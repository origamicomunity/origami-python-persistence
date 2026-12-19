from .validaciones import cantidades_validas

def convertir(celsius: float) -> float:
    """Convierte grados Celsius a Fahrenheit."""
    return celsius * 9 / 5 + 32

def calcular(a: int, b: int) -> list[int | float] | None:
    """Devuelve ocho resultados o None si el reparto es inválido."""
    if not cantidades_validas(a, b):
        return None
    return [a + b, a - b, a * b, a / b, a // b, a % b, a ** b, (a + b) / 2]
