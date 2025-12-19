from models.powerplant import Powerplant
from dtos.fuel_request import FuelRequest
from dtos.power_plant_request import PowerPlantRequest


class GasFired(Powerplant):
    
    def __init__(self, power_plant_dto: PowerPlantRequest):
        super().__init__(power_plant_dto)
    
    def compute_cost(self, fuels: FuelRequest) -> float:
        """Compute cost per MWh: gas_price / efficiency."""
        return fuels.gas_euro_per_mwh / self.efficiency

