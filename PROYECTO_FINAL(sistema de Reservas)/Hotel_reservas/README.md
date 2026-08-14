# Hotel_Reservas — Sistema de Reservas

Descripción
-----------
Sistema de escritorio escrito en Python (Tkinter) para gestionar clientes, habitaciones y reservas de un hotel pequeño. Permite crear, cancelar y completar reservas; generar reportes y comprobantes en `.txt` y `.pdf`; y administrar el estado de las habitaciones.

Estructura principal
--------------------
- `main.py`: punto de entrada; muestra la ventana de login y la ventana principal.
- `config.py`: configuración de conexión a la base de datos y credenciales de ejemplo (NO guardar contraseñas en el repositorio).
- `database/conexionDB.py`: clase singleton para conexión a MySQL con métodos `conectar`, `desconectar`, `ejecutarConsulta`, `obtenerDatos` y `obtenerUnDato`.
- `controllers/`: lógica de negocio y operaciones CRUD (clientes, habitaciones, reservas).
- `models/`: modelos de dominio (`Reserva`, `Cliente`, `Habitacion`) con validaciones.
- `gui/`: interfaces Tkinter (frames para clientes, habitaciones, reservas, login y ventana principal).
- `utils/manejadorArchivos.py`: generación de reportes `.txt` y `.pdf` (usa `reportlab` si está instalado).

Dependencias
------------
Las dependencias básicas están en `requirements.txt`. Instálalas en un entorno virtual:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Configuración y ejecución
-------------------------
1. Configura la base de datos MySQL: crea la base `hotel_reservas` y las tablas necesarias (clientes, habitaciones, reservas). Asegúrate de tener un usuario con permisos y actualizar las credenciales.
2. Por seguridad, no dejes contraseñas en `config.py`. En su lugar exporta variables de entorno o usa un archivo `.env` y `python-dotenv`.
3. Ejecuta la aplicación:

```bash
python Hotel_reservas\main.py
```

Seguridad y buenas prácticas
----------------------------
- Mover `DB_CONFIG` fuera del repositorio (variables de entorno o `.env`).
- Almacenar contraseñas de usuarios en la base de datos con hashing (`bcrypt` o `passlib`).
- Validar y sanitizar todas las entradas del GUI (fechas, números, textos).
- Añadir logging y manejo de excepciones centralizado.

Siguientes mejoras recomendadas
-------------------------------
- Añadir `requirements.txt` y `README.md` (hecho).
- Reemplazar `config.py` con lectura desde variables de entorno.
- Validación de fechas con `datetime.strptime` o integrar un datepicker en la GUI.
- Pruebas unitarias para modelos y controladores (usar `pytest`).
- Considerar un pool de conexiones si la app se vuelve multiusuario.

Contacto
--------
Proyecto entregado por Steven Orellana. Para dudas o mejoras, puedo ayudarte a implementar cualquiera de las recomendaciones anteriores.

-----------------------
Credenciales del sistema 
-----------------------
USUARIO_SISTEMA   = "steven"       
CONTRASENA_SISTEMA = "steven123"     