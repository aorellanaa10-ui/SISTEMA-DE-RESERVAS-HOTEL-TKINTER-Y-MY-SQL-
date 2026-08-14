# gui/frameHabitaciones.py
import tkinter as tk
# Importa la librería principal de Tkinter para la interfaz gráfica

from tkinter import ttk, messagebox
# ttk → widgets mejorados (Combobox, Treeview, Scrollbar)
# messagebox → ventanas emergentes de alerta y confirmación

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
# Agrega la carpeta raíz al path para encontrar los módulos del proyecto

from controllers.habitacionController import HabitacionController
# Importa el controlador con todas las operaciones CRUD de habitaciones

from models.habitacion import Habitacion
# Importa la clase Habitacion y sus constantes de tipos y estados válidos


class FrameHabitaciones(tk.Frame):
    # Clase que representa la pestaña visual de Habitaciones

    def __init__(self, parent):
        super().__init__(parent, bg="#f0f4f8")
        # Inicializa el Frame con fondo gris claro

        self.ctrl = HabitacionController()
        # Crea el controlador para comunicarse con la base de datos

        self._construirUI()
        # Construye todos los elementos visuales de la pestaña

        self.cargarHabitaciones()
        # Carga y muestra las habitaciones de la BD al abrir la pestaña


    def _construirUI(self):
    # Construye toda la interfaz visual de la pestaña

        tk.Label(self, text="Gestión de Habitaciones", font=("Segoe UI", 16, "bold"),
                 bg="#2c3e50", fg="white", pady=8).pack(fill="x")
        # Título de la pestaña con fondo azul oscuro

        frameForm = tk.LabelFrame(self, text="Datos de la Habitación",
                                  bg="#f0f4f8", padx=10, pady=8)
        frameForm.pack(fill="x", padx=10, pady=6)
        # Contenedor con borde y título para los campos del formulario

        # ── Fila 0 del formulario ──────────────────────────────────────────
        tk.Label(frameForm, text="Número*:", bg="#f0f4f8").grid(row=0, column=0, sticky="e", padx=4, pady=3)
        self.entNumero = tk.Entry(frameForm, width=10)
        self.entNumero.grid(row=0, column=1, sticky="w", padx=4)
        # Campo para el número de habitación (ej: 101, 202)

        tk.Label(frameForm, text="Tipo*:", bg="#f0f4f8").grid(row=0, column=2, sticky="e", padx=4)
        self.cmbTipo = ttk.Combobox(frameForm, values=Habitacion.TIPOS_VALIDOS,
                                    state="readonly", width=12)
        self.cmbTipo.set("Simple")
        self.cmbTipo.grid(row=0, column=3, sticky="w", padx=4)
        # Combobox que carga los tipos desde la constante TIPOS_VALIDOS del modelo
        # state="readonly" → el usuario solo puede elegir, no escribir
        # .set("Simple") → valor por defecto al abrir el formulario

        tk.Label(frameForm, text="Precio/noche*:", bg="#f0f4f8").grid(row=0, column=4, sticky="e", padx=4)
        self.entPrecio = tk.Entry(frameForm, width=10)
        self.entPrecio.grid(row=0, column=5, sticky="w", padx=4)
        # Campo numérico para el precio por noche

        # ── Fila 1 del formulario ──────────────────────────────────────────
        tk.Label(frameForm, text="Capacidad:", bg="#f0f4f8").grid(row=1, column=0, sticky="e", padx=4, pady=3)
        self.entCapacidad = tk.Entry(frameForm, width=10)
        self.entCapacidad.insert(0, "1")
        self.entCapacidad.grid(row=1, column=1, sticky="w", padx=4)
        # Campo para la capacidad de personas — por defecto 1

        tk.Label(frameForm, text="Estado:", bg="#f0f4f8").grid(row=1, column=2, sticky="e", padx=4)
        self.cmbEstado = ttk.Combobox(frameForm, values=Habitacion.ESTADOS_VALIDOS,
                                      state="readonly", width=14)
        self.cmbEstado.set("disponible")
        self.cmbEstado.grid(row=1, column=3, sticky="w", padx=4)
        # Combobox con los estados válidos desde la constante del modelo
        # Por defecto "disponible" al crear una habitación nueva

        tk.Label(frameForm, text="Descripción:", bg="#f0f4f8").grid(row=1, column=4, sticky="e", padx=4)
        self.entDesc = tk.Entry(frameForm, width=22)
        self.entDesc.grid(row=1, column=5, sticky="w", padx=4)
        # Campo opcional para descripción o características de la habitación

        # ── Botones CRUD ───────────────────────────────────────────────────
        frameBtns = tk.Frame(self, bg="#f0f4f8")
        frameBtns.pack(pady=6)
        botones = [
            ("➕ Agregar",    self.agregarHabitacion,    "#3498db"),
            ("✏ Actualizar", self.actualizarHabitacion, "#f39c12"),
            ("🗑 Eliminar",   self.eliminarHabitacion,   "#e74c3c"),
            ("🧹 Limpiar",    self.limpiarFormulario,    "#95a5a6"),
        ]
        # Lista de tuplas: texto del botón, función a ejecutar, color de fondo

        for texto, cmd, color in botones:
            tk.Button(frameBtns, text=texto, command=cmd, bg=color, fg="white",
                      width=13, pady=4).pack(side="left", padx=4)
        # Bucle que crea cada botón y lo posiciona horizontalmente

        # ── Tabla visual ───────────────────────────────────────────────────
        frameTabla = tk.Frame(self, bg="#f0f4f8")
        frameTabla.pack(fill="both", expand=True, padx=10, pady=6)
        # Contenedor que ocupa todo el espacio restante de la pestaña

        cols = ("ID", "Número", "Tipo", "Precio/noche", "Capacidad", "Estado", "Descripción")
        self.tabla = ttk.Treeview(frameTabla, columns=cols, show="headings", height=12)
        # Tabla visual con 7 columnas — show="headings" oculta la columna árbol

        anchos = {"ID": 40, "Número": 70, "Tipo": 80, "Precio/noche": 100,
                  "Capacidad": 80, "Estado": 100, "Descripción": 200}
        for c in cols:
            self.tabla.heading(c, text=c)
            self.tabla.column(c, width=anchos.get(c, 100), anchor="center")
        # Bucle que configura encabezado y ancho de cada columna

        self.tabla.tag_configure("disponible",   background="#d5f5e3")
        # Filas de habitaciones disponibles → fondo verde claro
        self.tabla.tag_configure("ocupada",       background="#fde8e8")
        # Filas de habitaciones ocupadas → fondo rojo claro
        self.tabla.tag_configure("mantenimiento", background="#fef9e7")
        # Filas en mantenimiento → fondo amarillo claro

        sb = ttk.Scrollbar(frameTabla, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscroll=sb.set)
        # Barra de scroll vertical vinculada a la tabla

        self.tabla.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        # Tabla a la izquierda y barra a la derecha

        self.tabla.bind("<<TreeviewSelect>>", self._seleccionarFila)
        # Al hacer clic en una fila llama automáticamente a _seleccionarFila()

        self.idSeleccionado = None
        # Variable que guarda el ID de la habitación seleccionada en la tabla


    def cargarHabitaciones(self):
    # Limpia la tabla y vuelve a cargar todas las habitaciones desde la BD

        for item in self.tabla.get_children():
            self.tabla.delete(item)
        # Elimina todas las filas actuales de la tabla visual

        for h in self.ctrl.obtenerHabitaciones():
            self.tabla.insert("", "end", values=(
                h["id"], h["numero"], h["tipo"], f"${h['precio_noche']:.2f}",
                h["capacidad"], h["estado"], h.get("descripcion", "")
            ), tags=(h["estado"],))
        # Inserta cada habitación como fila — tags aplica el color según el estado
        # f"${h['precio_noche']:.2f}" → formatea el precio con 2 decimales y $
        # h.get("descripcion", "") → si descripcion es NULL retorna "" en vez de error


    def agregarHabitacion(self):
    # Se ejecuta al presionar el botón Agregar

        try:
            hab = self._habDesdeFormulario()
            # Crea un objeto Habitacion con los datos del formulario

            ok, msg = self.ctrl.agregarHabitacion(hab)
            # Envía el objeto al controlador para guardarlo en la BD

            messagebox.showinfo("Éxito", msg) if ok else messagebox.showerror("Error", msg)
            # Muestra éxito o error según el resultado

            if ok:
                self.limpiarFormulario()
                self.cargarHabitaciones()
                # Si se agregó bien, limpia el formulario y recarga la tabla

        except Exception as e:
            messagebox.showerror("Error", str(e))


    def actualizarHabitacion(self):
    # Se ejecuta al presionar el botón Actualizar

        if not self.idSeleccionado:
            messagebox.showwarning("Aviso", "Seleccione una habitación.")
            return
        # Si no hay habitación seleccionada, avisa y detiene la operación

        try:
            hab = self._habDesdeFormulario()
            # Crea el objeto con los datos nuevos del formulario

            hab.idHabitacion = self.idSeleccionado
            # Le asigna el ID de la habitación seleccionada para el WHERE del UPDATE

            ok, msg = self.ctrl.actualizarHabitacion(hab)
            messagebox.showinfo("Resultado", msg) if ok else messagebox.showerror("Error", msg)
            self.cargarHabitaciones()
            # Recarga la tabla para mostrar los cambios

        except Exception as e:
            messagebox.showerror("Error", str(e))


    def eliminarHabitacion(self):
    # Se ejecuta al presionar el botón Eliminar

        if not self.idSeleccionado:
            messagebox.showwarning("Aviso", "Seleccione una habitación.")
            return

        if messagebox.askyesno("Confirmar", "¿Eliminar esta habitación?"):
        # Ventana Sí/No antes de eliminar

            ok, msg = self.ctrl.eliminarHabitacion(self.idSeleccionado)
            messagebox.showinfo("Resultado", msg) if ok else messagebox.showerror("Error", msg)
            self.limpiarFormulario()
            self.cargarHabitaciones()


    def limpiarFormulario(self):
    # Resetea todos los campos del formulario a sus valores por defecto

        self.entNumero.delete(0, "end")
        self.entPrecio.delete(0, "end")
        self.entCapacidad.delete(0, "end")
        self.entCapacidad.insert(0, "1")
        # Capacidad vuelve al valor por defecto 1

        self.entDesc.delete(0, "end")
        self.cmbTipo.set("Simple")
        # Tipo vuelve al valor por defecto

        self.cmbEstado.set("disponible")
        # Estado vuelve al valor por defecto

        self.idSeleccionado = None
        # Resetea el ID para evitar modificar la habitación anterior


    def _habDesdeFormulario(self) -> Habitacion:
    # Lee los campos y crea un objeto Habitacion con esos datos

        try:
            precio = float(self.entPrecio.get())
            cap    = int(self.entCapacidad.get())
        except ValueError:
            raise ValueError("Precio y capacidad deben ser valores numéricos.")
        # Convierte precio a decimal y capacidad a entero
        # Si el usuario escribió letras, lanza un error con mensaje claro

        return Habitacion(
            numero      = self.entNumero.get(),
            tipo        = self.cmbTipo.get(),
            precioNoche = precio,
            capacidad   = cap,
            estado      = self.cmbEstado.get(),
            descripcion = self.entDesc.get(),
        )
        # Crea y retorna el objeto Habitacion con todos los datos del formulario


    def _seleccionarFila(self, event):
    # Se ejecuta automáticamente al hacer clic en una fila de la tabla

        sel = self.tabla.selection()
        if not sel:
            return
        # Si no hay selección activa, no hace nada

        v = self.tabla.item(sel[0])["values"]
        # Obtiene los valores de la fila seleccionada como lista

        self.idSeleccionado = v[0]
        # Guarda el ID (primera columna) de la habitación seleccionada

        self.entNumero.delete(0, "end");    self.entNumero.insert(0, v[1])
        # Rellena el campo Número con el valor de la columna 1

        self.cmbTipo.set(v[2])
        # Selecciona el tipo en el combobox según el valor de la columna 2

        self.entPrecio.delete(0, "end");    self.entPrecio.insert(0, str(v[3]).replace("$", ""))
        # Rellena el precio quitando el símbolo $ que se agregó al mostrar

        self.entCapacidad.delete(0, "end"); self.entCapacidad.insert(0, v[4])
        # Rellena la capacidad

        self.cmbEstado.set(v[5])
        # Selecciona el estado en el combobox

        self.entDesc.delete(0, "end");      self.entDesc.insert(0, v[6])
        # Rellena la descripción con el último valor de la fila