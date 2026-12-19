"""Unidad 04. Ensaya sobre bases temporales y contrasta el resultado entre procesos."""
from contextlib import closing
from copy import deepcopy
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory

from centro.tareas import crear_tarea


def exigir(condicion, pista):
    if not condicion:
        raise ValueError(pista)


def rechazar(db, sql, valores, pista):
    try:
        db.execute(sql, valores)
    except sqlite3.IntegrityError:
        return
    raise ValueError(pista)


def esquema(db):
    for nombre, columnas in [
        ("talleres", ["id", "nombre"]),
        ("tareas", ["id", "title", "priority", "completed", "taller_id"])
    ]:
        info = {fila[1]: fila for fila in db.execute(f"PRAGMA table_info({nombre})")}
        exigir(set(columnas) <= info.keys(), f"Revisa las columnas de {nombre} y sus nombres.")
        exigir([c for c in info if info[c][5]] == ["id"], f"Usa id como clave primaria de {nombre}.")
    claves = db.execute("PRAGMA foreign_key_list(tareas)").fetchall()
    exigir(any(fila[2:5] == ("talleres", "taller_id", "id") for fila in claves),
           "En tareas, vincula taller_id con la columna id de talleres.")
    taller = "INSERT INTO talleres (id, nombre) VALUES (?, ?)"
    tarea = "INSERT INTO tareas (id, title, priority, completed, taller_id) VALUES (?, ?, ?, ?, ?)"
    for par in [(None, "Uno"), ("T01", None)]:
        rechazar(db, taller, par, "Exige código y nombre en talleres con NOT NULL.")
    db.execute(taller, ("T07", "Edición"))
    rechazar(db, taller, ("T07", "Otra"), "El código de taller debe ser único.")
    for valores, pista in [
        ((-1, "A", "alta", 0, None), "Rechaza los ID negativos con CHECK."),
        ((1, None, "alta", 0, None), "El título es obligatorio."),
        ((1, "A", None, 0, None), "La prioridad es obligatoria."),
        ((1, "A", "otra", 0, None), "Limita priority a alta, media o baja."),
        ((1, "A", "alta", None, None), "El estado es obligatorio."),
        ((1, "A", "alta", 2, None), "Solo admite 0 y 1 en completed."),
        ((1, "A", "alta", 0, "T99"), "Un código que falta en talleres debe provocar IntegrityError.")
    ]:
        rechazar(db, tarea, valores, pista)
    try:
        db.execute(tarea, (0, "A", "media", 1, None))
    except sqlite3.IntegrityError as error:
        raise ValueError("Admite el ID cero y permite NULL en taller_id para una tarea libre.") from error
    rechazar(db, tarea, (0, "B", "alta", 0, "T07"), "Un ID ya usado debe provocar IntegrityError.")
    db.commit()


class Consultas:
    """Registra las instrucciones para distinguir parámetros de texto interpolado."""
    def __init__(self, origen, llamadas=None):
        self.origen = origen
        self.llamadas = [] if llamadas is None else llamadas

    def execute(self, sql, parametros=()):
        self.llamadas.append((set(re.findall(r"[A-Z]+", sql.upper())), len(parametros)))
        return self.origen.execute(sql, parametros)

    def cursor(self):
        return Consultas(self.origen.cursor(), self.llamadas)

    def __iter__(self):
        return iter(self.origen)

    def __getattr__(self, nombre):
        return getattr(self.origen, nombre)


