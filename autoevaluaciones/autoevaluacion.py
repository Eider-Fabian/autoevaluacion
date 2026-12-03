import usuarios.conexion as conexion

connect = conexion.conectar()
database = connect[0]
cursor = connect[1]

class Autoevaluacion:

    def __init__(self, idCentro, idUsuario):
        self.idCentro = idCentro
        self.idUsuario = idUsuario   # quien crea y asigna (el usuario que inicio sesion)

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

    def programaDeAutoevaluacion(self, idAutoevaluacion):
        sql = """SELECT COALESCE(
                     (SELECT MAX(r.idPrograma_FK) FROM responsabilidad r WHERE r.idAutoevaluacion_FK = %s),
                     (SELECT MAX(s.idPrograma) FROM asignaciondeevidencias s WHERE s.idAutoevaluacion_FK = %s))"""
        cursor.execute(sql, (idAutoevaluacion, idAutoevaluacion))
        fila = cursor.fetchone()
        return fila[0] if fila else None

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

    def evidenciasDeCondicion(self, idCondicion, idAutoevaluacion):
        # Cada evidencia con cuantas personas la tienen asignada en esta autoevaluacion
        sql = """SELECT e.idIEvidencias, e.nombreEvidencia,
                        (SELECT COUNT(*) FROM asignaciondeevidencias s
                         WHERE s.idIEvidencia_FK = e.idIEvidencias
                           AND s.idAutoevaluacion_FK = %s) AS personas
                 FROM evidencias e
                 WHERE e.idCondicion_FK = %s
                 ORDER BY e.idIEvidencias"""
        cursor.execute(sql, (idAutoevaluacion, idCondicion))
        return cursor.fetchall()

    def personasAsignadas(self, idAutoevaluacion, idEvidencia):
        sql = """SELECT COUNT(*) FROM asignaciondeevidencias
                 WHERE idAutoevaluacion_FK = %s AND idIEvidencia_FK = %s"""
        cursor.execute(sql, (idAutoevaluacion, idEvidencia))
        return cursor.fetchone()[0]

    def listarRoles(self):
        cursor.execute("SELECT idRol, nombreRol FROM rol ORDER BY idRol")
        return cursor.fetchall()

    def personasDelRol(self, idRol):
        # Personas activas de ese rol en el centro, con su area
        sql = """SELECT u.idUsuario, u.nombreUsuario, IFNULL(ar.nombreArea, 'sin area'), u.idArea_FK
                 FROM usuario u
                 LEFT JOIN area ar ON ar.idArea = u.idArea_FK
                 WHERE u.idRol_FK = %s AND u.idCentro_FK = %s AND u.estadoUsu = 'Activo'
                 ORDER BY ar.nombreArea, u.nombreUsuario"""
        cursor.execute(sql, (idRol, self.idCentro))
        return cursor.fetchall()

    def asignarEvidencia(self, idAutoevaluacion, idPrograma, idEvidencia, idAsignado):
        # Una asignacion para una persona. Devuelve el id de la asignacion (0 si fallo)
        # El area es la guardada para la autoevaluacion (o la de quien la crea)
        sql = """INSERT INTO asignaciondeevidencias
                 (IdUsuarioasignador_FK, idUsuarioasignado_FK, idIEvidencia_FK, idCondicion_FK,
                  idArea_FK, idPrograma, InicioAsig, limiteAsig, estadoAsig, idAutoevaluacion_FK)
                 SELECT %s, %s, e.idIEvidencias, e.idCondicion_FK,
                        COALESCE((SELECT r.idAreaAsignada_FK FROM responsabilidad r
                                  WHERE r.idAutoevaluacion_FK = %s LIMIT 1), cal.idArea_FK),
                        %s, CURDATE(),
                        (SELECT DATE(a.fechaFinAut) FROM autoevaluacion a WHERE a.idAutoevaluacion = %s),
                        'Asignado', %s
                 FROM evidencias e
                 INNER JOIN usuario cal ON cal.idUsuario = %s
                 WHERE e.idIEvidencias = %s"""

        datos = (self.idUsuario, idAsignado, idAutoevaluacion, idPrograma,
                 idAutoevaluacion, idAutoevaluacion, self.idUsuario, idEvidencia)

        try:
            cursor.execute(sql, datos)
            database.commit()
            return cursor.lastrowid if cursor.rowcount >= 1 else 0
        except Exception as e:
            print(e)
            return 0

    def guardarDocumento(self, idAutoevaluacion, idEvidencia, idAsignacion, nombreArchivo, tipo, ruta):
        sql = """INSERT INTO evidenciasdocumentales
                 (idEvidencia_FK, nombreArchivo, tipoEvidencia, rutaArchivo, fechaCarga,
                  idAutoevaluacion, idUsuarioasignado_FK)
                 VALUES (%s, %s, %s, %s, NOW(), %s, %s)"""

        try:
            cursor.execute(sql, (idEvidencia, nombreArchivo, tipo, ruta, idAutoevaluacion, idAsignacion))
            database.commit()
            return cursor.rowcount >= 1
        except Exception as e:
            print(e)
            return False

    def buscarUsuario(self, correo):
    # Persona activa del centro a partir de su correo
        sql = """SELECT idUsuario, nombreUsuario FROM usuario
                 WHERE correoSoySenaUsu = %s AND idCentro_FK = %s AND estadoUsu = 'Activo'"""
        cursor.execute(sql, (correo, self.idCentro))
        return cursor.fetchone()