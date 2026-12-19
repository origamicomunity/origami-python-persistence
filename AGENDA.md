# Smart Task Manager

Abre una terminal dentro de la carpeta que contiene este README y el paquete centro.
Necesitas Python 3.11 o posterior. En Windows puedes sustituir python3 por py -3.
No necesitas instalar dependencias ni iniciar un servidor.

    python3 -m centro.pruebas
    python3 -m centro.pruebas_agenda
    python3 -m centro

Las dos primeras órdenes prueban las herramientas y la agenda. La tercera abre tu terminal.
Escribe tu nombre y elige 6. Cada inicio crea una agenda vacía.

## Ensayo de entrega

Pulsa N para cada tarea. Escribe cada campo en una línea y confirma con Enter.

| ID | Título | Prioridad | Taller |
| --- | --- | --- | --- |
| 47 | Leer guía | media | T03 |
| 63 | Leer notas | alta | T02 |
| 49 | Leer notas | alta | T01 |

- P muestra las pendientes en el orden 49, 63, 47.
- C y luego 49 completa solo esa tarea. V permite consultar por ID, incluso las hechas.
- T y luego T02 muestra la 63. P conserva también la 47. E elimina por ID.
- 0 vuelve al menú. Prueba 3 y 25 para convertir a 77.0. Vuelve con 6 y consulta la 49 con V.
- 0 y luego 5 cierra la sesión. Vuelve a ejecutar el programa, entra con 6 y elige P. La agenda se ha vaciado.

La colección de ejemplo se obtiene con ejemplo() en centro/pruebas_agenda.py.
Las tareas viven en memoria. El ZIP guarda el código y las pruebas, no la sesión.
