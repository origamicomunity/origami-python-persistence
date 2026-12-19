# Knowledge Vault · Entrega de Python Persistence

Abre una terminal en la carpeta de este README. Necesitas Python 3.11 o posterior.
Crea un entorno nuevo e instala pytest. En macOS y Linux ejecuta

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements-dev.txt
    .venv/bin/python -m pytest -q centro/test_persistencia.py
    .venv/bin/python -m centro.ensayo

En Windows ejecuta

    py -3 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
    .\.venv\Scripts\python.exe -m pytest -q centro/test_persistencia.py
    .\.venv\Scripts\python.exe -m centro.ensayo

Hay seis casos. La consulta y la reapertura se ejecutan en JSON y SQLite.
La reversión y la entrega se ejecutan en SQLite. El ensayo independiente debe mostrar

    Conflicto #81 · 5 tareas intactas
    Migración · 3 tareas y 1 taller nuevos
    Reintento · 0 altas
    Restauración · 8 tareas y 5 talleres

## Cómo revisar la entrega

- Compara muestras/inicio.json, conflicto.json y corregido.json. La tarea 81 conserva su identidad.
  Las altas son 90, 91 y 92. El taller T05 es nuevo y T03 se reutiliza.
- Lee DECISION en centro/test_persistencia.py. ¿Cómo distingue la solución una repetición de un
  conflicto? ¿Qué comprueba además de las cantidades?
- En centro/ensayo.py, Escenario prepara una carpeta vacía. Cada llamada a leer abre otra conexión.
  Tras el respaldo, el ensayo aparta la base temporal y restaura en otra ruta.
- esquema.sql contiene las definiciones de las tablas y la referencia opcional de tareas.taller_id
  a talleres.id. Activa las claves foráneas en cada conexión con centro.sqlite_agenda.abrir.

## Acceso para el siguiente proyecto

Para recuperar las dos colecciones desde un documento validado, usa este código en la raíz.

```python
from pathlib import Path
from centro.boveda import recuperar
from centro.repositorio import RepositorioTareas
from centro.almacenes import AlmacenJSON

ruta = Path("muestras/inicio.json")
documento = recuperar(ruta)
print(documento["talleres"])
print(RepositorioTareas(AlmacenJSON(ruta)).consultar(81))
```

Para SQLite usa centro.ensayo.leer_base con la ruta absoluta de una base ya creada.
Al importar datos externos valida los registros con centro.contrato.validar y usa
centro.migracion.migrar sobre una copia. Conserva los ID y los vínculos al transformar las filas.
Los ensayos se pueden repetir sin editar las muestras.
