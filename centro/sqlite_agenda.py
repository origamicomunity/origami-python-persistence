"""Unidad 04 · Sustituye los cuatro raise. La terminal gestiona el cierre y la confirmación."""
import sqlite3


def abrir(ruta):
    """Abre la ruta indicada, activa las claves foráneas y devuelve la conexión abierta."""
    # >>> TODO 4.1
    raise NotImplementedError("Usa sqlite3.connect y activa PRAGMA foreign_keys en esa conexión.")
    # <<< TODO 4.1


def crear_tablas(db):
    """Crea talleres y tareas si faltan. Conserva las filas si se repite la llamada."""
    # >>> TODO 4.2
    raise NotImplementedError("Define las dos tablas con sus claves y restricciones.")
    # <<< TODO 4.2


def insertar_tarea(db, tarea):
    """Inserta id, title, priority, completed y taller_id con parámetros. Deja pasar los errores."""
    # >>> TODO 4.3
    raise NotImplementedError("Usa los valores del diccionario y deja la confirmación al llamador.")
    # <<< TODO 4.3


def informe(db, hecha):
    """Devuelve tuplas (id, title, nombre) por ID ascendente. Usa 'Sin taller' si falta el vínculo."""
    # >>> TODO 4.4
    raise NotImplementedError("Relaciona las tablas con LEFT JOIN y filtra por estado con un parámetro.")
    # <<< TODO 4.4
