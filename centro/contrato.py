"""Reglas del documento de esta unidad. Se entregan implementadas para estudiar y reutilizar."""


def exigir(condicion, motivo):
    if not condicion:
        raise ValueError(motivo)


def codigo(valor):
    return isinstance(valor, str) and bool(valor.strip())


def validar(documento):
    """Devuelve el mismo documento si es válido. Los campos adicionales de cada registro se conservan."""
    exigir(isinstance(documento, dict) and set(documento) == {"tareas", "talleres"},
           "Esperaba un objeto con las claves tareas y talleres.")
    tareas, talleres = documento["tareas"], documento["talleres"]
    exigir(isinstance(tareas, list) and isinstance(talleres, list), "Tareas y talleres deben ser listas.")
    catalogo = set()
    for taller in talleres:
        exigir(isinstance(taller, dict) and codigo(taller.get("id")) and codigo(taller.get("nombre")),
               "Cada taller necesita un código y un nombre.")
        exigir(taller["id"] not in catalogo, "Código de taller repetido.")
        catalogo.add(taller["id"])
    ids = set()
    for tarea in tareas:
        exigir(isinstance(tarea, dict) and type(tarea.get("id")) is int and tarea["id"] >= 0,
               "Cada tarea necesita un ID entero no negativo.")
        exigir(tarea["id"] not in ids, "ID de tarea repetido.")
        ids.add(tarea["id"])
        exigir(codigo(tarea.get("title")) and tarea.get("priority") in ("alta", "media", "baja"),
               "Revisa el título o la prioridad de la tarea.")
        exigir(type(tarea.get("completed")) is bool, "El campo completed debe ser un booleano.")
        exigir("taller_id" in tarea, "Falta el campo taller_id.")
        ref = tarea["taller_id"]
        exigir(ref is None or (codigo(ref) and ref in catalogo), "Referencia de taller desconocida.")
    return documento


def objeto_unico(pares):
    """Al leer, evita que una clave repetida oculte su valor anterior."""
    objeto = {}
    for nombre, valor in pares:
        exigir(nombre not in objeto, f"Clave repetida en JSON: {nombre}.")
        objeto[nombre] = valor
    return objeto
