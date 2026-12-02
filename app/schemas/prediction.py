"""Esquema de salida: precio estimado en dólares y datos del modelo."""

from pydantic import BaseModel


class ModelInfo(BaseModel):
    registered_model: str
    alias: str
    version: str
    algorithm: str | None


class Prediction(BaseModel):
    sale_price: float
    model: ModelInfo


class BatchPrediction(BaseModel):
    sale_prices: list[float]
    model: ModelInfo


class Health(BaseModel):
    status: str
    model: ModelInfo
