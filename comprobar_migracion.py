"""Unidad 05 · Pruebas sobre copias temporales, con reaperturas y fallos de escritura."""
from contextlib import closing
from copy import deepcopy
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

from centro.sqlite_agenda import abrir, crear_tablas, insertar_tarea
from centro.tareas import crear_tarea
from centro.turno_sql import AlmacenTurnoSQLite


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def fallo(tipo, funcion, *args):
    try:
        funcion(*args)
    except tipo as error:
        return error
    raise ValueError(f"Se esperaba {tipo.__name__} en {funcion.__name__}. Deja visible el error.")


def comprobar(paso, carpeta):
    from centro.migracion import leer_lote, agregar_tarea, aplicar_lote, migrar

    ruta = carpeta / "lote de prueba.json"
    base = carpeta / "mi agenda.sqlite3"
    registro = carpeta / "revisión" / "errores.log"
    error = fallo(ValueError, leer_lote, ruta)
    exigir(str(error) and not ruta.exists(), "Si falta el archivo informa el motivo sin crearlo.")
    for datos in (b"", b'{"tareas":', b'{"tareas":[],"talleres":[],"tareas":[]}', b"null", b"\xff"):
        ruta.write_bytes(datos)
        fallo(ValueError, leer_lote, ruta)
        exigir(ruta.read_bytes() == datos, "El lote de entrada se abre solo para lectura.")

    def escribir(doc):
        ruta.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")

    vacio = {"tareas": [], "talleres": []}
    escribir(vacio)
    exigir(leer_lote(ruta) == vacio, "Un documento válido puede tener dos listas vacías.")
    taller = {"id": "T07", "nombre": "Edición", "cupos": 8}
    a = crear_tarea(106, "Guía d'Art", "baja", "T07")
    b = crear_tarea(0, a["title"], "media")
    b["completed"] = True
    b["nota"] = "Conserva el original"
    lote = {"tareas": [a, b], "talleres": [taller]}
    for invalido in (dict(lote, talleres=[]), dict(lote, tareas=[a, a]), dict(lote, tareas=[dict(b, completed=1)])):
        escribir(invalido)
        fallo(ValueError, leer_lote, ruta)
    escribir(lote)
    contenido = ruta.read_bytes()
    exigir(leer_lote(ruta) == lote and ruta.read_bytes() == contenido, "Devuelve el documento completo de recuperar.")
    if paso == "5.1":
        return

    with closing(abrir(base)) as db:
        crear_tablas(db)
        db.execute("INSERT INTO talleres (id, nombre) VALUES (?, ?)", ("T07", "Edición"))
        db.commit()
        antes = deepcopy(lote)
        for t in (a, b):
            exigir(agregar_tarea(db, t) is True, "Devuelve True en cada alta, incluso para el ID 0.")
            exigir(db.in_transaction, "No confirmes dentro de agregar_tarea. El lote completo decide.")
            cambios = db.total_changes
            exigir(agregar_tarea(db, t) is False and cambios == db.total_changes,
                   "Al repetir los mismos datos devuelve False sin volver a escribir.")
        for cambio in [dict(title="Otro"), dict(priority="alta"), dict(completed=True), dict(taller_id=None)]:
            error = fallo(ValueError, agregar_tarea, db, dict(a, **cambio))
            exigir("106" in str(error), "Indica el ID en el mensaje de conflicto.")
        exigir(lote == antes, "No modifiques el lote de entrada.")
        exigir(db.in_transaction, "La función de fila no debe cerrar ni revertir el lote.")
        db.rollback()
        exigir(db.execute("SELECT COUNT(*) FROM tareas").fetchone() == (0,), "Ambas altas deben poder revertirse.")
        if paso == "5.2":
            return

        anterior = crear_tarea(22, "Conservar", "alta")
        insertar_tarea(db, anterior)
        db.commit()
        almacen = AlmacenTurnoSQLite(db)
        inicio = almacen.leer()
        nuevo = {"id": "T08", "nombre": "Papel"}
        conflicto = {"talleres": [nuevo, taller], "tareas": [dict(a, id=107, taller_id="T08"), dict(anterior, title="Otra")]}
        fallo(ValueError, aplicar_lote, db, conflicto)
        exigir(not db.in_transaction and almacen.leer() == inicio,
               "Al fallar la segunda tarea revierte también el taller nuevo y la primera tarea.")
        fallo(ValueError, aplicar_lote, db, dict(vacio, talleres=[nuevo, dict(taller, nombre="Otro")]))
        exigir(almacen.leer() == inicio and not db.in_transaction, "El conflicto de taller también revierte el lote.")
        exigir(aplicar_lote(db, vacio) == (0, 0), "Sin filas devuelve (0, 0).")
        lote["talleres"].append(nuevo)
        copia = deepcopy(lote)
        exigir(aplicar_lote(db, lote) == (1, 2), "Cuenta altas reales en el orden (talleres, tareas).")
        exigir(lote == copia and not db.in_transaction, "Confirma el lote completo sin modificar la entrada.")
        cambios = db.total_changes
        exigir(aplicar_lote(db, lote) == (0, 0) and db.total_changes == cambios,
               "Una repetición idéntica no debe producir escrituras.")
    with closing(abrir(base)) as db:
        recuperado = AlmacenTurnoSQLite(db).leer()
        exigir(recuperado == {"talleres": [{"id": "T07", "nombre": "Edición"}, nuevo],
                              "tareas": [{k: v for k, v in b.items() if k != "nota"}, anterior, a]},
               "Reabre y comprueba que se mantengan referencias, prioridades y estados junto al registro anterior.")
        # Este fallo ocurre en SQLite después de una inserción correcta, incluso si se validó todo el JSON.
        db.execute("""CREATE TRIGGER corte BEFORE INSERT ON tareas WHEN NEW.id = 88
                      BEGIN SELECT RAISE(ABORT, 'Corte de prueba'); END""")
        corte = {"talleres": [{"id": "T11", "nombre": "Tinta"}],
                 "tareas": [crear_tarea(70, "Inicio", "media", "T11"), crear_tarea(88, "Fin", "alta")]}
        fallo(sqlite3.IntegrityError, aplicar_lote, db, corte)
        exigir(AlmacenTurnoSQLite(db).leer() == recuperado and not db.in_transaction,
               "Una excepción de SQLite también debe revertir la transacción completa.")
        if paso == "5.3":
            return

        escribir(corte)
        original = ruta.read_bytes()
        fallo(sqlite3.IntegrityError, migrar, db, ruta, registro)
        exigir(ruta.read_bytes() == original and registro.is_file(), "Registra el fallo sin tocar el origen.")
        escribir(conflicto)
        fallo(ValueError, migrar, db, ruta, registro)
        ruta.write_text('{"tareas":', encoding="utf-8")
        fallo(ValueError, migrar, db, ruta, registro)
        exigir(ruta.read_bytes() == b'{"tareas":', "No sobrescribas un JSON dañado.")
        lineas = registro.read_text(encoding="utf-8").splitlines()
        exigir(len(lineas) == 3 and "Corte de prueba" in lineas[0] and "22" in lineas[1] and lineas[2],
               "Conserva un motivo por intento, en orden, incluso si falla leer_lote.")
        exigir(not db.in_transaction and AlmacenTurnoSQLite(db).leer() == recuperado,
               "Un intento fallido no puede cambiar la agenda anterior.")
        escribir(dict(corte, tareas=corte["tareas"][:1]))
        original = ruta.read_bytes()
        exigir(migrar(db, ruta, registro) == (1, 1) and migrar(db, ruta, registro) == (0, 0),
               "Devuelve el resultado de aplicar_lote también al reintentar.")
        exigir(registro.read_text(encoding="utf-8").splitlines() == lineas and ruta.read_bytes() == original,
               "Un éxito no borra el historial ni añade errores.")
    with closing(abrir(base)) as db:
        exigir(db.execute("SELECT id FROM tareas ORDER BY id").fetchall() == [(0,), (22,), (70,), (106,)],
               "La recuperación debe sobrevivir al cierre de la conexión.")


