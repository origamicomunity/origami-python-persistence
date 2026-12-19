"""Comprobaciones en una copia temporal. Nunca inicializa el informe del estudiante."""
import ast
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parent
REGISTRO = BASE / ".curso/resultados.json"
LABS = json.loads((BASE / "laboratorios.json").read_text(encoding="utf-8"))
PROYECTOS = {"1": "archivos", "2": "boveda", "3": "repositorio", "4": "sqlite_agenda", "5": "migracion", "6": "test_persistencia"}
PASOS = {u: (u+".1", u+".2", u+".3", u) for u in PROYECTOS}
MODULOS = ("__init__", "__main__", "tareas", "agenda", "busqueda", "relaciones", "terminal",
           "colecciones", "menu", "operaciones", "validaciones", "pruebas", "pruebas_agenda", "archivos")


def exigir(condicion, pista):
    if not condicion:
        raise ValueError(pista)


def ejecutar(directorio, *args):
    salida = subprocess.run([sys.executable, "-B", "-X", "utf8", *args], cwd=directorio,
                            capture_output=True, encoding="utf-8", timeout=8)
    if salida.returncode:
        detalle = (salida.stderr.strip() or salida.stdout.strip() or "La ejecución falló.").splitlines()
        raise ValueError(detalle[-1][:320])
    return salida.stdout.removesuffix("\n")


def comprobar_paso(paso):
    # Esta función se ejecuta en un proceso nuevo situado fuera de la carpeta del proyecto.
    from centro import archivos
    destino = BASE / "datos" / "agenda.txt"
    ruta = archivos.ruta_informe()
    exigir(isinstance(ruta, Path) and ruta == destino,
           "Devuelve un Path absoluto. Sube desde centro/archivos.py hasta la raíz antes de añadir datos/agenda.txt.")
    exigir(not destino.parent.exists(), "Calcular una ruta no debe crear carpetas ni archivos.")
    if paso == "1.1":
        return

    ruta = BASE / "banco de pruebas" / "T03" / "turno.txt"
    for texto in ("  Lectura · Bogotá\n#49\n", "Mañana 東京", "", "  #63  \n"):
        archivos.guardar(ruta, texto)
        exigir(ruta.is_file(), "Crea los padres y escribe en la ruta recibida.")
        exigir(ruta.read_text(encoding="utf-8") == texto,
               "Reemplaza el informe completo en UTF-8, sin añadir saltos ni recortar espacios.")
    exigir(not destino.exists(), "Usa el argumento ruta en lugar del destino de la demostración.")
    if paso == "1.2":
        return

    ausente = BASE / "sin carpeta" / "ausente.txt"
    exigir(archivos.leer(ausente) is None and not ausente.parent.exists(),
           "Si falta la ruta, devuelve None sin modificar el disco.")
    for texto in ("", "  Edición 03\n", "☕\nDiseño"):
        ruta.write_text(texto, encoding="utf-8")
        exigir(archivos.leer(ruta) == texto and ruta.read_text(encoding="utf-8") == texto,
               "Devuelve el texto exacto, incluso vacío. No uses strip ni abras en modo w.")
    ruta.write_bytes(b"\xff")
    try:
        archivos.leer(ruta)
    except UnicodeDecodeError:
        pass
    else:
        raise ValueError("Los bytes inválidos no significan ausencia. Captura solo FileNotFoundError.")
    exigir(ruta.read_bytes() == b"\xff", "No modifiques un archivo ilegible.")
    if paso == "1.3":
        return

    from centro.tareas import crear_tarea
    from centro.agenda import completar_por_id
    tareas = [crear_tarea(105, "Diseño | otoño", "baja", "T02"), crear_tarea(0, "Diseño | otoño", "alta")]
    tareas, _ = completar_por_id(tareas, 0)
    for lote, esperado in [
        (tareas, "#105 | Diseño | otoño | baja | Pendiente | T02\n#0 | Diseño | otoño | alta | Hecha | Sin taller"),
        (tareas[1:], "#0 | Diseño | otoño | alta | Hecha | Sin taller"), ([], "")
    ]:
        antes = deepcopy(lote)
        archivos.exportar(lote, ruta)
        exigir(lote == antes, "Exportar no debe alterar ni reordenar la agenda.")
        exigir(ruta.read_text(encoding="utf-8") == esperado,
               "Genera una ficha por tarea en el orden recibido. Separa con un salto, sin salto final.")
    ruta.write_text("informe anterior", encoding="utf-8")
    try:
        archivos.exportar([tareas[0], {}], ruta)
    except KeyError:
        pass
    else:
        raise ValueError("Deja que ficha señale el campo ausente antes de escribir.")
    exigir(ruta.read_text(encoding="utf-8") == "informe anterior", "Prepara todas las fichas antes de abrir en w.")


