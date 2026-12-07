import datetime
import programas.programa as modelo


class Acciones:

     def agregarRegistro(self, usuario):
        print("\nOk!! Vamos a agregar el registro calificado de un programa...")

        nombre = input("Nombre del programa: ")
        numeroregistro= input("Numero de registro: ")
        fecha = input("Fecha de la resolucion (dd/mm/aaaa): ")

        if numeroregistro.strip() == "":
            print("\nEl numero de registro  es obligatorio.")
            return

        try:
            fechaResolucion = datetime.datetime.strptime(fecha, "%d/%m/%Y").date()
        except ValueError:
            print("\nFecha no valida, usa el formato dd/mm/aaaa (ejemplo 15/06/2023)")
            return

        programa = modelo.Programa('', '', usuario[4])
        idPrograma = programa.buscarPrograma(nombre)

        if idPrograma is None:
            print("\nEse programa no existe en tu centro, revisa como lo escribiste.")
            return

        if programa.agregarRegistroCalificado(idPrograma, numeroregistro, fechaResolucion) >= 1:
            renovacion, primera, segunda = programa.fechasRegistro(idPrograma)
            dias = (renovacion - datetime.date.today()).days

            print("\nPerfecto, registro calificado agregado.")
            print(f"  Numero de registro: {numeroregistro}")
            print(f"  Fecha de inicio: {fechaResolucion.strftime('%d/%m/%Y')}")
            print(f"  Fecha de renovacion: {renovacion.strftime('%d/%m/%Y')}")

            if dias >= 0:
                print(f"  Faltan {dias} dias para la renovacion")
            else:
                print(f"  La renovacion se vencio hace {-dias} dias")

            print(f"  Primera autoevaluacion: {primera.strftime('%d/%m/%Y')}")
            print(f"  Segunda autoevaluacion: {segunda.strftime('%d/%m/%Y')}")
        else:
            print("\nNo se pudo agregar el registro calificado!!")

     def vigencia(self, usuario):
         programa = modelo.Programa('', '', usuario[4])
         lista = programa.estadoRegistros()
 
         print("\nRegistros calificados de tu centro:")
         if not lista:
             print("Todavia no hay registros calificados.")
 
         hoy = datetime.date.today()
 
         for r in lista:
             nombre, numeroregistro, fechaRes, fechaVen, fechaAut = r
 
             if hoy > fechaVen:
                 estado = "REGISTRO VENCIDO"
             elif hoy >= fechaAut:
                 estado = "DEBE HACER LA AUTOEVALUACION YA"
             else:
                 dias = (fechaAut - hoy).days
                 estado = f"Autoevaluacion en {dias} dias ({fechaAut.strftime('%d/%m/%Y')})"
 
             print(f"\n{nombre}")
             print(f"  Numeroregistro: {numeroregistro} del {fechaRes.strftime('%d/%m/%Y')}")
             print(f"  Vence: {fechaVen.strftime('%d/%m/%Y')}")
             print(f"  Estado: {estado}")

     def registrar(self, usuario):
         print("\nOk!! Vamos a registrar un programa de formacion...")
 
         nombre = input("Nombre del programa: ")
         modalidad = input("Modalidad (Presencial, Virtual, A distancia): ")
 
         programa = modelo.Programa(nombre, modalidad, usuario[4])
         registro = programa.registrar()
 
         if registro[0] >= 1:
             print(f"\nPerfecto, el programa {nombre} quedo registrado en tu centro")
         else:
             print("\nNo se pudo registrar el programa!!")
 
     def listar(self, usuario):
         programa = modelo.Programa('', '', usuario[4])
         lista = programa.listar()
 
         print("\nProgramas de tu centro:")
         if not lista:
             print("Todavia no hay programas registrados.")
 
         for i, p in enumerate(lista, start=1):
            print(f"{i} - {p[1]} ({p[2]})")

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

     def subir(self, usuario):
         print("\nOk!! Vamos a subir los programas desde un archivo Excel...")

         nombreArchivo = input("Nombre del archivo Excel (ejemplo programas2026.xlsx): ").strip()
         ruta = input("Ruta del archivo (donde esta guardado): ").strip()

         if nombreArchivo == "" or ruta == "":
             print("\nEl nombre y la ruta son obligatorios, no se subio el archivo.")
             return

         print(f"\nArchivo recibido: {nombreArchivo}")
         print("Ahora registra los programas que trae el archivo.")
         print("(deja el nombre vacio para terminar)")

         guardados = 0

         while True:
             nombre = input("\nNombre del programa: ").strip()

             if nombre == "":
                 break

             programa = modelo.Programa(nombre, None, None)
             registro = programa.registrarSoloNombre()

             if registro[0] >= 1:
                 guardados += 1
                 print(f"Programa {nombre} guardado.")
             else:
                 print("No se pudo guardar ese programa (revisa que no este repetido).")

         print(f"\nListo, se cargaron {guardados} programa(s) del archivo {nombreArchivo}.")

     def listarTodos(self, usuario):
         lista = modelo.Programa('', '', None).listarTodos()

         print("\nProgramas de todos los centros:")

         if not lista:
             print("Todavia no hay programas registrados.")
             return

         centroActual = None
         numero = 0

         for p in lista:
             if p[2] != centroActual:
                 print(f"\n{p[2]}")
                 centroActual = p[2]

             numero += 1
             print(f"  {numero} - {p[0]} ({p[1] or 'sin modalidad'})")

     def mostrarProgramas(self, usuario):
        programa = modelo.Programa('', '', usuario[4])

        opcion = self.elegir("¿Que programas quieres ver?", [
            (1, "Todos"),
            (2, "Sin registro calificado"),
            (3, "Con registro calificado"),
            (4, "Pendientes de autoevaluacion (con registro y sin autoevaluacion)"),
            (5, "Con autoevaluacion"),
        ])

        if opcion[0] == 1:
            lista = programa.listarFiltrado()
        elif opcion[0] == 2:
            lista = programa.listarFiltrado(conRegistro=False)
        elif opcion[0] == 3:
            lista = programa.listarFiltrado(conRegistro=True)
        elif opcion[0] == 4:
            lista = programa.listarFiltrado(conRegistro=True, conAutoevaluacion=False)
        else:
            lista = programa.listarFiltrado(conAutoevaluacion=True)

        print("\nProgramas de formacion de tu centro:")
        if not lista:
            print("No hay programas con ese filtro.")
            return

        for i, p in enumerate(lista, start=1):
            if p[2]:
                print(f"{i} - {p[1]}: SI tiene registro calificado (No. {p[2]})")
            else:
                print(f"{i} - {p[1]}: NO tiene registro calificado")

     def tomarPrograma(self, usuario):
      programa = modelo.Programa('', '', usuario[4])
      lista = programa.listarSinCentro() 
      if not lista:
          print("\nNo hay programas pendientes por asignar a un centro.")
          return 
      elegido = self.elegir("Programas del catalogo nacional disponibles para tu centro:", lista)
      modalidad = self.elegir("Modalidad:", [(1, "Presencial"), (2, "Virtual"), (3, "A distancia")])[1] 
      if programa.tomarPrograma(elegido[0], modalidad) >= 1:
          print(f"\nListo, {elegido[1]} quedo en tu centro con modalidad {modalidad}.")
      else:
          print("\nNo se pudo asignar el programa!!")

        