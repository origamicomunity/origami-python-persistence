"""Puente de solo lectura del curso. No importa ni ejecuta archivos del estudiante."""
import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import secrets
from urllib.parse import urlsplit
import webbrowser

BASE = Path(__file__).resolve().parents[1]
CONFIG = json.loads((BASE/"plataforma.json").read_text(encoding="utf8"))
CURSO = CONFIG["curso"]
MODULOS = {"1": "archivos", "2": "boveda", "3": "repositorio", "4": "sqlite_agenda", "5": "migracion", "6": "test_persistencia"}
ARCHIVOS = {"archivos": "centro/archivos.py", "informe": "informe.py", "agenda_json": "agenda_json.py", "turno": "turno.py",
            "agenda_sql": "agenda_sql.py", "migrar": "migrar.py"}
ARCHIVOS.update(inicio06="muestras/inicio.json", conflicto06="muestras/conflicto.json",
                corregido06="muestras/corregido.json", guia06="ENTREGA.md", requisitos06="requirements-dev.txt")
for modulo in ("test_persistencia", "ensayo", "migracion", "sqlite_agenda", "turno_sql", "repositorio", "almacenes", "boveda", "contrato", "__init__", "__main__", "menu", "operaciones", "validaciones", "pruebas",
               "pruebas_agenda", "agenda", "tareas", "terminal", "busqueda", "colecciones", "relaciones"):
    ARCHIVOS[modulo] = f"centro/{modulo}.py"
for unidad in MODULOS:
    for lab in [f"0{unidad}.{i}" for i in range(1,9)] + [f"extra0{unidad}"]:
        ARCHIVOS[lab] = f"labs/{lab}.py"
RETOS = [k for u in MODULOS for k in (f"{u}.1", f"{u}.2", f"{u}.3", u)]


def sesion(nueva=False):
    ruta = BASE/".curso/servidor.json"
    ruta.parent.mkdir(exist_ok=True)
    if ruta.is_symlink() or ruta.parent.is_symlink():
        raise ValueError("La ruta de sesión no puede ser un enlace.")
    if ruta.exists() and not nueva:
        valor = json.loads(ruta.read_text())["token"]
        if re.fullmatch("[a-f0-9]{32}",valor):
            return valor
    token = secrets.token_hex(16)
    tmp=ruta.with_name(secrets.token_hex(10))
    with os.fdopen(os.open(tmp, os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),"w") as f:
        json.dump({"token":token},f)
    tmp.replace(ruta)
    return token


def leer(nombre,limite):
    archivo=BASE/nombre
    if archivo.resolve()!=archivo or not archivo.is_file() or archivo.stat().st_size>limite:
        raise FileNotFoundError()
    return archivo.read_bytes()


def progreso():
    try:
        datos=json.loads(leer(".curso/resultados.json",500000))
    except FileNotFoundError:
        datos={}
    for clave, dato in datos.items():
        nombre=ARCHIVOS.get(clave[4:] if clave.startswith("lab-") else MODULOS.get(clave.split(".")[0]))
        try:
            dato["cambio"]=hashlib.sha256(leer(nombre,64000)).hexdigest()!=dato["huella"] or any(hashlib.sha256(leer(ARCHIVOS[m],64000)).hexdigest()!=h for m,h in dato.get("dependencias",{}).items())
        except (OSError,KeyError,TypeError):
            dato["cambio"]=True
    return datos


def manejador(token,origen):
    class Puente(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass

        def enviar(self,estado,datos):
            cuerpo=json.dumps(datos).encode()
            self.send_response(estado)
            if self.headers.get("Origin")==origen:
                self.send_header("Access-Control-Allow-Origin",origen)
                self.send_header("Vary","Origin")
                self.send_header("Access-Control-Allow-Headers","X-Origami-Token")
                self.send_header("Access-Control-Allow-Methods","GET")
            self.send_header("Cache-Control","no-store")
            self.send_header("Content-Type","application/json; charset=utf-8")
            self.send_header("Content-Length",str(len(cuerpo)))
            self.end_headers()
            self.wfile.write(cuerpo)

        def permitido(self):
            return (self.headers.get("Host")==f"127.0.0.1:{self.server.server_port}" and
                    self.headers.get("Origin") in (None,origen))

        def do_OPTIONS(self):
            ok=(self.permitido() and self.headers.get("Origin")==origen and
                self.headers.get("Access-Control-Request-Method")=="GET" and
                self.headers.get("Access-Control-Request-Headers","").lower() in ("","x-origami-token"))
            self.enviar(200 if ok else 403,{})

        def do_GET(self):
            if not self.permitido():
                return self.enviar(403,{"error":"Origen no permitido"})
            ruta=urlsplit(self.path).path
            if ruta=="/api/salud":
                return self.enviar(200,dict(origami="servidor-local",api=1,taller=CURSO,token_requerido=True))
            if not secrets.compare_digest(self.headers.get("X-Origami-Token","").encode(),token.encode()):
                return self.enviar(401,{"error":"Código incorrecto"})
            try:
                if ruta=="/api/servidor":
                    return self.enviar(200,dict(curso=CURSO,api=1))
                if ruta=="/api/curso/retos":
                    return self.enviar(200,dict(archivos=ARCHIVOS,retos=RETOS))
                if ruta=="/api/curso/progreso":
                    return self.enviar(200,progreso())
                if ruta.startswith("/api/curso/codigo/"):
                    nombre=ARCHIVOS.get(ruta.removeprefix("/api/curso/codigo/"))
                    if nombre:
                        return self.enviar(200,dict(archivo=nombre,codigo=leer(nombre,64000).decode("utf8")))
            except (ValueError,OSError,AttributeError):
                return self.enviar(422,{"error":"Revisa el archivo local."})
            self.enviar(404,{})
    return Puente


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--unidad",choices=tuple(n.zfill(2) for n in MODULOS))
    parser.add_argument("--puerto",type=int,default=CONFIG["puerto"])
    parser.add_argument("--origen",default=CONFIG["plataforma_url"])
    parser.add_argument("--nuevo-token",action="store_true")
    parser.add_argument("--abrir",action="store_true")
    args=parser.parse_args()
    origen=args.origen.rstrip("/")
    if not re.fullmatch(r"https?://(?:127\.0\.0\.1|localhost):\d{4,5}|https://[a-z0-9.-]+",origen) or not 1024<=args.puerto<=65535:
        parser.error("Revisa el origen o el puerto.")
    try:
        servidor=ThreadingHTTPServer(("127.0.0.1",args.puerto),BaseHTTPRequestHandler)
    except OSError:
        parser.error("Puerto ocupado. Revisa tu terminal abierta o elige otro con --puerto.")
    token=sesion(args.nuevo_token)
    servidor.RequestHandlerClass=manejador(token,origen)
    codigo=f"{args.puerto}-{token}"
    unidad = "&unidad="+args.unidad if args.unidad else ""
    url=origen+"/?curso=persistencia"+unidad+"#conectar="+codigo
    print("Python Persistence · Abre el enlace privado y deja esta terminal abierta.\n"+url+
          "\nCódigo para conexión manual · "+codigo+"\nCtrl+C para detener.",flush=True)
    if args.abrir:
        webbrowser.open(url)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()


if __name__=="__main__":
    main()