def probar_proyecto(copia, paso):
    exigir(ejecutar(copia.parent, "-X", "warn_default_encoding", "-W", "error::EncodingWarning", "-c",
                    "import sys; sys.path.insert(0, sys.argv[1]); from comprobar import comprobar_paso; comprobar_paso(sys.argv[2])",
                    str(copia), paso) == "",
           "Dentro de las funciones devuelve resultados y deja la salida para informe.py.")
    if paso == "1.1":
        return
    arbol = ast.parse((copia/"centro/archivos.py").read_text(encoding="utf-8"))
    funciones = {n.name:n for n in arbol.body if isinstance(n, ast.FunctionDef)}
    for nombre in (["guardar"] if paso == "1.2" else ["guardar", "leer"]):
        exigir(any(isinstance(n, ast.With) for n in ast.walk(funciones[nombre])),
               f"Abre el archivo con with dentro de {nombre} para garantizar el cierre.")
    if paso != "1":
        return
    ejecutar(copia, "-m", "centro.pruebas")
    ejecutar(copia, "-m", "centro.pruebas_agenda")
    for accion, esperado in [
        ("guardar", "#47 | Leer guía | media | Pendiente | T03\n#63 | Leer notas | alta | Pendiente | T02\n#49 | Leer notas | alta | Hecha | T01"),
        ("turno", "#81 | Revisar diseño | media | Pendiente | T03\n#72 | Revisar diseño | alta | Hecha | Sin taller")
    ]:
        ejecutar(copia, "informe.py", accion)
        lectura = ejecutar(copia.parent, str(copia/"informe.py"), "leer")
        exigir(lectura == esperado, "La segunda ejecución debe recuperar el último informe desde otra carpeta.")


def preparar(copia, archivos):
    huellas = {}
    for nombre, relativo in archivos.items():
        origen = BASE / relativo
        exigir(origen.is_file() and origen.resolve() == origen, f"Revisa el archivo {relativo}.")
        destino = copia / relativo
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origen, destino)
        huellas[nombre] = hashlib.sha256(destino.read_bytes()).hexdigest()
    return huellas


