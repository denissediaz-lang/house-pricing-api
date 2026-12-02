"""Ruta de estado del servicio y del modelo cargado."""

from fastapi import APIRouter, Request

from app.schemas.prediction import Health, ModelInfo

router = APIRouter(tags=["health"])


@router.get("/health")
def health(request: Request) -> Health:
    return Health(status="ok", model=ModelInfo(**request.app.state.model.metadata))
