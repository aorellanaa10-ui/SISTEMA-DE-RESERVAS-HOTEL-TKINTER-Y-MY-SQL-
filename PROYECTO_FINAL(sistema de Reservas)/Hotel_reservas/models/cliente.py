# models/cliente.py


class Cliente:
    """Modelo de datos para un cliente del hotel (camelCase)."""
    # Esta clase representa un cliente como objeto Python
    # Solo contiene datos y validaciones — no toca la base de datos


    def __init__(self, nombre: str, apellido: str, cedula: str,
                 telefono: str = "", email: str = "", idCliente: int = None):
    # Constructor que recibe los datos del cliente
    # telefono, email e idCliente son opcionales (tienen valor por defecto)
    # idCliente=None porque al crear uno nuevo aún no tiene ID asignado por MySQL

        self.idCliente = idCliente
        # Guarda el ID del cliente (None si es nuevo, número si ya existe en BD)

        self.nombre = nombre.strip().title()
        # .strip() → elimina espacios al inicio y al final
        # .title() → convierte a formato título: "carlos" → "Carlos"

        self.apellido = apellido.strip().title()
        # Mismo tratamiento que nombre

        self.cedula = cedula.strip()
        # Solo elimina espacios — no cambia mayúsculas/minúsculas

        self.telefono = telefono.strip()
        # Elimina espacios del teléfono

        self.email = email.strip().lower()
        # .lower() → convierte a minúsculas: "Carlos@Gmail.COM" → "carlos@gmail.com"


    def validar(self) -> tuple:
        if not self.nombre:
            return False, "El nombre es obligatorio."
        if not self.apellido:
            return False, "El apellido es obligatorio."
        if not self.cedula or len(self.cedula) < 8:
            return False, "La cédula debe tener al menos 8 caracteres."
        
        if len(self.cedula) < 8:
            return False, "La cédula debe tener al menos 8 dígitos."
        if len(self.cedula) > 10:
            return False, "La cédula no puede tener más de 10 dígitos."

    # ──  validación numérica ────────────────────────────────────────
        if not self.cedula.isdigit():
            return False, "La cédula solo debe contener números."
        if self.telefono and not self.telefono.isdigit():
            return False, "El teléfono solo debe contener números."
        if len(self.telefono) > 10:
            return False, "El teléfono no puede tener más de 10 dígitos."
        return True, "OK"


    def __str__(self):
    # Define cómo se muestra el objeto si se imprime con print()
    # Ejemplo: print(cliente) → "Carlos Pérez | Cédula: 0912345678"

        return f"{self.nombre} {self.apellido} | Cédula: {self.cedula}"