def main(args):
    lab = args[1] if len(args)==2 and args[0]=="lab" and args[1] in LABS else None
    unidad = args[0].split(".")[0] if args and args[0].split(".")[0] in PASOS else "1"
    secuencia = PASOS[unidad]
    if not lab and (len(args)!=1 or args[0] not in (*secuencia, "entorno")):
        print("Usa python comprobar.py entorno, 1.1, 1.2, 1.3, 1, 2.1, 2.2, 2.3, 2, 3.1, 3.2, 3.3, 3, 4.1, 4.2, 4.3, 4, 5.1, 5.2, 5.3, 5, 6.1, 6.2, 6.3, 6 o lab 01.1 … 06.8 / extra01 … extra06.")
        return 2
    registro = json.loads(REGISTRO.read_text(encoding="utf-8")) if REGISTRO.exists() else {}
    with TemporaryDirectory() as temp:
        copia = Path(temp)/"Mi bóveda"
        archivos = {lab:f"labs/{lab}.py"} if lab else {m:f"centro/{m}.py" for m in MODULOS}
        if not lab:
            archivos["informe"] = "informe.py"
            if unidad in ("2", "3", "4", "5", "6"):
                archivos.update(boveda="centro/boveda.py", contrato="centro/contrato.py", agenda_json="agenda_json.py")
            if unidad in ("3", "4", "5", "6"):
                archivos.update(repositorio="centro/repositorio.py", almacenes="centro/almacenes.py", turno="turno.py")
            if unidad in ("4", "5", "6"):
                archivos.update(sqlite_agenda="centro/sqlite_agenda.py", turno_sql="centro/turno_sql.py",
                                agenda_sql="agenda_sql.py")
            if unidad in ("5", "6"):
                archivos.update(migracion="centro/migracion.py", migrar="migrar.py")
            if unidad == "6":
                archivos.update(test_persistencia="centro/test_persistencia.py", ensayo="centro/ensayo.py",
                                inicio06="muestras/inicio.json", conflicto06="muestras/conflicto.json",
                                corregido06="muestras/corregido.json", guia06="ENTREGA.md",
                                requisitos06="requirements-dev.txt")
        huellas = preparar(copia, archivos)
        if args == ["entorno"]:
            exigir(sys.version_info >= (3,11), "Necesitas Python 3.11 o posterior.")
            ejecutar(copia, "-m", "centro.pruebas")
            ejecutar(copia, "-m", "centro.pruebas_agenda")
            print("✓ Terminal y agenda listas. Puedes continuar con el reto 1.1.")
            return 0
        for nombre in ("comprobar.py", "laboratorios.json"):
            shutil.copyfile(BASE/nombre, copia/nombre)
        if unidad == "2":
            from comprobar_json import probar_json
            shutil.copyfile(BASE/"comprobar_json.py", copia/"comprobar_json.py")
        if unidad == "3":
            from comprobar_repositorio import probar_repositorio
            shutil.copyfile(BASE/"comprobar_repositorio.py", copia/"comprobar_repositorio.py")
        if unidad == "4":
            from comprobar_sqlite import probar_sqlite
            shutil.copyfile(BASE/"comprobar_sqlite.py", copia/"comprobar_sqlite.py")
        if unidad == "5":
            from comprobar_migracion import probar_migracion
            shutil.copyfile(BASE/"comprobar_migracion.py", copia/"comprobar_migracion.py")
        if unidad == "6":
            from comprobar_pruebas import probar_pruebas, empaquetar
            shutil.copyfile(BASE/"comprobar_pruebas.py", copia/"comprobar_pruebas.py")
        huella = huellas.pop(lab or PROYECTOS[unidad])
        pasos = ["lab-"+lab] if lab else secuencia[:secuencia.index(args[0])+1]
        for paso in pasos:
            fallo = ""
            try:
                if lab:
                    esperado = LABS[lab]
                    salida = ejecutar(copia.parent, str(copia/archivos[lab]))
                    exigir(salida == esperado, f"Esperaba {esperado!r}. Recibí {salida[:220]!r}.")
                elif unidad == "6":
                    probar_pruebas(copia, paso, ejecutar)
                    if paso == "6":
                        nombre_zip = empaquetar(copia.resolve(), BASE)
                elif unidad == "5":
                    probar_migracion(copia, paso, ejecutar)
                elif unidad == "4":
                    probar_sqlite(copia, paso, ejecutar)
                elif unidad == "3":
                    probar_repositorio(copia, paso, ejecutar)
                elif unidad == "2":
                    probar_json(copia, paso, ejecutar)
                else:
                    probar_proyecto(copia, paso)
            except subprocess.TimeoutExpired:
                fallo = "La prueba tardó demasiado. Revisa los bucles y las llamadas a input()."
            except (ValueError, OSError, SyntaxError, KeyError) as e:
                fallo = str(e).removeprefix("ValueError: ").removeprefix("NotImplementedError: ")
            if fallo.startswith("EncodingWarning:"):
                fallo = 'Declara encoding="utf-8" al abrir el archivo. La codificación por defecto puede variar entre equipos.'
            registro[paso] = dict(ok=not fallo, huella=huella, dependencias=huellas,
                                  pendientes=[fallo] if fallo else [],
                                  intentos=registro.get(paso,{}).get("intentos",0)+1)
            if fallo:
                if paso != pasos[-1]:
                    registro[pasos[-1]] = dict(ok=False, huella=huella, dependencias=huellas,
                        pendientes=[f"Primero revisa el reto {paso}. {fallo}"],
                        intentos=registro.get(pasos[-1],{}).get("intentos",0)+1)
                break
    REGISTRO.parent.mkdir(exist_ok=True)
    temporal = REGISTRO.with_suffix(".tmp")
    temporal.write_text(json.dumps(registro, ensure_ascii=False),encoding="utf-8")
    temporal.replace(REGISTRO)
    print(f"{paso} · {fallo}" if fallo else f"✓ {paso} · Superado")
    if paso == "6" and not fallo:
        print(f"Entrega creada en {nombre_zip}. Revisa tu explicación en DECISION antes de compartirla.")
    return int(bool(fallo))


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        sys.exit(str(error))
