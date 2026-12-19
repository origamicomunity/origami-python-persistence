"""Unidad 05 · Prueba personal. Sustituye el raise por tu propio caso."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from centro.boveda import guardar_agenda
from centro.migracion import migrar
from centro.sqlite_agenda import abrir, crear_tablas, informe
from centro.tareas import crear_tarea

with TemporaryDirectory() as carpeta:
    base = Path(carpeta) / "personal.sqlite3"
    origen = Path(carpeta) / "lote.json"
    registro = Path(carpeta) / "errores.log"
    with closing(abrir(base)) as db:
        crear_tablas(db)
        # Importa dos tareas de igual título y distinto ID. Deja una sin taller.
        # Cambia solo la prioridad de una tarea en el JSON y guarda de nuevo.
        # Intenta migrar, captura ValueError y comprueba el ID en el registro.
        raise NotImplementedError("Escribe tu ensayo con otros ID y comprueba el conflicto.")
    # Abre otra conexión. Verifica ambas filas y la prioridad original con assert.
