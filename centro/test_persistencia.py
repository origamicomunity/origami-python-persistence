"""Unidad 06 · Escribe las pruebas del proyecto. Usa solo los archivos del escenario."""
import pytest

from .ensayo import Escenario
from .repositorio import procesar_turno

# Completa esta frase con tu explicación antes de generar la entrega.
DECISION = ""


@pytest.fixture
def vault(tmp_path):
    """pytest prepara una carpeta diferente para cada caso, también al cambiar de medio."""
    return Escenario(tmp_path)


@pytest.mark.parametrize("medio", ["json", "sqlite"])
def test_consulta(vault, medio):
    """Dos títulos iguales. Distingue una tarea libre, una vinculada y un ID ausente."""
    # >>> TODO 6.1
    raise NotImplementedError("Abre vault.repositorio(medio). Consulta 72, 81 y 999.")
    # <<< TODO 6.1


@pytest.mark.parametrize("medio", ["json", "sqlite"])
def test_reapertura(vault, medio):
    """Procesa el turno, cierra y consulta en una segunda sesión del mismo medio."""
    # >>> TODO 6.2
    raise NotImplementedError("Procesa 72, 72 y 999. Reabre y comprueba la 72 y la 81.")
    # <<< TODO 6.2


def test_reversion(vault):
    """La última fila falla. Deben conservarse la agenda completa y el motivo."""
    # >>> TODO 6.3
    raise NotImplementedError("Exige el conflicto 81 con pytest.raises y compara antes y después.")
    # <<< TODO 6.3


def test_entrega(vault):
    """Importa tres tareas, repite el lote y demuestra que puedes restaurar sin la base original."""
    # >>> TODO 6.4
    raise NotImplementedError("Reabre, verifica las altas, respalda y compara la restauración.")
    # <<< TODO 6.4
