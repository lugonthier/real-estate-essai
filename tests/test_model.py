"""The model that train.py has just written is good enough to be delivered."""

import json

import joblib
import pandas as pd

from train import FEATURES, METRICS, MODEL, load

LIMIT = 780  # €/m²: above this error, the model is not delivered


def test_the_error_is_below_the_limit():
    mae = json.loads(METRICS.read_text())["mae"]
    assert mae <= LIMIT, f"MAE {mae} €/m², limit {LIMIT}"


def test_every_estimate_is_plausible():
    _, test = load()
    prices = joblib.load(MODEL).predict(test[FEATURES])
    assert ((prices > 500) & (prices < 20_000)).all()


def test_an_unknown_commune_gets_a_price():
    flat = pd.DataFrame([["99999", 60, 3]], columns=FEATURES)
    assert joblib.load(MODEL).predict(flat)[0] > 0
