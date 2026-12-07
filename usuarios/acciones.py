import datetime
import re
import usuarios.usuario as modelo
import programas.acciones
import autoevaluaciones.acciones


class Acciones:

    def correoInstitucional(self, correo):
        # @sena.edu.co (instructores y directivos) o @soy.sena.edu.co (aprendices)
        return re.fullmatch(r"[\w.\-+]+@(soy\.)?sena\.edu\.co", correo.strip().lower()) is not None

    def elegir(self, titulo, opciones):
        # Muestra las opciones numeradas y devuelve el id de la que elija el usuario
        print(f"\n{titulo}")

        for i, opcion in enumerate(opciones, start=1):
            print(f"{i} - {opcion[1]}")

        while True:
            seleccion = input("Digita el numero de la opcion: ").strip()

            if seleccion.isdigit():
                seleccion = int(seleccion)

                if 1 <= seleccion <= len(opciones):
                    return opciones[seleccion - 1][0]

            print("\nOpcion no valida. Intentalo nuevamente.\n")

    def registro(self):
        print("\nOk!! Vamos a registrarte en el sistema...")

        nombre = input("¿Cual es tu nombre?: ")
        tipoDocumento = input("Tipo de documento (CC, CE, PP): ").upper()
        documento = input("Digita tu número de documento: ")

        while True:
            correo = input("Digita tu correo institucional: ").strip()

            if self.correoInstitucional(correo):
                break

            print("\nEl correo debe terminar en @sena.edu.co (instructores y directivos) o @soy.sena.edu.co (aprendices).\n")

        contrasena = input("Digita tu contraseña: ")

        # Usuario temporal, solo para consultar las listas
        usuario = modelo.Usuario('', '', '', '', '', None, None)

        roles = usuario.listarRoles()
        if not roles:
            print("\nNo hay roles disponibles.")
            return
        idRol = self.elegir("Elige tu rol:", roles)
 
         # Calidad General no pertenece a un centro, solo el regional lo elige
        nombreRol = [r[1] for r in roles if r[0] == idRol][0]
 
        if nombreRol == modelo.ROL_GENERAL:
            idCentro = None
        else:
             centros = usuario.listarCentros()
             if not centros:
                 print("\nNo hay centros registrados.")
                 return
             idCentro = self.elegir("Elige el centro al que perteneces:", centros)

        usuario = modelo.Usuario(nombre, tipoDocumento, documento, correo, contrasena, idRol, idCentro)
        registro = usuario.registrar()

        if registro[0] >= 1:
            print(f"\nPerfecto {registro[1].nombre} te has registrado con el correo {registro[1].correo}")
        else:
            print("\nNo te has registrado correctamente!!")

    def login(self):
        print("\nVale!! Identificate en el sistema...")

        correo = input("Digita tu correo: ")
        contrasena = input("Digita tu contraseña: ")

        try:
            usuario = modelo.Usuario('', '', '', correo, contrasena, None, None)
            login = usuario.identificar()
        except Exception as e:
            print(type(e).__name__)
            print("Login incorrecto!! Intentelo mas tarde")
            return

        if login:
            fecha = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
            print(f"\nBienvenido {login[1]}, ha ingresado correctamente en el sistema el {fecha}")
            self.proximasAcciones(login)
        else:
            print("\nCorreo o contraseña incorrectos, o no tienes el rol permitido.")

    def proximasAcciones(self, usuario):
        # Segun el rol (usuario[3]) se muestra un menu distinto
        if usuario[3] == modelo.ROL_GENERAL:
            self.menuGeneral(usuario)
        elif usuario[3] == modelo.ROL_CALIDAD:
            self.menuCalidad(usuario)
        else:
            self.menuEvaluador(usuario)

    def menuGeneral(self, usuario):
        print("""
        Acciones disponibles (Direccion General):
        - Subir programas (1)
        - Mostrar programas (2)
        - Salir (3)
        """)
        accion = input("¿Que quieres hacer?: ").strip()
        hazEl = programas.acciones.Acciones()

        if accion == "1":
            hazEl.subir(usuario)
            self.menuGeneral(usuario)
        elif accion == "2":
            hazEl.listarTodos(usuario)
            self.menuGeneral(usuario)
        elif accion == "3":
            print(f"ok {usuario[1]}, hasta pronto!!")
            return
        else:
            print("\nOpcion no valida")
            self.menuGeneral(usuario)

    def menuCalidad(self, usuario):
        print("""
        Acciones disponibles (Calidad regional):
        - Programas de formacion (1)
        - Agregar registro calificado (2)
        - Crear autoevaluacion (3)
        - Renovacion Registro calificado (4)
        - Asignar programas a mi centro (5)
        - Salir (6)
        """)
        accion = input("¿Que quieres hacer?: ").strip()
        hazEl = programas.acciones.Acciones()
        hazAut = autoevaluaciones.acciones.Acciones()

        if accion == "1":
            hazEl.mostrarProgramas(usuario)
            self.menuCalidad(usuario)
        elif accion == "2":
            hazEl.agregarRegistro(usuario)
            self.menuCalidad(usuario)
        elif accion == "3":
            hazAut.crear(usuario)
            self.menuCalidad(usuario)
        elif accion == "4":
            hazAut.renovar(usuario)
            self.menuCalidad(usuario)
        elif accion == "5":
            hazEl.tomarPrograma(usuario)
            self.menuCalidad(usuario)
        elif accion == "6":
            print(f"ok {usuario[1]}, hasta pronto!!")
            return
        else:
            print("\nOpcion no valida")
            self.menuCalidad(usuario)

    def menuEvaluador(self, usuario):
        print(f"""
        Acciones disponibles ({usuario[3]}):
        - Mis asignaciones (1)
        - Calificar evidencias (2)
        - Salir (3)
        """)
        accion = input("¿Que quieres hacer?: ").strip()
        hazAut = autoevaluaciones.acciones.Acciones()

        if accion == "1":
            hazAut.misAsignaciones(usuario)
            self.menuEvaluador(usuario)
        elif accion == "2":
            hazAut.calificar(usuario)
            self.menuEvaluador(usuario)
        elif accion == "3":
            print(f"ok {usuario[1]}, hasta pronto!!")
            return
        else:
            print("\nOpcion no valida")
            self.menuEvaluador(usuario)