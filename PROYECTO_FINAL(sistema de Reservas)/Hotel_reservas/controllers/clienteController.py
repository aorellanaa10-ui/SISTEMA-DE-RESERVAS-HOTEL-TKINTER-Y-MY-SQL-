# controllers/clienteController.py
import sys, os
# Importa librerías para manejar rutas del sistema

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
# Agrega la carpeta raíz del proyecto al path para encontrar los módulos

from database.conexionDB import ConexionDB
# Importa la clase que conecta con MySQL

from models.cliente import Cliente
# Importa la clase Cliente para usarla como tipo de dato


class ClienteController:
    # Clase que contiene todas las operaciones de la tabla clientes

    def __init__(self):
        self.db = ConexionDB()
        # Al crear el controlador, conecta automáticamente con la base de datos


    def agregarCliente(self, cliente: Cliente) -> tuple:
        # Recibe un objeto Cliente y lo inserta en la base de datos

        valido, msg = cliente.validar()
        # Verifica que los datos del cliente sean correctos

        if not valido:
            return False, msg
            # Si hay error en los datos, detiene la operación y avisa

        try:
            query = """INSERT INTO clientes (nombre, apellido, cedula, telefono, email)
                       VALUES (%s, %s, %s, %s, %s)"""
            # SQL para insertar un nuevo cliente — los %s son los valores reales

            cursor = self.db.ejecutarConsulta(query, (
                cliente.nombre, cliente.apellido, cliente.cedula,
                cliente.telefono, cliente.email
            ))
            # Ejecuta el SQL reemplazando los %s con los datos del cliente

            if cursor:
                return True, f"Cliente '{cliente.nombre} {cliente.apellido}' registrado."
                # Si se insertó bien, retorna éxito con el nombre del cliente

            return False, "Error al registrar el cliente."
            # Si no se insertó, retorna error

        except Exception as e:
            return False, str(e)
            # Captura cualquier error inesperado y lo retorna como texto


    def obtenerClientes(self) -> list:
        # Retorna la lista de todos los clientes ordenados alfabéticamente
        return self.db.obtenerDatos("SELECT * FROM clientes ORDER BY apellido, nombre")


    def buscarPorCedula(self, cedula: str):
        # Busca y retorna UN cliente por su número de cédula exacto
        return self.db.obtenerUnDato("SELECT * FROM clientes WHERE cedula = %s", (cedula,))


    def buscarPorNombre(self, texto: str) -> list:
        like = f"%{texto}%"
        # El % significa "cualquier cosa" — busca texto en cualquier posición

        return self.db.obtenerDatos(
            "SELECT * FROM clientes WHERE nombre LIKE %s OR apellido LIKE %s OR cedula LIKE %s",
            (like, like, like)
        )
        # Busca el texto en nombre, apellido o cédula al mismo tiempo


    def actualizarCliente(self, cliente: Cliente) -> tuple:
        # Recibe un objeto Cliente con datos nuevos y actualiza su registro

        valido, msg = cliente.validar()
        if not valido:
            return False, msg
            # Valida antes de modificar la base de datos

        try:
            query = """UPDATE clientes
                       SET nombre=%s, apellido=%s, cedula=%s, telefono=%s, email=%s
                       WHERE id=%s"""
            # SQL que actualiza solo el cliente con ese ID específico

            cursor = self.db.ejecutarConsulta(query, (
                cliente.nombre, cliente.apellido, cliente.cedula,
                cliente.telefono, cliente.email, cliente.idCliente
            ))
            # Ejecuta el SQL con los nuevos datos + el ID del cliente al final

            return (True, "Cliente actualizado.") if cursor else (False, "Error al actualizar.")
            # Retorna éxito o error según el resultado


        except Exception as e:
            return False, str(e)


    def eliminarCliente(self, idCliente: int) -> tuple:
        # Recibe el ID del cliente y lo elimina de la base de datos

        try:
            cursor = self.db.ejecutarConsulta("DELETE FROM clientes WHERE id=%s", (idCliente,))
            # SQL que elimina únicamente el cliente con ese ID

            return (True, "Cliente eliminado.") if cursor else (False, "Error al eliminar.")
            # Retorna éxito o error según el resultado

        except Exception as e:
            return False, str(e)
            # Captura errores, por ejemplo si el cliente tiene reservas activas