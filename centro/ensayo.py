"""Escenarios temporales para comprobar Knowledge Vault sin usar la agenda de trabajo."""
from contextlib import closing, contextmanager
from pathlib import Path
from shutil import copyfile
import sqlite3
from tempfile import TemporaryDirectory

from .almacenes import AlmacenJSON
from .boveda import recuperar
from .migracion import aplicar_lote, migrar
from .repositorio import RepositorioTareas
from .sqlite_agenda import abrir, crear_tablas
from .turno_sql import AlmacenTurnoSQLite

MUESTRAS = Path(__file__).resolve().parents[1] / "muestras"


def leer_base(ruta):
    """Lee las dos tablas desde una conexión nueva. No crees una base ausente."""
    with closing(sqlite3.connect(ruta.as_uri() + "?mode=ro", uri=True)) as db:
        return AlmacenTurnoSQLite(db).leer()


def copiar_base(origen, destino):
    """Usa la copia de seguridad de SQLite. Nunca reemplaza un archivo existente."""
    with closing(sqlite3.connect(origen.as_uri() + "?mode=ro", uri=True)) as fuente:
        destino.touch(exist_ok=False)
        with closing(abrir(destino)) as copia:
            fuente.backup(copia)


class Escenario:
    """Cada caso recibe un directorio nuevo de pytest o TemporaryDirectory."""
    def __init__(self, carpeta):
        raiz = carpeta.resolve() / "turno"
        raiz.mkdir()
        self.agenda = raiz / "inicio.json"
        self.conflicto = raiz / "conflicto.json"
        self.corregido = raiz / "corregido.json"
        self.base = raiz / "agenda.sqlite3"
        self.registro = raiz / "errores.log"
        self.respaldo = raiz / "respaldo.sqlite3"
        self.restaurada = raiz / "restaurada.sqlite3"
        for ruta in (self.agenda, self.conflicto, self.corregido):
            copyfile(MUESTRAS / ruta.name, ruta)
        with closing(abrir(self.base)) as db:
            crear_tablas(db)
            aplicar_lote(db, recuperar(self.agenda))

    @contextmanager
    def repositorio(self, medio):
        """Cada entrada al bloque abre otra sesión sobre el mismo destino."""
        if medio == "json":
            yield RepositorioTareas(AlmacenJSON(self.agenda))
        elif medio == "sqlite":
            with closing(abrir(self.base)) as db, db:
                yield RepositorioTareas(AlmacenTurnoSQLite(db))
        else:
            raise ValueError("Elige json o sqlite.")

    def leer(self):
        return leer_base(self.base)

    def importar(self, ruta):
        with closing(abrir(self.base)) as db:
            return migrar(db, ruta, self.registro)

    def respaldar(self):
        copiar_base(self.base, self.respaldo)

    def restaurar(self):
        copiar_base(self.respaldo, self.restaurada)
        return leer_base(self.restaurada)


def demostrar():
    """Reconstruye la evidencia de entrega en una carpeta temporal."""
    with TemporaryDirectory() as carpeta:
        vault = Escenario(Path(carpeta))
        inicio = vault.leer()
        assert len(inicio["tareas"]) == 5 and len(inicio["talleres"]) == 4
        for medio in ("json", "sqlite"):
            with vault.repositorio(medio) as repo:
                assert repo.consultar(72)["taller_id"] is None
                assert repo.consultar(81)["completed"] is True
        try:
            vault.importar(vault.conflicto)
        except ValueError as error:
            assert "81" in str(error) and "81" in vault.registro.read_text(encoding="utf-8")
        else:
            raise AssertionError("El lote con el ID 81 debía fallar.")
        assert vault.leer() == inicio
        print("Conflicto #81 · 5 tareas intactas")
        altas = vault.importar(vault.corregido)
        final = vault.leer()
        assert altas == (1, 3)
        assert len(final["tareas"]) == 8 and len(final["talleres"]) == 5
        assert all(t in final["tareas"] for t in inicio["tareas"])
        assert all(t in final["tareas"] for t in recuperar(vault.corregido)["tareas"])
        assert all(t in final["talleres"] for t in inicio["talleres"])
        assert all(t in final["talleres"] for t in recuperar(vault.corregido)["talleres"])
        print("Migración · 3 tareas y 1 taller nuevos")
        repeticion = vault.importar(vault.corregido)
        assert repeticion == (0, 0) and vault.leer() == final
        print("Reintento · 0 altas")
        vault.respaldar()
        # Solo apartamos el archivo temporal. La recuperación debe funcionar sin él.
        vault.base.rename(vault.base.with_suffix(".apartada"))
        assert vault.restaurar() == final
        print("Restauración · 8 tareas y 5 talleres")


if __name__ == "__main__":
    demostrar()
