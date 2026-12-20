"""Contrats typés communs à REST et MCP ; aucune entrée de chemin ou SQL."""
from datetime import date, datetime
import re
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

DatasetKey = Literal['demand', 'quality', 'spot', 'gas', 'fx', 'forecast', 'forecast_metrics',
                     'positions', 'budget', 'risk', 'stress', 'electric_tariffs', 'gas_tariffs',
                     'feed_in', 'tariff_anomalies', 'production', 'mix', 'go', 'go_quarters', 'transition',
                     'monitor', 'monitor_metrics', 'monitor_watch', 'monitor_drift', 'freshness',
                     'weather_observations', 'weather_latest', 'weather_evaluation', 'qualification',
                     'market_spot', 'market_gas', 'market_fx']
Strategy = Literal['unhedged', 'balanced', 'balanced_fx_hedged', 'high_cover']
Recipe = Literal['persistence', 'seasonal_week', 'ridge_load', 'ridge_weather',
                 'lgb_load', 'lgb_weather', 'lgb_weather_regularized']
GoScenario = Literal['seasonal_mismatch', 'quarter_aligned', 'efficiency_10pct',
                     'late_cancellation', 'domestic_target']
ShortText = Annotated[str, Field(strict=True, min_length=1, max_length=100)]


class Contract(BaseModel):
    model_config = ConfigDict(extra='forbid')


class Period(Contract):
    start: date | None = None
    end: date | None = None

    @field_validator('start', 'end', mode='before')
    @classmethod
    def civil_date(cls, value):
        if value is None or (isinstance(value, date) and not isinstance(value, datetime)):
            return value
        if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
            raise ValueError('Date civile ISO attendue.')
        return value

    @model_validator(mode='after')
    def ordered_period(self):
        if self.start and self.end and self.start > self.end:
            raise ValueError('Période inversée.')
        return self


class Selection(Period):
    dataset: DatasetKey
    equals: dict[ShortText, ShortText] = Field(default_factory=dict, max_length=8)


class Query(Selection):
    offset: int = Field(default=0, ge=0, le=100000, strict=True)
    limit: int = Field(default=200, ge=1, le=500, strict=True)


class PositionRequest(Period):
    strategy: Strategy


class ForecastRequest(Period):
    target: Literal['ch', 'ne']
    horizon: Literal[1, 2, 7]
    recipe: Recipe

    @field_validator('horizon', mode='before')
    @classmethod
    def integer_horizon(cls, value):
        if type(value) is not int:
            raise ValueError('Horizon entier attendu.')
        return value


class GoRequest(Contract):
    scenario: GoScenario


class Envelope(Contract):
    request_id: str
    operation: str
    result: dict
    provenance: list[dict]
