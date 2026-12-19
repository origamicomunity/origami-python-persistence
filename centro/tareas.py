"""Smart Task Manager · Unidad 01. Conserva la terminal y trabaja aquí."""


def crear_tarea(identificador, titulo, prioridad, taller_id=None):
    """Devuelve un diccionario nuevo por llamada."""
    return {
        "id": identificador, "title": titulo,
        "priority": prioridad, "completed": False,
        "taller_id": taller_id
    }


def ficha(tarea):
    """Devuelve una línea legible sin modificar la tarea."""
    estado = "Hecha" if tarea["completed"] else "Pendiente"
    ref = tarea["taller_id"]
    taller = "Sin taller" if ref is None else ref
    return f"#{tarea['id']} | {tarea['title']} | {tarea['priority']} | {estado} | {taller}"


def completar(tarea):
    """Devuelve una copia completada y conserva el registro original."""
    nueva = tarea.copy()
    nueva["completed"] = True
    return nueva


def demostracion():
    """Dos tareas con igual título cambian de posición."""
    a = crear_tarea(14, "Leer", "alta", "T01")
    b = crear_tarea(27, "Leer", "baja")
    terminada = completar(a)
    return [ficha(b), ficha(terminada)]


if __name__ == "__main__":
    for linea in demostracion():
        print(linea)
