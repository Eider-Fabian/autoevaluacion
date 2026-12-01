import datetime
import usuarios.usuario as modelo
import programas.acciones
import autoevaluaciones.acciones


class Acciones:

    def registro(self):
        print("\nOk!! Vamos a registrarte en el sistema...")

        nombre = input("¿Cual es tu nombre?: ")
        tipoDocumento = input("Tipo de documento (CC, CE, PP): ").upper()
        documento = input("Digita tu número de documento: ")
        correo = input("Digita tu correo SoySena: ")
        contrasena = input("Digita tu contraseña: ")
        nombreRol = input("¿Cual es tu rol?: ")
        nombreCentro = input("¿A que centro perteneces?: ")
        nombreArea = input("¿A que area perteneces?: ")

        # Por ahora solo se registra el rol de Aseguramiento de la Calidad
        if nombreRol.lower() != modelo.ROL_CALIDAD.lower():
            print(f"\nPor ahora solo se puede registrar el rol {modelo.ROL_CALIDAD}")
            return

        # Usuario temporal, solo para buscar los ids por nombre
        usuario = modelo.Usuario('', '', '', '', '', None, None, None)

        idRol = usuario.buscarRol(nombreRol)
        idCentro = usuario.buscarCentro(nombreCentro)
        idArea = usuario.buscarArea(nombreArea)

        if idRol is None:
            print("\nEse rol no existe, revisa como lo escribiste.")
            return
        if idCentro is None:
            print("\nEse centro no existe, revisa como lo escribiste.")
            return
        if idArea is None:
            print("\nEsa area no existe, revisa como la escribiste.")
            return

        usuario = modelo.Usuario(nombre, tipoDocumento, documento, correo, contrasena, idRol, idCentro, idArea)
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
            usuario = modelo.Usuario('', '', '', correo, contrasena, None, None, None)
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
        print("""
        Acciones disponibles:
        - Registrar programa (registrar)
        - Mostrar programas (mostrar)
        - Agregar registro calificado (calificado)
        - Ver vigencia y autoevaluacion (vigencia)
        - Hacer autoevaluacion y asignar (autoevaluar)
        - Salir (salir)
        """)
        accion = input("¿Que quieres hacer?: ")
        hazEl = programas.acciones.Acciones()
        hazAut = autoevaluaciones.acciones.Acciones()

        if accion == "registrar":
            hazEl.registrar(usuario)
            self.proximasAcciones(usuario)
        elif accion == "mostrar":
            hazEl.listar(usuario)
            self.proximasAcciones(usuario)
        elif accion == "calificado":
            hazEl.agregarRegistro(usuario)
            self.proximasAcciones(usuario)
        elif accion == "vigencia":
            hazEl.vigencia(usuario)
            self.proximasAcciones(usuario)
        elif accion == "autoevaluar":
            hazAut.hacer(usuario)
            self.proximasAcciones(usuario)
        elif accion == "salir":
            print(f"ok {usuario[1]}, hasta pronto!!")
            return
        else:
            print("\nOpcion no valida")
            self.proximasAcciones(usuario)