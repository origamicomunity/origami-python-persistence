# Python Persistence · Knowledge Vault

Curso 04 de Origami, nivel intermedio. La unidad 01 añade un informe de texto a Smart Task Manager.
Un segundo proceso debe poder leer el último informe desde otra carpeta. El menú sigue empezando con una agenda vacía.
En la unidad 02 trabajaremos con registros editables en JSON.

## Preparar el proyecto

Usa Python 3.11 o posterior. Las unidades 01 a 05 usan la biblioteca estándar. En la 06 instalarás pytest en un entorno virtual. En Windows puedes sustituir python3 por py -3.
Abre una terminal en la carpeta donde están este README y comprobar.py.

- Si completas Data Structures, extrae tu smart-task-manager.zip aparte. Copia los archivos .py de entrega/centro
  sobre los equivalentes de esta nueva carpeta centro. Conserva archivos.py. Trabaja sobre una copia.
- Si entras por experiencia previa, usa la base incluida. Abre AGENDA.md y comprueba cómo distinguir las dos tareas
  llamadas Leer notas. El ejemplo conserva la 63 pendiente al completar la 49.

    python3 comprobar.py entorno

Si falla la agenda, revisa primero centro/pruebas_agenda.py y las operaciones por ID. Puedes verificar las partes
por separado con python3 -m centro.pruebas y python3 -m centro.pruebas_agenda. Para abrir el menú usa python3 -m centro.

## Conectar la práctica

En la primera terminal, usa el comando que muestra la guía. Para el frontend local del puerto 5306 puedes ejecutar

    python3 visualizer/server.py --origen http://127.0.0.1:5306

Abre el enlace privado o pega el código en la práctica de Python Persistence. No compartas el enlace ni subas .curso.
Si el puerto está ocupado agrega --puerto 8796. Deja abierta esa terminal. Ctrl+C detiene el servidor.
El servidor solo muestra el código y los resultados permitidos. Puedes hacer toda la práctica sin conexión.

## Unidad 01 · Archivos y rutas

En una segunda terminal, edita centro/archivos.py. Reemplaza el raise de cada bloque y guarda el archivo.
Los comandos nota, guardar y turno reemplazan el informe de demostración datos/agenda.txt. No guardes allí información personal.

1. En ruta_informe devuelve la ruta absoluta desde el módulo hasta datos/agenda.txt sin tocar el disco.
   Comprueba con python3 informe.py ruta. Dentro de labs, python3 ../informe.py ruta debe mostrar lo mismo.
2. En guardar crea las carpetas necesarias y escribe el texto exacto con with, modo w y encoding UTF-8.
   Prueba dos veces python3 informe.py nota y revisa que la nota aparezca una sola vez.
3. En leer usa with y modo r en UTF-8. Si la ruta no existe devuelve None. Respeta el texto vacío, los espacios,
   los saltos de línea y deja visibles los errores de lectura distintos de FileNotFoundError.
4. En exportar genera primero todas las fichas con la función de centro.tareas. Conserva el orden y los estados.
   Une las líneas sin salto final y delega la escritura en guardar. Con una lista vacía escribe texto vacío.

Desde la raíz ejecuta la prueba correspondiente después de cada cambio.

    python3 comprobar.py 1.1
    python3 comprobar.py 1.2
    python3 comprobar.py 1.3
    python3 comprobar.py 1

La misión comprueba los pasos acumulados, los dos turnos y el funcionamiento de la agenda previa.
La verificación se ejecuta en una copia temporal. Cambiar el código después de comprobar lo marca para revisión.

## Ensayo final

    python3 informe.py guardar
    python3 informe.py leer
    python3 informe.py turno
    cd labs
    python3 ../informe.py leer
    cd ..

En el primer informe aparecen 47, 63 y 49. Solo la 49 está hecha. En el segundo esperas lo siguiente.

    #81 | Revisar diseño | media | Pendiente | T03
    #72 | Revisar diseño | alta | Hecha | Sin taller

Como prueba personal, completa prueba_personal.py y ejecútala. Justifica por qué un archivo ausente y uno de cero bytes
tienen significados distintos. Conserva la prueba y tu explicación. Esta parte se revisa por separado.

## Refuerzo opcional

