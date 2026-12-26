"""The sales are the ones the model expects."""

from train import FEATURES, load


def test_no_column_is_missing():
    for sales in load():
        assert {*FEATURES, "date_mutation", "prix_m2"} <= set(sales.columns)


def test_the_model_is_measured_on_later_sales():
    train, test = load()
    assert train["date_mutation"].max() < test["date_mutation"].min()


def test_every_price_is_plausible():
    for sales in load():
        assert sales["prix_m2"].between(500, 20_000).all()
