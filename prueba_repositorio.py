"""Ensayo personal. Usa dos almacenes independientes construidos a partir del mismo documento."""
from centro.almacenes import AlmacenMemoria
from centro.repositorio import RepositorioTareas
from centro.tareas import crear_tarea


base = {"tareas": [crear_tarea(0, "Diseñar", "alta")], "talleres": []}
# Sustituye el raise por tu prueba. Construye dos repositorios, cada uno con su propio AlmacenMemoria.
# Completa el ID 0 en el primero y comprueba con assert que siga pendiente en el segundo y en base.
# Después crea un tercer repositorio con el mismo almacén del primero. ¿Qué estado observa y por qué?
raise NotImplementedError("Añade tu prueba de independencia y de almacenamiento compartido.")
