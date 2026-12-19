"""Terminal de Knowledge Vault. Inicia una vez, vuelve a leer y completa tareas por ID."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from centro.agenda import completar_por_id
from centro.boveda import completar_guardada, guardar_agenda, recuperar, serializar
from centro.busqueda import indexar
from centro.pruebas_agenda import ejemplo
from centro.relaciones import describir, talleres_de_prueba

RUTA = Path(__file__).resolve().parent / "datos" / "agenda.json"


def muestra():
    tareas, _ = completar_por_id(ejemplo(), 49)
    return tareas, talleres_de_prueba()


def ver(ruta):
    documento = recuperar(ruta)
    if documento is None:
        print("Primer arranque. Todavía no hay agenda.")
        return
    tareas = documento["tareas"]
    catalogo = indexar(documento["talleres"])
    print(f"{len(tareas)} tareas · {len(catalogo)} talleres")
    for tarea in tareas:
        estado = "Hecha" if tarea["completed"] else "Pendiente"
        print(describir(tarea, catalogo), "|", estado)


def ensayar():
    """Reproduce cuatro situaciones en una carpeta aislada."""
    with TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "prueba.json"
        for nombre, texto in [("Ausente", None), ("Vacío", ""), ("Cortado", '{"tareas":'),
                              ("Sin tareas", '{"tareas": [], "talleres": []}')]:
            if texto is not None:
                ruta.write_text(texto, encoding="utf-8")
            try:
                documento = recuperar(ruta)
                resultado = "primer arranque" if documento is None else "agenda válida"
            except json.JSONDecodeError:
                resultado = "JSON mal formado"
            except ValueError:
                resultado = "archivo vacío"
            print(nombre, "→", resultado)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("accion", choices=("vista", "ensayo", "iniciar", "ver", "completar"))
    parser.add_argument("id", type=int, nargs="?")
    args = parser.parse_args()
    if args.accion == "vista":
        texto = serializar(*muestra())
        print(texto)
    elif args.accion == "ensayo":
        ensayar()
    elif args.accion == "iniciar":
        if recuperar(RUTA) is None:
            guardar_agenda(RUTA, *muestra())
            print("Agenda creada en datos/agenda.json.")
        else:
            print("Ya hay una agenda. Se conserva tu versión.")
    elif args.accion == "ver":
        ver(RUTA)
    else:
        if args.id is None:
            parser.error("Indica un ID entero después de completar.")
        print(f"#{args.id} · {completar_guardada(RUTA, args.id)}")


if __name__ == "__main__":
    try:
        main()
    except json.JSONDecodeError as error:
        raise SystemExit(f"JSON mal formado en línea {error.lineno}, columna {error.colno}. Revisa una copia.") from None
    except UnicodeDecodeError:
        raise SystemExit("No se pudo leer el texto en UTF-8. Revisa una copia.") from None
    except (ValueError, OSError, NotImplementedError) as error:
        raise SystemExit(str(error)) from None
