"""Knowledge Vault · Unidad 05. Sustituye los cuatro raise y conserva los marcadores."""
import sqlite3

from .boveda import recuperar
from .sqlite_agenda import insertar_tarea


def leer_lote(ruta):
    """Recupera el documento validado. Si falta, lanza ValueError con el motivo."""
    # >>> TODO 5.1
    raise NotImplementedError("Reutiliza recuperar de la 02. Una ruta ausente no es un lote vacío.")
    # <<< TODO 5.1


def agregar_taller(db, taller):
    """Ejemplo resuelto. El esquema de la 04 guarda el código y el nombre."""
    codigo, nombre = taller["id"], taller["nombre"]
    anterior = db.execute("SELECT nombre FROM talleres WHERE id = ?", (codigo,)).fetchone()
    if anterior is None:
        db.execute("INSERT INTO talleres (id, nombre) VALUES (?, ?)", (codigo, nombre))
        return True
    if anterior != (nombre,):
        raise ValueError(f"Conflicto en taller {codigo}")
    return False


def agregar_tarea(db, tarea):
    """Devuelve True al insertar, False si coincide y lanza ValueError si el ID tiene otros datos."""
    # >>> TODO 5.2
    raise NotImplementedError("Compara title, priority, completed y taller_id del mismo ID antes de insertar.")
    # <<< TODO 5.2


def aplicar_lote(db, documento):
    """Procesa un documento validado en una sola transacción. Devuelve (talleres nuevos, tareas nuevas)."""
    if db.in_transaction:
        raise ValueError("La conexión ya tiene una transacción abierta.")
    # >>> TODO 5.3
    raise NotImplementedError("Abre la transacción, procesa talleres y luego tareas. Si falla algo, revierte todo.")
    # <<< TODO 5.3


def registrar_error(registro, error):
    """El registro es externo a SQLite. Cada intento fallido añade una sola línea."""
    registro.parent.mkdir(parents=True, exist_ok=True)
    detalle = " ".join(str(error).splitlines())
    with registro.open("a", encoding="utf-8") as archivo:
        archivo.write(f"{type(error).__name__} · {detalle}\n")


def migrar(db, ruta, registro):
    """Lee, aplica y devuelve los contadores. Registra los fallos previstos y vuelve a lanzarlos."""
    # >>> TODO 5.4
    raise NotImplementedError("Captura los errores fuera de la transacción. Usa registrar_error y luego raise.")
    # <<< TODO 5.4
