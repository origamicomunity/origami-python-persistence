"""Unidad 03 · Ejecuta python3 -m centro.agenda desde la raíz del proyecto."""
from .tareas import crear_tarea, completar, ficha
from .colecciones import auditar, lote_de_prueba, ids_en_orden


def consultar(tareas, identificador):
    """Devuelve una copia de la tarea o None si el ID no existe."""
    for tarea in tareas:
        if tarea["id"] == identificador:
            return tarea.copy()
    return None


def agregar(tareas, nueva):
    """Devuelve (lista nueva, 'creada' o 'duplicada')."""
    salida = tareas.copy()
    if consultar(tareas, nueva["id"]) is not None:
        return salida, "duplicada"
    salida.append(nueva.copy())
    return salida, "creada"


def completar_por_id(tareas, identificador):
    """Devuelve (lista nueva, 'completada', 'ya hecha' o 'ausente')."""
    salida = tareas.copy()
    for i, tarea in enumerate(tareas):
        if tarea["id"] == identificador:
            if tarea["completed"]:
                return salida, "ya hecha"
            salida[i] = completar(tarea)
            return salida, "completada"
    return salida, "ausente"


def eliminar_por_id(tareas, identificador):
    """Devuelve (lista nueva, 'eliminada' o 'ausente')."""
    salida = []
    estado = "ausente"
    for tarea in tareas:
        if tarea["id"] == identificador:
            estado = "eliminada"
        else:
            salida.append(tarea)
    return salida, estado


def sesion(tareas):
    """Devuelve el informe de la misión como una lista de seis cadenas."""
    nueva = crear_tarea(42, "Repasar", "alta", "T01")
    actual, alta = agregar(tareas, nueva)
    actual, cambio = completar_por_id(actual, 31)
    actual, baja = eliminar_por_id(actual, 27)
    lineas = [
        f"Alta 42: {alta}",
        f"Completar 31: {cambio}",
        f"Eliminar 27: {baja}",
    ]
    for n in [27, 31]:
        tarea = consultar(actual, n)
        detalle = "ausente" if tarea is None else ficha(tarea)
        lineas.append(f"Consulta {n}: {detalle}")
    lineas.append(f"Agenda: {ids_en_orden(actual)}")
    return lineas


if __name__ == "__main__":
    aceptadas, descartes, revisar = auditar(lote_de_prueba())
    for linea in sesion(aceptadas):
        print(linea)
