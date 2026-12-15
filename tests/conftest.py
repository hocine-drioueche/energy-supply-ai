"""La CI utilise des fixtures synthétiques ; les recettes locales gardent tout."""
import pytest


def pytest_collection_modifyitems(items):
    for item in items:
        needs_local = (item.path.name in {'test_phase10_copilot.py', 'test_phase06_tariffs.py', 'test_weather_ingestion.py'} or
                       item.name in {'test_versions_preserve_availability_and_cross_rate_direction',
                                     'test_interrupted_grid_batch_stays_unpublished'})
        if (needs_local or
                (item.path.name == 'test_phase08_dashboard.py' and item.cls and item.cls.__name__ == 'DashboardInteractionTests')):
            item.add_marker(pytest.mark.local_data)
