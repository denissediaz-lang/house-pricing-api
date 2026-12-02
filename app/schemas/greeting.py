"""Esquemas de entrada y salida de la ruta de saludo."""

from pydantic import BaseModel


class GreetingRequest(BaseModel):
    name: str


class GreetingResponse(BaseModel):
    message: str
