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
            print("\nPerfecto, registro calificado agregado con vigencia de 7 años.")
            print("La autoevaluacion se debe hacer a los 2 años y medio.")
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

    