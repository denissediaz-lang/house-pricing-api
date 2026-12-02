"""Rutas para generar predicciones de SalePrice."""

from fastapi import APIRouter, Request

from app.schemas.house import House, HouseBatch
from app.schemas.prediction import BatchPrediction, ModelInfo, Prediction
from app.services.predictor import predict

router = APIRouter(prefix="/predictions", tags=["predictions"])


@router.post("")
def predict_one(house: House, request: Request) -> Prediction:
    model = request.app.state.model
    [price] = predict(model.pipeline, [house.model_dump(by_alias=True)])
    return Prediction(sale_price=price, model=ModelInfo(**model.metadata))


@router.post("/batch")
def predict_batch(batch: HouseBatch, request: Request) -> BatchPrediction:
    model = request.app.state.model
    houses = [house.model_dump(by_alias=True) for house in batch.houses]
    return BatchPrediction(
        sale_prices=predict(model.pipeline, houses), model=ModelInfo(**model.metadata)
    )
