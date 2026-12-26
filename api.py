"""The price service: uv run uvicorn api:app"""

import os

import joblib
import pandas as pd
from fastapi import FastAPI

from train import FEATURES, MODEL

app = FastAPI()
model = joblib.load(MODEL)


@app.get("/version")
def version():
    """Tell which version of the application is running."""
    return {"version": os.environ.get("VERSION", "local")}


@app.get("/price")
def price(code_commune: str, surface: float, pieces: int):
    """Estimate the price per m² of a flat."""
    flat = pd.DataFrame([[code_commune, surface, pieces]], columns=FEATURES)
    return {"prix_m2": round(model.predict(flat)[0])}
