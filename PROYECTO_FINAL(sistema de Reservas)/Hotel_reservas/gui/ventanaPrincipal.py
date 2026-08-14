# gui/ventanaPrincipal.py
import tkinter as tk
# Importa la librería principal de Tkinter para crear la ventana

from tkinter import ttk, messagebox
# ttk → widgets mejorados (Notebook para las pestañas, Style para los colores)
# messagebox → ventana emergente para el error de conexión

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
# Agrega la carpeta raíz al path para encontrar los módulos del proyecto

from database.conexionDB import ConexionDB
# Importa la clase de conexión para verificar MySQL al iniciar

from gui.frameClientes     import FrameClientes
from gui.frameHabitaciones import FrameHabitaciones
from gui.frameReservas     import FrameReservas
# Importa los 3 paneles que se mostrarán como pestañas dentro de la ventana


class VentanaPrincipal(tk.Tk):
    # Clase que representa la ventana principal del sistema
    # Hereda de tk.Tk → ES la ventana raíz de toda la aplicación

    def __init__(self):
    # Constructor que se ejecuta al crear la ventana

        super().__init__()
        # Inicializa la ventana de Tkinter (obligatorio al heredar de tk.Tk)

        self.title("🏨  Sistema de Reservas - Hotel")
        # Texto que aparece en la barra superior de la ventana

        self.geometry("1050x680")
        # Tamaño inicial de la ventana en píxeles: ancho x alto

        self.minsize(900, 600)
        # Tamaño mínimo — el usuario no puede hacer la ventana más pequeña que esto

        self.configure(bg="#2c3e50")
        # Color de fondo de la ventana: azul oscuro

        self._verificarConexion()
        # Verifica que MySQL esté activo antes de construir la interfaz

        self._construirUI()
        # Construye todos los elementos visuales de la ventana


    def _verificarConexion(self):
    # Intenta conectar a MySQL antes de abrir la aplicación

        self.db = ConexionDB()
        # Obtiene la instancia singleton de la conexión (patrón singleton)

        if not self.db.conectar():
        # Si conectar() retorna False, la conexión a MySQL falló

            messagebox.showerror(
                "Error de conexión",
                "No se pudo conectar a MySQL.\n"
                "Verifique config.py y que el servidor MySQL esté activo."
            )
            # Muestra ventana de error con instrucciones para solucionar

            self.destroy()
            # Cierra la ventana de Tkinter que se estaba creando

            sys.exit(1)
            # Termina el programa completamente con código de error 1


    def _construirUI(self):
    # Construye todos los elementos visuales de la ventana principal

        # ── Header (barra superior) ───────────────────────────────────────
        header = tk.Frame(self, bg="#1a252f", height=60)
        header.pack(fill="x")
        # Crea un frame negro oscuro que ocupa todo el ancho arriba

        header.pack_propagate(False)
        # Evita que el frame se encoja si su contenido es más pequeño que 60px

        tk.Label(header, text="🏨  SISTEMA DE RESERVAS DE HOTEL",
                 font=("Segoe UI", 18, "bold"), bg="#1a252f", fg="#ecf0f1"
                 ).pack(side="left", padx=20, pady=10)
        # Título grande en blanco a la izquierda del header

        tk.Label(header, text="Python · MySQL · Tkinter",
                 font=("Segoe UI", 9), bg="#1a252f", fg="#7f8c8d"
                 ).pack(side="right", padx=20)
        # Subtítulo gris pequeño a la derecha mostrando las tecnologías usadas

        # ── Estilo del Notebook (pestañas) ────────────────────────────────
        style = ttk.Style()
        style.theme_use("clam")
        # Activa el tema "clam" que permite personalizar colores de los widgets

        style.configure("TNotebook", background="#2c3e50")
        # Fondo del contenedor de pestañas: azul oscuro

        style.configure("TNotebook.Tab", background="#34495e", foreground="white",
                                         padding=[14, 8], font=("Segoe UI", 10, "bold"))
        # Pestañas inactivas: gris oscuro con texto blanco y fuente grande

        style.map("TNotebook.Tab",
                  background=[("selected", "#3498db")],
                  foreground=[("selected", "white")])
        # Pestaña activa/seleccionada: se vuelve azul brillante

        # ── Notebook (contenedor de pestañas) ─────────────────────────────
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=6, pady=6)
        # Crea el widget de pestañas y lo hace ocupar todo el espacio disponible

        # ── Creación de los 3 paneles ─────────────────────────────────────
        self.tabClientes     = FrameClientes(self.notebook)
        self.tabHabitaciones = FrameHabitaciones(self.notebook)
        self.tabReservas     = FrameReservas(self.notebook)
        # Crea una instancia de cada Frame pasando el notebook como padre

        # ── Agregar pestañas al notebook ──────────────────────────────────
        self.notebook.add(self.tabClientes,     text="👤  Clientes")
        self.notebook.add(self.tabHabitaciones, text="🛏  Habitaciones")
        self.notebook.add(self.tabReservas,     text="📋  Reservas")
        # Registra cada Frame como una pestaña con su etiqueta visible
        # El orden aquí define el índice: Clientes=0, Habitaciones=1, Reservas=2

        self.notebook.bind("<<NotebookTabChanged>>", self._alCambiarPestana)
        # Cada vez que el usuario cambia de pestaña llama a _alCambiarPestana()

        # ── Barra de estado (parte inferior) ──────────────────────────────
        statusBar = tk.Frame(self, bg="#1a252f", height=24)
        statusBar.pack(fill="x", side="bottom")
        # Frame oscuro pegado al fondo de la ventana

        tk.Label(statusBar, text="✅ Conectado a MySQL  |  hotel_reservas",
                 bg="#1a252f", fg="#2ecc71", font=("Segoe UI", 8)
                 ).pack(side="left", padx=10)
        # Texto verde a la izquierda indicando que la conexión está activa

        tk.Label(statusBar, text="Sistema de Reservas © 2026",
                 bg="#1a252f", fg="#7f8c8d", font=("Segoe UI", 8)
                 ).pack(side="right", padx=10)
        # Texto gris a la derecha con el nombre y año del sistema


    def on_closing(self):
    # Se ejecuta cuando el usuario cierra la ventana con la X

        self.db.desconectar()
        # Cierra la conexión con MySQL de forma limpia antes de salir

        self.destroy()
        # Destruye la ventana y termina el programa


    def _alCambiarPestana(self, event):
    # Se ejecuta automáticamente cada vez que el usuario cambia de pestaña

        pestanaActual = self.notebook.index(self.notebook.select())
        # .select() → retorna el ID de la pestaña activa
        # .index(...) → convierte ese ID al número de posición (0, 1 o 2)

        if pestanaActual == 2:
        # Solo actúa si el usuario entró a la pestaña Reservas (índice 2)

            self.tabReservas.refrescarDatos()
            # Llama al método que actualiza combos y tabla de reservas
            # Así los clientes nuevos aparecen sin reiniciar el programa