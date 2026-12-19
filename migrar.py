"""Unidad 05. Solo la copia de datos/migracion recibe los lotes de práctica."""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

from agenda_sql import RUTA as ORIGINAL
from centro.boveda import guardar_agenda
from centro.migracion import agregar_tarea, aplicar_lote, leer_lote, migrar
from centro.sqlite_agenda import abrir, crear_tablas, informe
from centro.tareas import crear_tarea

CARPETA = ORIGINAL.parent / "migracion"
BASE = CARPETA / "agenda.sqlite3"
REGISTRO = CARPETA / "errores.log"
LOTES = {nombre: CARPETA / f"{nombre}.json" for nombre in ("conflicto", "corregido")}


def copiar(origen, destino):
    with closing(sqlite3.connect(origen.as_uri() + "?mode=ro", uri=True)) as fuente:
        fuente.backup(destino)


def preparar():
    if CARPETA.exists():
        print("La carpeta de migración ya existe. Se conserva el trabajo anterior.")
        return
    if not ORIGINAL.is_file():
        raise ValueError("Falta la base de la 04. Prepara la muestra y completa la tarea 81.")
    talleres = [{"id": "T05", "nombre": "Edición"}, {"id": "T03", "nombre": "Datos"}]
    # Prepara todo fuera de la carpeta de trabajo antes de publicar la copia.
    with TemporaryDirectory(dir=CARPETA.parent) as tmp:
        destino = Path(tmp) / "copia"
        destino.mkdir()
        with closing(abrir(destino / BASE.name)) as db:
            copiar(ORIGINAL, db)
            informe(db, False)
        for nombre, ultimo in [("conflicto", 81), ("corregido", 92)]:
            tareas = [crear_tarea(90, "Editar guía", "alta", "T05"),
                      crear_tarea(91, "Leer notas", "media", "T03"),
                      crear_tarea(ultimo, "Revisar citas", "baja")]
            tareas[1]["completed"] = True
            guardar_agenda(destino / LOTES[nombre].name, tareas, talleres)
        destino.rename(CARPETA)
    print("Copia lista · conflicto.json · corregido.json")


def estado(db, hechas=False):
    talleres = db.execute("SELECT COUNT(*) FROM talleres").fetchone()[0]
    tareas = db.execute("SELECT COUNT(*) FROM tareas").fetchone()[0]
    print(f"{tareas} tareas · {talleres} talleres")
    for n, titulo, nombre in informe(db, hechas):
        print(f"#{n} | {titulo} | {nombre}")


def probar():
    with closing(abrir(":memory:")) as db:
        crear_tablas(db)
        tarea = crear_tarea(90, "Editar guía", "alta")
        print("Nueva:", agregar_tarea(db, tarea))
        print("Idéntica:", agregar_tarea(db, tarea))
        try:
            agregar_tarea(db, dict(tarea, completed=True))
        except ValueError as error:
            print(error)
        else:
            raise ValueError("Un estado diferente para el mismo ID debe generar un conflicto.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    acciones = ("preparar", "estado", "hechas", "revisar", "probar", "ensayar", "importar", "registro")
    parser.add_argument("accion", choices=acciones)
    parser.add_argument("lote", nargs="?", help="conflicto, corregido o una ruta JSON")
    args = parser.parse_args()
    if (args.accion in ("revisar", "ensayar", "importar")) != bool(args.lote):
        parser.error("Solo revisar, ensayar e importar requieren un lote.")
    if args.accion == "preparar":
        return preparar()
    if args.accion == "probar":
        return probar()
    if args.accion == "registro":
        print(REGISTRO.read_text(encoding="utf-8").rstrip() if REGISTRO.exists() else "Sin errores registrados.")
        return
    if args.lote:
        ruta = LOTES.get(args.lote, Path(args.lote))
        if args.accion == "revisar":
            doc = leer_lote(ruta)
            print(f'{len(doc["tareas"])} tareas · {len(doc["talleres"])} talleres en el JSON')
            return
    if not BASE.is_file():
        raise ValueError("Ejecuta primero python migrar.py preparar junto a comprobar.py.")
    ensayo = args.accion == "ensayar"
    with closing(abrir(":memory:" if ensayo else BASE)) as db:
        if args.accion in ("estado", "hechas"):
            return estado(db, args.accion == "hechas")
        if ensayo:
            copiar(BASE, db)
            try:
                altas = aplicar_lote(db, leer_lote(ruta))
            except (ValueError, sqlite3.Error, OverflowError) as error:
                print(error)
                print("Estado del ensayo después del fallo")
                estado(db)
                raise SystemExit(1) from None
        else:
            altas = migrar(db, ruta, REGISTRO)
        print("Ensayo" if ensayo else "Importación", f"· altas de talleres: {altas[0]} · altas de tareas: {altas[1]}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, sqlite3.Error, OverflowError, NotImplementedError) as error:
        raise SystemExit(str(error)) from None
