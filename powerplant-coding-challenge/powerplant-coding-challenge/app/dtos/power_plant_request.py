from pydantic import BaseModel


class PowerPlantRequest(BaseModel):
    """Power plant model."""

    name: str
    type: str
    efficiency: float
    pmin: float
    pmax: float

