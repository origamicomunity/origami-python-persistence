"""Unidad 06 · Verifica que las pruebas pasen y detecten fallos en copias aisladas."""
from contextlib import closing, contextmanager
from io import BytesIO
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

CASOS = {"6.1": "test_consulta", "6.2": "test_reapertura",
         "6.3": "test_reversion", "6": "test_entrega"}
MODULOS = ("__init__", "agenda", "colecciones", "tareas", "archivos", "boveda", "contrato",
           "almacenes", "repositorio", "sqlite_agenda", "turno_sql", "migracion", "ensayo", "test_persistencia")
MUESTRAS = ("inicio", "conflicto", "corregido")


def empaquetar(copia, destino):
    """Solo código, contrato, muestras públicas y guía. No recorre la carpeta personal."""
    archivos = [f"centro/{m}.py" for m in MODULOS] + [f"muestras/{m}.json" for m in MUESTRAS]
    archivos += ["esquema.sql", "requirements-dev.txt", "ENTREGA.md"]
    contenido = BytesIO()
    with ZipFile(contenido, "w", compression=ZIP_DEFLATED) as paquete:
        for ruta in archivos:
            origen = copia / ruta
            if origen.resolve() != origen or not origen.is_file():
                raise ValueError(f"Revisa {ruta} antes de empaquetar.")
            nombre = "README.md" if ruta == "ENTREGA.md" else ruta
            paquete.write(origen, "entrega/" + nombre)
    numero = 1
    while True:
        nombre = "knowledge-vault" + (f"-{numero}" if numero > 1 else "") + ".zip"
        try:
            with (destino / nombre).open("xb") as archivo:
                archivo.write(contenido.getvalue())
            return nombre
        except FileExistsError:
            numero += 1


def probar_pruebas(copia, paso, ejecutar):
    ejecutar(copia, "comprobar_pruebas.py", paso)
    if paso == "6":
        ejecutar(copia, "-m", "centro.ensayo")


def generar_esquema():
    from centro.sqlite_agenda import abrir, crear_tablas
    with closing(abrir(":memory:")) as db:
        crear_tablas(db)
        tablas = db.execute("SELECT sql FROM sqlite_master WHERE type='table' "
                            "AND name IN ('talleres','tareas') ORDER BY name")
        sql = ["PRAGMA foreign_keys = ON"] + [fila[0] for fila in tablas]
    Path("esquema.sql").write_text(";\n".join(sql) + ";\n", encoding="utf-8")


def detectar(prueba, simular, pista, *args):
    from centro.ensayo import Escenario
    with TemporaryDirectory() as carpeta:
        vault = Escenario(Path(carpeta))
        simular(vault)
        try:
            prueba(vault, *args)
        except AssertionError:
            return
    raise ValueError("Tu prueba pasó también con un fallo. " + pista)


def consulta_incorrecta(vault, fallo="libre"):
    abrir = vault.repositorio
    sesiones = 0

    @contextmanager
    def repositorio(medio):
        nonlocal sesiones
        sesiones += 1
        with abrir(medio) as repo:
            consultar = repo.consultar

            def consulta(n):
                tarea = consultar(n)
                if fallo == "reabrir" and n == 72 and sesiones > 1:
                    return dict(tarea, completed=False)
                if fallo == "vinculo" and n == 81:
                    return dict(tarea, taller_id=None)
                if fallo == "ausente" and n == 999:
                    return consultar(81)
                if fallo == "libre" and n == 72:
                    return dict(tarea, taller_id="T03")
                return tarea

            repo.consultar = consulta
            yield repo

    vault.repositorio = repositorio


def reversion_parcial(vault):
    leer = vault.leer

    def lectura():
        datos = leer()
        if vault.registro.exists():
            datos["talleres"].append({"id": "T05", "nombre": "Edición"})
        return datos

    vault.leer = lectura


def sin_registro(vault):
    importar = vault.importar

    def intento(ruta):
        try:
            return importar(ruta)
        finally:
            vault.registro.write_text("Conflicto", encoding="utf-8")

    vault.importar = intento


