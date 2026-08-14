# controllers/reservaController.py
import sys, os
# Importa librerías para manejar rutas del sistema

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
# Agrega la carpeta raíz al path para encontrar los módulos

from database.conexionDB import ConexionDB
# Importa la clase que gestiona la conexión a MySQL

from models.reserva import Reserva
# Importa la clase Reserva para usarla como tipo de dato


class ReservaController:
    # Clase que contiene todas las operaciones sobre la tabla 'reservas'

    def __init__(self):
        self.db = ConexionDB()
        # Prepara la conexión con la base de datos al crear el controlador


    def crearReserva(self, reserva: Reserva) -> tuple:
        # Recibe un objeto Reserva y lo inserta en la base de datos

        valido, msg = reserva.validar()
        if not valido:
            return False, msg
            # Si las fechas o datos son incorrectos, detiene la operación

        try:
            solapada = self.db.obtenerUnDato("""
                SELECT id FROM reservas
                WHERE habitacion_id = %s AND estado = 'activa'
                  AND NOT (fecha_salida <= %s OR fecha_entrada >= %s)
            """, (reserva.habitacionId, reserva.fechaEntrada, reserva.fechaSalida))
            # Busca si ya existe una reserva activa en esa habitación
            # que se cruce con las fechas que se quieren reservar
            # La lógica NOT(...) detecta cualquier solapamiento de fechas

            if solapada:
                return False, "La habitación no está disponible en esas fechas."
                # Si hay cruce de fechas, cancela la operación con un aviso

            query = """INSERT INTO reservas
                       (cliente_id, habitacion_id, fecha_entrada, fecha_salida, noches, total, observaciones)
                       VALUES (%s, %s, %s, %s, %s, %s, %s)"""
            # SQL para insertar la nueva reserva con todos sus datos

            cursor = self.db.ejecutarConsulta(query, (
                reserva.clienteId, reserva.habitacionId,
                reserva.fechaEntrada, reserva.fechaSalida,
                reserva.noches, reserva.total, reserva.observaciones
            ))
            # Ejecuta el SQL reemplazando los %s con los datos de la reserva

            if cursor:
                self.db.ejecutarConsulta(
                    "UPDATE habitaciones SET estado='ocupada' WHERE id=%s",
                    (reserva.habitacionId,)
                )
                # Si la reserva se creó, cambia el estado de la habitación
                # de 'disponible' a 'ocupada' automáticamente

                return True, f"Reserva creada. Total: ${reserva.total:.2f}"
                # Retorna éxito mostrando el total calculado con 2 decimales

            return False, "Error al crear la reserva."
            # Si el cursor es None, algo falló en la inserción

        except Exception as e:
            return False, str(e)
            # Captura cualquier error inesperado


    def obtenerReservas(self) -> list:
        # Retorna todas las reservas con datos del cliente y habitación combinados
        return self.db.obtenerDatos("""
            SELECT r.id, CONCAT(c.nombre,' ',c.apellido) AS cliente,
            # CONCAT une nombre y apellido en un solo campo llamado 'cliente'

                   c.cedula, h.numero AS habitacion, h.tipo,
                   # Trae la cédula del cliente y el número/tipo de habitación

                   r.fecha_entrada, r.fecha_salida, r.noches,
                   r.total, r.estado, r.observaciones,
                   r.cliente_id, r.habitacion_id
                   # Trae todos los campos de la reserva

            FROM reservas r
            JOIN clientes     c ON r.cliente_id    = c.id
            JOIN habitaciones h ON r.habitacion_id = h.id
            # JOIN une las 3 tablas usando las llaves foráneas
            # r=reservas, c=clientes, h=habitaciones

            ORDER BY r.fecha_entrada DESC
            # Ordena del más reciente al más antiguo
        """)


    def obtenerPorId(self, idReserva: int):
        # Busca y retorna UNA reserva específica por su ID con datos completos
        return self.db.obtenerUnDato("""
            SELECT r.id, CONCAT(c.nombre,' ',c.apellido) AS cliente,
                   c.cedula, h.numero AS habitacion, h.tipo,
                   r.fecha_entrada, r.fecha_salida, r.noches,
                   r.total, r.estado, r.observaciones,
                   r.cliente_id, r.habitacion_id
            FROM reservas r
            JOIN clientes     c ON r.cliente_id    = c.id
            JOIN habitaciones h ON r.habitacion_id = h.id
            WHERE r.id = %s
        """, (idReserva,))
        # Hace JOIN completo como obtenerReservas() para tener todos los datos


    def cancelarReserva(self, idReserva: int, idHabitacion: int) -> tuple:
        # Recibe el ID de la reserva y el ID de la habitación

        try:
            self.db.ejecutarConsulta(
                "UPDATE reservas SET estado='cancelada' WHERE id=%s", (idReserva,)
            )
            # Cambia el estado de la reserva a 'cancelada'

            self.db.ejecutarConsulta(
                "UPDATE habitaciones SET estado='disponible' WHERE id=%s", (idHabitacion,)
            )
            # Libera la habitación cambiándola a 'disponible' de nuevo

            return True, "Reserva cancelada correctamente."

        except Exception as e:
            return False, str(e)


    def completarReserva(self, idReserva: int, idHabitacion: int) -> tuple:
        # Marca una reserva como completada cuando el cliente hace checkout

        try:
            self.db.ejecutarConsulta(
                "UPDATE reservas SET estado='completada' WHERE id=%s", (idReserva,)
            )
            # Cambia el estado de la reserva a 'completada'

            self.db.ejecutarConsulta(
                "UPDATE habitaciones SET estado='disponible' WHERE id=%s", (idHabitacion,)
            )
            # Libera la habitación igual que al cancelar

            return True, "Reserva marcada como completada."



        except Exception as e:
            return False, str(e)
            # Captura cualquier error inesperado en las dos operaciones