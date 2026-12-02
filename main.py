from usuarios import acciones

hazel = acciones.Acciones()

while True:
    print("""
Acciones disponibles:
    1 - Registro
    2 - Login
    3 - Cerrar el programa
""")

    accion = input("¿Que quiere hacer?: ").strip()

    if accion == "1":
        hazel.registro()
    elif accion == "2":
        hazel.login()
    elif accion == "3":
        print("Hasta pronto!!")
        break
    else:
        print("\nOpcion no valida")