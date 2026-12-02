"""Fixtures compartidas de las pruebas."""

import pytest
from fastapi.testclient import TestClient

from app.core.config import MODEL_METADATA_PATH, MODEL_PATH
from app.main import app


@pytest.fixture(scope="session")
def client():
    if not (MODEL_PATH.exists() and MODEL_METADATA_PATH.exists()):
        pytest.skip("Falta el modelo: ejecuta scripts/export_champion.py")
    with TestClient(app) as test_client:
        yield test_client