Cada archivo de labs trae su consigna. Por ejemplo, ejecuta python3 labs/01.1.py y python3 comprobar.py lab 01.1.
Los identificadores van de 01.1 a 01.8. El desafío independiente usa extra01. Usa carpetas temporales para ensayar.

## Unidad 02 · Guardar y recuperar JSON

Continúa en esta carpeta si ya resolviste la unidad 01. Si tienes la versión anterior, conserva
tu entrega y abre la descarga de la unidad 02 en otra carpeta. Esa descarga incluye una solución
de referencia de la 01. Puedes reemplazar sus módulos anteriores por los tuyos. Conserva los nuevos
`centro/boveda.py` y `centro/contrato.py`, el servidor y los comprobadores de la descarga.
El repositorio del curso mantiene los ejercicios de ambas unidades sin resolver.

Verifica el trabajo anterior y reinicia la conexión en la primera terminal, con la dirección de tu guía.

    python3 comprobar.py 1
    python3 visualizer/server.py --unidad 02 --origen http://127.0.0.1:5306

En otra terminal, completa los cuatro bloques TODO de `centro/boveda.py`. No se necesitan paquetes externos.
El nuevo comando usa `datos/agenda.json` y conserva por separado `datos/agenda.txt`.
El menú anterior mantiene su comportamiento. Para trabajar entre sesiones usa `agenda_json.py`.

1. **Documento.** `serializar(tareas, talleres)` reúne las dos listas en un diccionario con esas claves.
   Usa `validar` y devuelve una cadena de json.dumps con indent=2, ensure_ascii=False y allow_nan=False.
2. **Lectura.** `recuperar(ruta)` usa leer de la 01. Devuelve None solo si falta el archivo. Lanza ValueError
   si solo hay blancos. Decodifica con json.loads y object_pairs_hook=objeto_unico. Devuelve el documento
   validado. Deja visibles los errores de UTF-8, sintaxis y estructura.
3. **Guardado.** `guardar_agenda(ruta, tareas, talleres)` comprueba primero el destino con recuperar.
   Serializa los datos nuevos y llama a reemplazar. Si alguna fase falla, el original debe quedar intacto.
4. **Misión.** `completar_guardada(ruta, identificador)` devuelve «sin agenda» si falta el archivo.
   Usa completar_por_id y devuelve su estado. Guarda solo en caso de «completada», usando la lista actualizada
   y el catálogo recuperado. No reescribas ante «ausente» o «ya hecha».

Después de cada bloque, ensaya y comprueba en orden.

    python3 agenda_json.py vista
    python3 comprobar.py 2.1
    python3 agenda_json.py ensayo
    python3 comprobar.py 2.2
    python3 agenda_json.py iniciar
    python3 agenda_json.py ver
    python3 comprobar.py 2.3
    python3 agenda_json.py completar 63
    cd labs
    python3 ../agenda_json.py ver
    cd ..
    python3 agenda_json.py completar 63
    python3 comprobar.py 2

El primer inicio usa la colección de ejemplo del informe de tres tareas de la 01 y los cuatro talleres
originales. La tarea 49 ya está hecha. Al volver a abrir debes ver también la 63 hecha y la 47 pendiente.
Repetir iniciar respeta la agenda existente. Si encuentras un archivo inválido conserva el original
y revisa una copia. Para repetir desde cero usa otra carpeta. Ensayo y el comprobador usan datos temporales.

Completa `prueba_json.py` y ejecútala para la revisión personal. Los laboratorios opcionales
se comprueban con `python3 comprobar.py lab 02.1` hasta `02.8` y `extra02`.

## Unidad 03 · Diseñar el almacenamiento

En Knowledge Vault vas a ejecutar el mismo turno en memoria y en JSON. Las funciones de agenda
siguen calculando los cambios. El nuevo repositorio recibe un almacén que sabe leer y guardar.

### Preparación

Si vienes del ZIP de la unidad 02, abre la descarga de la 03 en otra carpeta. Incluye una solución
de referencia para las dos unidades anteriores. Para mantener tu entrega puedes copiar tus módulos
anteriores de centro, tus laboratorios y tus pruebas personales. Conserva los nuevos archivos
`centro/repositorio.py`, `centro/almacenes.py`, `turno.py` y los comprobadores y el servidor actualizados.
El repositorio Git mantiene las plantillas de las tres unidades para avanzar en la misma carpeta.

