"""Contrats de restitution : intégrité, sélections, calculs et tableurs."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pandas as pd
from openpyxl import load_workbook

from scripts.dashboard.catalog import (EvidenceError, Repository, contained_path,
                                       forecast_scores, numbers, position_totals, select)
from scripts.dashboard.export import export_csv, export_workbook, safe_csv_text


class DashboardContractTests(unittest.TestCase):
    def fixture(self, root):
        run = root / 'reports/phase05/example'
        (run / 'tables').mkdir(parents=True)
        raw = b'date,demand_mwh,fixed_mwh,short_mwh,long_mwh,open_mwh,strategy\n2027-01-01,10,8,2,0,2,balanced\n'
        table = run / 'tables/portfolio_daily_positions.csv'
        table.write_bytes(raw)
        manifest = {'artifacts': {'tables/portfolio_daily_positions.csv': sha256(raw).hexdigest()},
                    'tables': {'portfolio_daily_positions': {'rows': 1, 'columns': ['date', 'demand_mwh', 'fixed_mwh', 'short_mwh', 'long_mwh', 'open_mwh', 'strategy']}}}
        manifest_path = run / 'manifest.json'
        manifest_path.write_text(json.dumps(manifest))
        config = {'schema_version': 1, 'sources': {phase: {'run': 'reports/phase05/example',
                  'manifest_sha256': sha256(manifest_path.read_bytes()).hexdigest()} for phase in ('03', '04', '05', '06', '07')}}
        (root / 'config').mkdir()
        (root / 'config/dashboard_sources.json').write_text(json.dumps(config))
        return Repository(root), table, manifest_path

    def test_artifact_tampering_is_refused_even_after_first_read(self):
        with TemporaryDirectory() as temporary:
            repo, table, _ = self.fixture(Path(temporary))
            frame, meta = repo.evidence('positions')
            self.assertEqual(frame['__source_record'].tolist(), [1])
            self.assertEqual(meta['scope'], 'Portefeuille électrique entièrement simulé, 2025')
            table.write_bytes(table.read_bytes().replace(b',10,', b',99,'))
            with self.assertRaises(EvidenceError):
                repo.table('positions')

    def test_manifest_tampering_is_refused(self):
        with TemporaryDirectory() as temporary:
            repo, _, manifest = self.fixture(Path(temporary))
            manifest.write_text('{}')
            with self.assertRaises(EvidenceError):
                repo.table('positions')

    def test_unlisted_tables_missing_sources_and_wrong_phase_are_refused(self):
        with TemporaryDirectory() as temporary:
            repo, table, _ = self.fixture(Path(temporary))
            for key in ('../.env', 'scenario_costs', 'investing', 'anything'):
                with self.assertRaises(EvidenceError):
                    repo.table(key)
            with self.assertRaises(EvidenceError):
                repo.manifest('04')
            table.unlink()
            with self.assertRaises(EvidenceError):
                repo.table('positions')

    def test_traversal_absolute_and_symlink_escape_are_refused(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name in ('../../.env', '/etc/passwd'):
                with self.assertRaises(EvidenceError):
                    contained_path(root, name)
            (root / 'escape').symlink_to('/tmp', target_is_directory=True)
            with self.assertRaises(EvidenceError):
                contained_path(root, 'escape/something')

    def test_date_filter_is_inclusive_and_keeps_source_identity(self):
        frame = pd.DataFrame({'date': ['2027-01-01', '2027-01-02', '2027-01-03'],
                              'strategy': ['a', 'b', 'a'], '__source_record': [1, 2, 3]})
        result = select(frame, equals={'strategy': 'a'}, date_column='date', start='2027-01-01', end='2027-01-03')
        self.assertEqual(result['__source_record'].tolist(), [1, 3])
        self.assertTrue(select(frame, date_column='date', start='2028-01-01').empty)
        self.assertEqual(len(frame), 3)
        with self.assertRaises(EvidenceError):
            select(frame, date_column='date', start='2027-02-01', end='2027-01-01')

    def test_missing_numbers_are_not_zero_and_invalid_numbers_are_refused(self):
        frame = pd.DataFrame({'energy': ['1.5', '', '0', '-2']})
        result = numbers(frame, 'energy')
        self.assertTrue(pd.isna(result.energy.iloc[1]))
        self.assertEqual(frame.energy.iloc[1], '')
        self.assertEqual(result.energy.iloc[3], -2)
        for value in ('not-a-number', 'inf', '-inf'):
            with self.assertRaises(EvidenceError):
                numbers(pd.DataFrame({'energy': [value]}), 'energy')

    def test_short_and_long_positions_do_not_cancel_and_coverage_is_weighted(self):
        frame = pd.DataFrame({'demand_mwh': ['10', '30'], 'fixed_mwh': ['20', '15'],
                              'short_mwh': ['0', '15'], 'long_mwh': ['10', '0'], 'open_mwh': ['-10', '15']})
        result = position_totals(frame)
        self.assertEqual(result['short_mwh'], 15)
        self.assertEqual(result['long_mwh'], 10)
        self.assertEqual(result['open_mwh'], 5)
        self.assertEqual(result['coverage_pct'], 87.5)

    def test_forecast_selection_scores_are_deterministic(self):
        frame = pd.DataFrame({'actual_mwh': ['10', '20'], 'predicted_mwh': ['12', '16'],
                              'lower_90_mwh': ['9', '15'], 'upper_90_mwh': ['13', '19']})
        result = forecast_scores(frame)
        self.assertEqual(result['mae_mwh'], 3)
        self.assertEqual(result['bias_mwh'], -1)
        self.assertEqual(result['empirical_coverage'], .5)
        self.assertEqual(result['wape_pct'], 20)
        self.assertEqual(forecast_scores(frame.iloc[:0]), {})

    def export_fixture(self):
        frame = pd.DataFrame({'__source_record': [2, 5], 'amount': ['12.123456789', '-2'],
                              'evidence': ['=HYPERLINK("bad")', '@SUM(1)']})
        meta = dict(dataset='test', scope='Fictif', unit='CHF', limitation='Simulation seulement',
                    run='reports/phase05/example', artifact='tables/test.csv', table_sha256='abc', manifest_sha256='def')
        return frame, meta

    def test_csv_neutralizes_formulas_preserves_decimal_and_provenance(self):
        frame, meta = self.export_fixture()
        result = pd.read_csv(BytesIO(export_csv(frame, meta, {'year': 2027})), dtype=str, keep_default_na=False)
        self.assertEqual(result.amount.tolist(), ['12.123456789', '-2'])
        self.assertTrue(result.evidence.iloc[0].startswith("'="))
        self.assertEqual(result['__source_record'].tolist(), ['2', '5'])
        self.assertEqual(result['__source_sha256'].tolist(), ['abc', 'abc'])
        self.assertIn('2027', result['__filters'].iloc[0])
        for value in ('=1+1', ' +cmd', '-cmd', '@SUM(1)', '\t=1', '\n=1'):
            self.assertTrue(safe_csv_text(value).startswith("'"))
        self.assertEqual(frame.evidence.iloc[0], '=HYPERLINK("bad")')

    def test_excel_cells_are_text_and_workbook_replays_exactly(self):
        frame, meta = self.export_fixture()
        first = export_workbook(frame, meta, {'year': 2027})
        self.assertEqual(first, export_workbook(frame, meta, {'year': 2027}))
        book = load_workbook(BytesIO(first), data_only=False)
        self.assertEqual(book['Selection']['B2'].value, '12.123456789')
        self.assertEqual(book['Selection']['C2'].value, '=HYPERLINK("bad")')
        self.assertEqual(book['Selection']['C2'].data_type, 's')
        context = dict(book['Contexte'].values)
        self.assertEqual(context['scope'], 'Fictif')
        self.assertIn('2027', context['filters'])


class DashboardInteractionTests(unittest.TestCase):
    def test_navigation_filters_empty_period_and_excel(self):
        from streamlit.testing.v1 import AppTest
        from scripts.dashboard.catalog import ROOT
        from scripts.dashboard.ui import PAGES

        app = AppTest.from_file(str(ROOT / 'app/dashboard.py'), default_timeout=30).run()

        def healthy():
            self.assertFalse(app.exception, [e.message for e in app.exception])
            self.assertFalse(app.error, [e.value for e in app.error])

        healthy()
        for page in PAGES:
            app.radio(key='page').set_value(page).run()
            healthy()
        # All primary modes, then every option of their dependent selectors.
        for page, primary in [('Données & qualité', 'demand_scope'),
                              ('Prévisions', 'forecast_target'),
                              ('Marchés', 'market_indicator'),
                              ('Court terme simulé', 'ops_strategy'),
                              ('Portefeuille & risques', 'risk_horizon'),
                              ('Tarifs', 'tariff_kind'), ('Énergie verte', 'green_mode')]:
            app.radio(key='page').set_value(page).run()
            for value in list(app.selectbox(key=primary).options):
                app.selectbox(key=primary).select(value).run()
                healthy()
                for key in [w.key for w in app.selectbox if w.key != primary]:
                    for option in list(app.selectbox(key=key).options):
                        app.selectbox(key=key).select(option).run()
                        healthy()
                for key in [w.key for w in app.button if w.key.startswith('prepare_')]:
                    app.button(key=key).click().run()
                    healthy()
                    dataset = key.removeprefix('prepare_')
                    self.assertTrue(any(w.key == f'xlsx_{dataset}' for w in app.get('download_button')))
        app.radio(key='page').set_value('Court terme simulé').run()
        first = app.date_input(key='ops_period').value[0]
        app.date_input(key='ops_period').set_value((first,)).run()
        healthy()
        self.assertTrue(any('date de début' in item.value for item in app.info))


if __name__ == '__main__':
    unittest.main()
