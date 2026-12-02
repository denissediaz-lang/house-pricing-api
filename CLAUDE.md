# House Pricing API

API en FastAPI para generar predicciones en línea de `SalePrice` (Kaggle House Prices) con el modelo champion del proyecto `house-pricing`. Proyecto de la maestría en BI y Analytics, curso Product Development, Universidad Galileo.

## Estado (2026-12-01)

- El API funciona en local: `GET /health`, `POST /predictions`, `POST /predictions/batch` y la ruta de ejemplo `POST /saludar`. Hay 16 pruebas y todas pasan.
- `scripts/export_champion.py` ya exportó el champion v1 a `models/`.
- El `Dockerfile` sigue siendo un marcador.
- Repositorio en la rama `main`, sin remoto todavía.

Actualiza esta sección cuando cambie el estado.

## Cómo trabajar con la usuaria

La usuaria pidió estas reglas en el proyecto del modelo y aplican aquí:

- Responder en español. Títulos y descripciones directos y profesionales.
- Si algo no está claro, preguntar; no asumir.
- Hacer solo lo que se pide, sin agregar extras.
- Al instalar una librería que no está en el entorno, agregarla al archivo de dependencias que corresponda (`requirements.txt` si la usa el servicio, `requirements-dev.txt` si no).
- Sin rutas locales de su computadora en archivos versionados.
- Commit y push solo cuando los pida.

## Decisiones tomadas

- **FastAPI** como framework.
- **Modelo independiente de MLflow:** el champion se exporta a `models/` con `scripts/export_champion.py`. El servicio lee solo ese archivo, para que sea fácil empaquetarlo en Docker. MLflow es dependencia de desarrollo, no del servicio.
- `models/*` no se versiona.
- Versiones fijas en `requirements.txt`, iguales a las del entorno de entrenamiento (Python 3.11, scikit-learn 1.9.1, feature-engine 1.9.4). Si se reentrena con otras versiones, actualizarlas.
- **Exportación:** el pipeline completo que devuelve dólares, armado igual que en el notebook 4.0 directamente desde el champion de MLflow, más `model_metadata.json` con alias, versión y algoritmo. Las respuestas incluyen esos metadatos.
- **Endpoints:** una casa (`POST /predictions`) y varias (`POST /predictions/batch`, máximo 1,000).
- **Vacíos permitidos:** las 30 variables son opcionales. El esquema rechaza categorías fuera del diccionario y campos desconocidos (`extra="forbid"`), para que un nombre mal escrito no se convierta en un vacío.
- **Entorno:** `env_house_pricing`.
- **GitHub:** repositorio público. Lo crea la usuaria en github.com (vacío) y pasa la URL para conectar el remoto; `gh` no está instalado.

## Estructura

| Ruta | Función prevista |
|---|---|
| `app/main.py` | Crea la aplicación, carga el modelo al iniciar y registra las rutas |
| `app/api/routes/` | Rutas HTTP: `health.py` y `predictions.py` |
| `app/core/config.py` | Configuración desde variables de entorno |
| `app/schemas/` | Validación con Pydantic: `house.py` (entrada) y `prediction.py` (salida) |
| `app/services/` | `model_loader.py` y `predictor.py`, sin dependencias de HTTP |
| `scripts/export_champion.py` | Exporta el champion a `models/` |
| `tests/` | Pruebas con pytest |

## Proyecto del modelo: `../House_Pricing`

Carpeta hermana y repositorio aparte: https://github.com/denissediaz-lang/house-pricing. MLflow ya está integrado en su `main` remota.

- **Entorno:** conda `env_house_pricing` (Python 3.11). Puede que `conda` no esté en el PATH.
- **Configuración:** `pipeline_config.yaml` contiene `MODEL_FEATURES` (las 30 variables), las rutas y las secciones `WINNER`, `INFERENCE` y `MLFLOW`. Es la fuente de verdad para los nombres de variables.
- **Diccionario de datos:** `data/raw/data_description.txt`, con los valores válidos de cada categórica (no versionado).
- **MLflow:** modelo registrado `house-pricing` en `mlflow.db` (SQLite local, no versionado). Alias: `champion-gradientboosting` (v1), `challenger-1-mlp` (v2) y `challenger-2-randomforest` (v3). El alias incluye el algoritmo, así que el champion se busca por el prefijo `champion-`. `sqlite:///mlflow.db` es una ruta relativa a la raíz de ese proyecto.
- **Champion:** GradientBoosting, RMSE de validación de 26,687 dólares. Es provisional: tiene sobreajuste y subestima las casas más caras.

### Dos artefactos distintos

| Artefacto | Salida |
|---|---|
| Modelo registrado en MLflow (igual a `models/winner_model.joblib`) | `log1p(SalePrice)`; requiere `np.expm1` |
| `models/inference_pipeline.joblib` | Dólares; selecciona columnas, preprocesa, predice y convierte |

`inference_pipeline.joblib` lo genera el notebook 4.0 con el champion de ese momento: si cambia el champion, hay que volver a correr el 4.0 antes de exportarlo.

### Comportamiento verificado de `inference_pipeline.joblib`

- Acepta un `DataFrame` con solo las 30 variables, incluso de una fila, y da el mismo resultado que con el CSV completo.
- Acepta `None` en cualquiera de las 30 variables, probado una por una: el pipeline imputa.
- Si falta una columna, genera `ValueError`.
- Una categoría nominal desconocida (probado con `Neighborhood`) **no falla**: usa el promedio global y devuelve un precio. Debe validarse en el esquema.
- Una calidad ordinal desconocida (probado con `KitchenQual`) genera `ValueError`. La escala es `Po`, `Fa`, `TA`, `Gd`, `Ex`.
- Vacío en `BsmtQual`, `BsmtFinType1`, `GarageType`, `GarageFinish` y `FireplaceQu` significa que la casa no tiene esa característica.
- `1stFlrSF` no es un identificador válido de Python: el esquema Pydantic necesita un alias.

## Comandos

Con `env_house_pricing`:

```bash
pip install -r requirements.txt       # servicio
pip install -r requirements-dev.txt   # pruebas y exportación
python scripts/export_champion.py     # exporta el champion a models/
uvicorn app.main:app --reload         # API en http://127.0.0.1:8000/docs
pytest
```

Si `conda` no está en el PATH, el Python del entorno está en la carpeta `envs/env_house_pricing` de Anaconda. Los comandos de Docker se agregan cuando exista la imagen.