Detén el servidor anterior y abre la primera terminal en la raíz del proyecto.

    python3 comprobar.py 1
    python3 comprobar.py 2

Para reconstruir el final de la unidad 02 en una carpeta nueva usa estos comandos.

    python3 agenda_json.py iniciar
    python3 agenda_json.py completar 63
    python3 agenda_json.py ver

Si ya cuentas con una agenda, trabaja sobre una copia y usa solo el comando ver para inspeccionarla.
Con la muestra quedan tres tareas y cuatro talleres. La 47 está pendiente y la 63 y la 49 ya están hechas.

    python3 visualizer/server.py --unidad 03 --origen http://127.0.0.1:5306

Usa el origen de tu guía. Abre el enlace privado que imprime el servidor y deja esa terminal abierta.

### Tres retos y una misión

En una segunda terminal completa los cuerpos de `centro/repositorio.py`. Conserva la sangría y los marcadores.
En `centro/almacenes.py` se entregan las dos implementaciones. Ambas ofrecen `leer()` y `guardar(documento)`.
La lectura devuelve un documento independiente con tareas y talleres o None si falta. Los datos
inválidos producen un error. El repositorio nunca debe ocultarlo.

1. En `__init__` asigna el almacén recibido a `self.almacen` sin leer ni escribir.
2. En `consultar` lee en cada llamada. Devuelve None si falta el documento. Usa `buscar_por_id` para
   devolver una copia de la tarea o None si no existe. Evita guardar.
3. En `completar` devuelve «sin agenda» si falta el documento. Usa `completar_por_id` con la lista
   leída y devuelve su estado. Solo si es «completada», guarda un documento con la lista actualizada
   y los talleres originales. No escribas si el estado es «ya hecha» o «ausente».
4. En `procesar_turno` recorre los ID en orden, incluidos los repetidos. Para cada uno llama a
   `repo.completar(n)` y después a `repo.consultar(n)`. Devuelve una lista de líneas con el formato del
   ejemplo. Usa Hecha, Pendiente o la raya larga — si no hay registro. Con una entrada vacía devuelve [].
   Esta función desconoce el medio. Cada cambio se confirma por separado.

Prueba cada bloque antes de pasar al siguiente.

    python3 turno.py conectar
    python3 comprobar.py 3.1
    python3 turno.py consultar 47
    python3 comprobar.py 3.2
    python3 turno.py ensayo 47
    python3 comprobar.py 3.3

Primero simula sobre una copia en memoria. Comprueba desde otra ejecución que la 47 siga pendiente.

    python3 turno.py simular 47 47 63 999
    python3 turno.py consultar 47

El comando aplicar sí modifica `datos/agenda.json`. Ejecútalo en tu copia de trabajo.

    python3 turno.py aplicar 47 47 63 999
    cd labs
    python3 ../turno.py consultar 47
    cd ..
    python3 comprobar.py 3

Con la agenda de muestra ambos turnos producen estas cuatro líneas la primera vez.

    #47 · completada · Hecha
    #47 · ya hecha · Hecha
    #63 · ya hecha · Hecha
    #999 · ausente · —

Al reabrir, la tarea 47 sigue hecha. Repetir el turno ya no provoca escrituras.
El comprobador usa datos de prueba en carpetas temporales, incluyendo el ID cero y un JSON truncado.
Completa `prueba_repositorio.py` y explica cuándo basta una función y qué dato comparten tus métodos.
Para los ejercicios opcionales usa `python3 comprobar.py lab 03.1` hasta `03.8` o `extra03`.

## Unidad 04 · SQLite y relaciones

Trabaja con Python 3.11 o posterior y su módulo sqlite3. Conserva tu agenda y el repositorio de la 03.
Si usas el ZIP persistencia-04, las tres unidades anteriores ya incluyen soluciones de referencia. También
puedes traer tus módulos de centro sobre los equivalentes de esa carpeta. Conserva sqlite_agenda.py,
turno_sql.py, la terminal agenda_sql.py, visualizer y los comprobadores actuales. Usa una copia.

