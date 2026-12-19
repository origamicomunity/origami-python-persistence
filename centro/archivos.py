"""Unidad 01 · Una copia legible de la agenda. Edita los cuatro bloques."""
from pathlib import Path

from .tareas import ficha


def ruta_informe():
    """Devuelve un Path absoluto a datos/agenda.txt desde la raíz del proyecto."""
    # >>> TODO 1.1
    raise NotImplementedError("Ubica el archivo desde este módulo.")
    # <<< TODO 1.1


def guardar(ruta, texto):
    """Crea las carpetas necesarias y reemplaza solo el informe indicado."""
    # >>> TODO 1.2
    raise NotImplementedError("Escribe el texto en UTF-8.")
    # <<< TODO 1.2


def leer(ruta):
    """Devuelve todo el texto o None si falta el archivo. Conserva los espacios."""
    # >>> TODO 1.3
    raise NotImplementedError("Distingue archivo ausente y archivo vacío.")
    # <<< TODO 1.3


def exportar(tareas, ruta):
    """Guarda una ficha por línea en el orden recibido, sin salto al final."""
    # >>> TODO 1.4
    raise NotImplementedError("Usa ficha y guardar sin alterar la agenda.")
    # <<< TODO 1.4
