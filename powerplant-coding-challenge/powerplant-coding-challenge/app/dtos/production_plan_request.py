from typing import List
from pydantic import BaseModel
from dtos.fuel_request import FuelRequest
from dtos.power_plant_request import PowerPlantRequest


class ProductionPlanRequest(BaseModel):
    """Production plan request model."""

    load: float
    fuels: FuelRequest
    powerplants: List[PowerPlantRequest]

