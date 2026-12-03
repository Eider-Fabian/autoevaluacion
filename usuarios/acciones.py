import datetime
import usuarios.usuario as modelo
import programas.acciones
import autoevaluaciones.acciones
import re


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
        correo = input("Digita tu correo SoySena: ")
        contrasena = input("Digita tu contraseña: ")

        # Usuario temporal, solo para consultar las listas
        usuario = modelo.Usuario('', '', '', '', '', None, None, None)

        roles = usuario.listarRoles()
        if not roles:
            print("\nNo hay roles disponibles.")
            return
        idRol = self.elegir("Elige tu rol:", roles)

        centros = usuario.listarCentros()
        if not centros:
            print("\nNo hay centros registrados.")
            return
        idCentro = self.elegir("Elige el centro al que perteneces:", centros)

        areas = usuario.listarAreas(idCentro)
        if not areas:
            print("\nEse centro todavia no tiene areas registradas, no se puede completar el registro.")
            return
        idArea = self.elegir("Elige tu area:", areas)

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
        - Registrar programa (1)
        - Mostrar programas (2)
        - Agregar registro calificado (3)
        - Estado de autoevaluaciones (4)
        - Crear autoevaluacion (5)
        - Salir (6)
        """)
        accion = input("¿Que quieres hacer?: ").strip()
        hazEl = programas.acciones.Acciones()
        hazAut = autoevaluaciones.acciones.Acciones()

        if accion == "1":
            hazEl.registrar(usuario)
            self.proximasAcciones(usuario)
        elif accion == "2":
            hazEl.listar(usuario)
            self.proximasAcciones(usuario)
        elif accion == "3":
            hazEl.agregarRegistro(usuario)
            self.proximasAcciones(usuario)
        elif accion == "4":
            hazAut.estado(usuario)
            self.proximasAcciones(usuario)
        elif accion == "5":
            hazAut.crear(usuario)
            self.proximasAcciones(usuario)
        elif accion == "6":
            print(f"ok {usuario[1]}, hasta pronto!!")
            return
        else:
            print("\nOpcion no valida")
            self.proximasAcciones(usuario)
