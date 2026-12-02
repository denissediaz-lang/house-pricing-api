# House Pricing API

API para generar predicciones en línea del precio de venta de viviendas (`SalePrice`) con el modelo champion del proyecto [house-pricing](https://github.com/denissediaz-lang/house-pricing).

**Estado:** las predicciones funcionan en local. La imagen de Docker aún no está implementada.

## Estructura

```
house-pricing-api/
├── app/
│   ├── main.py              <- Punto de entrada de FastAPI
│   ├── api/routes/          <- Rutas HTTP: health y predictions
│   ├── core/config.py       <- Configuración desde variables de entorno
│   ├── schemas/             <- Validación de entrada y salida con Pydantic
│   └── services/            <- Carga del modelo y predicción
├── models/                  <- Champion exportado (no se versiona)
├── scripts/
│   └── export_champion.py   <- Exporta el champion a models/
├── tests/                   <- Pruebas con pytest
├── Dockerfile
├── requirements.txt         <- Dependencias del servicio
└── requirements-dev.txt     <- Pruebas y exportación del modelo
```

## Modelo

El champion se exporta desde MLflow a `models/`. El servicio solo lee ese archivo, por lo que no necesita MLflow para ejecutarse y puede empaquetarse en Docker. `scikit-learn`, `feature-engine`, `pandas`, `numpy` y `joblib` usan las versiones exactas del entorno de entrenamiento.

`scripts/export_champion.py` busca en el registro de MLflow el alias que empieza con `champion-`, arma el pipeline completo de inferencia (devuelve dólares) y verifica que coincida con el modelo registrado. Genera dos archivos:

| Archivo | Contenido |
|---|---|
| `models/inference_pipeline.joblib` | Pipeline completo: selecciona columnas, preprocesa, predice y convierte a dólares |
| `models/model_metadata.json` | Modelo registrado, alias, versión y algoritmo del champion |

Si cambia el champion, hay que volver a ejecutar el script.

## Uso

Requiere Python 3.11 y el entorno conda `env_house_pricing`. El proyecto [house-pricing](https://github.com/denissediaz-lang/house-pricing) debe estar en la carpeta hermana `../House_Pricing`, con `mlflow.db` y los datos de `data/raw/`.

```bash
conda activate env_house_pricing
pip install -r requirements-dev.txt            # solo si falta alguna librería
python scripts/export_champion.py              # o --model-project <ruta a House_Pricing>
uvicorn app.main:app --reload
pytest
```

La documentación interactiva queda en http://127.0.0.1:8000/docs.

## Endpoints

| Método y ruta | Descripción |
|---|---|
| `GET /health` | Estado del servicio y champion cargado |
| `POST /predictions` | Precio de una casa |
| `POST /predictions/batch` | Precios de hasta 1,000 casas: `{"houses": [...]}` |
| `POST /saludar` | Ejemplo: `{"name": "Ana"}` devuelve `{"message": "Hola Ana, un saludo"}` |

La entrada usa los nombres originales de Kaggle de las 30 variables (`GrLivArea`, `1stFlrSF`, `Neighborhood`, etc.). Todas son opcionales: un valor `null` u omitido lo imputa el pipeline. En `BsmtQual`, `BsmtFinType1`, `GarageType`, `GarageFinish` y `FireplaceQu`, vacío significa que la casa no tiene esa característica.

La solicitud se rechaza con código 422 si una categórica tiene un valor fuera del diccionario de datos, si un número es negativo o está fuera de rango, o si incluye un campo que no es una de las 30 variables.

Ejemplo de respuesta de `POST /predictions`:

```json
{
  "sale_price": 123532.49,
  "model": {
    "registered_model": "house-pricing",
    "alias": "champion-gradientboosting",
    "version": "1",
    "algorithm": "GradientBoosting"
  }
}
```
