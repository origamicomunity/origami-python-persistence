"""Knowledge Vault · Unidad 02. Sustituye solo los cuatro raise de los bloques TODO."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .agenda import completar_por_id
from .archivos import guardar, leer
from .contrato import objeto_unico, validar


def serializar(tareas, talleres):
    """Valida las dos listas y devuelve un único texto JSON con tildes e indentación de dos espacios."""
    # >>> TODO 2.1
    raise NotImplementedError("Reúne tareas y talleres en un documento.")
    # <<< TODO 2.1


def recuperar(ruta):
    """Devuelve el documento validado o None si no existe. Un archivo dañado debe dar error."""
    # >>> TODO 2.2
    raise NotImplementedError("Lee el texto, distingue el primer arranque y valida los datos.")
    # <<< TODO 2.2


def reemplazar(ruta, texto):
    """Ya está resuelto. Escribe al lado del destino y publica solo tras cerrar la copia."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=ruta.parent) as carpeta:
        provisional = Path(carpeta) / "nuevo.json"
        guardar(provisional, texto)
        provisional.replace(ruta)


def guardar_agenda(ruta, tareas, talleres):
    """Comprueba el destino, prepara el documento completo y reemplaza con la ayuda anterior."""
    # >>> TODO 2.3
    raise NotImplementedError("Protege el original si hay un error al leer o al preparar el texto.")
    # <<< TODO 2.3


def completar_guardada(ruta, identificador):
    """Devuelve 'sin agenda', 'ausente', 'ya hecha' o 'completada'. Guarda solo si cambió."""
    # >>> TODO 2.4
    raise NotImplementedError("Recupera, completa por ID y conserva el catálogo.")
    # <<< TODO 2.4
