"""Pruebas de las rutas de predicción."""

import pytest

from app.schemas.house import EXAMPLE


def test_predicts_one_house(client):
    response = client.post("/predictions", json=EXAMPLE)

    assert response.status_code == 200
    body = response.json()
    assert body["sale_price"] > 0
    assert body["model"]["alias"].startswith("champion-")


def test_batch_matches_single_predictions(client):
    other = {**EXAMPLE, "OverallQual": 8, "Neighborhood": "NridgHt"}
    single = [
        client.post("/predictions", json=house).json()["sale_price"]
        for house in (EXAMPLE, other)
    ]

    response = client.post("/predictions/batch", json={"houses": [EXAMPLE, other]})

    assert response.status_code == 200
    assert response.json()["sale_prices"] == single


@pytest.mark.parametrize(
    "house",
    [{}, {name: None for name in EXAMPLE}, {"GrLivArea": 1500, "KitchenQual": "Gd"}],
    ids=["vacia", "todo-null", "parcial"],
)
def test_accepts_missing_values(client, house):
    response = client.post("/predictions", json=house)

    assert response.status_code == 200
    assert response.json()["sale_price"] > 0


def test_missing_values_in_whole_batch_column(client):
    houses = [{**EXAMPLE, "GarageYrBlt": None, "BsmtQual": None}] * 2

    response = client.post("/predictions/batch", json={"houses": houses})

    assert response.status_code == 200


@pytest.mark.parametrize(
    "change",
    [
        {"Neighborhood": "Desconocido"},
        {"KitchenQual": "Excelente"},
        {"GrLivArea": -10},
        {"OverallQual": 11},
        {"GrLivArea": "grande"},
        {"FirstFlrSF": 896},
        {"Campo": 1},
    ],
    ids=["nominal", "ordinal", "negativo", "fuera-de-rango", "tipo", "sin-alias", "extra"],
)
def test_rejects_invalid_values(client, change):
    response = client.post("/predictions", json={**EXAMPLE, **change})

    assert response.status_code == 422


@pytest.mark.parametrize("body", [{"houses": []}, {}], ids=["lista-vacia", "sin-houses"])
def test_rejects_invalid_batch(client, body):
    response = client.post("/predictions/batch", json=body)

    assert response.status_code == 422