En la primera terminal detén el servidor anterior. Desde la raíz del proyecto ejecuta

    python3 comprobar.py 1
    python3 comprobar.py 2
    python3 comprobar.py 3
    python3 visualizer/server.py --unidad 04 --origen http://127.0.0.1:5306

Ajusta el origen si tu guía se abre en otra dirección. Abre el enlace privado y deja ese proceso activo.
En la segunda terminal trabaja en centro/sqlite_agenda.py. Sustituye solo el raise de cada bloque.

1. En abrir(ruta), conecta con sqlite3.connect, activa PRAGMA foreign_keys = ON en esa conexión y
   devuélvela abierta. La terminal elige memoria o la ruta al archivo y se encarga de cerrarla.

       python3 agenda_sql.py conexion
       python3 comprobar.py 4.1

2. En crear_tablas(db), usa CREATE TABLE IF NOT EXISTS. En talleres define id TEXT PRIMARY KEY NOT NULL
   y nombre TEXT NOT NULL. En tareas usa id INTEGER PRIMARY KEY con CHECK para ID no negativos,
   title y priority de texto obligatorios, completed entero obligatorio y taller_id de texto opcional
   con REFERENCES talleres(id). Limita priority a alta, media o baja y completed a 0 o 1 con CHECK.

       python3 agenda_sql.py tablas
       python3 comprobar.py 4.2

3. En insertar_tarea(db, tarea), escribe un INSERT con los cinco campos de la tarea y cinco parámetros.
   Incluye el ID original, el booleano y el código o None. Deja pasar IntegrityError y reserva la
   confirmación para la terminal. El ensayo rechazo usa una base en memoria y un código T99 inexistente.

       python3 agenda_sql.py rechazo
       python3 comprobar.py 4.3
       python3 agenda_sql.py muestra

   La muestra reconstruye las tres tareas hechas del cierre anterior, añade las pendientes 81 y 72 y
   utiliza el código y el nombre de cuatro talleres. Solo se carga en una base vacía. Si ya hay registros,
   se conservan. Los comandos conexion, tablas y rechazo usan memoria. La muestra se guarda en
   datos/agenda.sqlite3. Conserva tu JSON para la unidad 05. Aquí todavía no importamos archivos.

4. En informe(db, hecha), usa un SELECT desde tareas con LEFT JOIN a talleres. Filtra completed con
   un parámetro y ordena por ID de tarea ascendente. Devuelve con fetchall una lista de tuplas
   (id, title, nombre) y utiliza COALESCE para mostrar Sin taller cuando falte el vínculo.

       python3 agenda_sql.py pendientes

   Espera dos filas antes de ejecutar el turno.

       #72 | Revisar diseño | Sin taller
       #81 | Revisar diseño | Datos

   El adaptador AlmacenTurnoSQLite de centro/turno_sql.py solo permite completar tareas ya existentes.
   El repositorio y procesar_turno de la unidad 03 siguen a cargo de los pedidos. Comprueba un cambio,
   una repetición y un ID ausente. Lee la misma base desde otra carpeta.

       python3 agenda_sql.py completar 81 81 999
       cd labs
       python3 ../agenda_sql.py pendientes
       python3 ../agenda_sql.py hechas
       cd ..
       python3 comprobar.py 4

   Debe quedar pendiente solo la 72. Entre las hechas deben figurar la 47, la 49, la 63 y la 81.
   Repetir el turno indicará que la 81 ya estaba hecha. Para partir de cero usa una carpeta nueva
   con tus módulos resueltos y sin la carpeta datos. El comprobador usa copias temporales en cada intento.

Completa aparte prueba_sqlite.py. Renombra un taller con UPDATE y verifica que las fichas vinculadas
muestran el nombre actual y las tareas sin taller siguen visibles. Ejecuta python3 prueba_sqlite.py.
Los laboratorios opcionales van de labs/04.1.py a labs/04.8.py más labs/extra04.py. Usa, por ejemplo,
python3 comprobar.py lab 04.1 y python3 comprobar.py lab extra04.

## Unidad 05 · Migración y recuperación