def comprobar(paso, ruta):
    from centro.sqlite_agenda import abrir, crear_tablas, insertar_tarea, informe

    for destino in (":memory:", ruta, ruta):
        with closing(abrir(destino)) as db:
            exigir(db.execute("PRAGMA foreign_keys").fetchone() == (1,),
                   "Activa PRAGMA foreign_keys = ON cada vez que abras una conexión.")
            if destino != ":memory:":
                exigir(ruta.is_file(), "Usa la ruta recibida incluso si tiene espacios.")
                db.execute("CREATE TABLE IF NOT EXISTS marca (id INTEGER)")
    if paso == "4.1":
        return
    with closing(abrir(ruta)) as db:
        crear_tablas(db)
        esquema(db)
        crear_tablas(db)
        exigir(db.execute("SELECT id FROM tareas").fetchall() == [(0,)],
               "Usa IF NOT EXISTS. Volver a crear las tablas debe conservar las filas.")
        if paso == "4.2":
            return
        titulo = "Leer O'Connor · año 東京"
        registros = [crear_tarea(105, titulo, "media", "T07"), crear_tarea(8, titulo, "baja"),
                     crear_tarea(45, "Anotar", "alta", "T07")]
        registros[2]["completed"] = True
        copia = deepcopy(registros)
        for tarea in registros:
            observada = Consultas(db)
            insertar_tarea(observada, tarea)
            exigir(any("INSERT" in sql and n == 5 for sql, n in observada.llamadas),
                   "Pasa los cinco valores como parámetros de un INSERT con execute.")
            exigir(db.in_transaction, "Deja la confirmación a cargo de quien llama a insertar_tarea.")
        exigir(registros == copia, "Respeta el diccionario de entrada.")
        for invalida in (registros[0], crear_tarea(82, "A", "alta", "T99")):
            try:
                insertar_tarea(db, invalida)
            except sqlite3.IntegrityError:
                continue
            raise ValueError("Deja pasar IntegrityError al repetir un ID o usar T99. Evita IGNORE y REPLACE.")
        db.commit()
    with closing(abrir(ruta)) as db:
        filas = db.execute("SELECT id, title, priority, completed, taller_id FROM tareas ORDER BY id").fetchall()
        exigir(filas == [(0, "A", "media", 1, None), (8, titulo, "baja", 0, None),
                         (45, "Anotar", "alta", 1, "T07"), (105, titulo, "media", 0, "T07")],
               "Conserva los cinco valores de cada tarea y admite títulos repetidos, ID cero y referencias nulas.")
        if paso == "4.3":
            return
        db.execute("UPDATE talleres SET nombre = ? WHERE id = ?", ("Diseño", "T07"))
        db.execute("INSERT INTO talleres (id, nombre) VALUES (?, ?)", ("T08", "Sin registros"))
        for hecha, esperado in [(False, [(8, titulo, "Sin taller"), (105, titulo, "Diseño")]),
                                (True, [(0, "A", "Sin taller"), (45, "Anotar", "Diseño")])]:
            lectura = Consultas(db)
            cambios = db.total_changes
            salida = informe(lectura, hecha)
            exigir(salida == esperado,
                   "Devuelve una lista de tuplas (id, title, nombre) por ID ascendente. Incluye Sin taller y filtra el estado.")
            exigir(any({"SELECT", "LEFT", "JOIN", "WHERE", "ORDER", "BY"} <= sql and n >= 1
                       for sql, n in lectura.llamadas),
                   "Usa SELECT con LEFT JOIN, WHERE con parámetro y ORDER BY en la misma consulta.")
            exigir(db.total_changes == cambios, "El informe solo lee las tablas.")
    with closing(abrir(":memory:")) as db:
        crear_tablas(db)
        exigir(informe(db, False) == [], "Si no hay coincidencias devuelve una lista vacía.")


def probar_sqlite(copia, paso, ejecutar):
    salida = ejecutar(copia.parent, str(copia / "comprobar_sqlite.py"), paso)
    exigir(not salida, "Deja la impresión en agenda_sql.py y devuelve los datos desde tu módulo.")
    if paso != "4":
        return

    def ejecutar_sql(*args):
        return ejecutar(copia.parent, str(copia / "agenda_sql.py"), *args)

    ejecutar(copia, "agenda_json.py", "iniciar")
    original = (copia / "datos/agenda.json").read_bytes()
    ejecutar_sql("muestra")
    exigir(ejecutar_sql("pendientes").splitlines() == ["#72 | Revisar diseño | Sin taller", "#81 | Revisar diseño | Datos"],
           "Al abrir de nuevo deben aparecer ambas pendientes, incluida la 72.")
    exigir(ejecutar_sql("completar", "81", "81", "999").splitlines() ==
           ["#81 · completada · Hecha", "#81 · ya hecha · Hecha", "#999 · ausente · —"],
           "Revisa el turno de la unidad 03. Solo cambia el estado de la 81.")
    exigir(ejecutar_sql("pendientes") == "#72 | Revisar diseño | Sin taller" and
           ejecutar_sql("hechas").splitlines() == ["#47 | Leer guía | Datos", "#49 | Leer notas | Python",
                                                   "#63 | Leer notas | Agentes", "#81 | Revisar diseño | Datos"],
           "Vuelve a abrir la base y comprueba los dos estados y los nombres de taller.")
    exigir((copia / "datos/agenda.json").read_bytes() == original, "Conserva tu JSON para la siguiente unidad.")


if __name__ == "__main__":
    import sys
    with TemporaryDirectory() as carpeta:
        comprobar(sys.argv[1], Path(carpeta) / "agenda temporal.sqlite3")