def copia_incompleta(vault):
    restaurar = vault.restaurar

    def lectura():
        datos = restaurar()
        datos["tareas"].pop()
        return datos

    vault.restaurar = lectura


def alta_repetida(vault):
    importar = vault.importar

    def intento(ruta):
        altas = importar(ruta)
        return (0, 1) if altas == (0, 0) else altas

    vault.importar = intento


def vinculo_perdido(vault):
    # Ambas lecturas y la copia concuerdan entre sí, pero la 90 perdió su taller.
    def alterar(lector):
        def lectura():
            datos = lector()
            for tarea in datos["tareas"]:
                if tarea["id"] == 90:
                    tarea["taller_id"] = None
            return datos
        return lectura

    vault.leer = alterar(vault.leer)
    vault.restaurar = alterar(vault.restaurar)


def original_disponible(vault):
    restaurar = vault.restaurar

    def comprobar_origen():
        if vault.base.exists():
            raise ValueError("Aparta vault.base después del respaldo y antes de restaurar.")
        return restaurar()

    vault.restaurar = comprobar_origen


def comprobar(paso):
    try:
        import pytest
    except ModuleNotFoundError:
        raise ValueError("Usa el Python de .venv e instala pytest con -m pip install -r requirements-dev.txt.")
    os.environ["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    os.environ["PYTEST_ADDOPTS"] = ""
    nombre = CASOS[paso]
    aprobados = set()

    class Informe:
        def pytest_runtest_logreport(self, report):
            if report.when == "call" and report.passed:
                aprobados.add(report.nodeid.split("::")[-1])

    archivo = "centro/test_persistencia.py"
    resultado = pytest.main(["-q", "--tb=short", "-p", "no:cacheprovider", archivo+"::"+nombre],
                            plugins=[Informe()])
    dobles = paso in ("6.1", "6.2")
    esperados = {nombre+"[json]", nombre+"[sqlite]"} if dobles else {nombre}
    if resultado or aprobados != esperados:
        raise ValueError(f"Revisa {nombre}. Ejecuta -m pytest -q {archivo}::{nombre} con el Python de .venv.")
    from centro import test_persistencia as pruebas
    prueba = getattr(pruebas, nombre)
    if dobles:
        for medio in ("json", "sqlite"):
            if paso == "6.1":
                detectar(prueba, consulta_incorrecta, f"Verifica que la 72 siga libre en {medio}.", medio)
                detectar(prueba, lambda v: consulta_incorrecta(v, "vinculo"),
                         f"Comprueba el taller de la 81 en {medio}.", medio)
                detectar(prueba, lambda v: consulta_incorrecta(v, "ausente"),
                         f"Prueba un ID ausente en {medio} con el 999.", medio)
            else:
                detectar(prueba, lambda v: consulta_incorrecta(v, "reabrir"),
                         f"Abre otra sesión de {medio} y exige que la 72 siga hecha.", medio)
    elif paso == "6.3":
        detectar(prueba, reversion_parcial, "Compara también los talleres después del conflicto.")
        detectar(prueba, sin_registro, "Busca el ID 81 en el registro de errores.")
    else:
        detectar(prueba, vinculo_perdido, "Verifica que la tarea 90 conserva T05 después de la migración.")
        detectar(prueba, alta_repetida, "Verifica las cero altas en el segundo intento.")
        detectar(prueba, copia_incompleta, "Compara el documento restaurado con el que reabriste.")
        with TemporaryDirectory() as carpeta:
            from centro.ensayo import Escenario
            vault = Escenario(Path(carpeta))
            original_disponible(vault)
            prueba(vault)
        if not isinstance(pruebas.DECISION, str) or not pruebas.DECISION.strip():
            raise ValueError("Completa DECISION en tus palabras. ¿Por qué repetir el lote no crea filas?")
        generar_esquema()


if __name__ == "__main__":
    try:
        comprobar(sys.argv[1])
    except (ValueError, AssertionError) as error:
        sys.exit(str(error) or "Revisa las condiciones de la prueba.")
