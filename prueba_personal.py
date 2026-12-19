"""Prueba de transferencia. Sustituye el TODO y ejecuta python3 prueba_personal.py."""
from pathlib import Path
from tempfile import TemporaryDirectory

from centro.archivos import exportar, leer
from centro.tareas import crear_tarea, ficha


with TemporaryDirectory() as carpeta:
    destino = Path(carpeta) / "ensayo" / "ficha.txt"
    # Crea una tarea con tilde y sin taller. Expórtala en una lista.
    # Compara con assert la lectura del archivo y la ficha esperada.
    raise NotImplementedError("Añade tu prueba personal.")
