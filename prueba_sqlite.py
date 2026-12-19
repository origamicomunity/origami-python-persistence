"""Prueba personal de la unidad 04. Usa solo datos de ensayo."""
from contextlib import closing
from centro.sqlite_agenda import abrir, crear_tablas, insertar_tarea, informe
from centro.tareas import crear_tarea

with closing(abrir(":memory:")) as db:
    crear_tablas(db)
    # Crea el taller T07 con un nombre distinto al de la muestra.
    # Inserta dos tareas pendientes con igual título, una con T07 y otra sin taller.
    # Cambia solo el nombre del taller con UPDATE y dos parámetros.
    # Comprueba con assert que el informe muestra el nombre nuevo y conserva la tarea libre.
    raise NotImplementedError("Prueba la diferencia entre guardar un código y copiar un nombre.")
