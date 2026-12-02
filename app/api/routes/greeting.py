"""Ruta de ejemplo que devuelve un saludo."""

from fastapi import APIRouter

from app.schemas.greeting import GreetingRequest, GreetingResponse

router = APIRouter()


@router.post("/saludar")
def greet(request: GreetingRequest) -> GreetingResponse:
    return GreetingResponse(message=f"Hola {request.name}, un saludo")
