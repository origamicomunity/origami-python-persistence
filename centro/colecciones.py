"""Smart Task Manager · Unidad 02. Ejecuta python3 -m centro.colecciones."""
from .tareas import crear_tarea, completar, ficha


def ids_en_orden(tareas):
    """Devuelve una lista nueva de ID en orden de llegada, incluidas repeticiones."""
    ids = []
    for tarea in tareas:
        ids.append(tarea["id"])
    return ids


def clave_revision(tarea):
    """Devuelve el par (taller_id, title). Conserva None y el texto exacto."""
    return (tarea["taller_id"], tarea["title"])


def auditar(tareas):
    """Devuelve tres listas en una tupla. No cambies los registros recibidos."""
    vistos = set()
    claves = set()
    aceptadas = []
    descartes = []
    revisar = []
    for i, tarea in enumerate(tareas):
        n = tarea["id"]
        if n in vistos:
            descartes.append(i)
            continue
        vistos.add(n)
        par = clave_revision(tarea)
        if par in claves:
            revisar.append(n)
        claves.add(par)
        aceptadas.append(tarea)
    return aceptadas, descartes, revisar


def informe(tareas):
    """Devuelve las cuatro líneas del resumen y una ficha por tarea aceptada."""
    aceptadas, descartes, revisar = auditar(tareas)
    lineas = [
        f"Entrada: {ids_en_orden(tareas)}",
        f"Aceptadas: {ids_en_orden(aceptadas)}",
        f"Índices descartados: {descartes}",
        f"Revisar: {revisar}",
    ]
    for tarea in aceptadas:
        lineas.append(ficha(tarea))
    return lineas


def lote_de_prueba():
    """Las dos tareas de la unidad 01, un reenvío y otra lectura del taller."""
    lectura = crear_tarea(14, "Leer", "alta", "T01")
    libre = crear_tarea(27, "Leer", "baja")
    reenvio = lectura.copy()
    otra = crear_tarea(31, "Leer", "media", "T01")
    return [libre, completar(lectura), reenvio, otra]


if __name__ == "__main__":
    for linea in informe(lote_de_prueba()):
        print(linea)
