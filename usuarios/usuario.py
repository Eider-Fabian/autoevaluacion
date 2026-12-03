import usuarios.conexion as conexion

connect = conexion.conectar()
database = connect[0]
cursor = connect[1]

LLAVE = '1234-75AVdevil'
ROL_CALIDAD = 'Profesional Aseguramiento de la Calidad'

class Usuario:

    def __init__(self, nombre, tipoDocumento, documento, correo, contrasena, idRol, idCentro, idArea):
        self.nombre = nombre
        self.tipoDocumento = tipoDocumento
        self.documento = documento
        self.correo = correo
        self.contrasena = contrasena
        self.idRol = idRol
        self.idCentro = idCentro
        self.idArea = idArea

    def registrar(self):
        # El trigger cifra la contraseña usando @jackpot
        cursor.execute("SET @jackpot = %s", (LLAVE,))

        sql = """INSERT INTO usuario
                 (nombreUsuario, tipoDocumentoUsu, documentoUsu, correoSoySenaUsu,
                  idRol_FK, idCentro_FK, contrasenaUsu, estadoUsu, idArea_FK)
                 VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"""

        usuario = (self.nombre, self.tipoDocumento, self.documento, self.correo,
                   self.idRol, self.idCentro, self.contrasena, 'Activo', self.idArea)

        try:
            cursor.execute(sql, usuario)
            database.commit()
            result = [cursor.rowcount, self]
        except Exception as e:
            print(e)
            result = [0, self]

        return result

    def identificar(self):
        cursor.execute("SET @jackpot = %s", (LLAVE,))

        # Solo la contraseña se cifra para compararla
        sql = """SELECT u.idUsuario, u.nombreUsuario, u.correoSoySenaUsu, r.nombreRol, u.idCentro_FK
                 FROM usuario u
                 INNER JOIN rol r ON u.idRol_FK = r.idRol
                 WHERE u.correoSoySenaUsu = %s
                   AND u.contrasenaUsu = encriptar_dato(%s, @jackpot)
                   AND r.nombreRol = %s
                   AND u.estadoUsu = 'Activo'"""

        datos = (self.correo, self.contrasena, ROL_CALIDAD)

        cursor.execute(sql, datos)
        return cursor.fetchone()

    def listarRoles(self):
        # Por ahora solo esta disponible el rol de Aseguramiento de la Calidad
        cursor.execute("SELECT idRol, nombreRol FROM rol WHERE nombreRol = %s", (ROL_CALIDAD,))
        return cursor.fetchall()

    def listarCentros(self):
        cursor.execute("SELECT idCentro, nombreCe FROM centro ORDER BY idCentro")
        return cursor.fetchall()

    def listarAreas(self, idCentro):
        cursor.execute("SELECT idArea, nombreArea FROM area WHERE idCentro_FK = %s ORDER BY idArea", (idCentro,))
        return cursor.fetchall()