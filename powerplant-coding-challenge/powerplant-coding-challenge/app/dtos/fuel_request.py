from pydantic import BaseModel, Field


class FuelRequest(BaseModel):
    """Fuel cost model."""

    gas_euro_per_mwh: float = Field(..., alias="gas(euro/MWh)")
    kerosine_euro_per_mwh: float = Field(..., alias="kerosine(euro/MWh)")
    co2_euro_per_ton: float = Field(..., alias="co2(euro/ton)")
    wind_percent: float = Field(..., alias="wind(%)")

