"""Carga del modelo exportado en models/."""

import json
from dataclasses import dataclass
from pathlib import Path

import joblib
from sklearn.pipeline import Pipeline


@dataclass(frozen=True)
class LoadedModel:
    pipeline: Pipeline
    metadata: dict


def load_model(model_path: Path, metadata_path: Path) -> LoadedModel:
    """Lee el pipeline y sus metadatos; falla si no se ha exportado el champion."""
    for path in (model_path, metadata_path):
        if not path.exists():
            raise FileNotFoundError(
                f"No existe {path}. Exporta el champion con scripts/export_champion.py."
            )
    with open(metadata_path, encoding="utf-8") as f:
        metadata = json.load(f)
    return LoadedModel(pipeline=joblib.load(model_path), metadata=metadata)
