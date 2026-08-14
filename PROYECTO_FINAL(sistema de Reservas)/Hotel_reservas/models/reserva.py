# models/reserva.py
from datetime import date
# Importa el tipo date para manejar fechas sin hora


class Reserva:
    """Modelo de datos para una reserva."""
    # Solo contiene datos y lógica de cálculo — no toca la base de datos


    ESTADOS_VALIDOS = ("activa", "completada", "cancelada")
    # Constante de clase con los 3 estados posibles de una reserva


    def __init__(self, clienteId: int, habitacionId: int,
                 fechaEntrada: date, fechaSalida: date,
                 total: float = 0.0, estado: str = "activa",
                 observaciones: str = "", idReserva: int = None):
    # Constructor con los datos de la reserva
    # total, estado, observaciones e idReserva son opcionales

        self.idReserva    = idReserva
        # ID de la reserva — None si es nueva, número si ya existe en BD

        self.clienteId    = clienteId
        # ID del cliente que hace la reserva (llave foránea → tabla clientes)

        self.habitacionId = habitacionId
        # ID de la habitación reservada (llave foránea → tabla habitaciones)

        self.fechaEntrada = fechaEntrada
        # Objeto date con la fecha de llegada del cliente

        self.fechaSalida  = fechaSalida
        # Objeto date con la fecha de salida del cliente

        self.observaciones = observaciones.strip()
        # Notas opcionales de la reserva — elimina espacios

        self.estado = estado
        # Estado de la reserva — por defecto "activa" al crearla

        delta = (self.fechaSalida - self.fechaEntrada)
        # Resta las dos fechas → retorna un objeto timedelta con la diferencia

        self.noches = max(delta.days, 0)
        # .days → extrae el número de días de la diferencia
        # max(..., 0) → evita valores negativos si la salida es antes de entrada

        self.total = total if total > 0 else 0.0
        # Si ya viene un total calculado lo guarda, sino lo deja en 0.0
        # Se calcula después llamando a calcularTotal()


    def validar(self) -> tuple:
    # Verifica que los datos de la reserva sean correctos antes de guardar

        if not self.clienteId or not self.habitacionId:
            return False, "Debe seleccionar un cliente y una habitación."
        # Verifica que ambos IDs tengan valor (no sean None ni 0)

        if self.fechaEntrada >= self.fechaSalida:
            return False, "La fecha de salida debe ser posterior a la de entrada."
        # La salida debe ser estrictamente mayor que la entrada

        if self.noches < 1:
            return False, "La reserva debe tener al menos 1 noche."
        # Evita reservas de 0 noches (entrada y salida el mismo día)

        return True, "OK"
        # Si pasó todas las validaciones, retorna éxito


    def calcularTotal(self, precioNoche: float):
    # Multiplica las noches por el precio para obtener el total a pagar

        self.total = self.noches * precioNoche
        # Ej: 3 noches × $45.00 = $135.00

        return self.total
        # Retorna el total para usarlo si se necesita directamente


    def __str__(self):
    # Define cómo se muestra el objeto si se imprime con print()
    # Ejemplo: "Reserva #5 | Entrada: 2026-04-20 | Salida: 2026-04-23 | Total: $135.00"

        return (f"Reserva #{self.idReserva} | "
                f"Entrada: {self.fechaEntrada} | "
                f"Salida: {self.fechaSalida} | "
                f"Total: ${self.total:.2f}")
        # :.2f → formatea el total con 2 decimales exactos