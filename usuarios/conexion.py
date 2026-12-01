import mysql.connector

def conectar():

    database = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="evaluacionsindatos_nv4",
        port=3306,
        autocommit=True
    )

    cursor = database.cursor(buffered=True)
    return [database, cursor]