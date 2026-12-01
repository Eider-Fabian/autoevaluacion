"""
Proyecto Python y Mysql por Consola
- Abrir un asistente
- Login o registro
- Si elegimos registro, creara un uauario en BBDD
- Si elegimos login, identifica al usuario y nos pregunta
- Registrar programas, registro calificado y autoevaluacion
"""
from usuarios import acciones

hazel = acciones.Acciones()

while True:
    print("""
Acciones disponibles:
    - registro
    - login
    - cerrar (cierra el programa)
""")

    accion = input("¿Que quiere hacer?: ")

    if accion == "registro":
        hazel.registro()
    elif accion == "login":
        hazel.login()
    elif accion == "cerrar":
        print("Hasta pronto!!")
        break
    else:
        print("\nOpcion no valida")