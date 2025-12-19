import logging
from typing import List
from fastapi import APIRouter, HTTPException, status
from dtos.production_plan_request import ProductionPlanRequest
from dtos.plants_allocation_response import PlantsAllocationResponse
from services.production_plan_service import ProductionPlanService


logger = logging.getLogger(__name__)
router = APIRouter()



@router.post(
    "/productionplan",
    response_model=List[PlantsAllocationResponse],
    status_code=status.HTTP_200_OK,
    summary="Calculate production plan",
    description="Calculate how much power each powerplant should produce to meet the load",
)
def calculate_production_plan(request: ProductionPlanRequest):
    """Calculate production plan endpoint."""
    try:
        service = ProductionPlanService()
        load = request.load
        fuels = request.fuels
        powerplants = request.powerplants
        result = service.calculate_production_plan(load, fuels, powerplants)

        return result

    except Exception as e:
        logger.exception(f"Unexpected error in production plan calculation: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while calculating the production plan",
        )




