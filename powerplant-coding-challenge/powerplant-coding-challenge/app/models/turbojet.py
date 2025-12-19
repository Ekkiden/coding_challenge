from models.powerplant import Powerplant
from dtos.fuel_request import FuelRequest
from dtos.power_plant_request import PowerPlantRequest


class Turbojet(Powerplant):
    
    def __init__(self, power_plant_dto: PowerPlantRequest):
        super().__init__(power_plant_dto)
    
    def compute_cost(self, fuels: FuelRequest) -> float:
        """Compute cost per MWh: kerosine_price / efficiency."""
        return fuels.kerosine_euro_per_mwh / self.efficiency

