"""Train the model on January to September 2024, measure it on October to December: uv run train.py"""

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OrdinalEncoder

FEATURES = ["code_commune", "surface_reelle_bati", "nombre_pieces_principales"]
MODEL = Path("model/model.joblib")
METRICS = Path("model/metrics.json")

# The smallest number of sales in a leaf of a tree: the larger it is, the lighter the model.
MIN_SAMPLES_LEAF = 200


def load():
    """Read the sales. Return those that train the model, and those that measure it."""
    sales = pd.read_csv("data/ventes.csv.gz", dtype={"code_commune": str})
    return sales[sales["date_mutation"] < "2024-10-01"], sales[sales["date_mutation"] >= "2024-10-01"]


def build():
    """Return a model that has not learned anything yet."""
    prepare = ColumnTransformer([
        ("commune", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), ["code_commune"]),
        ("numbers", SimpleImputer(strategy="median"), FEATURES[1:]),
    ])
    forest = RandomForestRegressor(n_estimators=100, min_samples_leaf=MIN_SAMPLES_LEAF, random_state=0)
    return make_pipeline(prepare, forest)


if __name__ == "__main__":
    train, test = load()
    model = build().fit(train[FEATURES], train["prix_m2"])
    mae = mean_absolute_error(test["prix_m2"], model.predict(test[FEATURES]))

    MODEL.parent.mkdir(exist_ok=True)
    joblib.dump(model, MODEL, compress=3)
    metrics = {"mae": round(float(mae), 1), "size_kb": round(MODEL.stat().st_size / 1000)}
    METRICS.write_text(json.dumps(metrics))
    print(f"MAE {metrics['mae']} €/m², model of {metrics['size_kb']} kB")
