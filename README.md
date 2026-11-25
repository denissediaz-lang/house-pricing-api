# House Pricing API

API para generar predicciones en línea del precio de venta de viviendas (`SalePrice`) con el modelo champion del proyecto [house-pricing](https://github.com/denissediaz-lang/house-pricing).

**Estado:** estructura inicial. Los endpoints, la exportación del modelo y la imagen de Docker aún no están implementados.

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

## Instalación

Requiere Python 3.11.

```bash
pip install -r requirements.txt
```
