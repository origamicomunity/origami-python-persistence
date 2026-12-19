def mostrar_menu(opciones: list[str]) -> None:
    """Muestra las opciones numeradas desde uno."""
    print()
    print("MENÚ")
    for numero, texto in enumerate(opciones, start=1):
        print(str(numero) + ". " + texto)

def saludar(nombre: str) -> str:
    """Devuelve el saludo personalizado."""
    return "Hola, " + nombre + "."
