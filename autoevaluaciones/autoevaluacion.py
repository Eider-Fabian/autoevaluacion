import usuarios.conexion as conexion

connect = conexion.conectar()
database = connect[0]
cursor = connect[1]

class Autoevaluacion:

    def __init__(self, idCentro, idUsuario):
        self.idCentro = idCentro
        self.idUsuario = idUsuario   # quien crea (el usuario que inicio sesion)

    def listarProgramas(self):
        sql = "SELECT idPrograma, nombreProg FROM programa WHERE idCentro_FK = %s ORDER BY nombreProg"
        cursor.execute(sql, (self.idCentro,))
        return cursor.fetchall()

    def registroDelPrograma(self, idPrograma):
        # Registro calificado mas reciente del programa
        sql = """SELECT numeroResolucionRC, fechaResolucionRC, fechaVencimientoRC,
                        DATE_ADD(fechaResolucionRC, INTERVAL 30 MONTH)
                 FROM registrocalificado
                 WHERE idPrograma_FK = %s
                 ORDER BY fechaResolucionRC DESC
                 LIMIT 1"""
        cursor.execute(sql, (idPrograma,))
        return cursor.fetchone()

    def ultimaAutoevaluacion(self, idPrograma):
        # Autoevaluacion mas reciente del programa (por responsable o por asignaciones)
        sql = """SELECT a.idAutoevaluacion, a.estadoAut
                 FROM autoevaluacion a
                 WHERE a.idAutoevaluacion = GREATEST(
                     IFNULL((SELECT MAX(r.idAutoevaluacion_FK) FROM responsabilidad r
                             WHERE r.idPrograma_FK = %s), 0),
                     IFNULL((SELECT MAX(s.idAutoevaluacion_FK) FROM asignaciondeevidencias s
                             WHERE s.idPrograma = %s), 0))"""
        cursor.execute(sql, (idPrograma, idPrograma))
        return cursor.fetchone()

    def crear(self, nombreAut):
        sql = """INSERT INTO autoevaluacion (nombreAut, fechaInicioAut, estadoAut, fechaFinAut)
                 VALUES (%s, NOW(), 'En curso', DATE_ADD(NOW(), INTERVAL 3 MONTH))"""
        cursor.execute(sql, (nombreAut,))
        database.commit()
        return cursor.lastrowid

    def registrarResponsable(self, idAutoevaluacion, idPrograma):
        # Deja guardado de que programa es la autoevaluacion y quien la creo
        sql = """INSERT INTO responsabilidad
                 (idasignador_FK, idasignado_FK, fechaInicioResp, fechaFinResp,
                  idAutoevaluacion_FK, idPrograma_FK, idCentro_FK, idAreaAsignada_FK)
                 SELECT u.idUsuario, u.idUsuario, NOW(),
                        (SELECT fechaFinAut FROM autoevaluacion WHERE idAutoevaluacion = %s),
                        %s, %s, u.idCentro_FK, u.idArea_FK
                 FROM usuario u
                 WHERE u.idUsuario = %s"""

        try:
            cursor.execute(sql, (idAutoevaluacion, idAutoevaluacion, idPrograma, self.idUsuario))
            database.commit()
            return cursor.rowcount >= 1
        except Exception as e:
            print(e)
            return False

    def eliminar(self, idAutoevaluacion):
        cursor.execute("DELETE FROM autoevaluacion WHERE idAutoevaluacion = %s", (idAutoevaluacion,))
        database.commit()

    def estadoProgramas(self):
        # Por cada programa: su registro calificado mas reciente y su autoevaluacion mas reciente
        sql = """SELECT p.nombreProg,
                        rc.numeroResolucionRC, rc.fechaResolucionRC, rc.fechaVencimientoRC,
                        DATE_ADD(rc.fechaResolucionRC, INTERVAL 30 MONTH) AS fechaAutoevaluacion,
                        a.idAutoevaluacion, a.estadoAut
                 FROM programa p
                 LEFT JOIN registrocalificado rc
                        ON rc.idPrograma_FK = p.idPrograma
                       AND rc.fechaResolucionRC = (SELECT MAX(r2.fechaResolucionRC)
                                                   FROM registrocalificado r2
                                                   WHERE r2.idPrograma_FK = p.idPrograma)
                 LEFT JOIN autoevaluacion a
                        ON a.idAutoevaluacion = GREATEST(
                            IFNULL((SELECT MAX(r.idAutoevaluacion_FK) FROM responsabilidad r
                                    WHERE r.idPrograma_FK = p.idPrograma), 0),
                            IFNULL((SELECT MAX(s.idAutoevaluacion_FK) FROM asignaciondeevidencias s
                                    WHERE s.idPrograma = p.idPrograma), 0))
                 WHERE p.idCentro_FK = %s
                 ORDER BY p.nombreProg"""

        cursor.execute(sql, (self.idCentro,))
        return cursor.fetchall()

    def detalle(self, idAutoevaluacion):
        sql = """SELECT c.idCondiciones, c.nombreCondi, e.idIEvidencias, e.nombreEvidencia,
                        u.nombreUsuario, u.correoSoySenaUsu, asg.estadoAsig, asg.limiteAsig
                 FROM asignaciondeevidencias asg
                 INNER JOIN condiciones c ON c.idCondiciones = asg.idCondicion_FK
                 INNER JOIN evidencias e ON e.idIEvidencias = asg.idIEvidencia_FK
                 INNER JOIN usuario u ON u.idUsuario = asg.idUsuarioasignado_FK
                 INNER JOIN programa p ON p.idPrograma = asg.idPrograma
                 WHERE asg.idAutoevaluacion_FK = %s AND p.idCentro_FK = %s
                 ORDER BY c.idCondiciones, e.idIEvidencias, u.nombreUsuario"""

        cursor.execute(sql, (idAutoevaluacion, self.idCentro))
        return cursor.fetchall()


    def condicionesConConteo(self):
    # Cada condicion con la cantidad de evidencias que trae de la base de datos
        sql = """SELECT c.idCondiciones, c.nombreCondi, COUNT(e.idIEvidencias)
                 FROM condiciones c
                 LEFT JOIN evidencias e ON e.idCondicion_FK = c.idCondiciones
                 GROUP BY c.idCondiciones, c.nombreCondi
                 ORDER BY c.idCondiciones"""
        cursor.execute(sql)
        return cursor.fetchall()

    def evidenciasDeCondicion(self, idCondicion):
        sql = """SELECT idIEvidencias, nombreEvidencia
                 FROM evidencias
                 WHERE idCondicion_FK = %s
                 ORDER BY idIEvidencias"""
        cursor.execute(sql, (idCondicion,))
        return cursor.fetchall()