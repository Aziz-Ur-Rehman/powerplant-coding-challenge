# app/main.py
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import logging

from .models import Payload
from .solver import find_production_plan, LoadCouldNotBeMatchedError

app = FastAPI(title="Production Plan API")

logger = logging.getLogger("production_plan_api")
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
logger.setLevel(logging.INFO)


@app.post("/productionplan", response_class=JSONResponse)
async def productionplan(payload: Payload):
    try:
        plan, order = find_production_plan(
            payload.load, payload.fuels, payload.powerplants
        )

        for p in payload.powerplants:
            plan.setdefault(p.name, 0.0)

        active = [
            {"name": p.name, "p": plan[p.name]}
            for p in order
            if plan[p.name] > 0
        ]

        zeroes = [
            {"name": p.name, "p": 0.0}
            for p in payload.powerplants
            if plan[p.name] == 0
        ]

        result = active + zeroes
        return JSONResponse(content=result)

    except LoadCouldNotBeMatchedError as le:
        logger.warning(f"Load could not be matched: {le}")
        raise HTTPException(
            status_code=400,
            detail="Load cannot be matched with available powerplants and constraints."
        )

    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))

    except Exception as exc:
        logger.exception("Unexpected error")
        raise HTTPException(status_code=500, detail="Internal server error")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8888)
