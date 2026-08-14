# gui/frameReservas.py
import tkinter as tk
# Importa la librería principal de Tkinter para la interfaz gráfica

from tkinter import ttk, messagebox
# ttk → widgets mejorados (Combobox, Treeview, Scrollbar)
# messagebox → ventanas emergentes de alerta y confirmación

from datetime import date
# Importa date para obtener la fecha de hoy como valor por defecto en el formulario

import sys, os
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
# Igual que los otros frames: agrega la carpeta raíz al path del proyecto

from controllers.reservaController    import ReservaController
from controllers.clienteController    import ClienteController
from controllers.habitacionController import HabitacionController
# Importa los 3 controladores porque Reservas necesita datos de los 3

from models.reserva import Reserva
# Importa la clase Reserva para crear objetos con los datos del formulario

from utils.manejadorArchivos import ManejadorArchivos
# Importa la clase que genera reportes TXT y PDF


class FrameReservas(tk.Frame):
    # Clase que representa la pestaña visual de Reservas

    def __init__(self, parent):
        super().__init__(parent, bg="#f0f4f8")
        # Inicializa el Frame con fondo gris claro

        self.ctrl     = ReservaController()
        # Controlador para operaciones sobre la tabla 'reservas'

        self.ctrlCli  = ClienteController()
        # Controlador para obtener la lista de clientes del combo

        self.ctrlHab  = HabitacionController()
        # Controlador para obtener las habitaciones disponibles del combo

        self.archivos = ManejadorArchivos()
        # Instancia para generar reportes y comprobantes

        self._clientes     = []
        self._habitaciones = []
        # Listas internas que guardan los datos de combos para poder
        # acceder al ID seleccionado por índice

        self._construirUI()
        self._cargarCombos()
        self.cargarReservas()
        # Construye la UI, carga los combos y muestra las reservas existentes


    def _construirUI(self):
    # Construye todos los elementos visuales de la pestaña

        tk.Label(self, text="Gestión de Reservas", font=("Segoe UI", 16, "bold"),
                 bg="#2c3e50", fg="white", pady=8).pack(fill="x")
        # Título de la pestaña con fondo azul oscuro

        frameForm = tk.LabelFrame(self, text="Nueva Reserva",
                                  bg="#f0f4f8", padx=10, pady=8)
        frameForm.pack(fill="x", padx=10, pady=6)
        # Contenedor con borde y título para el formulario de nueva reserva

        # ── Fila 0 — cliente y habitación ────────────────────────────────
        tk.Label(frameForm, text="Cliente*:", bg="#f0f4f8").grid(
            row=0, column=0, sticky="e", padx=4)
        self.cmbCliente = ttk.Combobox(frameForm, state="readonly", width=28)
        self.cmbCliente.grid(row=0, column=1, sticky="w", padx=4)
        # Combobox de solo lectura para seleccionar el cliente de la reserva

        tk.Label(frameForm, text="Habitación*:", bg="#f0f4f8").grid(
            row=0, column=2, sticky="e", padx=4)
        self.cmbHabitacion = ttk.Combobox(frameForm, state="readonly", width=22)
        self.cmbHabitacion.grid(row=0, column=3, sticky="w", padx=4)
        # Combobox de solo lectura — muestra solo habitaciones disponibles

        self.cmbHabitacion.bind("<<ComboboxSelected>>", self._actualizarPrecio)
        # Cada vez que el usuario elige una habitación actualiza el precio mostrado

        # ── Fila 1 — fechas ───────────────────────────────────────────────
        tk.Label(frameForm, text="Entrada* (YYYY-MM-DD):", bg="#f0f4f8").grid(
            row=1, column=0, sticky="e", padx=4, pady=3)
        self.entEntrada = tk.Entry(frameForm, width=14)
        self.entEntrada.insert(0, str(date.today()))
        self.entEntrada.grid(row=1, column=1, sticky="w", padx=4)
        # Campo de fecha de entrada — se pre-rellena con la fecha de hoy [web:85]

        tk.Label(frameForm, text="Salida* (YYYY-MM-DD):", bg="#f0f4f8").grid(
            row=1, column=2, sticky="e", padx=4)
        self.entSalida = tk.Entry(frameForm, width=14)
        self.entSalida.grid(row=1, column=3, sticky="w", padx=4)
        # Campo de fecha de salida — el usuario la escribe manualmente

        # ── Fila 2 — precio y observaciones ──────────────────────────────
        tk.Label(frameForm, text="Precio/noche:", bg="#f0f4f8").grid(
            row=2, column=0, sticky="e", padx=4, pady=3)
        self.lblPrecio = tk.Label(frameForm, text="$0.00", bg="#f0f4f8",
                                  width=10, anchor="w")
        self.lblPrecio.grid(row=2, column=1, sticky="w", padx=4)
        # Etiqueta (no Entry) que muestra el precio de la habitación seleccionada
        # Se actualiza automáticamente al elegir habitación, no se puede editar

        tk.Label(frameForm, text="Observaciones:", bg="#f0f4f8").grid(
            row=2, column=2, sticky="e", padx=4)
        self.entObs = tk.Entry(frameForm, width=26)
        self.entObs.grid(row=2, column=3, sticky="w", padx=4)
        # Campo opcional para notas o comentarios de la reserva

        # ── Botones CRUD ──────────────────────────────────────────────────
        frameBtns = tk.Frame(self, bg="#f0f4f8")
        frameBtns.pack(pady=5)
        acciones = [
            ("Crear reserva",    self.crearReserva,      "#3498db"),
            ("Completar",        self.completarReserva,  "#27ae60"),
            ("Cancelar reserva", self.cancelarReserva,   "#e74c3c"),
            ("Limpiar",          self.limpiarFormulario, "#95a5a6"),
        ]
        # Lista de tuplas: texto, función, color de cada botón de acción

        for texto, cmd, color in acciones:
            tk.Button(frameBtns, text=texto, command=cmd, bg=color,
                      fg="white", width=16, pady=4).pack(side="left", padx=3)
        # Bucle que crea y posiciona cada botón horizontalmente

        # ── Botones de reportes ───────────────────────────────────────────
        frameRep = tk.Frame(self, bg="#f0f4f8")
        frameRep.pack(pady=2)
        tk.Label(frameRep, text="Exportar:", bg="#f0f4f8").pack(side="left", padx=5)
        tk.Button(frameRep, text="Reporte TXT",     command=self.exportarTxt,
                  bg="#8e44ad", fg="white", width=14).pack(side="left", padx=3)
        # Botón morado → genera reporte de todas las reservas en .txt

        tk.Button(frameRep, text="Reporte PDF",     command=self.exportarPdf,
                  bg="#c0392b", fg="white", width=14).pack(side="left", padx=3)
        # Botón rojo oscuro → genera reporte de todas las reservas en .pdf

        tk.Button(frameRep, text="Comprobante TXT", command=self.comprobanteTxt,
                  bg="#2980b9", fg="white", width=16).pack(side="left", padx=3)
        # Botón azul → genera comprobante de LA reserva seleccionada en .txt

        tk.Button(frameRep, text="Comprobante PDF", command=self.comprobantePdf,
                  bg="#1abc9c", fg="white", width=16).pack(side="left", padx=3)
        # Botón verde agua → genera comprobante de LA reserva seleccionada en .pdf

        # ── Botón actualizar combos ───────────────────────────────────────
        frameActualizar = tk.Frame(self, bg="#f0f4f8")
        frameActualizar.pack(pady=2)
        tk.Button(frameActualizar, text="🔄 Actualizar clientes y habitaciones",
                  command=self._cargarCombos, bg="#27ae60", fg="white",
                  width=35, pady=3).pack()
        # Botón manual para refrescar los combos sin cambiar de pestaña

        # ── Tabla visual ──────────────────────────────────────────────────
        frameTabla = tk.Frame(self, bg="#f0f4f8")
        frameTabla.pack(fill="both", expand=True, padx=10, pady=6)
        # Contenedor que ocupa todo el espacio restante

        cols = ("ID", "Cliente", "Cedula", "Hab.", "Tipo",
                "Entrada", "Salida", "Noches", "Total", "Estado")
        self.tabla = ttk.Treeview(frameTabla, columns=cols,
                                  show="headings", height=10)
        # Tabla con 10 columnas para mostrar todas las reservas

        anchos = {"ID": 40, "Cliente": 140, "Cedula": 90, "Hab.": 50,
                  "Tipo": 70, "Entrada": 90, "Salida": 90,
                  "Noches": 55, "Total": 80, "Estado": 90}
        for c in cols:
            self.tabla.heading(c, text=c)
            self.tabla.column(c, width=anchos.get(c, 80), anchor="center")
        # Bucle que configura encabezado y ancho de cada columna

        self.tabla.tag_configure("activa",     background="#d5f5e3")
        # Reservas activas → fondo verde claro
        self.tabla.tag_configure("cancelada",  background="#fde8e8")
        # Reservas canceladas → fondo rojo claro
        self.tabla.tag_configure("completada", background="#d6eaf8")
        # Reservas completadas → fondo azul claro

        sb = ttk.Scrollbar(frameTabla, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscroll=sb.set)
        self.tabla.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        # Barra de scroll vinculada a la tabla

        self.tabla.bind("<<TreeviewSelect>>", self._seleccionarFila)
        # Al hacer clic en una fila llama a _seleccionarFila()

        self._filaSeleccionada  = None
        # Guarda el diccionario completo de la reserva seleccionada (no solo el ID)

        self._precioNocheActual = 0.0
        # Guarda el precio de la habitación elegida para calcular el total


    def _cargarCombos(self):
    # Consulta la BD y llena ambos combobox con datos actualizados

        self._clientes = self.ctrlCli.obtenerClientes()
        self.cmbCliente["values"] = [
            f"{c['id']} - {c['nombre']} {c['apellido']} ({c['cedula']})"
            for c in self._clientes
        ]
        # List comprehension que genera el texto visible de cada opción del combo
        # Ej: "3 - Carlos Pérez (0912345678)"

        self._habitaciones = self.ctrlHab.obtenerDisponibles()
        self.cmbHabitacion["values"] = [
            f"{h['id']} - Hab.{h['numero']} {h['tipo']} ${h['precio_noche']:.2f}"
            for h in self._habitaciones
        ]
        # Solo carga habitaciones con estado='disponible'
        # Ej: "2 - Hab.101 Simple $45.00"


    def _actualizarPrecio(self, event=None):
    # Se ejecuta al seleccionar una habitación en el combo [web:84]

        idx = self.cmbHabitacion.current()
        # .current() retorna el índice de la opción seleccionada, o -1 si no hay ninguna

        if 0 <= idx < len(self._habitaciones):
            self._precioNocheActual = float(self._habitaciones[idx]["precio_noche"])
            self.lblPrecio.config(text=f"${self._precioNocheActual:.2f}")
            # Actualiza la etiqueta de precio con el valor de la habitación elegida


    def crearReserva(self):
    # Se ejecuta al presionar el botón "Crear reserva"

        try:
            idCli    = self._idCliente()
            idHab, _ = self._idHabitacion()
            # Obtiene el ID del cliente y habitación seleccionados en los combos

            from datetime import datetime
            fechaEnt = datetime.strptime(self.entEntrada.get().strip(), "%Y-%m-%d").date()
            fechaSal = datetime.strptime(self.entSalida.get().strip(),  "%Y-%m-%d").date()
            # Convierte el texto de las fechas a objetos date con formato YYYY-MM-DD
            # Si el formato es incorrecto lanza ValueError automáticamente [web:88]

            reserva = Reserva(idCli, idHab, fechaEnt, fechaSal,
                              observaciones=self.entObs.get())
            # Crea el objeto Reserva con todos los datos del formulario

            reserva.calcularTotal(self._precioNocheActual)
            # Calcula las noches y el total usando el precio guardado

            ok, msg = self.ctrl.crearReserva(reserva)
            # Envía la reserva al controlador para validar y guardar en la BD

            if ok:
                messagebox.showinfo("Resultado", msg)
                self.limpiarFormulario()
                self._cargarCombos()
                self.cargarReservas()
                # Si se creó bien: avisa, limpia el form, refresca combos y tabla
            else:
                messagebox.showerror("Error", msg)

        except ValueError as e:
            messagebox.showerror("Error de formato", str(e))
            # Captura errores de fecha mal escrita o campos no numéricos

        except Exception as e:
            messagebox.showerror("Error", str(e))
            # Captura cualquier otro error inesperado


    def cancelarReserva(self):
    # Se ejecuta al presionar "Cancelar reserva" con una fila seleccionada

        if not self._filaSeleccionada:
            messagebox.showwarning("Aviso", "Seleccione una reserva.")
            return
        # Si no hay fila seleccionada, avisa y detiene la operación

        if messagebox.askyesno("Confirmar", "Cancelar esta reserva?"):
        # Ventana Sí/No antes de proceder

            ok, msg = self.ctrl.cancelarReserva(
                self._filaSeleccionada["id"],
                self._filaSeleccionada["habitacion_id"]
            )
            # Pasa el ID de la reserva y el ID de la habitación para liberarla

            messagebox.showinfo("Resultado", msg) if ok \
                else messagebox.showerror("Error", msg)
            self._cargarCombos()
            self.cargarReservas()
            # Refresca combos (habitación queda disponible) y tabla


    def completarReserva(self):
    # Marca la reserva seleccionada como completada (checkout del cliente)

        if not self._filaSeleccionada:
            messagebox.showwarning("Aviso", "Seleccione una reserva.")
            return

        ok, msg = self.ctrl.completarReserva(
            self._filaSeleccionada["id"],
            self._filaSeleccionada["habitacion_id"]
        )
        # Cambia estado a 'completada' y libera la habitación

        messagebox.showinfo("Resultado", msg) if ok \
            else messagebox.showerror("Error", msg)
        self._cargarCombos()
        self.cargarReservas()


    def limpiarFormulario(self):
    # Resetea todos los campos del formulario a sus valores por defecto

        self.cmbCliente.set("")
        self.cmbHabitacion.set("")
        # Limpia la selección de ambos combos

        self.entEntrada.delete(0, "end")
        self.entEntrada.insert(0, str(date.today()))
        # Resetea la fecha de entrada a hoy

        self.entSalida.delete(0, "end")
        self.entObs.delete(0, "end")
        self.lblPrecio.config(text="$0.00")
        self._precioNocheActual = 0.0
        self._filaSeleccionada  = None
        # Resetea precio, variable interna y fila seleccionada


    def cargarReservas(self):
    # Limpia la tabla y vuelve a cargar todas las reservas desde la BD

        for item in self.tabla.get_children():
            self.tabla.delete(item)
        # Elimina todas las filas actuales

        for r in self.ctrl.obtenerReservas():
            self.tabla.insert("", "end", values=(
                r["id"], r["cliente"], r["cedula"],
                r["habitacion"], r["tipo"],
                r["fecha_entrada"], r["fecha_salida"],
                r["noches"],
                f"${float(r['total']):.2f}",
                r["estado"]
            ), tags=(r["estado"],))
        # Inserta cada reserva — tags aplica el color de fondo según el estado
        # r["cliente"] viene del CONCAT del SQL en obtenerReservas()


    def _seleccionarFila(self, event):
    # Se ejecuta al hacer clic en una fila de la tabla

        sel = self.tabla.selection()
        if not sel:
            return

        idRes = self.tabla.item(sel[0])["values"][0]
        # Obtiene el ID de la reserva de la primera columna de la fila

        self._filaSeleccionada = self.ctrl.obtenerPorId(idRes)
        # Consulta la BD para obtener el diccionario completo de esa reserva
        # Necesita habitacion_id para cancelar/completar


    def exportarTxt(self):
    # Genera un archivo .txt con todas las reservas

        try:
            reservas = self.ctrl.obtenerReservas()
            ruta = self.archivos.guardarReporteTxt(reservas)
            messagebox.showinfo("Reporte TXT", f"Guardado en:\n{ruta}")
            # Muestra la ruta donde se guardó el archivo
        except Exception as e:
            messagebox.showerror("Error", str(e))


    def exportarPdf(self):
    # Genera un archivo .pdf con todas las reservas usando reportlab

        try:
            reservas = self.ctrl.obtenerReservas()
            ruta = self.archivos.guardarReportePdf(reservas)
            messagebox.showinfo("Reporte PDF", f"Guardado en:\n{ruta}")
        except Exception as e:
            messagebox.showerror("Error", str(e))


    def comprobanteTxt(self):
    # Genera un comprobante .txt de la reserva seleccionada

        if not self._filaSeleccionada:
            messagebox.showwarning("Aviso", "Seleccione una reserva primero.")
            return
        # Solo funciona si hay una reserva seleccionada en la tabla

        try:
            ruta = self.archivos.guardarComprobanteTxt(self._filaSeleccionada)
            messagebox.showinfo("Comprobante TXT", f"Guardado en:\n{ruta}")
        except Exception as e:
            messagebox.showerror("Error", str(e))


    def comprobantePdf(self):
    # Genera un comprobante .pdf de la reserva seleccionada

        if not self._filaSeleccionada:
            messagebox.showwarning("Aviso", "Seleccione una reserva primero.")
            return

        try:
            ruta = self.archivos.guardarComprobantePdf(self._filaSeleccionada)
            messagebox.showinfo("Comprobante PDF", f"Guardado en:\n{ruta}")
        except Exception as e:
            messagebox.showerror("Error", str(e))


    def _idCliente(self) -> int:
    # Retorna el ID del cliente seleccionado en el combo

        idx = self.cmbCliente.current()
        if idx < 0:
            raise ValueError("Seleccione un cliente.")
        # Si .current() retorna -1, no hay nada seleccionado [web:84]

        return self._clientes[idx]["id"]
        # Usa el índice para buscar el ID real en la lista interna


    def _idHabitacion(self) -> tuple:
    # Retorna el ID y precio de la habitación seleccionada en el combo

        idx = self.cmbHabitacion.current()
        if idx < 0:
            raise ValueError("Seleccione una habitación.")

        h = self._habitaciones[idx]
        return h["id"], float(h["precio_noche"])
        # Retorna tupla (id, precio) — el precio se usa para calcularTotal()


    def refrescarDatos(self):
    # Método llamado automáticamente al entrar a esta pestaña
    # Lo invoca ventanaPrincipal._alCambiarPestana()

        self._cargarCombos()
        self.cargarReservas()
        # Actualiza combos y tabla sin que el usuario tenga que hacer nada