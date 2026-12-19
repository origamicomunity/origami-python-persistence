from .operaciones import convertir, calcular
from .validaciones import cantidades_validas
from .menu import saludar

assert convertir(25) == 77
assert convertir(-40) == -40
assert calcular(8, 0) is None
assert calcular(0, 4)[4] == 0
assert cantidades_validas(-1, 2) is False
assert saludar("Ana") == "Hola, Ana."
assert convertir(0) == 32
assert calcular(8, 2)[4] == 4
print("Pruebas correctas.")
