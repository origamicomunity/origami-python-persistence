"""Prueba personal de la unidad 02. Completa el ensayo en esta carpeta temporal."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from centro.boveda import completar_guardada, guardar_agenda, recuperar
from centro.tareas import crear_tarea

with TemporaryDirectory() as carpeta:
    ruta = Path(carpeta) / "prueba.json"
    tarea = crear_tarea(0, "Diseñar", "alta")
    # Guarda [tarea] y un catálogo vacío. Completa el ID 0 y vuelve a recuperar.
    # Usa assert para comprobar el estado, el ID y que taller_id siga siendo None.
    # Para comprobar que no se vuelve a guardar, completa también la línea con ... al final.
    raise NotImplementedError("Escribe tu prueba con el ID cero.")

    # Este bloque observa las llamadas a guardar_agenda durante un segundo intento.
    with patch("centro.boveda.guardar_agenda") as escritura:
        estado = ...  # Repite la operación de completar el ID cero.
        assert estado == "ya hecha"
        escritura.assert_not_called()
