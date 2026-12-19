"""Pruebas de la unidad 02. El comprobador principal trabaja en una copia temporal."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


def exigir(condicion, pista):
    if not condicion:
        raise ValueError(pista)


def rechazar(tipo, operacion, pista):
    try:
        operacion()
    except tipo:
        return
    raise ValueError(pista)


def comprobar(paso, ruta):
    from centro import boveda
    from centro.tareas import crear_tarea

    tareas = [crear_tarea(105, "Guía | 東京", "media", "T90"), crear_tarea(0, "Guía | 東京", "alta")]
    talleres = [{"id": "T90", "nombre": "Edición", "cupos": 8}]
    esperado = deepcopy({"tareas": tareas, "talleres": talleres})
    texto = boveda.serializar(tareas, talleres)
    exigir(isinstance(texto, str), "Devuelve texto desde serializar, sin imprimir ni escribir archivos.")
    exigir("Guía | 東京" in texto and '\n  "' in texto, "Usa ensure_ascii=False e indent=2.")
    exigir(json.loads(texto) == esperado and json.loads(texto)["tareas"][0]["completed"] is False,
           "Conserva ambas listas, los tipos y todos los campos del catálogo.")
    exigir(json.loads(boveda.serializar([], [])) == {"tareas": [], "talleres": []}, "Admite dos listas vacías.")
    rechazar(ValueError, lambda: boveda.serializar(tareas, []), "Valida los enlaces antes de generar el texto.")
    rechazar(ValueError, lambda: boveda.serializar([], [dict(talleres[0], precio_mxn=float("nan"))]),
             "Usa allow_nan=False para rechazar números que JSON no puede representar.")
    exigir(esperado == {"tareas": tareas, "talleres": talleres}, "No cambies los datos originales.")
    if paso == "2.1":
        return

    exigir(boveda.recuperar(ruta) is None and not ruta.parent.exists(),
           "Solo el archivo ausente devuelve None y leer no debe crear carpetas.")
    ruta.parent.mkdir(parents=True)
    for entrada, error, motivo in [
        (b"", ValueError, "archivo vacío"), (b"  \n\t", ValueError, "solo espacios"),
        (b'{"tareas":', json.JSONDecodeError, "JSON cortado"), (b"\xff", UnicodeDecodeError, "UTF-8 ilegible"),
        (b"null", ValueError, "raíz null"), (b"[]", ValueError, "raíz de tipo lista"),
        (b'{"tareas":[]}', ValueError, "catálogo ausente"),
        (b'{"tareas":[],"tareas":[],"talleres":[]}', ValueError, "clave repetida"),
        (json.dumps(dict(esperado, tareas=[dict(tareas[0], completed="false")])).encode(), ValueError, "estado como texto"),
        (json.dumps(dict(esperado, tareas=tareas+tareas)).encode(), ValueError, "ID repetido"),
        (json.dumps(dict(esperado, talleres=[])).encode(), ValueError, "taller inexistente"),
    ]:
        ruta.write_bytes(entrada)
        rechazar(error, lambda: boveda.recuperar(ruta), f"Revisa el caso de {motivo}. Deja visible el error.")
        exigir(ruta.read_bytes() == entrada, "Una lectura nunca debe reparar ni sustituir el contenido.")
        if paso in ("2.3", "2"):
            rechazar(error, lambda: boveda.guardar_agenda(ruta, tareas, talleres),
                     f"Comprueba el destino antes de guardar. Revisa el caso de {motivo}.")
            exigir(ruta.read_bytes() == entrada, "Conserva el archivo que el lector rechazó.")
        if paso == "2":
            rechazar(error, lambda: boveda.completar_guardada(ruta, 0), f"Propaga el error de {motivo}.")
            exigir(ruta.read_bytes() == entrada, "Una edición fallida debe respetar los bytes originales.")
    for doc in (esperado, {"tareas": [], "talleres": []}):
        ruta.write_text(json.dumps(doc), encoding="utf-8")
        exigir(boveda.recuperar(ruta) == doc, "Devuelve ambas listas aunque estén vacías.")
    if paso == "2.2":
        return

    ruta = ruta.parent / "otra carpeta" / "respaldo.json"
    if paso == "2":
        exigir(boveda.completar_guardada(ruta, 0) == "sin agenda" and not ruta.exists(),
               "La misión no crea datos en el primer arranque.")
    boveda.guardar_agenda(ruta, [], [])
    boveda.guardar_agenda(ruta, tareas, talleres)
    exigir(boveda.recuperar(ruta) == esperado, "Reemplaza un solo documento completo y usa la ruta recibida.")
    anterior = ruta.read_bytes()
    rechazar(ValueError, lambda: boveda.guardar_agenda(ruta, tareas, []), "No guardes una referencia huérfana.")
    with patch.object(boveda, "guardar", side_effect=OSError("ensayo de escritura interrumpida")):
        rechazar(OSError, lambda: boveda.guardar_agenda(ruta, [], []),
                 "Usa reemplazar para escribir primero una copia provisional.")
    exigir(ruta.read_bytes() == anterior, "Tras el fallo debe quedar el documento original.")
    if paso == "2.3":
        return

    exigir(boveda.completar_guardada(ruta, 0) == "completada", "El ID cero es válido.")
    esperado["tareas"][1]["completed"] = True
    real = boveda.recuperar(ruta)
    exigir(real == esperado and real["tareas"][1]["completed"] is True,
           "Cambia solo el estado del ID elegido. Conserva el orden, los campos del catálogo y los nulos.")
    with patch.object(boveda, "guardar_agenda", side_effect=ValueError("Si nada cambió, evita guardar.")):
        for identificador, estado in ((0, "ya hecha"), (999, "ausente")):
            exigir(boveda.completar_guardada(ruta, identificador) == estado,
                   f"Para el ID {identificador} devuelve {estado!r}.")


def probar_json(copia, paso, ejecutar):
    salida = ejecutar(copia.parent, str(copia / "comprobar_json.py"), paso)
    exigir(salida == "", "Reserva print para la terminal. Las funciones deben devolver sus resultados.")
    if paso == "2.2":
        exigir(ejecutar(copia, "agenda_json.py", "ensayo") ==
               "Ausente → primer arranque\nVacío → archivo vacío\nCortado → JSON mal formado\nSin tareas → agenda válida",
               "Distingue el archivo vacío con ValueError antes de usar json.loads. Revisa la salida del ensayo.")
    if paso != "2":
        return
    ejecutar(copia, "-m", "centro.pruebas_agenda")
    ejecutar(copia, "agenda_json.py", "iniciar")
    ejecutar(copia.parent, str(copia / "agenda_json.py"), "completar", "63")
    salida = ejecutar(copia.parent, str(copia / "agenda_json.py"), "ver")
    exigir(salida == "3 tareas · 4 talleres\n#47 | Leer guía | T03 · Datos | Pendiente\n"
                     "#63 | Leer notas | T02 · Agentes | Hecha\n#49 | Leer notas | T01 · Python | Hecha",
           "Otra ejecución debe recuperar la 49 y la 63 hechas y la 47 pendiente.")


if __name__ == "__main__":
    import sys
    with TemporaryDirectory() as carpeta:
        comprobar(sys.argv[1], Path(carpeta) / "práctica" / "agenda.json")
