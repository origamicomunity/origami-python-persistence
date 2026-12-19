"""Colección de ejemplo y pruebas independientes. Ejecuta python3 -m centro.pruebas_agenda."""
from .tareas import crear_tarea
from .colecciones import ids_en_orden
from .agenda import completar_por_id, consultar
from .busqueda import indexar
from .relaciones import talleres_de_prueba
from .terminal import alta, listar, por_taller


def ejemplo():
    """Cada llamada crea una colección nueva. La terminal arranca vacía."""
    return [
        crear_tarea(47, "Leer guía", "media", "T03"),
        crear_tarea(63, "Leer notas", "alta", "T02"),
        crear_tarea(49, "Leer notas", "alta", "T01"),
    ]


def probar():
    catalogo = indexar(talleres_de_prueba())
    tareas = []
    for t in ejemplo():
        tareas, estado = alta(tareas, str(t["id"]), t["title"], t["priority"], t["taller_id"], catalogo)
        assert estado == "creada"
    assert tareas == ejemplo()
    assert listar(tareas, catalogo) == [
        "#49 | Leer notas | T01 · Python | alta",
        "#63 | Leer notas | T02 · Agentes | alta",
        "#47 | Leer guía | T03 · Datos | media",
    ]
    actual, estado = completar_por_id(tareas, 49)
    assert estado == "completada"
    assert consultar(actual, 49)["completed"] is True
    assert consultar(actual, 63)["completed"] is False
    assert por_taller(actual, "T02", catalogo) == ["#63 | Leer notas | T02 · Agentes | alta"]
    assert por_taller(actual, "T01", catalogo) == []
    assert ids_en_orden(actual) == [47, 63, 49]
    assert tareas == ejemplo()
    print("Agenda verificada. Solo la #49 está hecha.")


if __name__ == "__main__":
    probar()
