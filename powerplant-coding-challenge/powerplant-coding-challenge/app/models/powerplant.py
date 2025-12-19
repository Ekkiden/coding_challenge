from abc import ABC, abstractmethod
from dtos.fuel_request import FuelRequest
from dtos.power_plant_request import PowerPlantRequest


class Powerplant(ABC):
    
    def __init__(self, power_plant_dto: PowerPlantRequest):
        self.name = power_plant_dto.name
        self.type = power_plant_dto.type
        self.efficiency = power_plant_dto.efficiency
        self.pmin = power_plant_dto.pmin
        self.pmax = power_plant_dto.pmax
        self.power_plant_dto = power_plant_dto
    
    @abstractmethod
    def compute_cost(self, fuels: FuelRequest) -> float:
        """Compute the cost per MWh for this powerplant."""
        pass
    
    def get_available_power(self, fuels: FuelRequest) -> float:
        """Get available power considering constraints (e.g., wind percentage)."""
        return self.pmax
