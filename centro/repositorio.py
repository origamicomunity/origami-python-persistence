"""Knowledge Vault · Unidad 03. Sustituye solo los raise de los cuatro bloques."""
from .agenda import completar_por_id, consultar as buscar_por_id


class RepositorioTareas:
    """Recibe un objeto con leer() y guardar(documento). El medio se elige fuera."""

    def __init__(self, almacen):
        """Conserva el objeto en self.almacen. Todavía no leas ni guardes."""
        # >>> TODO 3.1
        raise NotImplementedError("Conecta cada instancia con el almacén que recibe.")
        # <<< TODO 3.1

    def consultar(self, identificador):
        """Lee la versión actual y devuelve una copia de la tarea o None."""
        # >>> TODO 3.2
        raise NotImplementedError("Consulta por ID sin escribir en el almacén.")
        # <<< TODO 3.2

    def completar(self, identificador):
        """Devuelve sin agenda, ausente, ya hecha o completada. Guarda solo al cambiar."""
        # >>> TODO 3.3
        raise NotImplementedError("Reutiliza completar_por_id y conserva los talleres.")
        # <<< TODO 3.3


def procesar_turno(repo, identificadores):
    """Por cada ID llama a completar y luego a consultar. Devuelve las líneas en orden."""
    # >>> TODO 3.4
    raise NotImplementedError("Devuelve líneas como #47 · completada · Hecha o #999 · ausente · —.")
    # <<< TODO 3.4
