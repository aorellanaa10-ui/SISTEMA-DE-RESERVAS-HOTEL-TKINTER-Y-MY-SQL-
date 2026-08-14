# models/habitacion.py


class Habitacion:
    """Modelo de datos para una habitación del hotel."""
    # Solo contiene datos y validaciones — no toca la base de datos


    TIPOS_VALIDOS   = ("Simple", "Doble", "Suite", "Familiar")
    # Constante de clase — lista fija de tipos permitidos
    # Se usa en el Combobox de frameHabitaciones para mostrar las opciones
    # Al ser constante de clase se accede como Habitacion.TIPOS_VALIDOS

    ESTADOS_VALIDOS = ("disponible", "ocupada", "mantenimiento")
    # Constante de clase — estados permitidos para una habitación
    # Se usa en el Combobox de estado en frameHabitaciones


    def __init__(self, numero: str, tipo: str, precioNoche: float,
                 capacidad: int = 1, estado: str = "disponible",
                 descripcion: str = "", idHabitacion: int = None):
    # Constructor con los datos de la habitación
    # capacidad, estado, descripcion e idHabitacion son opcionales

        self.idHabitacion = idHabitacion
        # ID de la habitación — None si es nueva, número si ya existe en BD

        self.numero = numero.strip().upper()
        # .strip() elimina espacios — .upper() convierte a mayúsculas
        # Ej: " 101 " → "101", "suite a" → "SUITE A"

        self.tipo = tipo
        # Tipo de habitación: Simple, Doble, Suite o Familiar

        self.precioNoche = float(precioNoche)
        # Convierte a decimal por si llega como string desde el Entry
        # Ej: "45" → 45.0

        self.capacidad = int(capacidad)
        # Convierte a entero por si llega como string desde el Entry
        # Ej: "2" → 2

        self.estado = estado
        # Estado actual: "disponible", "ocupada" o "mantenimiento"

        self.descripcion = descripcion.strip()
        # Elimina espacios al inicio y al final de la descripción


    def validar(self) -> tuple:
    # Verifica que los datos obligatorios sean correctos
    # Retorna (True, "OK") si todo está bien, o (False, "mensaje") si hay error

        if not self.numero:
            return False, "El número de habitación es obligatorio."
        # Si el número está vacío después del .strip(), falla

        try:
            if int(self.numero) > 750:
                return False, "El número de habitación no puede ser mayor a 750."
            if int(self.numero) <= 0:
                return False, "El número de habitación debe ser mayor a 0."
        except ValueError:
            return False, "El número de habitación solo debe contener dígitos."

        if self.tipo not in self.TIPOS_VALIDOS:
            return False, f"Tipo inválido. Opciones: {self.TIPOS_VALIDOS}"
        # Verifica que el tipo sea uno de los 4 permitidos en TIPOS_VALIDOS
        # Aunque el Combobox ya lo restringe, esta validación es un respaldo extra

        if self.precioNoche <= 0:
            return False, "El precio por noche debe ser mayor a 0."
        # El precio debe ser un número positivo mayor a cero

        return True, "OK"
        # Si pasó todas las validaciones, retorna éxito


    def __str__(self):
    # Define cómo se muestra el objeto si se imprime con print()
    # Ejemplo: "Hab. 101 | Simple | $45.00/noche | disponible"

        return f"Hab. {self.numero} | {self.tipo} | ${self.precioNoche:.2f}/noche | {self.estado}"
        # :.2f → formatea el precio con exactamente 2 decimales