from .operaciones import convertir, calcular
from .menu import mostrar_menu, saludar

from .terminal import abrir_agenda
from .busqueda import indexar
from .relaciones import talleres_de_prueba

if __name__ == "__main__":
    nombre = "ORIGAMI TERMINAL"
    version = "2.10"
    usuario = input("Nombre: ")
    entorno = "Producción"
    ancho_texto = "064"
    ancho = int(ancho_texto)
    limite_texto = "08"
    pausa_texto = "0.75"
    limite = int(limite_texto)
    pausa = float(pausa_texto)
    resumen = str(limite) + " operaciones · " + str(pausa) + " s de pausa"
    en_marcha = False
    ultimo = None

    titulo = nombre + " v" + version
    barra = "=" * ancho
    separador = "-" * ancho
    saludo = "Bienvenido, " + usuario + "."

    print(barra)
    print(titulo.center(ancho))
    print(barra)
    print()
    print("INFORMACIÓN DEL SISTEMA")
    print(separador)
    print("Aplicación :", nombre)
    print("Versión    :", version)
    print("Usuario    :", usuario)
    print("Entorno    :", entorno)

    estado = "Iniciando"
    modulos = 0
    print()
    print("INICIANDO SISTEMA")
    print(separador)
    print("Estado     :", estado)
    print("En marcha  :", en_marcha)
    print("Módulos    :", modulos)
    print()
    print("Cargando herramientas...")
    modulos = modulos + 1
    print("Cargando configuración...")
    modulos = modulos + 1
    print("Cargando servicios...")
    modulos = modulos + 1
    estado = "Operativo"
    en_marcha = True
    print()
    print("Estado     :", estado)
    print("Módulos    :", modulos)

    print()
    print(barra)
    print(saludo)
    print("Tu centro de comandos está listo.")
    print(barra)

    print()
    print("AJUSTES DE SESIÓN")
    print(separador)
    print(resumen)
    print("En marcha  :", en_marcha)
    print("Último comando :", ultimo)
    print("Hay comando    :", isinstance(ultimo, str))

    opciones = ["Saludar", "Calcular", "Convertir temperatura", "Consultar información", "Salir"]
    historial = []
    opciones.append("Agenda")
    tareas = []
    catalogo = indexar(talleres_de_prueba())
    while en_marcha:
        mostrar_menu(opciones)
        opcion = input("Opción: ")
        if opcion == "1":
            print(saludar(usuario))
        elif opcion == "2":
            try:
                primero = int(input("Piezas: "))
                segundo = int(input("Por grupo: "))
            except ValueError:
                print("Usa números enteros.")
                continue
            resultados = calcular(primero, segundo)
            if resultados is not None:
                suma, resta, producto, division, grupos, resto, potencia, promedio = resultados
                mayor = producto > suma
                exacto = resto == 0
                disponible = en_marcha and 8 <= limite
                revisar = not disponible or not exacto

                print()
                print("CALCULADORA")
                print(separador)
                print("Valores:", primero, segundo)
                print("Suma:", suma)
                print("Resta:", resta)
                print("Producto:", producto)
                print("División:", division)
                print("Grupos completos:", grupos)
                print("Resto:", resto)
                print("Potencia:", potencia)
                print("Promedio:", promedio)
                print("Producto mayor:", mayor)
                print("Reparto exacto:", exacto)
                print("Disponible:", disponible)
                print("Revisar:", revisar)
                print("Informe de", usuario, "| Grupos:", grupos, "| Resto:", resto)
            else:
                print("Revisa las cantidades.")
                continue
        elif opcion == "3":
            try:
                celsius = float(input("Celsius: "))
            except ValueError:
                print("Temperatura inválida.")
                continue
            fahrenheit = convertir(celsius)
            print("Fahrenheit:", fahrenheit)
        elif opcion == "4":
            print(titulo)
            print(resumen)
        elif opcion == "5":
            print("Hasta pronto.")
            break
        elif opcion == "6":
            tareas = abrir_agenda(tareas, catalogo)
        else:
            print("Opción inválida.")
            continue
        historial.append(opciones[int(opcion) - 1])
    print("Acciones:", len(historial))
    if historial:
        print("Última:", historial[-1])
    else:
        print("Última: Ninguna")
