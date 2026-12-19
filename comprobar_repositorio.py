"""Unidad 03. Comprueba el comportamiento con datos temporales y un almacén de prueba."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


class Registro:
    """Registra los accesos para detectar lecturas anticipadas o escrituras innecesarias."""

    def __init__(self, documento):
        self.documento = deepcopy(documento)
        self.lecturas = self.escrituras = 0

    def leer(self):
        self.lecturas += 1
        return deepcopy(self.documento)

    def guardar(self, documento):
        self.escrituras += 1
        self.documento = deepcopy(documento)


class Bitacora:
    """Un cliente de la misión solo necesita consultar y completar."""

    def __init__(self):
        self.llamadas = []

    def completar(self, n):
        self.llamadas.append(("completar", n))
        return "ausente" if n == 92 else "ya hecha"

    def consultar(self, n):
        self.llamadas.append(("consultar", n))
        return None if n == 92 else {"completed": True}


def comprobar(paso):
    from centro.repositorio import RepositorioTareas, procesar_turno
    from centro.almacenes import AlmacenJSON, AlmacenMemoria
    from centro.tareas import crear_tarea

    base = {"tareas": [crear_tarea(105, "Guía", "media", "T07"), crear_tarea(0, "Guía", "alta")],
            "talleres": [{"id": "T07", "nombre": "Edición", "cupos": 5}, {"id": "T99", "nombre": "Arte"}]}
    uno, dos = Registro(base), Registro(None)
    repo, otro = RepositorioTareas(uno), RepositorioTareas(dos)
    exigir(getattr(repo, "almacen", None) is uno and getattr(otro, "almacen", None) is dos,
           "Conserva cada almacén en self.almacen, sin compartirlo entre instancias.")
    exigir(not (uno.lecturas or uno.escrituras or dos.lecturas or dos.escrituras),
           "El constructor recibe el almacén. Lee recién al invocar una operación.")
    if paso == "3.1":
        return

    tarea = repo.consultar(0)
    exigir(tarea == base["tareas"][1], "Busca el ID entero 0, incluso si otro registro tiene el mismo título.")
    tarea["title"] = "Cambio local"
    exigir(repo.consultar(0) == base["tareas"][1], "Devuelve una copia sin alterar la tarea guardada.")
    exigir(otro.consultar(0) is None and repo.consultar(92) is None, "Sin documento o sin ID devuelve None.")
    uno.documento["tareas"][0]["title"] = "Actualizada"
    exigir(repo.consultar(105)["title"] == "Actualizada", "Consulta el almacén en cada llamada. La agenda pudo cambiar.")
    exigir(not uno.escrituras and not dos.escrituras, "Una consulta nunca debe guardar.")
    if paso == "3.2":
        return

    esperado = deepcopy(uno.documento)
    esperado["tareas"][1]["completed"] = True
    exigir(repo.completar(0) == "completada" and uno.escrituras == 1, "Una tarea pendiente se guarda una sola vez.")
    exigir(uno.documento == esperado and uno.documento["tareas"][1]["completed"] is True,
           "Respeta el orden, el título actualizado, los tipos y el catálogo completo.")
    exigir(repo.completar(0) == "ya hecha" and repo.completar(92) == "ausente",
           "Devuelve el estado de completar_por_id también cuando no hay cambios.")
    exigir(otro.completar(0) == "sin agenda" and not dos.escrituras, "Si leer devuelve None, informa sin agenda.")
    dos.documento = {"tareas": [], "talleres": []}
    exigir(otro.completar(0) == "ausente" and not dos.escrituras, "Una agenda vacía sí existe.")
    exigir(uno.escrituras == 1, "Evita escribir si el ID está ausente o ya estaba hecho.")

    with TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "prueba.json"
        archivo = RepositorioTareas(AlmacenJSON(ruta))
        exigir(archivo.completar(0) == "sin agenda" and not ruta.exists(), "No inicialices un archivo ausente.")
        for original in [b"", b'{"tareas":', b"null", b"\xff"]:
            ruta.write_bytes(original)
            for operacion in (archivo.consultar, archivo.completar):
                try:
                    operacion(0)
                except ValueError:
                    pass
                else:
                    raise ValueError("Deja que los errores del lector lleguen al llamador.")
                exigir(ruta.read_bytes() == original, "Conserva el archivo dañado para su revisión.")
        if paso == "3.3":
            return
        medio = AlmacenJSON(ruta.with_name("turno.json"))
        medio.guardar(base)
        memoria = AlmacenMemoria(base)
        for almacen in (memoria, medio):
            ids = [0, 0, 92, 105]
            lineas = procesar_turno(RepositorioTareas(almacen), ids)
            exigir(lineas == ["#0 · completada · Hecha", "#0 · ya hecha · Hecha", "#92 · ausente · —",
                              "#105 · completada · Hecha"], "Procesa en orden y conserva cada repetición y el ID ausente.")
            exigir(ids == [0, 0, 92, 105], "No modifiques la lista de entrada.")
        exigir(memoria.leer() == medio.leer() and not base["tareas"][0]["completed"],
               "Comprueba que el mismo turno funcione en ambos medios sin alterar la muestra.")
    cliente = Bitacora()
    exigir(procesar_turno(cliente, []) == [], "Una lista sin ID debe devolver una lista vacía.")
    exigir(procesar_turno(cliente, [105, 92]) == ["#105 · ya hecha · Hecha", "#92 · ausente · —"],
           "La función recibe un repositorio. Usa solo completar y consultar.")
    exigir(cliente.llamadas == [("completar", 105), ("consultar", 105), ("completar", 92), ("consultar", 92)],
           "Por cada ID, completa una vez y luego consulta el resultado guardado.")
    exigir(procesar_turno(RepositorioTareas(Registro(None)), [0]) == ["#0 · sin agenda · —"],
           "Sin documento conserva el estado sin agenda y usa la raya larga.")


def probar_repositorio(copia, paso, ejecutar):
    salida = ejecutar(copia.parent, str(copia / "comprobar_repositorio.py"), paso)
    exigir(salida == "", "Devuelve los resultados. La interfaz de turno.py se ocupa de imprimir.")
    if paso != "3":
        return
    ejecutar(copia, "-m", "centro.pruebas_agenda")
    ejecutar(copia, "agenda_json.py", "iniciar")
    ejecutar(copia, "agenda_json.py", "completar", "63")
    ruta = copia / "datos" / "agenda.json"
    inicial = ruta.read_bytes()
    ids = ("47", "47", "63", "999")
    ensayo = ejecutar(copia, "turno.py", "simular", *ids)
    exigir(ruta.read_bytes() == inicial, "El ensayo en memoria no debe escribir en agenda.json.")
    real = ejecutar(copia.parent, str(copia / "turno.py"), "aplicar", *ids)
    exigir(real == ensayo and real.splitlines() == ["#47 · completada · Hecha", "#47 · ya hecha · Hecha",
                                                  "#63 · ya hecha · Hecha", "#999 · ausente · —"],
           "La misma secuencia debe producir las mismas líneas en memoria y en JSON.")
    exigir(ejecutar(copia, "turno.py", "consultar", "47") == "#47 | Leer guía | media | Hecha | T03",
           "Cierra el proceso y comprueba que JSON conserva la tarea 47 hecha.")


if __name__ == "__main__":
    import sys
    comprobar(sys.argv[1])