def probar_migracion(copia, paso, ejecutar):
    exigir(ejecutar(copia.parent, str(copia / "comprobar_migracion.py"), paso) == "",
           "Devuelve resultados desde el módulo. La terminal se ocupa de imprimirlos.")
    if paso != "5":
        return

    def terminal(*args):
        return ejecutar(copia.parent, str(copia / "migrar.py"), *args)

    ejecutar(copia, "agenda_sql.py", "muestra")
    ejecutar(copia, "agenda_sql.py", "completar", "81")
    origen = copia / "datos/agenda.sqlite3"
    antes = origen.read_bytes()
    terminal("preparar")
    inicial = terminal("estado")
    try:
        terminal("importar", "conflicto")
    except ValueError as error:
        exigir("81" in str(error), "El conflicto debe identificar la tarea 81.")
    else:
        raise ValueError("El conflicto de la 81 debe interrumpir la importación.")
    exigir("81" in terminal("registro") and terminal("estado") == inicial, "Reabre la copia y busca la causa en el registro.")
    exigir(terminal("importar", "corregido").endswith("altas de talleres: 1 · altas de tareas: 3"),
           "El lote corregido añade un taller y tres tareas.")
    exigir(terminal("importar", "corregido").endswith("altas de talleres: 0 · altas de tareas: 0"),
           "Comprueba el reintento desde otro proceso.")
    exigir(terminal("estado").splitlines() == ["8 tareas · 5 talleres", "#72 | Revisar diseño | Sin taller",
                                               "#90 | Editar guía | Edición", "#92 | Revisar citas | Sin taller"],
           "El informe debe recuperar las tres pendientes, incluida la 72 de la unidad 04.")
    exigir(terminal("hechas").splitlines()[-2:] == ["#81 | Revisar diseño | Datos", "#91 | Leer notas | Datos"],
           "Comprueba que la 81 mantuvo su título y la 91 se importó hecha.")
    exigir(origen.read_bytes() == antes, "Conserva intacta la base de la 04.")


if __name__ == "__main__":
    import sys
    with TemporaryDirectory() as carpeta:
        comprobar(sys.argv[1], Path(carpeta))
