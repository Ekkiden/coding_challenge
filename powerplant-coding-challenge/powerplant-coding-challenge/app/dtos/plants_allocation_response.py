from pydantic import BaseModel


class PlantsAllocationResponse(BaseModel):
    """Plants allocation response model."""

    name: str
    p: float

