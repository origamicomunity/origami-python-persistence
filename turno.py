"""Interfaz de la unidad 03. Solo aplicar modifica la copia de trabajo de agenda.json."""
import argparse
import json

from agenda_json import RUTA
from centro.almacenes import AlmacenJSON, AlmacenMemoria
from centro.repositorio import RepositorioTareas, procesar_turno
from centro.tareas import ficha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("accion", choices=("conectar", "consultar", "ensayo", "simular", "aplicar"))
    parser.add_argument("ids", nargs="*", type=int)
    args = parser.parse_args()
    cantidad = len(args.ids)
    if args.accion == "conectar" and cantidad:
        parser.error("Usa conectar sin ID.")
    if args.accion in ("consultar", "ensayo") and cantidad != 1:
        parser.error("Indica un solo ID entero.")
    if args.accion in ("simular", "aplicar") and not cantidad:
        parser.error("Indica al menos un ID entero.")
    if any(n < 0 for n in args.ids):
        parser.error("Los ID son enteros no negativos.")

    archivo = AlmacenJSON(RUTA)
    real = RepositorioTareas(archivo)
    if args.accion == "conectar":
        memoria = AlmacenMemoria(None)
        ensayo = RepositorioTareas(memoria)
        print("Memoria:", ensayo.almacen is memoria)
        print("JSON:", real.almacen is archivo)
        return
    if args.accion == "consultar":
        tarea = real.consultar(args.ids[0])
        print(ficha(tarea) if tarea is not None else "Sin coincidencia.")
        return
    if args.accion == "aplicar":
        repo = real
    else:
        repo = RepositorioTareas(AlmacenMemoria(archivo.leer()))
    if args.accion == "ensayo":
        n = args.ids[0]
        print("Primer intento:", repo.completar(n))
        print("Segundo intento:", repo.completar(n))
        return
    for linea in procesar_turno(repo, args.ids):
        print(linea)


if __name__ == "__main__":
    try:
        main()
    except json.JSONDecodeError as error:
        raise SystemExit(f"JSON mal formado en línea {error.lineno}, columna {error.colno}. Revisa una copia.") from None
    except UnicodeDecodeError:
        raise SystemExit("Texto ilegible. Revisa una copia en UTF-8.") from None
    except (ValueError, OSError, NotImplementedError) as error:
        raise SystemExit(str(error)) from None
