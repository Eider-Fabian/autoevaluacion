import usuarios.conexion as conexion

connect = conexion.conectar()
database = connect[0]
cursor = connect[1]

class Programa:

    def __init__(self, nombre, modalidad, idCentro):
        self.nombre = nombre
        self.modalidad = modalidad
        self.idCentro = idCentro

    def registrar(self):
        # La direccion nacional se toma del centro
        sql = """INSERT INTO programa (nombreProg, modalidadProg, idDireccion_FK, idCentro_FK)
                 SELECT %s, %s, c.idDireccionNacional_FK, c.idCentro
                 FROM centro c
                 WHERE c.idCentro = %s"""

        datos = (self.nombre, self.modalidad, self.idCentro)

        try:
            cursor.execute(sql, datos)
            database.commit()
            result = [cursor.rowcount, self]
        except Exception as e:
            print(e)
            result = [0, self]

        return result

    def listar(self):
        sql = """SELECT idPrograma, nombreProg, modalidadProg
                 FROM programa
                 WHERE idCentro_FK = %s"""

        cursor.execute(sql, (self.idCentro,))
        return cursor.fetchall()

    def buscarPrograma(self, nombre):
        sql = "SELECT idPrograma FROM programa WHERE nombreProg = %s AND idCentro_FK = %s"
        cursor.execute(sql, (nombre, self.idCentro))
        fila = cursor.fetchone()
        return fila[0] if fila else None

    def agregarRegistroCalificado(self, idPrograma, resolucion, fechaResolucion):
        # El vencimiento es 7 años despues de la fecha de la resolucion
        sql = """INSERT INTO registrocalificado
                 (idPrograma_FK, numeroResolucionRC, fechaResolucionRC, fechaVencimientoRC)
                 VALUES (%s, %s, %s, DATE_ADD(%s, INTERVAL 7 YEAR))"""

        datos = (idPrograma, resolucion, fechaResolucion, fechaResolucion)

        try:
            cursor.execute(sql, datos)
            database.commit()
            return cursor.rowcount
        except Exception as e:
            print(e)
            return 0

    def estadoRegistros(self):
        # La autoevaluacion se hace a los 30 meses (2 años y medio) de la resolucion
        sql = """SELECT p.nombreProg, rc.numeroResolucionRC, rc.fechaResolucionRC,
                        rc.fechaVencimientoRC,
                        DATE_ADD(rc.fechaResolucionRC, INTERVAL 30 MONTH) AS fechaAutoevaluacion
                 FROM registrocalificado rc
                 INNER JOIN programa p ON p.idPrograma = rc.idPrograma_FK
                 WHERE p.idCentro_FK = %s
                   AND rc.fechaResolucionRC = (SELECT MAX(r2.fechaResolucionRC)
                                               FROM registrocalificado r2
                                               WHERE r2.idPrograma_FK = rc.idPrograma_FK)
                 ORDER BY p.nombreProg"""

        cursor.execute(sql, (self.idCentro,))
        return cursor.fetchall()

    def listarConRegistro(self):
        # Programas del centro y su registro calificado mas reciente (si lo tienen)
        sql = """SELECT p.idPrograma, p.nombreProg, rc.numeroResolucionRC
                 FROM programa p
                 LEFT JOIN registrocalificado rc ON rc.idPrograma_FK = p.idPrograma
                      AND rc.fechaResolucionRC = (SELECT MAX(r2.fechaResolucionRC)
                                                  FROM registrocalificado r2
                                                  WHERE r2.idPrograma_FK = p.idPrograma)
                 WHERE p.idCentro_FK = %s
                 ORDER BY p.nombreProg"""

        cursor.execute(sql, (self.idCentro,))
        return cursor.fetchall()

    def listarFiltrado(self, conRegistro=None, conAutoevaluacion=None):
       # None = no filtrar, True = que si tenga, False = que no tenga
       sql = """SELECT p.idPrograma, p.nombreProg, rc.numeroResolucionRC
                FROM programa p
                LEFT JOIN registrocalificado rc ON rc.idPrograma_FK = p.idPrograma
                     AND rc.fechaResolucionRC = (SELECT MAX(r2.fechaResolucionRC)
                                                 FROM registrocalificado r2
                                                 WHERE r2.idPrograma_FK = p.idPrograma)
                WHERE p.idCentro_FK = %s"""
       if conRegistro is True:
           sql += " AND rc.numeroResolucionRC IS NOT NULL"
       elif conRegistro is False:
           sql += " AND rc.numeroResolucionRC IS NULL"
       if conAutoevaluacion is True:
           sql += " AND EXISTS (SELECT 1 FROM responsabilidad r WHERE r.idPrograma_FK = p.idPrograma)"
       elif conAutoevaluacion is False:
           sql += " AND NOT EXISTS (SELECT 1 FROM responsabilidad r WHERE r.idPrograma_FK = p.idPrograma)"
       sql += " ORDER BY p.nombreProg"
       cursor.execute(sql, (self.idCentro,))
       return cursor.fetchall()
    
    def fechasRegistro(self, idPrograma):
        # Lee las fechas que la base calcula sola a partir de la fecha de inicio
        sql = """SELECT fechaRenovacionRC, fechaPrimeraAutoRC, fechaSegundaAutoRC
                 FROM registrocalificado
                 WHERE idPrograma_FK = %s
                 ORDER BY idRegistroCal DESC
                 LIMIT 1"""

        cursor.execute(sql, (idPrograma,))
        return cursor.fetchone()

    def listarTodos(self):
        # Programas de todos los centros (para Calidad General)
        sql = """SELECT p.nombreProg, p.modalidadProg, c.nombreCe
                 FROM programa p
                 INNER JOIN centro c ON c.idCentro = p.idCentro_FK
                 ORDER BY c.nombreCe, p.nombreProg"""

        cursor.execute(sql)
        return cursor.fetchall()

    def listarCentros(self):
        cursor.execute("SELECT idCentro, nombreCe FROM centro ORDER BY idCentro")
        return cursor.fetchall()

    def registrarSoloNombre(self):
        # La direccion general solo registra el nombre (catalogo nacional, sin centro ni modalidad)
        sql = """INSERT INTO programa (nombreProg)
                 SELECT %s FROM DUAL
                 WHERE NOT EXISTS (SELECT 1 FROM programa
                                   WHERE nombreProg = %s AND idCentro_FK IS NULL)"""

        try:
            cursor.execute(sql, (self.nombre, self.nombre))
            database.commit()
            result = [cursor.rowcount, self]
        except Exception as e:
            print(e)
            result = [0, self]

        return result

    def listarSinCentro(self):
        # Programas del catalogo nacional que mi centro todavia no tiene
        sql = """SELECT p.idPrograma, p.nombreProg
                 FROM programa p
                 WHERE p.idCentro_FK IS NULL
                   AND NOT EXISTS (SELECT 1 FROM programa q
                                   WHERE q.nombreProg = p.nombreProg AND q.idCentro_FK = %s)
                 ORDER BY p.nombreProg"""

        cursor.execute(sql, (self.idCentro,))
        return cursor.fetchall()

    def tomarPrograma(self, idPrograma, modalidad):
        # Crea el programa en mi centro a partir del catalogo nacional (el catalogo queda disponible para otros centros)
        sql = """INSERT INTO programa (nombreProg, modalidadProg, idDireccion_FK, idCentro_FK)
                 SELECT p.nombreProg, %s, c.idDireccionNacional_FK, c.idCentro
                 FROM programa p
                 INNER JOIN centro c ON c.idCentro = %s
                 WHERE p.idPrograma = %s AND p.idCentro_FK IS NULL"""

        try:
            cursor.execute(sql, (modalidad, self.idCentro, idPrograma))
            database.commit()
            return cursor.rowcount
        except Exception as e:
            print(e)
            return 0

    def listarTodos(self):
        # Programas de todos los centros (para Calidad General), incluido el catalogo nacional
        sql = """SELECT p.nombreProg, p.modalidadProg, IFNULL(c.nombreCe, 'Catalogo nacional (sin centro)')
                 FROM programa p
                 LEFT JOIN centro c ON c.idCentro = p.idCentro_FK
                 ORDER BY c.nombreCe, p.nombreProg"""

        cursor.execute(sql)
        return cursor.fetchall()

    