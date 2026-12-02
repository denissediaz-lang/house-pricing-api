"""Exporta el champion de House_Pricing a models/ para que el API no dependa de MLflow.

Busca en el registro de MLflow el alias que empieza con "champion-", arma el pipeline
completo de inferencia (igual al del notebook 4.0, devuelve dólares) y lo guarda junto
con sus metadatos.

Uso, desde la raíz del repositorio y con el entorno env_house_pricing:
    python scripts/export_champion.py
    python scripts/export_champion.py --model-project ../House_Pricing
"""

import argparse
import json
import os
from datetime import UTC, datetime
from pathlib import Path

os.environ["MLFLOW_DISABLE_AGENT_HINT"] = "1"

import joblib
import mlflow
import numpy as np
import pandas as pd
import sklearn
import yaml
from mlflow import MlflowClient
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.frozen import FrozenEstimator
from sklearn.pipeline import Pipeline

API_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = API_ROOT / "models"
PIPELINE_FILE = "inference_pipeline.joblib"
METADATA_FILE = "model_metadata.json"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--model-project",
        type=Path,
        default=API_ROOT.parent / "House_Pricing",
        help="Raíz del proyecto House_Pricing (por defecto, la carpeta hermana).",
    )
    project = parser.parse_args().model_project.resolve()

    with open(project / "pipeline_config.yaml", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    features = config["MODEL_FEATURES"]
    target = config["TARGET"]
    registered_model = config["MLFLOW"]["REGISTERED_MODEL"]

    mlflow.set_tracking_uri(
        f"sqlite:///{(project / config['MLFLOW']['TRACKING_DB']).as_posix()}"
    )
    client = MlflowClient()
    aliases = client.get_registered_model(registered_model).aliases
    champion = [(a, v) for a, v in aliases.items() if a.startswith("champion-")]
    if len(champion) != 1:
        raise SystemExit(f"Se esperaba un alias champion-*, se encontraron: {champion}")
    alias, version = champion[0]

    model_version = client.get_model_version(registered_model, version)
    algorithm = client.get_run(model_version.run_id).data.tags.get("algorithm")
    winner_model = mlflow.sklearn.load_model(f"models:/{registered_model}@{alias}")

    raw_dir = project / config["DATA"]["RAW_DIR"]
    raw_train = pd.read_csv(raw_dir / config["DATA"]["TRAIN_FILE"])
    raw_test = pd.read_csv(raw_dir / config["DATA"]["TEST_FILE"])

    column_selector = ColumnTransformer(
        [("features", "passthrough", features)],
        verbose_feature_names_out=False,
    ).set_output(transform="pandas")

    pipeline = Pipeline([
        ("column_selector", column_selector),
        (
            "model",
            TransformedTargetRegressor(
                regressor=FrozenEstimator(winner_model),
                func=np.log1p,
                inverse_func=np.expm1,
            ),
        ),
    ])
    pipeline.fit(raw_train, raw_train[target])

    expected = np.expm1(winner_model.predict(raw_test[features]))
    if not np.allclose(pipeline.predict(raw_test[features]), expected):
        raise SystemExit("El pipeline exportado no coincide con el modelo registrado.")

    metadata = {
        "registered_model": registered_model,
        "alias": alias,
        "version": str(version),
        "algorithm": algorithm,
        "features": features,
        "scikit_learn_version": sklearn.__version__,
        "exported_at": datetime.now(UTC).isoformat(timespec="seconds"),
    }

    OUTPUT_DIR.mkdir(exist_ok=True)
    joblib.dump(pipeline, OUTPUT_DIR / PIPELINE_FILE)
    with open(OUTPUT_DIR / METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print(f"Exportado {alias} (versión {version}, {algorithm}) en models/{PIPELINE_FILE}")


if __name__ == "__main__":
    main()
