"""Unidad 04 · Ejecuta python3 -m centro.busqueda desde la raíz del proyecto."""
from .tareas import crear_tarea, ficha
from .colecciones import auditar, lote_de_prueba, ids_en_orden
from .agenda import agregar, consultar, completar_por_id, eliminar_por_id


def agenda_de_prueba():
    """Reconstruye la sesión de la unidad 03 y agrega tareas para comparar."""
    actual, _, _ = auditar(lote_de_prueba())
    actual, _ = agregar(actual, crear_tarea(42, "Repasar", "alta", "T01"))
    actual, _ = completar_por_id(actual, 31)
    actual, _ = eliminar_por_id(actual, 27)
    for nueva in [
        crear_tarea(63, "Leer notas", "alta", "T02"),
        crear_tarea(58, "Leer", "baja"),
        crear_tarea(49, "Leer notas", "alta", "T01"),
        crear_tarea(47, "Leer guía", "media"),
        crear_tarea(52, "Repasar", "media", "T02"),
    ]:
        actual, _ = agregar(actual, nueva)
    return actual


def pendientes(tareas, texto=""):
    """Devuelve copias de las pendientes cuyo título contiene el texto."""
    parte = texto.strip().casefold()
    return [t.copy() for t in tareas
            if not t["completed"] and parte in t["title"].casefold()]


def ordenar(tareas):
    """Devuelve otra lista ordenada por prioridad, título e ID."""
    pesos = {"alta": 0, "media": 1, "baja": 2}

    def clave(t):
        return (pesos[t["priority"]], t["title"].casefold(), t["id"])

    return sorted(tareas, key=clave)


def indexar(tareas):
    """Relaciona cada ID único con una copia de su registro completo."""
    return {t["id"]: t.copy() for t in tareas}


def informe(tareas, texto, consultas):
    """Devuelve tres líneas de ID y una línea por consulta, en el orden pedido."""
    visibles = pendientes(tareas, texto)
    vista = ordenar(visibles)
    indice = indexar(tareas)
    lineas = [
        f"Agenda: {ids_en_orden(tareas)}",
        f"Pendientes: {ids_en_orden(visibles)}",
        f"Por prioridad: {ids_en_orden(vista)}",
    ]
    for n in consultas:
        registro = consultar(tareas, n)
        directo = indice.get(n)
        if registro != directo:
            raise ValueError("Las consultas no coinciden")
        detalle = "ausente" if directo is None else ficha(directo)
        lineas.append(f"ID {n}: {detalle}")
    return lineas


if __name__ == "__main__":
    for linea in informe(agenda_de_prueba(), " LEER ", [31, 27, 49]):
        print(linea)
