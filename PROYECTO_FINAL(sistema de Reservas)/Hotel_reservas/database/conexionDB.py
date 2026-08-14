# database/conexionDB.py
import mysql.connector
# Importa el conector oficial de MySQL para Python

from mysql.connector import Error, MySQLConnection
# Error → clase para capturar errores de MySQL
# MySQLConnection → tipo de dato de una conexión (usado por Pylance)

from mysql.connector.pooling import PooledMySQLConnection
# Tipo de dato para conexiones en pool (usado por Pylance para no marcar errores)

import sys, os
# Librerías para manejar rutas del sistema


BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# __file__             → ruta de este archivo (conexionDB.py)
# os.path.dirname(...) → sube a /database
# os.path.join(..,"..") → sube a la carpeta raíz /Hotel_reservas
# os.path.abspath(...)  → convierte a ruta absoluta completa

if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
    # Si la carpeta raíz no está en el path, la agrega en la posición 0
    # Esto permite hacer "from config import DB_CONFIG" desde cualquier archivo


from config import DB_CONFIG
# Importa el diccionario con los datos de conexión (host, user, password, database)


class ConexionDB:
    """Clase singleton para gestionar la conexión a MySQL."""
    # SINGLETON = patrón de diseño que garantiza que solo exista
    # UNA instancia de esta clase en todo el programa

    _instancia = None
    # Variable de clase que almacena la única instancia creada
    # Empieza en None porque aún no se ha creado ninguna


    def __new__(cls):
    # __new__ se ejecuta ANTES de __init__ al crear un objeto
    # Aquí es donde se controla que solo exista una instancia

        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            # Si no existe instancia, crea UNA sola y la guarda

            cls._instancia.conexion = None  # type: ignore
            # Inicializa el atributo conexion en None
            # type: ignore → le dice a Pylance que ignore el aviso de tipo

        return cls._instancia
        # Siempre retorna LA MISMA instancia sin importar cuántas veces
        # se llame a ConexionDB() en el proyecto


    def conectar(self) -> bool:
    # Abre la conexión a MySQL y retorna True si lo logra, False si falla

        try:
            conn = self.conexion  # type: ignore
            # Guarda la conexión actual en variable local para que Pylance no marque error

            if conn is None or not conn.is_connected():
                self.conexion = mysql.connector.connect(**DB_CONFIG)  # type: ignore
                # Si no hay conexión activa, crea una nueva usando los datos de config.py
                # **DB_CONFIG desempaca el diccionario como parámetros individuales

            return True
            # Retorna True indicando que la conexión fue exitosa

        except Error as e:
            print(f"[ConexionDB] Error al conectar: {e}")
            return False
            # Si falla la conexión, muestra el error en consola y retorna False


    def desconectar(self):
    # Cierra la conexión con MySQL de forma segura

        try:
            conn = self.conexion  # type: ignore
            if conn and conn.is_connected():
                conn.close()
                # Solo cierra si la conexión existe y está activa

        except Error as e:
            print(f"[ConexionDB] Error al desconectar: {e}")


    def ejecutarConsulta(self, query: str, params=None):
    # Ejecuta INSERT, UPDATE o DELETE
    # Retorna el cursor si tuvo éxito, o None si falló

        try:
            conn = self.conexion  # type: ignore
            cursor = conn.cursor()
            # Crea un cursor → objeto que permite enviar comandos SQL a MySQL

            cursor.execute(query, params or ())
            # Ejecuta el SQL — si params es None usa () como tupla vacía

            conn.commit()
            # Confirma los cambios en la base de datos (sin commit no se guardan)

            return cursor
            # Retorna el cursor para verificar si la operación fue exitosa

        except Error as e:
            print(f"[ConexionDB] Error en consulta: {e}")
            self.conexion.rollback()  # type: ignore
            # Si hubo error, revierte los cambios para no dejar datos a medias
            return None


    def obtenerDatos(self, query: str, params=None) -> list:
    # Ejecuta un SELECT y retorna TODOS los resultados como lista de diccionarios

        try:
            conn = self.conexion  # type: ignore
            cursor = conn.cursor(dictionary=True)
            # dictionary=True → cada fila se retorna como dict en vez de tupla
            # Ej: {"id": 1, "nombre": "Carlos"} en lugar de (1, "Carlos")

            cursor.execute(query, params or ())
            # Ejecuta el SELECT con los parámetros dados

            return cursor.fetchall()
            # fetchall() → trae TODOS los registros del resultado

        except Error as e:
            print(f"[ConexionDB] Error al obtener datos: {e}")
            return []
            # Si falla retorna lista vacía para no romper los bucles que la usan


    def obtenerUnDato(self, query: str, params=None):
    # Ejecuta un SELECT y retorna solo UN registro como diccionario o None

        try:
            conn = self.conexion  # type: ignore
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params or ())

            return cursor.fetchone()
            # fetchone() → trae solo el PRIMER registro del resultado
            # Retorna None si no encontró nada

        except Error as e:
            print(f"[ConexionDB] Error: {e}")
            return None