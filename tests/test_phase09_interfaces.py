"""Recette REST/MCP : filtres, preuves, limites, refus et journal sans entrée brute."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from openpyxl import load_workbook
import pandas as pd
from pydantic import ValidationError

from app.api import create_app
from app.mcp_server import TOOLS, create_server
from fastmcp import Client
from fastmcp.exceptions import ToolError
from scripts.dashboard.catalog import DATASETS, Repository
from scripts.interfaces.models import Query
from scripts.interfaces.service import AuditLog, EnergyService, ServiceError


def fixture(root, *, missing=False):
    run = root / 'reports/phase05/example'
    (run / 'tables').mkdir(parents=True)
    raw = ('date,strategy,demand_mwh,fixed_mwh,short_mwh,long_mwh,open_mwh\n'
           '2025-01-01,balanced,10,20,0,10,-10\n'
           f'2025-01-02,balanced,{"" if missing else "30"},15,15,0,15\n').encode()
    table = run / 'tables/portfolio_daily_positions.csv'
    table.write_bytes(raw)
    manifest = {'artifacts': {'tables/portfolio_daily_positions.csv': sha256(raw).hexdigest()},
                'tables': {'portfolio_daily_positions': {'rows': 2, 'columns': raw.decode().splitlines()[0].split(',')}}}
    manifest_path = run / 'manifest.json'
    manifest_path.write_text(json.dumps(manifest))
    (root / 'config').mkdir()
    (root / 'config/dashboard_sources.json').write_text(json.dumps({'schema_version': 1,
        'sources': {phase: {'run': 'reports/phase05/example', 'manifest_sha256': sha256(manifest_path.read_bytes()).hexdigest()}
                    for phase in ('03', '04', '05', '06', '07')}}))
    return Repository(root), table


class InterfaceCase(unittest.TestCase):
    def setUp(self):
        self.temporary = TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.repository, self.table = fixture(self.root)
        self.log = AuditLog(self.root, 'events.jsonl')
        self.service = EnergyService(self.repository, self.log)

    def events(self):
        return [json.loads(line) for line in (self.root / 'events.jsonl').read_text().splitlines()]


class ServiceTests(InterfaceCase):
    def test_pagination_inclusive_period_and_source_ranges(self):
        first = self.service.invoke('query', {'dataset': 'positions', 'limit': 1})
        self.assertEqual(first['result']['next_offset'], 1)
        second = self.service.invoke('query', {'dataset': 'positions', 'offset': 1, 'limit': 1})
        self.assertEqual(second['result']['rows'][0]['__source_record'], 2)
        self.assertIsNone(second['result']['next_offset'])
        selection = self.service.invoke('query', {'dataset': 'positions', 'start': '2025-01-02', 'end': '2025-01-02'})
        self.assertEqual(selection['provenance'][0]['source_record_ranges'], [[2, 2]])
        self.assertEqual(selection['result']['total_records'], 1)
        empty = self.service.invoke('query', {'dataset': 'positions', 'start': '2026-01-01'})
        self.assertEqual(empty['result']['rows'], [])
        self.assertEqual(empty['provenance'][0]['source_record_ranges'], [])

    def test_short_long_are_separate_and_coverage_is_weighted(self):
        metrics = self.service.invoke('positions', {'strategy': 'balanced'})['result']['metrics']
        self.assertEqual(metrics['short_mwh'], 15)
        self.assertEqual(metrics['long_mwh'], 10)
        self.assertEqual(metrics['open_mwh'], 5)
        self.assertEqual(metrics['coverage_pct'], 87.5)
        empty = self.service.invoke('positions', {'strategy': 'balanced', 'start': '2026-01-01'})
        self.assertTrue(all(value is None for value in empty['result']['metrics'].values()))

    def test_missing_position_is_not_aggregated_as_complete(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            repo, _ = fixture(root, missing=True)
            result = EnergyService(repo, AuditLog(root, 'events.jsonl')).invoke('positions', {'strategy': 'balanced'})
            self.assertEqual(result['result']['missing_numeric_records'], 1)
            self.assertTrue(all(value is None for value in result['result']['metrics'].values()))

    def test_tampering_after_first_read_is_refused_and_audited(self):
        self.service.invoke('query', {'dataset': 'positions'})
        self.table.write_bytes(self.table.read_bytes().replace(b',10,20,', b',99,20,'))
        with self.assertRaises(ServiceError) as raised:
            self.service.invoke('query', {'dataset': 'positions'})
        self.assertEqual(raised.exception.code, 'evidence_unavailable')
        self.assertEqual(self.events()[-1]['status'], 'evidence_unavailable')

    def test_unknown_operations_filters_and_inputs_are_refused_without_echo(self):
        for operation, request in [('query', {'dataset': '../UNTRUSTED_TEST_INPUT'}),
                                   ('query', {'dataset': 'positions', 'equals': {'open_mwh': '15'}}),
                                   ('query', {'dataset': 'positions', 'equals': {'strategy': 'UNTRUSTED_TEST_INPUT'}}),
                                   ('query', {'dataset': 'risk', 'start': '2025-01-01'}),
                                   ('query', {'dataset': 'positions', 'sql': 'UNTRUSTED_TEST_INPUT'}),
                                   ('execute', {'command': 'UNTRUSTED_TEST_INPUT'}),
                                   ('positions', {'strategy': ['balanced', 'unhedged']})]:
            with self.assertRaises(ServiceError):
                self.service.invoke(operation, request)
        self.assertNotIn('UNTRUSTED_TEST_INPUT', (self.root / 'events.jsonl').read_text())
        self.assertEqual(len(self.events()), 7)

    def test_query_schema_refuses_extra_parameters_and_unbounded_pages(self):
        for extra in ({'limit': 0}, {'limit': 501}, {'limit': True}, {'offset': -1},
                      {'offset': 100001}, {'limit': 1.5}, {'start': '2025-02-01', 'end': '2025-01-01'},
                      {'start': 'not-a-date'}, {'start': 0}, {'path': '/etc/passwd'}):
            with self.assertRaises(ValidationError):
                Query.model_validate({'dataset': 'positions', **extra})

    def test_journal_correlates_ids_and_handles_concurrent_appends(self):
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda _: self.service.invoke('query', {'dataset': 'positions'}), range(12)))
        events = self.events()
        self.assertEqual({event['request_id'] for event in events}, {item['request_id'] for item in results})
        self.assertEqual(len(events), 12)
        self.assertNotIn('filters', events[0]['provenance'][0])

    def test_journal_failure_and_symlink_escape_suspend_the_call(self):
        (self.root / 'escape').symlink_to('/tmp', target_is_directory=True)
        self.service.audit = AuditLog(self.root, 'escape/never_written.jsonl')
        with self.assertRaises(ServiceError) as raised:
            self.service.invoke('positions', {'strategy': 'balanced'})
        self.assertEqual(raised.exception.code, 'audit_unavailable')

    def test_export_is_whole_selection_and_text_preserves_precision(self):
        content, meta, request_id = self.service.export({'dataset': 'positions'}, 'csv')
        frame = pd.read_csv(BytesIO(content), dtype=str, keep_default_na=False)
        self.assertEqual(len(frame), 2)
        self.assertEqual(frame['__source_record'].tolist(), ['1', '2'])
        self.assertEqual(frame['__source_sha256'].iloc[0], meta['table_sha256'])
        content, _, _ = self.service.export({'dataset': 'positions'}, 'xlsx')
        book = load_workbook(BytesIO(content), data_only=False)
        self.assertEqual(book['Selection']['D2'].value, '10')
        self.assertEqual(book['Selection']['D2'].data_type, 's')
        self.assertEqual(dict(list(book['Contexte'].values)[1:])['exported_records'], '2')
        self.assertEqual(self.events()[0]['request_id'], request_id)
        with self.assertRaises(ServiceError):
            self.service.export({'dataset': 'positions', 'limit': 1}, 'csv')
        with self.assertRaises(ServiceError) as raised:
            self.service.export({'dataset': 'positions', 'start': '2026-01-01'}, 'csv')
        self.assertEqual(raised.exception.code, 'empty_selection')

    def test_large_export_is_refused_before_serialization(self):
        frame, meta = self.repository.evidence('positions')
        oversized = pd.concat([frame] * 5001, ignore_index=True)
        with patch.object(self.repository, 'evidence', return_value=(oversized, meta)):
            with self.assertRaises(ServiceError) as raised:
                self.service.export({'dataset': 'positions'}, 'xlsx')
        self.assertEqual(raised.exception.code, 'export_too_large')

    def test_incomplete_forecast_exposes_scoring_population_without_imputation(self):
        frame = pd.DataFrame({'__source_record': [1, 2, 3], 'delivery_date': ['2025-01-01', '2025-01-02', '2025-01-03'],
            'target': ['ch'] * 3, 'horizon': ['1'] * 3, 'recipe': ['persistence'] * 3,
            'actual_mwh': ['10', '', '20'], 'predicted_mwh': ['12', '99', '16'],
            'lower_90_mwh': ['9', '0', '15'], 'upper_90_mwh': ['13', '100', '19']})
        with patch.object(self.repository, 'evidence', return_value=(frame, {'dataset': 'forecast'})):
            result = self.service.invoke('forecast', {'target': 'ch', 'horizon': 1, 'recipe': 'persistence'})['result']
        self.assertEqual((result['records'], result['scored_records'], result['missing_numeric_records']), (3, 2, 1))
        self.assertEqual(result['metrics']['mae_mwh'], 3)
        self.assertEqual(result['metrics']['empirical_coverage'], .5)


class ApiTests(InterfaceCase):
    def client(self):
        return TestClient(create_app(self.service), base_url='http://127.0.0.1:8009', client=('127.0.0.1', 12345))

    def test_rest_envelope_openapi_and_export_headers(self):
        with self.client() as client:
            schema = client.get('/openapi.json').json()
            self.assertIn('/v1/query', schema['paths'])
            self.assertFalse(schema['components']['schemas']['Query']['additionalProperties'])
            response = client.post('/v1/query', json={'dataset': 'positions', 'limit': 1})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()['result']['total_records'], 2)
            request_id = response.json()['request_id']
            exported = client.post('/v1/exports/csv', json={'dataset': 'positions'})
            self.assertEqual(exported.status_code, 200)
            self.assertEqual(exported.headers['x-exported-records'], '2')
            self.assertEqual(len(pd.read_csv(BytesIO(exported.content))), 2)
            self.assertEqual(exported.headers['cache-control'], 'no-store')
        self.assertIn(request_id, {event['request_id'] for event in self.events()})

    def test_rest_validation_and_errors_do_not_echo_inputs(self):
        with self.client() as client:
            for body in ({'dataset': '../UNTRUSTED_TEST_INPUT'}, {'dataset': 'positions', 'limit': 501},
                         {'dataset': 'positions', 'equals': {'strategy': 'UNTRUSTED_TEST_INPUT'}}):
                response = client.post('/v1/query', json=body)
                self.assertEqual(response.status_code, 422)
                self.assertNotIn('UNTRUSTED_TEST_INPUT', response.text)
            self.table.unlink()
            response = client.post('/v1/query', json={'dataset': 'positions'})
            self.assertEqual(response.status_code, 503)
            self.assertNotIn(str(self.root), response.text)
            response = client.delete('/v1/query')
            self.assertEqual(response.status_code, 404)

    def test_rest_refuses_remote_host_origin_and_oversized_chunked_body(self):
        with self.client() as client:
            for headers in ({'Host': 'evil.example'}, {'Origin': 'https://evil.example'}, {'Origin': 'null'}):
                self.assertEqual(client.get('/health', headers=headers).status_code, 403)
            response = client.post('/v1/query', content=iter([b'x' * 10000, b'x' * 10000]))
            self.assertEqual(response.status_code, 413)
        with TestClient(create_app(self.service), base_url='http://127.0.0.1', client=('192.0.2.1', 1234)) as client:
            self.assertEqual(client.get('/health').status_code, 403)

    def test_rest_journal_failure_suspends_valid_and_rejected_calls(self):
        with self.client() as client, patch.object(self.log, 'append', side_effect=OSError('unavailable')):
            for body in ({'dataset': 'positions'}, {'dataset': 'not_allowed'}):
                result = client.post('/v1/query', json=body)
                self.assertEqual(result.status_code, 503)
                self.assertEqual(result.json()['error']['code'], 'audit_unavailable')
            self.assertEqual(client.get('/health', headers={'Host': 'evil.example'}).status_code, 503)


class McpTests(unittest.IsolatedAsyncioTestCase):
    async def test_protocol_discovery_tools_resources_errors_and_journal(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            repo, _ = fixture(root)
            service = EnergyService(repo, AuditLog(root, 'events.jsonl'))
            async with Client(create_server(service)) as client:
                tools = await client.list_tools()
                self.assertEqual({tool.name for tool in tools}, TOOLS)
                for tool in tools:
                    self.assertTrue(tool.annotations.read_only_hint)
                    self.assertFalse(tool.annotations.destructive_hint)
                resources = await client.list_resources()
                self.assertEqual({str(item.uri) for item in resources}, {'energy://catalog', 'energy://policy'})
                result = await client.call_tool('position_summary', {'request': {'strategy': 'balanced'}})
                self.assertEqual(result.data['result']['metrics']['coverage_pct'], 87.5)
                result = await client.call_tool('query_data', {'request': {'dataset': 'positions', 'limit': 1}})
                self.assertEqual(result.data['result']['rows'][0]['__source_record'], 1)
                resource = await client.read_resource('energy://policy')
                self.assertTrue(json.loads(resource[0].text)['result']['local_only'])
                for name, body in [('query_data', {'request': {'dataset': '../UNTRUSTED_TEST_INPUT'}}),
                                   ('query_data', {'request': {'dataset': 'positions', 'limit': 501}}),
                                   ('execute', {})]:
                    with self.assertRaises(Exception) as raised:
                        await client.call_tool(name, body)
                    self.assertNotIn('UNTRUSTED_TEST_INPUT', str(raised.exception))
            events = [json.loads(line) for line in (root / 'events.jsonl').read_text().splitlines()]
            self.assertEqual(len(events), 6)
            self.assertTrue(all(item['transport'] == 'mcp' for item in events))
            self.assertNotIn('UNTRUSTED_TEST_INPUT', (root / 'events.jsonl').read_text())


if __name__ == '__main__':
    unittest.main()