Usa Python 3.11 o posterior. Si descargaste persistencia-05.zip, incluye una referencia resuelta de las
unidades 01 a 04. Puedes traer tus módulos de centro y las pruebas personales a una copia de esa carpeta.
Mantén centro/migracion.py, migrar.py, el servidor y los comprobadores nuevos. Desde la raíz comprueba la base.

    python3 comprobar.py 1
    python3 comprobar.py 2
    python3 comprobar.py 3
    python3 comprobar.py 4

Si ya tienes la base de la 04 en datos/agenda.sqlite3, consérvala y salta los dos comandos siguientes.
Solo en una carpeta nueva sin base de datos, reconstruye el cierre de la 04.

    python3 agenda_sql.py muestra
    python3 agenda_sql.py completar 81

Crea el entorno de migración. El comando preparar abre la base anterior en modo de lectura y crea
una copia independiente en datos/migracion. Si la carpeta existe, conserva su contenido. El ejemplo
parte de cinco tareas y cuatro talleres, con la 72 pendiente y sin taller. Una agenda propia puede
dar otras cantidades. Para reproducir estos resultados usa la muestra del ZIP en una carpeta nueva.

    python3 migrar.py preparar
    python3 migrar.py estado

Detén el servidor anterior con Ctrl+C y abre el de esta unidad con el origen exacto de la guía.

    python3 visualizer/server.py --unidad 05 --origen http://127.0.0.1:5306

Deja abierta esa terminal. En una segunda terminal sustituye el raise de cada bloque TODO de
centro/migracion.py. Los comprobadores usan archivos temporales. Los comandos importar y registro
usan la copia y el historial en datos/migracion. Los nombres conflicto y corregido corresponden a
los JSON de esa carpeta. También puedes pasar la ruta de un JSON de prueba a revisar, ensayar e importar.

1. En leer_lote(ruta) delega en recuperar de la 02. Si devuelve None lanza ValueError con un motivo.
   Conserva el documento completo y deja que se propaguen los errores de lectura y validación.
   Ambos archivos de ejemplo son válidos antes de compararlos con el destino.

       python3 migrar.py revisar conflicto
       python3 migrar.py revisar corregido
       python3 comprobar.py 5.1

2. En agregar_tarea(db, tarea) busca el ID con un parámetro. Compara title, priority, completed y
   taller_id en ese orden. Si falta la fila, usa insertar_tarea de la 04 y devuelve True. Ante una
   coincidencia devuelve False sin escribir. Si el ID tiene datos distintos, lanza ValueError con
   el mensaje Conflicto en tarea seguido de un espacio y el ID. Evita confirmar en esta función.

       python3 migrar.py probar
       python3 comprobar.py 5.2

3. En aplicar_lote(db, documento) conserva la comprobación inicial. Usa un solo bloque with db y
   ejecuta BEGIN IMMEDIATE dentro. Procesa primero los talleres con agregar_taller y después las
   tareas con agregar_tarea. Cuenta solo las altas. Al salir con éxito devuelve la tupla de altas
   (talleres, tareas). Deja que cualquier excepción salga del bloque para revertir todos los cambios.

       python3 migrar.py ensayar conflicto
       python3 migrar.py ensayar corregido
       python3 migrar.py estado
       python3 comprobar.py 5.3

   El primer ensayo debe fallar al llegar a la 81. El segundo añade un taller y tres tareas en memoria.
   La copia en disco todavía debe mostrar las cinco tareas y los cuatro talleres de la muestra.

4. En migrar(db, ruta, registro) lee el lote y devuelve el resultado de aplicarlo. Captura ValueError,
   OSError, sqlite3.Error y OverflowError fuera de la transacción. Llama una sola vez a
   registrar_error(registro, error) y vuelve a lanzar la excepción con raise.

       python3 migrar.py importar conflicto
       python3 migrar.py registro
       python3 migrar.py estado

   El rechazo de la tarea 81 es el resultado previsto. Busca el motivo en datos/migracion/errores.log.
   Compara conflicto.json con corregido.json. Revisar citas es otra tarea y su ID correcto es 92.

       python3 migrar.py importar corregido
       python3 migrar.py estado
       cd labs
       python3 ../migrar.py importar corregido
       python3 ../migrar.py estado
       python3 ../migrar.py hechas
       python3 ../migrar.py registro
       cd ..
       python3 comprobar.py 5

   La copia queda con ocho tareas y cinco talleres. Las pendientes son 72, 90 y 92. El comando hechas
   muestra que la tarea 81 sigue siendo Revisar diseño y que la 91 llegó hecha.
   El reintento produce cero altas y conserva el registro anterior. La tabla talleres representa solo
   el código y el nombre. Los campos adicionales se conservan en el JSON de origen.

