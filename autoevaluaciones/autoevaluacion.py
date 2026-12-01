import usuarios.conexion as conexion

connect = conexion.conectar()
database = connect[0]
cursor = connect[1]

class Autoevaluacion:

    def __init__(self, idCentro, idUsuario):
        self.idCentro = idCentro
        self.idUsuario = idUsuario   # quien asigna (el usuario que inicio sesion)

    def buscarPrograma(self, nombre):
        sql = "SELECT idPrograma, nombreProg FROM programa WHERE nombreProg = %s AND idCentro_FK = %s"
        cursor.execute(sql, (nombre, self.idCentro))
        return cursor.fetchone()

    def crear(self, nombreAut):
        sql = """INSERT INTO autoevaluacion (nombreAut, fechaInicioAut, estadoAut, fechaFinAut)
                 VALUES (%s, NOW(), 'En curso', DATE_ADD(NOW(), INTERVAL 3 MONTH))"""
        cursor.execute(sql, (nombreAut,))
        database.commit()
        return cursor.lastrowid

    def eliminar(self, idAutoevaluacion):
        cursor.execute("DELETE FROM autoevaluacion WHERE idAutoevaluacion = %s", (idAutoevaluacion,))
        database.commit()

    def listarCondiciones(self):
        cursor.execute("SELECT idCondiciones, nombreCondi FROM condiciones ORDER BY idCondiciones")
        return cursor.fetchall()

    def buscarUsuario(self, correo):
        sql = """SELECT idUsuario, nombreUsuario FROM usuario
                 WHERE correoSoySenaUsu = %s AND idCentro_FK = %s AND estadoUsu = 'Activo'"""
        cursor.execute(sql, (correo, self.idCentro))
        return cursor.fetchone()

    def asignarCondicion(self, idAutoevaluacion, idPrograma, idCondicion, idAsignado):
           # Una asignacion por cada evidencia de la condicion
           sql = """INSERT INTO asignaciondeevidencias
                    (IdUsuarioasignador_FK, idUsuarioasignado_FK, idIEvidencia_FK, idCondicion_FK,
                     idArea_FK, idPrograma, InicioAsig, limiteAsig, estadoAsig, idAutoevaluacion_FK)
                    SELECT %s, u.idUsuario, e.idIEvidencias, e.idCondicion_FK, u.idArea_FK, %s,
                           CURDATE(),
                           (SELECT DATE(fechaFinAut) FROM autoevaluacion WHERE idAutoevaluacion = %s),
                           'Asignado', %s
                    FROM evidencias e
                    INNER JOIN usuario u ON u.idUsuario = %s
                    WHERE e.idCondicion_FK = %s"""
   
           datos = (self.idUsuario, idPrograma, idAutoevaluacion, idAutoevaluacion, idAsignado, idCondicion)
   
           try:
               cursor.execute(sql, datos)
               database.commit()
               return cursor.rowcount
           except Exception as e:
               print(e)
               return 0