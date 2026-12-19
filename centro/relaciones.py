"""Unidad 05 · Ejecuta python3 -m centro.relaciones desde la raíz del proyecto."""
from .tareas import crear_tarea
from .agenda import agregar
from .busqueda import agenda_de_prueba, indexar, pendientes, ordenar


def talleres_de_prueba():
    """Catálogo ficticio compartido con las próximas entregas del proyecto."""
    return [
        {"id": "T01", "nombre": "Python", "modalidad": "virtual", "nivel": "inicial", "precio_mxn": 180, "cupos": 5},
        {"id": "T02", "nombre": "Agentes", "modalidad": "virtual", "nivel": "inicial", "precio_mxn": 300, "cupos": 6},
        {"id": "T03", "nombre": "Datos", "modalidad": "presencial", "nivel": "inicial", "precio_mxn": 100, "cupos": 8},
        {"id": "T04", "nombre": "Web", "modalidad": "virtual", "nivel": "inicial", "precio_mxn": 100, "cupos": 1},
    ]


def tareas_de_prueba():
    """Una lectura heredada conserva un código que no está en el catálogo."""
    recibida = crear_tarea(71, "Leer temario", "baja", "T99")
    tareas, _ = agregar(agenda_de_prueba(), recibida)
    return tareas


def resolver(tarea, catalogo):
    """Devuelve (estado, copia del taller o None). El catálogo ya está indexado."""
    codigo = tarea["taller_id"]
    if codigo is None:
        return "sin taller", None
    taller = catalogo.get(codigo)
    if taller is None:
        return "desconocida", None
    return "vinculada", taller.copy()


def vincular(tarea, codigo, catalogo):
    """Devuelve (copia de la tarea, estado del pedido) sin alterar el original."""
    copia = tarea.copy()
    if codigo is not None and codigo not in catalogo:
        return copia, "desconocida"
    copia["taller_id"] = codigo
    if codigo is None:
        return copia, "sin taller"
    return copia, "vinculada"


def describir(tarea, catalogo):
    """Devuelve una línea con ID, título y la referencia resuelta."""
    estado, taller = resolver(tarea, catalogo)
    codigo = tarea["taller_id"]
    if estado == "vinculada":
        detalle = f"{codigo} · {taller['nombre']}"
    elif estado == "sin taller":
        detalle = "Sin taller"
    else:
        detalle = f"Revisar {codigo}"
    return f"#{tarea['id']} | {tarea['title']} | {detalle}"


def informe(tareas, talleres, identificador, codigo):
    """Recibe dos listas. Devuelve el resultado del cambio y las lecturas pendientes."""
    catalogo = indexar(talleres)
    actual = tareas.copy()
    estado = "ausente"
    for i, tarea in enumerate(tareas):
        if tarea["id"] == identificador:
            actual[i], estado = vincular(tarea, codigo, catalogo)
            break
    lineas = [f"Cambio #{identificador}: {estado}"]
    for tarea in ordenar(pendientes(actual, "leer")):
        lineas.append(describir(tarea, catalogo))
    return lineas


if __name__ == "__main__":
    for linea in informe(tareas_de_prueba(), talleres_de_prueba(), 47, "T03"):
        print(linea)
