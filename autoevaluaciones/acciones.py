import datetime
import autoevaluaciones.autoevaluacion as modelo


class Acciones:

    def elegir(self, titulo, opciones):
        # Muestra las opciones numeradas y devuelve la que elija el usuario
        print(f"\n{titulo}")

        for i, opcion in enumerate(opciones, start=1):
            print(f"{i} - {opcion[1]}")

        while True:
            numero = input("Digita el numero: ").strip()

            if numero.isdigit() and 1 <= int(numero) <= len(opciones):
                return opciones[int(numero) - 1]

            print("Numero no valido, intenta de nuevo.")

    def estado(self, usuario):
        autoevaluacion = modelo.Autoevaluacion(usuario[4], usuario[0])
        lista = autoevaluacion.estadoProgramas()

        print("\nEstado de las autoevaluaciones de tu centro:")

        if not lista:
            print("Todavia no hay programas registrados.")
            return

        hoy = datetime.date.today()
        autoevaluaciones = {}   # numero de autoevaluacion -> programa

        for p in lista:
            nombreProg, resolucion, fechaRes, fechaVen, fechaAut, idAut, estadoAut = p

            print(f"\n{nombreProg}")

            if resolucion is None:
                print("  Registro calificado: no tiene (agregalo con la opcion 3)")
            else:
                vencido = " (VENCIDO)" if hoy > fechaVen else ""
                print(f"  Registro calificado: {resolucion} del {fechaRes.strftime('%d/%m/%Y')}")
                print(f"  Vence: {fechaVen.strftime('%d/%m/%Y')}{vencido}")

            if idAut is not None:
                autoevaluaciones[idAut] = nombreProg
                print(f"  Autoevaluacion: numero {idAut} - {estadoAut}")
            elif resolucion is not None:
                if hoy >= fechaAut:
                    print("  Autoevaluacion: DEBE HACERLA YA")
                else:
                    dias = (fechaAut - hoy).days
                    print(f"  Autoevaluacion: sin crear, se debe hacer en {dias} dias ({fechaAut.strftime('%d/%m/%Y')})")

        if not autoevaluaciones:
            return

        numero = input("\nDigita el numero de una autoevaluacion para entrar (vacio para volver): ").strip()

        if numero == "":
            return

        if not numero.isdigit() or int(numero) not in autoevaluaciones:
            print("\nEse numero no esta en la lista.")
            return

        idAut = int(numero)
        titulo = f"Autoevaluacion numero {idAut} - {autoevaluaciones[idAut]}"

        opcion = self.elegir(f"{titulo}\n¿Que quieres ver?", [
            (1, "Condiciones con sus evidencias"),
            (2, "Evidencias asignadas y personas"),
            (3, "Volver"),
        ])

        if opcion[0] == 1:
            self.condiciones(usuario, titulo)
        elif opcion[0] == 2:
            self.verAsignaciones(usuario, idAut)

    def verAsignaciones(self, usuario, idAut):
        autoevaluacion = modelo.Autoevaluacion(usuario[4], usuario[0])
        filas = autoevaluacion.detalle(idAut)

        if not filas:
            print("\nEsa autoevaluacion todavia no tiene evidencias asignadas.")
            return

        condicionActual = None
        evidenciaActual = None

        for f in filas:
            idCondicion, nombreCondi, idEvidencia, nombreEvidencia, persona, correo, estadoAsig, limite = f

            if idCondicion != condicionActual:
                print(f"\nCondicion {idCondicion}: {nombreCondi}")
                condicionActual = idCondicion
                evidenciaActual = None

            if idEvidencia != evidenciaActual:
                if len(nombreEvidencia) > 90:
                    nombreEvidencia = nombreEvidencia[:90] + "..."
                print(f"  Evidencia: {nombreEvidencia}")
                evidenciaActual = idEvidencia

            print(f"     - {persona} ({correo}) | {estadoAsig} | limite {limite.strftime('%d/%m/%Y')}")

    def condiciones(self, usuario, titulo):
        autoevaluacion = modelo.Autoevaluacion(usuario[4], usuario[0])
        lista = autoevaluacion.condicionesConConteo()

        if not lista:
            print("\nNo hay condiciones registradas.")
            return

        nombres = {}
        opciones = []

        for c in lista:
            nombres[c[0]] = c[1]
            opciones.append((c[0], f"{c[1]} ({c[2]} evidencia(s))"))

        opciones.append((0, "Volver"))

        while True:
            condicion = self.elegir(f"{titulo}\nElige una condicion:", opciones)

            if condicion[0] == 0:
                return

            print(f"\nCondicion {condicion[0]}: {nombres[condicion[0]]}")

            for i, evidencia in enumerate(autoevaluacion.evidenciasDeCondicion(condicion[0]), start=1):
                print(f"  {i}. {evidencia[1]}")

    def crear(self, usuario):
        print("\nOk!! Vamos a crear una autoevaluacion...")

        autoevaluacion = modelo.Autoevaluacion(usuario[4], usuario[0])
        programas = autoevaluacion.listarProgramas()

        if not programas:
            print("\nTu centro todavia no tiene programas registrados.")
            return

        programa = self.elegir("Elige el programa:", programas)
        idPrograma = programa[0]
        nombrePrograma = programa[1]

        registro = autoevaluacion.registroDelPrograma(idPrograma)

        if registro is None:
            print(f"\n{nombrePrograma} no tiene registro calificado, agregalo primero (opcion 3 del menu).")
            return

        resolucion, fechaRes, fechaVen, fechaAut = registro
        hoy = datetime.date.today()

        print(f"\nRegistro calificado de {nombrePrograma}:")
        print(f"  Resolucion: {resolucion} del {fechaRes.strftime('%d/%m/%Y')}")
        print(f"  Vence: {fechaVen.strftime('%d/%m/%Y')}")
        print(f"  Autoevaluacion a los 2 años y medio: {fechaAut.strftime('%d/%m/%Y')}")

        if hoy > fechaVen:
            print("  OJO: este registro calificado ya esta VENCIDO.")

        ultima = autoevaluacion.ultimaAutoevaluacion(idPrograma)

        if ultima is not None and ultima[1] == "En curso":
            print(f"\nEste programa ya tiene una autoevaluacion en curso (numero {ultima[0]}).")
            return

        respuesta = input("\n¿Crear la autoevaluacion de este programa? (si/no): ").strip().lower()

        if respuesta not in ("si", "sí", "s"):
            print("\nNo se creo la autoevaluacion.")
            return

        nombreAut = f"Autoevaluacion {nombrePrograma} {hoy.year}"
        idAutoevaluacion = autoevaluacion.crear(nombreAut)

        if not autoevaluacion.registrarResponsable(idAutoevaluacion, idPrograma):
            autoevaluacion.eliminar(idAutoevaluacion)
            print("\nNo se pudo crear la autoevaluacion!!")
            return

        print(f"\nListo, se creo: {nombreAut}")

        respuesta = input("\n¿Desea traer las condiciones con sus evidencias? (si/no): ").strip().lower()

        if respuesta in ("si", "sí", "s"):
            self.condiciones(usuario, f"Autoevaluacion numero {idAutoevaluacion} - {nombrePrograma}")