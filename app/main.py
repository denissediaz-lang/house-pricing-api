"""Punto de entrada: crea la aplicación FastAPI, carga el modelo al iniciar y registra las rutas."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import greeting, health, predictions
from app.core.config import MODEL_METADATA_PATH, MODEL_PATH
from app.services.model_loader import load_model


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model = load_model(MODEL_PATH, MODEL_METADATA_PATH)
    yield


app = FastAPI(title="House Pricing API", lifespan=lifespan)

app.include_router(health.router)
app.include_router(predictions.router)
app.include_router(greeting.router)
