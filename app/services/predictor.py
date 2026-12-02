"""Generación de predicciones a partir de datos validados."""

import pandas as pd
from sklearn.pipeline import Pipeline

from app.schemas.house import CATEGORICAL_FEATURES, NUMERIC_FEATURES


def predict(pipeline: Pipeline, houses: list[dict]) -> list[float]:
    """Devuelve SalePrice en dólares para cada casa, con las variables por su nombre original.

    Los tipos se fijan por columna para que una variable vacía en todas las filas no
    cambie de tipo y el pipeline pueda imputarla.
    """
    frame = pd.DataFrame(houses, columns=NUMERIC_FEATURES + CATEGORICAL_FEATURES)
    frame[NUMERIC_FEATURES] = frame[NUMERIC_FEATURES].astype(float)
    frame[CATEGORICAL_FEATURES] = frame[CATEGORICAL_FEATURES].astype(object)
    return [round(float(price), 2) for price in pipeline.predict(frame)]
