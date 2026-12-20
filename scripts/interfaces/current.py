"""Extension locale vérifiée pour le Copilot, sans changement des lots historiques."""
from scripts.dashboard.current import DashboardRepository
from scripts.dashboard.freshness import current_status
from scripts.interfaces.service import EnergyService, FILTERS, DATES

ADDITIONAL_FILTERS = {
    'monitor': ('target', 'horizon', 'recipe', 'is_selected'),
    'monitor_metrics': ('target', 'horizon', 'recipe'),
    'monitor_watch': ('target', 'horizon', 'recipe'),
    'monitor_drift': ('target', 'horizon', 'recipe', 'feature'),
    'weather_observations': ('station',), 'weather_latest': ('station', 'model_name'),
    'weather_evaluation': ('station', 'model_name', 'horizon'),
    'qualification': ('target', 'horizon'), 'freshness': ('dataset',),
    'market_spot': (), 'market_gas': (), 'market_fx': (),
}


class CurrentEnergyService(EnergyService):
    filters = {**FILTERS, **ADDITIONAL_FILTERS}
    dates = {**DATES, 'monitor': 'delivery_date', 'monitor_watch': 'delivery_date',
             'monitor_drift': 'month', 'weather_observations': 'timestamp', 'weather_latest': 'valid_at',
             'market_spot': 'period_start', 'market_gas': 'period_start', 'market_fx': 'period_start'}
    datasets = {key: DashboardRepository.datasets[key] for key in (*FILTERS, *ADDITIONAL_FILTERS)}

    def __init__(self, repository=None, audit=None):
        super().__init__(repository=repository or DashboardRepository(), audit=audit)

    def selected(self, selection):
        frame, metadata = super().selected(selection)
        if selection.dataset == 'freshness':
            frame = current_status(frame)
            metadata['derived_fields'] = 'age_days et status recalculés à la lecture ; dates source inchangées'
        if selection.dataset.startswith('market_') and not selection.start and not selection.end:
            frame = frame.tail(30).reset_index(drop=True)
            records = frame['__source_record'].tolist()
            metadata.update(selected_records=len(frame),
                            source_record_ranges=[[int(n), int(n)] for n in records],
                            default_selection='30 derniers relevés publiés, sans imputation')
        return frame, metadata
