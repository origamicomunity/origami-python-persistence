"""Dos formas de almacenar el mismo documento. Estas clases ya están implementadas."""
from copy import deepcopy

from .boveda import guardar_agenda, recuperar
from .contrato import validar


class AlmacenMemoria:
    """El ensayo empieza con una copia independiente de la agenda."""

    def __init__(self, documento):
        self._documento = deepcopy(validar(documento)) if documento is not None else None

    def leer(self):
        return deepcopy(self._documento)

    def guardar(self, documento):
        self._documento = deepcopy(validar(documento))


class AlmacenJSON:
    """Delega la lectura, la validación y la escritura en la unidad 02."""

    def __init__(self, ruta):
        self.ruta = ruta

    def leer(self):
        return recuperar(self.ruta)

    def guardar(self, documento):
        guardar_agenda(self.ruta, documento["tareas"], documento["talleres"])
