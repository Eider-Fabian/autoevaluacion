import datetime
import autoevaluaciones.autoevaluacion as modelo


class Acciones:

    def hacer(self, usuario):
        print("\nOk!! Vamos a hacer la autoevaluacion de un programa...")

        nombre = input("Nombre del programa: ")

        autoevaluacion = modelo.Autoevaluacion(usuario[4], usuario[0])
        programa = autoevaluacion.buscarPrograma(nombre)

        if programa is None:
            print("\nEse programa no existe en tu centro, revisa como lo escribiste.")
            return

        idPrograma = programa[0]
        nombrePrograma = programa[1]

        # De momento solo se trabaja con la primera condicion
        condiciones = autoevaluacion.listarCondiciones()

        if not condiciones:
            print("\nNo hay condiciones registradas.")
            return

        condicion = condiciones[0]

        print(f"\nCondicion {condicion[0]}: {condicion[1]}")
        print("(deja el correo vacio para terminar)")

        nombreAut = f"Autoevaluacion {nombrePrograma} {datetime.date.today().year}"
        idAutoevaluacion = None   # se crea al asignar a la primera persona
        personas = []             # personas ya asignadas a la condicion

        while True:
            correo = input("\nCorreo de la persona asignada: ").strip()

            if correo == "":
                break

            asignado = autoevaluacion.buscarUsuario(correo)

            if asignado is None:
                print("No hay un usuario activo con ese correo en tu centro, intenta de nuevo.")
                continue

            if asignado[0] in personas:
                print(f"{asignado[1]} ya esta asignado a esta condicion.")
                continue

            if idAutoevaluacion is None:
                idAutoevaluacion = autoevaluacion.crear(nombreAut)

            cantidad = autoevaluacion.asignarCondicion(idAutoevaluacion, idPrograma, condicion[0], asignado[0])

            if cantidad == 0:
                print("No se pudo asignar a esa persona, intenta de nuevo.")
                continue

            personas.append(asignado[0])
            print(f"{cantidad} evidencia(s) asignadas a {asignado[1]}")

            otra = input("¿Agregar a otra persona? (si/no): ").strip().lower()

            if otra not in ("si", "sí", "s"):
                break

        if len(personas) == 0:
            if idAutoevaluacion is not None:
                autoevaluacion.eliminar(idAutoevaluacion)
            print("\nNo se asigno a nadie, la autoevaluacion no se creo.")
            return

        print(f"\nListo, se creo: {nombreAut}")
        print(f"La condicion {condicion[0]} quedo asignada a {len(personas)} persona(s).")