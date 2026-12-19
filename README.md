# Python Persistence · Knowledge Vault

Curso 04 de Origami, nivel intermedio. La unidad 01 añade un informe de texto a Smart Task Manager.
Un segundo proceso debe poder leer el último informe desde otra carpeta. El menú sigue empezando con una agenda vacía.
En la unidad 02 trabajaremos con registros editables en JSON.

## Preparar el proyecto

Usa Python 3.11 o posterior. No hay dependencias externas. En Windows puedes sustituir python3 por py -3.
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
