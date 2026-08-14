# controllers/habitacionController.py
import sys, os
# Importa librerías para manejar rutas del sistema

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
# Agrega la carpeta raíz al path para que Python encuentre los módulos

from database.conexionDB import ConexionDB
# Importa la clase que gestiona la conexión a MySQL

from models.habitacion import Habitacion
# Importa la clase Habitacion para usarla como tipo de dato


class HabitacionController:
    # Clase que contiene todas las operaciones sobre la tabla 'habitaciones'

    def __init__(self):
        self.db = ConexionDB()
        # Al crear el controlador, prepara la conexión con la base de datos


    def agregarHabitacion(self, hab: Habitacion) -> tuple:
        # Recibe un objeto Habitacion y lo inserta en la base de datos

        valido, msg = hab.validar()
        # Verifica que los datos de la habitación sean correctos

        if not valido:
            return False, msg
            # Si los datos fallan la validación, detiene la operación

        try:
            query = """INSERT INTO habitaciones (numero, tipo, precio_noche, capacidad, estado, descripcion)
                       VALUES (%s, %s, %s, %s, %s, %s)"""
            # SQL para insertar una nueva habitación con 6 campos

            cursor = self.db.ejecutarConsulta(query, (
                hab.numero, hab.tipo, hab.precioNoche,
                hab.capacidad, hab.estado, hab.descripcion
            ))
            # Ejecuta el SQL reemplazando los %s con los datos del objeto hab

            return (True, f"Habitación {hab.numero} registrada.") if cursor else (False, "Error.")
            # Si se insertó bien retorna éxito con el número de habitación, sino error

        except Exception as e:
            return False, str(e)
            # Captura cualquier error inesperado y lo retorna como texto


    def obtenerHabitaciones(self) -> list:
        # Retorna la lista de TODAS las habitaciones ordenadas por número
        return self.db.obtenerDatos("SELECT * FROM habitaciones ORDER BY numero")


    def obtenerDisponibles(self) -> list:
        # Retorna solo las habitaciones con estado 'disponible'
        # Se usa en el combo de Reservas para mostrar solo las que se pueden reservar
        return self.db.obtenerDatos(
            "SELECT * FROM habitaciones WHERE estado='disponible' ORDER BY numero"
        )


    def actualizarEstado(self, idHab: int, estado: str) -> tuple:
        # Cambia solo el estado de una habitación (disponible/ocupada/mantenimiento)

        try:
            cursor = self.db.ejecutarConsulta(
                "UPDATE habitaciones SET estado=%s WHERE id=%s", (estado, idHab)
            )
            # SQL que actualiza únicamente la columna estado de esa habitación

            return (True, f"Estado actualizado a '{estado}'.") if cursor else (False, "Error.")
            # Retorna éxito mostrando el nuevo estado, o error si falló

        except Exception as e:
            return False, str(e)


    def actualizarHabitacion(self, hab: Habitacion) -> tuple:
        # Recibe un objeto Habitacion con datos nuevos y actualiza su registro completo

        valido, msg = hab.validar()
        if not valido:
            return False, msg
            # Valida los datos antes de modificar la base de datos

        try:
            query = """UPDATE habitaciones
                       SET numero=%s, tipo=%s, precio_noche=%s, capacidad=%s, estado=%s, descripcion=%s
                       WHERE id=%s"""
            # SQL que actualiza todos los campos de la habitación con ese ID

            cursor = self.db.ejecutarConsulta(query, (
                hab.numero, hab.tipo, hab.precioNoche,
                hab.capacidad, hab.estado, hab.descripcion, hab.idHabitacion
            ))
            # Los datos nuevos van primero y el ID al final para el WHERE

            return (True, "Habitación actualizada.") if cursor else (False, "Error.")

        except Exception as e:
            return False, str(e)


    def eliminarHabitacion(self, idHab: int) -> tuple:
        # Recibe el ID de la habitación y la elimina de la base de datos

        try:
            cursor = self.db.ejecutarConsulta("DELETE FROM habitaciones WHERE id=%s", (idHab,))
            # SQL que elimina únicamente la habitación con ese ID

            return (True, "Habitación eliminada.") if cursor else (False, "Error.")

        except Exception as e:
            return False, str(e)
            # Captura errores, por ejemplo si la habitación tiene reservas asociadas