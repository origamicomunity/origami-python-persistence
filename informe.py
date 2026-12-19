"""Herramienta de la unidad 01. Guarda una muestra o lee el último informe."""
import argparse

from centro.agenda import completar_por_id
from centro.archivos import exportar, guardar, leer, ruta_informe
from centro.pruebas_agenda import ejemplo
from centro.tareas import crear_tarea


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("accion", choices=["ruta", "nota", "leer", "guardar", "turno"])
    accion = parser.parse_args().accion
    ruta = ruta_informe()
    if accion == "ruta":
        print(ruta)
    elif accion == "nota":
        guardar(ruta, "Mañana · revisión #49")
        print("Nota guardada.")
    elif accion == "leer":
        texto = leer(ruta)
        if texto is None:
            print("Todavía no hay informe.")
        elif texto == "":
            print("El informe está vacío.")
        else:
            print(texto)
    else:
        if accion == "guardar":
            tareas, _ = completar_por_id(ejemplo(), 49)
        else:
            tareas = [crear_tarea(81, "Revisar diseño", "media", "T03"),
                      crear_tarea(72, "Revisar diseño", "alta")]
            tareas, _ = completar_por_id(tareas, 72)
        exportar(tareas, ruta)
        print(f"Informe guardado · {len(tareas)} tareas.")


if __name__ == "__main__":
    try:
        main()
    except NotImplementedError as error:
        print("Falta completar el proyecto.", error)
        raise SystemExit(1)