Completa por separado prueba_migracion.py con dos tareas del mismo título. Cambia una prioridad, captura
el conflicto y reabre la base para comprobar la prioridad original. Ejecuta python3 prueba_migracion.py.
Los laboratorios van de labs/05.1.py a labs/05.8.py y labs/extra05.py. Usa python3 comprobar.py lab 05.1
o python3 comprobar.py lab extra05.

Para empezar otro intento desde la agenda anterior, cierra el programa y guarda la carpeta
datos/migracion con otro nombre. Vuelve a ejecutar preparar. Mantén el JSON y la base originales.

## Unidad 06 · Pruebas de persistencia y entrega final

Continúa en esta carpeta si resolviste las primeras cinco unidades. Si usas el ZIP de la guía,
ya incluye esas cinco referencias. Para seguir con tu propio código, trae solo los módulos resueltos
de centro a una copia nueva. Conserva ensayo.py y test_persistencia.py. Deja tus bases en su lugar.
Los tres JSON de muestras reconstruyen el turno de la 05, con cinco tareas iniciales, un conflicto
en el ID 81 y su corrección con el ID 92.

Desde la raíz, usa Python 3.11 o posterior. En macOS o Linux ejecuta

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements-dev.txt
    .venv/bin/python comprobar.py 5
    .venv/bin/python -m centro.ensayo

En Windows usa `py -3 -m venv .venv` y sustituye `.venv/bin/python` por
`.\.venv\Scripts\python.exe` en todos los comandos. La primera instalación necesita conexión.
Si el ensayo falla antes de escribir las pruebas, revisa la migración de la 05.
Para conectarte usa el origen de la página abierta y deja la primera terminal en ejecución.

    python3 visualizer/server.py --unidad 06 --origen http://127.0.0.1:5306

En la segunda terminal, junto a comprobar.py, sustituye cada raise en centro/test_persistencia.py.
Conserva las firmas, los decoradores y el escenario. Cada prueba recibe una carpeta temporal propia.

1. Consulta la 72 libre y pendiente, la 81 hecha en T03 y el ID ausente 999 en JSON y SQLite.
2. Procesa [72, 72, 999], compara el informe y comprueba los datos desde una nueva sesión de cada medio.
3. Exige ValueError con el ID 81, compara el documento completo tras el fallo y lee el registro.
4. Migra el lote corregido, comprueba sus vínculos y repítelo. Respalda, aparta solo vault.base
   en la carpeta temporal y restaura desde la copia. Escribe en DECISION qué distingue el
   reintento de un conflicto y por qué se conservan las ocho tareas.

Prueba cada bloque por separado. Cambia test_consulta por test_reapertura, test_reversion o
test_entrega según corresponda. El resto de las pruebas fallará hasta completar sus bloques.

    .venv/bin/python -m pytest -q centro/test_persistencia.py::test_consulta
    .venv/bin/python comprobar.py 6.1
    .venv/bin/python comprobar.py 6.2
    .venv/bin/python comprobar.py 6.3
    .venv/bin/python -m pytest -q centro/test_persistencia.py
    .venv/bin/python comprobar.py 6

El último comando comprueba que los seis casos pasen, introduce fallos en copias temporales y
genera knowledge-vault.zip si las pruebas los detectan. Los intentos posteriores llevan un número.
El comprobador verifica que escribiste una explicación. Revisa el razonamiento con otra persona.
Extrae el ZIP en otra carpeta y sigue entrega/README.md. Revisa tu código y las muestras antes de
compartirlos. El paquete deja fuera datos, .venv, .curso y cualquier base personal.

Los laboratorios opcionales van de labs/06.1.py a labs/06.8.py y labs/extra06.py.
Usa `.venv/bin/python comprobar.py lab 06.1` o `.venv/bin/python comprobar.py lab extra06`.
