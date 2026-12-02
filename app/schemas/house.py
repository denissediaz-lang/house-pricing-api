"""Esquema de entrada: las 30 variables crudas de una vivienda.

Todas son opcionales: un valor vacío (null u omitido) lo imputa el pipeline. En
BsmtQual, BsmtFinType1, GarageType, GarageFinish y FireplaceQu, vacío significa que
la casa no tiene esa característica. Los valores válidos de las categóricas vienen
del diccionario de datos de Kaggle.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Quality = Literal["Po", "Fa", "TA", "Gd", "Ex"]
NeighborhoodCode = Literal[
    "Blmngtn", "Blueste", "BrDale", "BrkSide", "ClearCr", "CollgCr", "Crawfor",
    "Edwards", "Gilbert", "IDOTRR", "MeadowV", "Mitchel", "NAmes", "NoRidge",
    "NPkVill", "NridgHt", "NWAmes", "OldTown", "SWISU", "Sawyer", "SawyerW",
    "Somerst", "StoneBr", "Timber", "Veenker",
]

NUMERIC_FEATURES = [
    "GrLivArea", "GarageArea", "TotalBsmtSF", "1stFlrSF", "YearBuilt",
    "YearRemodAdd", "GarageYrBlt", "MasVnrArea", "BsmtFinSF1", "LotFrontage",
    "OverallQual", "GarageCars", "FullBath", "TotRmsAbvGrd", "MSSubClass",
    "Fireplaces", "OverallCond", "HalfBath", "BedroomAbvGr", "BsmtFullBath",
]
CATEGORICAL_FEATURES = [
    "Neighborhood", "ExterQual", "BsmtQual", "KitchenQual", "GarageFinish",
    "FireplaceQu", "Foundation", "GarageType", "BsmtFinType1", "HeatingQC",
]

EXAMPLE = {
    "GrLivArea": 896, "GarageArea": 730, "TotalBsmtSF": 882, "1stFlrSF": 896,
    "YearBuilt": 1961, "YearRemodAdd": 1961, "GarageYrBlt": 1961, "MasVnrArea": 0,
    "BsmtFinSF1": 468, "LotFrontage": 80, "OverallQual": 5, "GarageCars": 1,
    "FullBath": 1, "TotRmsAbvGrd": 5, "MSSubClass": 20, "Fireplaces": 0,
    "OverallCond": 6, "HalfBath": 0, "BedroomAbvGr": 2, "BsmtFullBath": 0,
    "Neighborhood": "NAmes", "ExterQual": "TA", "BsmtQual": "TA",
    "KitchenQual": "TA", "GarageFinish": "Unf", "FireplaceQu": None,
    "Foundation": "CBlock", "GarageType": "Attchd", "BsmtFinType1": "Rec",
    "HeatingQC": "TA",
}


class House(BaseModel):
    """Variables de una vivienda con los nombres originales de Kaggle."""

    model_config = ConfigDict(extra="forbid", json_schema_extra={"example": EXAMPLE})

    # Continuas
    GrLivArea: float | None = Field(None, ge=0)
    GarageArea: float | None = Field(None, ge=0)
    TotalBsmtSF: float | None = Field(None, ge=0)
    FirstFlrSF: float | None = Field(None, ge=0, alias="1stFlrSF")
    YearBuilt: int | None = Field(None, ge=1800)
    YearRemodAdd: int | None = Field(None, ge=1800)
    GarageYrBlt: int | None = Field(None, ge=1800)
    MasVnrArea: float | None = Field(None, ge=0)
    BsmtFinSF1: float | None = Field(None, ge=0)
    LotFrontage: float | None = Field(None, ge=0)

    # Discretas
    OverallQual: int | None = Field(None, ge=1, le=10)
    GarageCars: int | None = Field(None, ge=0)
    FullBath: int | None = Field(None, ge=0)
    TotRmsAbvGrd: int | None = Field(None, ge=0)
    MSSubClass: int | None = Field(None, ge=0)
    Fireplaces: int | None = Field(None, ge=0)
    OverallCond: int | None = Field(None, ge=1, le=10)
    HalfBath: int | None = Field(None, ge=0)
    BedroomAbvGr: int | None = Field(None, ge=0)
    BsmtFullBath: int | None = Field(None, ge=0)

    # Categóricas
    Neighborhood: NeighborhoodCode | None = None
    ExterQual: Quality | None = None
    BsmtQual: Quality | None = None
    KitchenQual: Quality | None = None
    GarageFinish: Literal["Fin", "RFn", "Unf"] | None = None
    FireplaceQu: Quality | None = None
    Foundation: Literal["BrkTil", "CBlock", "PConc", "Slab", "Stone", "Wood"] | None = None
    GarageType: (
        Literal["2Types", "Attchd", "Basment", "BuiltIn", "CarPort", "Detchd"] | None
    ) = None
    BsmtFinType1: Literal["GLQ", "ALQ", "BLQ", "Rec", "LwQ", "Unf"] | None = None
    HeatingQC: Quality | None = None


class HouseBatch(BaseModel):
    """Varias viviendas en una sola solicitud."""

    model_config = ConfigDict(json_schema_extra={"example": {"houses": [EXAMPLE]}})

    houses: list[House] = Field(min_length=1, max_length=1000)
