# app/models.py
from pydantic import BaseModel, Field
from typing import List, Literal


class FuelInfo(BaseModel):
    gas: float = Field(..., alias="gas(euro/MWh)", gt=0.0)
    kerosine: float = Field(..., alias="kerosine(euro/MWh)", gt=0.0)
    co2: float = Field(..., alias="co2(euro/ton)", gt=0.0)
    wind: float = Field(..., alias="wind(%)", le=100)

    model_config = {
        "populate_by_name": True,
        "extra": "ignore"
    }


class PowerPlantSpec(BaseModel):
    name: str
    type: Literal["gasfired", "turbojet", "windturbine"]
    efficiency: float = Field(..., gt=0.0)
    pmin: float = Field(..., ge=0.0)
    pmax: float = Field(..., gt=0.0)

    model_config = {"extra": "ignore"}


class Payload(BaseModel):
    load: float = Field(..., gt=0.0)
    fuels: FuelInfo
    powerplants: List[PowerPlantSpec]

    model_config = {"extra": "ignore"}


class ProductionPlanItem(BaseModel):
    name: str
    p: float = Field(..., ge=0.0)


ProductionPlanResponse = list[ProductionPlanItem]