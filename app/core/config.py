"""Configuración del servicio, leída de variables de entorno."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = Path(
    os.getenv("MODEL_PATH", BASE_DIR / "models" / "inference_pipeline.joblib")
)
MODEL_METADATA_PATH = Path(
    os.getenv("MODEL_METADATA_PATH", BASE_DIR / "models" / "model_metadata.json")
)
