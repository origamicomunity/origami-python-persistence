"""Knowledge Vault · Unidad 04. Trabaja en una base de ejemplo independiente de agenda.json."""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3

from agenda_json import muestra
from centro.agenda import completar_por_id
from centro.repositorio import RepositorioTareas, procesar_turno
from centro.sqlite_agenda import abrir, crear_tablas, insertar_tarea, informe
from centro.tareas import crear_tarea
from centro.turno_sql import AlmacenTurnoSQLite

RUTA = Path(__file__).resolve().parent / "datos" / "agenda.sqlite3"


def cargar_muestra(db):
    if any(db.execute(consulta).fetchone() for consulta in
           ("SELECT 1 FROM talleres LIMIT 1", "SELECT 1 FROM tareas LIMIT 1")):
        print("La base ya tiene datos. Se conserva el turno actual.")
        return
    tareas, talleres = muestra()
    for n in (63, 47):
        tareas, _ = completar_por_id(tareas, n)
    # El catálogo de práctica usa solo el código y el nombre. Aquí no importamos JSON.
    db.executemany("INSERT INTO talleres (id, nombre) VALUES (?, ?)",
                   [(t["id"], t["nombre"]) for t in talleres])
    tareas.extend([crear_tarea(81, "Revisar diseño", "media", "T03"),
                   crear_tarea(72, "Revisar diseño", "alta")])
    for tarea in tareas:
        insertar_tarea(db, tarea)
    print("5 tareas · 4 talleres · 2 pendientes")


def probar_referencia(db):
    # Incluso si falta la restricción, el ejemplo inválido nunca debe quedar guardado.
    db.execute("INSERT INTO talleres (id, nombre) VALUES (?, ?)", ("T03", "Datos"))
    try:
        insertar_tarea(db, crear_tarea(90, "Prueba", "alta", "T99"))
    except sqlite3.IntegrityError as error:
        if error.sqlite_errorname != "SQLITE_CONSTRAINT_FOREIGNKEY":
            raise
        print("T99 rechazada · clave foránea")
    else:
        raise ValueError("Se aceptó T99. Revisa REFERENCES y PRAGMA foreign_keys.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("accion", choices=("conexion", "tablas", "muestra", "rechazo",
                                           "pendientes", "hechas", "completar"))
    parser.add_argument("ids", nargs="*", type=int)
    args = parser.parse_args()
    if (args.accion == "completar") != bool(args.ids) or any(n < 0 for n in args.ids):
        parser.error("Solo completar recibe ID. Indica uno o más enteros no negativos.")
    demostracion = args.accion in ("conexion", "tablas", "rechazo")
    if not demostracion:
        RUTA.parent.mkdir(parents=True, exist_ok=True)
        if args.accion != "muestra" and not RUTA.exists():
            parser.error("Ejecuta primero python agenda_sql.py muestra.")
    with closing(abrir(":memory:" if demostracion else RUTA)) as db:
        if args.accion == "conexion":
            print("Claves foráneas:", db.execute("PRAGMA foreign_keys").fetchone()[0])
            return
        with db:
            if demostracion or args.accion == "muestra":
                crear_tablas(db)
            if args.accion == "tablas":
                nombres = db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
                print(" · ".join(n for n, in nombres if not n.startswith("sqlite_")))
            elif args.accion == "rechazo":
                probar_referencia(db)
            elif args.accion == "muestra":
                cargar_muestra(db)
            elif args.accion == "completar":
                repo = RepositorioTareas(AlmacenTurnoSQLite(db))
                for linea in procesar_turno(repo, args.ids):
                    print(linea)
            else:
                filas = informe(db, args.accion == "hechas")
                for n, titulo, nombre in filas:
                    print(f"#{n} | {titulo} | {nombre}")
                if not filas:
                    print("Sin tareas para este estado.")


if __name__ == "__main__":
    try:
        main()
    except (sqlite3.Error, OSError, ValueError, NotImplementedError, OverflowError) as error:
        raise SystemExit(str(error)) from None
