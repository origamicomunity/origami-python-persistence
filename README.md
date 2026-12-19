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
