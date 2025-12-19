from models.powerplant import Powerplant
from dtos.fuel_request import FuelRequest
from dtos.power_plant_request import PowerPlantRequest


class WindTurbine(Powerplant):
    
    def __init__(self, power_plant_dto: PowerPlantRequest):
        super().__init__(power_plant_dto)
    
    def compute_cost(self, fuels: FuelRequest) -> float:
        """Compute cost per MWh: wind turbines generate power at zero cost."""
        return 0.0
    
    def get_available_power(self, fuels: FuelRequest) -> float:
        """Get available power considering wind percentage."""
        return self.pmax * (fuels.wind_percent / 100.0)

