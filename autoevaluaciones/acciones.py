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
            (1, "Condiciones: subir evidencias y asignar quien califica"),
            (2, "Evidencias asignadas y personas"),
            (3, "Volver"),
        ])

        if opcion[0] == 1:
            self.condiciones(usuario, idAut, titulo)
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

    def condiciones(self, usuario, idAut, titulo):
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

            if self.evidencias(usuario, idAut, condicion[0], nombres[condicion[0]]):
                return

    def evidencias(self, usuario, idAut, idCondicion, nombreCondicion):
        autoevaluacion = modelo.Autoevaluacion(usuario[4], usuario[0])

        while True:
            lista = autoevaluacion.evidenciasDeCondicion(idCondicion, idAut)

            textos = {}
            opciones = []

            for e in lista:
                textos[e[0]] = e[1]
                nombre = e[1] if len(e[1]) <= 100 else e[1][:100] + "..."
                marca = f" [asignada a {e[2]} persona(s)]" if e[2] > 0 else ""
                opciones.append((e[0], nombre + marca))

            opciones.append((0, "Volver"))

            evidencia = self.elegir(f"Condicion {idCondicion}: {nombreCondicion}\nElige una evidencia para subirla y asignar quien califica:", opciones)

            if evidencia[0] == 0:
                return

            if self.subirYAsignar(usuario, idAut, evidencia[0], textos[evidencia[0]]):
                return True

    def elegirPersonas(self, nombreRol, personas):
            # Devuelve los ids de las personas que el usuario marque
            print(f"\nPersonas con el rol {nombreRol} en tu centro:")
    
            for i, p in enumerate(personas, start=1):
                print(f"{i} - {p[1]}")
    
            print("\nEscribe los numeros separados por coma (ejemplo 1,3),")
            print("'todos' para marcar a todos,")
            print("o deja vacio para no marcar a nadie de este rol.")
    
            while True:
                texto = input("Marcar: ").strip().lower()
    
                if texto == "":
                    return []
    
                if texto == "todos":
                    return [p[0] for p in personas]
    
                partes = [x.strip() for x in texto.split(",")]
    
                if all(x.isdigit() and 1 <= int(x) <= len(personas) for x in partes):
                    return list(dict.fromkeys(personas[int(x) - 1][0] for x in partes))
    
                print("Escribe numeros de la lista o 'todos'.")

    def subirYAsignar(self, usuario, idAut, idEvidencia, nombreEvidencia):
        autoevaluacion = modelo.Autoevaluacion(usuario[4], usuario[0])

        print(f"\nEvidencia: {nombreEvidencia}")

        if autoevaluacion.personasAsignadas(idAut, idEvidencia) > 0:
            print("\nEsta evidencia ya fue subida y asignada en esta autoevaluacion.")
            return

        idPrograma = autoevaluacion.programaDeAutoevaluacion(idAut)

        if idPrograma is None:
            print("\nNo se encontro el programa de esta autoevaluacion.")
            return

        print("\n--- Subir la evidencia ---")
        nombreArchivo = input("Nombre del documento: ").strip()
        tipo = self.elegir("Tipo de documento:", [(1, "PDF"), (2, "Word"), (3, "Excel"), (4, "Otro")])[1]
        ruta = input("Ruta del archivo (donde esta guardado): ").strip()

        if nombreArchivo == "" or ruta == "":
            print("\nEl nombre y la ruta son obligatorios, no se subio la evidencia.")
            return

        print("\n--- Quien califica esta evidencia ---")

        roles = autoevaluacion.rolesDeEvidencia(idEvidencia)

        if not roles:
            print("\nEsta evidencia no tiene roles asignados para calificar, no se guardo la evidencia.")
            return

        elegidos = []   # ids de las personas que califican

        for rol in roles:
            personas = autoevaluacion.personasDelRol(rol[0])

            if not personas:
                print(f"\nNo hay personas activas con el rol {rol[1]} en tu centro.")
                continue

            for idPersona in self.elegirPersonas(rol[1], personas):
                if idPersona not in elegidos:
                    elegidos.append(idPersona)
        if len(elegidos) == 0:
            print("\nNo se marco a nadie, no se guardo la evidencia.")
            return

        primera = None

        for idPersona in elegidos:
            idAsignacion = autoevaluacion.asignarEvidencia(idAut, idPrograma, idEvidencia, idPersona)

            if idAsignacion == 0:
                autoevaluacion.eliminarAsignaciones(idAut, idEvidencia)
                print("\nNo se pudo asignar, no se guardo nada.")
                return

            if primera is None:
                primera = idAsignacion

        if not autoevaluacion.guardarDocumento(idAut, idEvidencia, primera, nombreArchivo, tipo, ruta):
            autoevaluacion.eliminarAsignaciones(idAut, idEvidencia)
            print("\nNo se pudo guardar el documento, no se guardo nada.")
            return

        print(f"\nListo, la evidencia quedo subida y asignada a {len(elegidos)} persona(s).")
        return True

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
            self.condiciones(usuario, idAutoevaluacion, f"Autoevaluacion numero {idAutoevaluacion} - {nombrePrograma}")

        def renovar(self, usuario):
         print("\nOk!! Vamos a revisar la renovacion del registro calificado...")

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
            print(f"\n{nombrePrograma} no tiene registro calificado, agregalo primero (opcion 2 del menu).")
            return

        resolucion, fechaRes, fechaVen, fechaAut = registro
        renovacion = autoevaluacion.fechaRenovacion(idPrograma)
        dias = (renovacion - datetime.date.today()).days

        print(f"\nRegistro calificado de {nombrePrograma}:")
        print(f"  Resolucion: {resolucion}")
        print(f"  Fecha de inicio: {fechaRes.strftime('%d/%m/%Y')}")
        print(f"  Fecha de renovacion: {renovacion.strftime('%d/%m/%Y')}")

        if dias >= 0:
            print(f"  Faltan {dias} dias para la renovacion")
        else:
            print(f"  La renovacion se vencio hace {-dias} dias")

        ultima = autoevaluacion.ultimaAutoevaluacion(idPrograma)

        if ultima is None:
            print("\nEste programa todavia no tiene autoevaluacion, creala primero (opcion 3 del menu).")
            return

        idAut, estadoAut = ultima
        print(f"\nAutoevaluacion numero {idAut} - {estadoAut}")

        condicion = autoevaluacion.primeraCondicion()

        if condicion is None:
            print("\nNo hay condiciones registradas.")
            return

        print(f"\nCondicion {condicion[0]}: {condicion[1]}")

        evidenciaActual = None

        for e in autoevaluacion.evidenciasConDocumentos(condicion[0], idAut):
            idEvidencia, nombreEvidencia, archivo, tipo, fechaCarga = e

            if idEvidencia != evidenciaActual:
                if len(nombreEvidencia) > 90:
                    nombreEvidencia = nombreEvidencia[:90] + "..."
                print(f"  Evidencia: {nombreEvidencia}")
                evidenciaActual = idEvidencia

            if archivo is None:
                print("     Sin documento subido")
            else:
                print(f"     Documento: {archivo} ({tipo}) subido el {fechaCarga.strftime('%d/%m/%Y')}")

    def misAsignaciones(self, usuario):
        autoevaluacion = modelo.Autoevaluacion(usuario[4], usuario[0])
        filas = autoevaluacion.misAsignaciones()

        if not filas:
            print("\nTodavia no tienes evidencias asignadas.")
            return

        print("\nEvidencias que te asignaron:")

        autoActual = None
        condicionActual = None

        for f in filas:
            nombreProg, idAut, idCondicion, nombreCondi, nombreEvidencia, archivo, tipo, limite, estado = f

            if idAut != autoActual:
                print(f"\nAutoevaluacion numero {idAut} - {nombreProg}")
                autoActual = idAut
                condicionActual = None

            if idCondicion != condicionActual:
                print(f"\n  Condicion {idCondicion}: {nombreCondi}")
                condicionActual = idCondicion

            if len(nombreEvidencia) > 90:
                nombreEvidencia = nombreEvidencia[:90] + "..."

            print(f"    Evidencia: {nombreEvidencia}")

            if archivo is None:
                print("       Documento: sin documento subido")
            else:
                print(f"       Documento: {archivo} ({tipo})")

            print(f"       Estado: {estado} | limite {limite.strftime('%d/%m/%Y')}")

    def gradoCumplimiento(self, nota):
        # Escala de valoracion del grado de cumplimiento (1 a 5)
        if nota < 3.0:
            return "No se cumple"
        elif nota < 3.5:
            return "Insatisfactoriamente"
        elif nota < 4.0:
            return "Aceptablemente"
        elif nota < 4.5:
            return "Alto grado"
        else:
            return "Plenamente"

    def calificar(self, usuario):
        autoevaluacion = modelo.Autoevaluacion(usuario[4], usuario[0])
        filas = autoevaluacion.pendientesDeCalificar()

        if not filas:
            print("\nNo tienes evidencias pendientes por calificar.")
            return

        opciones = []

        for f in filas:
            nombre = f[3] if len(f[3]) <= 80 else f[3][:80] + "..."
            opciones.append((f[0], f"Condicion {f[1]} - {nombre}"))

        opciones.append((0, "Volver"))

        eleccion = self.elegir("Evidencias pendientes por calificar:", opciones)

        if eleccion[0] == 0:
            return

        fila = [f for f in filas if f[0] == eleccion[0]][0]
        idAsignacion, idCondicion, nombreCondi, nombreEvidencia, idDoc, archivo, tipo, ruta, nombreProg, idAut = fila

        print(f"\nAutoevaluacion numero {idAut} - {nombreProg}")
        print(f"Condicion {idCondicion}: {nombreCondi}")
        print(f"Evidencia: {nombreEvidencia}")

        if idDoc is None:
            print("\nEsta evidencia todavia no tiene documento subido, no se puede calificar.")
            return

        print(f"Documento: {archivo} ({tipo})")
        print(f"Ruta: {ruta}")

        while True:
            texto = input("\nNota (de 0 a 5, ejemplo 4.5): ").strip().replace(",", ".")

            try:
                nota = float(texto)
            except ValueError:
                nota = None

            if nota is not None and 0 <= nota <= 5:
                break

            print("Nota no valida, escribe un numero entre 0 y 5.")

        nota = round(nota, 2)
        comentario = input("Comentario u observaciones: ").strip()

        print(f"\nNota: {nota} - {self.gradoCumplimiento(nota)}")

        respuesta = input("¿Guardar la calificacion? (si/no): ").strip().lower()

        if respuesta not in ("si", "sí", "s"):
            print("\nNo se guardo la calificacion.")
            return

        if autoevaluacion.calificar(idAsignacion, idDoc, nota, comentario):
            print("\nListo, la calificacion quedo guardada.")
        else:
            print("\nNo se pudo guardar la calificacion!!")