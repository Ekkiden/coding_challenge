import logging
from typing import List
from dtos.production_plan_request import ProductionPlanRequest
from dtos.plants_allocation_response import PlantsAllocationResponse
from models.gasfired import GasFired
from models.turbojet import Turbojet
from models.windturbine import WindTurbine
from models.powerplant import Powerplant



class ProductionPlanService:
    """Service for calculating production plans."""
    
    def __init__(self):
        """Initialize the production plan service."""
        logging.info("ProductionPlanService initialized")
    
    def _instantiate_powerplant(self, power_plant_dto) -> Powerplant:
        """Instantiate the appropriate powerplant object based on type."""
        plant_type = power_plant_dto.type.lower()
        if plant_type == "gasfired":
            return GasFired(power_plant_dto)
        elif plant_type == "turbojet":
            return Turbojet(power_plant_dto)
        elif plant_type == "windturbine":
            return WindTurbine(power_plant_dto)
        else:
            raise ValueError(f"Unknown powerplant type: {plant_type}")
    
    def _create_powerplant_objects(self, powerplants: list) -> List[Powerplant]:
        """Create powerplant objects from DTOs."""
        return [self._instantiate_powerplant(pp) for pp in powerplants]
    
    def _calculate_merit_order(self, plant_objects: List[Powerplant], fuels) -> List[tuple]:
        """Calculate costs and sort powerplants by merit order (cost)."""
        plant_costs = [(i, plant, plant.compute_cost(fuels)) for i, plant in enumerate(plant_objects)]
        plant_costs.sort(key=lambda x: (x[2], x[0]))  # Sort by cost, then by original index
        return plant_costs
    
    def _calculate_power_allocation(self, power_to_allocate: float, plant: Powerplant, available_power: float) -> float:
        """Calculate power allocation respecting pmin constraint and rounding."""
        # Check pmin constraint: if we need to use this plant and it's below pmin, use pmin
        if power_to_allocate > 0 and power_to_allocate < plant.pmin and plant.pmin > 0:
            power_to_allocate = plant.pmin
        
        # Ensure we don't exceed available power
        power_to_allocate = min(power_to_allocate, available_power)
        
        # Round to 0.1 MWh
        return round(power_to_allocate * 10) / 10.0
    
    def _allocate_initial_load(self, remaining_load: float, plant_costs: List[tuple], fuels, allocations: dict) -> float:
        """First pass: allocate in merit order, skipping plants where remaining_load < pmin."""
        for idx, plant, cost in plant_costs:
            available_power = plant.get_available_power(fuels)
            
            if remaining_load <= 0:
                allocations[plant.name] = 0.0
            elif remaining_load <= available_power:
                # If remaining load is less than pmin and pmin > 0, skip this plant
                if remaining_load > 0 and remaining_load < plant.pmin and plant.pmin > 0:
                    allocations[plant.name] = 0.0
                else:
                    power_to_allocate = min(remaining_load, available_power)
                    # If using this plant, ensure it meets pmin if power > 0
                    if power_to_allocate > 0 and power_to_allocate < plant.pmin:
                        power_to_allocate = plant.pmin
                    power_to_allocate = min(power_to_allocate, available_power)
                    allocations[plant.name] = round(power_to_allocate * 10) / 10.0
                    remaining_load -= power_to_allocate
            else:
                # Allocate full available power
                power_to_allocate = available_power
                allocations[plant.name] = round(power_to_allocate * 10) / 10.0
                remaining_load -= power_to_allocate
        
        return remaining_load
    
    def _allocate_remaining_load(self, remaining_load: float, plant_costs: List[tuple], fuels, allocations: dict) -> float:
        """Second pass: handle remaining load by turning on additional plants with pmin."""
        if remaining_load > 0.01:
            for idx, plant, cost in plant_costs:
                if allocations.get(plant.name, 0) == 0 and remaining_load > 0.01:
                    available_power = plant.get_available_power(fuels)
                    # If we need to use this plant, use at least pmin
                    if remaining_load < plant.pmin and plant.pmin <= available_power:
                        # Use pmin, which will cause over-allocation
                        allocations[plant.name] = round(plant.pmin * 10) / 10.0
                        excess = plant.pmin - remaining_load
                        remaining_load = -excess  # Negative means we have excess
                    elif remaining_load <= available_power:
                        power_to_allocate = max(remaining_load, plant.pmin) if plant.pmin > 0 else remaining_load
                        power_to_allocate = min(power_to_allocate, available_power)
                        allocations[plant.name] = round(power_to_allocate * 10) / 10.0
                        remaining_load -= power_to_allocate
        
        return remaining_load
    
    def _reduce_excess_power(self, excess: float, plant_costs: List[tuple], allocations: dict) -> None:
        """Third pass: reduce excess power from marginal plants in reverse merit order."""
        # Reduce from plants in reverse merit order (most expensive first)
        for idx, plant, cost in reversed(plant_costs):
            current_power = allocations.get(plant.name, 0)
            if current_power > 0 and excess > 0.01:
                # Can we reduce this plant's power?
                min_power = plant.pmin if current_power >= plant.pmin else 0
                reduction = min(excess, current_power - min_power)
                if reduction > 0.01:
                    new_power = current_power - reduction
                    allocations[plant.name] = round(new_power * 10) / 10.0
                    excess -= reduction
    
    def _allocate_load_to_plants(self, load: float, plant_costs: List[tuple], fuels) -> dict:
        """Allocate load to powerplants following merit order."""
        allocations = {}
        remaining_load = load
        
        remaining_load = self._allocate_initial_load(remaining_load, plant_costs, fuels, allocations)
        remaining_load = self._allocate_remaining_load(remaining_load, plant_costs, fuels, allocations)
        
        # If we have excess (negative remaining_load), reduce from marginal plants
        if remaining_load < -0.01:
            self._reduce_excess_power(-remaining_load, plant_costs, allocations)
        
        return allocations
    
    def _adjust_for_rounding(self, load: float, allocations: dict, plant_costs: List[tuple]) -> None:
        """Adjust allocations to account for rounding differences, as the powers need to add up."""
        total_allocated = sum(allocations.values())
        difference = round((load - total_allocated) * 10) / 10.0
        
        if abs(difference) > 0.01:  # If difference is significant
            # Adjust the last plant that was allocated power (in merit order)
            for idx, plant, cost in reversed(plant_costs):
                if allocations.get(plant.name, 0) > 0:
                    new_power = round((allocations[plant.name] + difference) * 10) / 10.0
                    allocations[plant.name] = max(0.0, new_power)  # Ensure non-negative
                    break
    
    def _build_response(self, plant_objects: List[Powerplant], allocations: dict) -> List[PlantsAllocationResponse]:
        """Build response in original powerplant order."""
        return [PlantsAllocationResponse(name=plant.name, p=allocations.get(plant.name, 0.0)) 
                for plant in plant_objects]
    
    def calculate_production_plan(self, load: float, fuels, powerplants: list) -> List[PlantsAllocationResponse]:
        """Calculate production plan for given load and powerplants."""
        logging.info(
            f"Calculating production plan for load: {load} MWh, "
            f"with {len(powerplants)} powerplants"
        )
        
        # Algorithm Steps:
        plant_objects = self._create_powerplant_objects(powerplants)
        
        plant_costs = self._calculate_merit_order(plant_objects, fuels)
        
        allocations = self._allocate_load_to_plants(load, plant_costs, fuels)
        
        # Adjust for rounding while respecting constraints
        self._adjust_for_rounding(load, allocations, plant_costs)
        
        
        return self._build_response(plant_objects, allocations)

