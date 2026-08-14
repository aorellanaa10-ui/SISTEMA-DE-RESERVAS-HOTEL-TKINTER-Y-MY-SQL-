# gui/frameClientes.py
import tkinter as tk
# Importa la librería principal de Tkinter para crear la interfaz gráfica

from tkinter import ttk, messagebox
# ttk → widgets mejorados visualmente (Treeview, Scrollbar)
# messagebox → ventanas emergentes de alerta, error y confirmación

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
# Agrega la carpeta raíz al path para encontrar los módulos del proyecto

from controllers.clienteController import ClienteController
# Importa el controlador que tiene todas las operaciones CRUD de clientes

from models.cliente import Cliente
# Importa la clase Cliente para crear objetos con los datos del formulario


class FrameClientes(tk.Frame):
    # Clase que representa la pestaña visual de Clientes
    # Hereda de tk.Frame → es un panel/contenedor de Tkinter

    def __init__(self, parent):
    # Constructor que recibe el notebook (contenedor padre) como parámetro

        super().__init__(parent, bg="#f0f4f8")
        # Inicializa el Frame con fondo gris claro

        self.ctrl = ClienteController()
        # Crea el controlador para comunicarse con la base de datos

        self._construirUI()
        # Construye todos los elementos visuales de la pestaña

        self.cargarClientes()
        # Carga y muestra los clientes de la BD al abrir la pestaña


    def _construirUI(self):
    # Método que construye toda la interfaz visual de la pestaña

        tk.Label(self, text="Gestión de Clientes", font=("Segoe UI", 16, "bold"),
                 bg="#2c3e50", fg="white", pady=8).pack(fill="x")
        # Crea el título de la pestaña con fondo azul oscuro y letras blancas

        frameSearch = tk.Frame(self, bg="#f0f4f8", pady=6)
        frameSearch.pack(fill="x", padx=10)
        # Crea un contenedor para la barra de búsqueda

        tk.Label(frameSearch, text="Buscar:", bg="#f0f4f8").pack(side="left")
        # Etiqueta "Buscar:" a la izquierda del campo de búsqueda

        self.varBuscar = tk.StringVar()
        # Variable que guarda el texto escrito en el campo de búsqueda en tiempo real

        self.varBuscar.trace_add("write", lambda *_: self.buscarCliente())
        # Cada vez que el usuario escribe algo, llama automáticamente a buscarCliente()

        tk.Entry(frameSearch, textvariable=self.varBuscar, width=30).pack(side="left", padx=5)
        # Campo de texto para escribir la búsqueda, vinculado a varBuscar

        tk.Button(frameSearch, text="↺ Actualizar", command=self.cargarClientes,
                  bg="#27ae60", fg="white").pack(side="right")
        # Botón verde que recarga todos los clientes desde la base de datos

        frameForm = tk.LabelFrame(self, text="Datos del Cliente",
                                  bg="#f0f4f8", padx=10, pady=8)
        frameForm.pack(fill="x", padx=10, pady=4)
        # Contenedor con borde y título para los campos del formulario

        campos = [
            ("Nombre*:",   "entNombre"),
            ("Apellido*:", "entApellido"),
            ("Cédula*:",   "entCedula"),
            ("Teléfono:",  "entTelefono"),
            ("Email:",     "entEmail"),
        ]
        # Lista de tuplas con el texto de la etiqueta y la clave del campo

        self._entradas = {}
        # Diccionario vacío donde se guardarán los campos Entry del formulario

        for i, (label, key) in enumerate(campos):
        # Recorre la lista de campos con su índice para calcular posición en la grilla

            col = (i % 3) * 2
            # Calcula la columna: 0,2,4 para los primeros 3 campos, luego 0,2 para los siguientes

            row = i // 3
            # Calcula la fila: 0 para los primeros 3 campos, 1 para los siguientes

            tk.Label(frameForm, text=label, bg="#f0f4f8").grid(
                row=row, column=col, sticky="e", padx=4, pady=3)
            # Crea la etiqueta del campo y la posiciona en la grilla

            ent = tk.Entry(frameForm, width=22)
            ent.grid(row=row, column=col+1, sticky="w", padx=4, pady=3)
            # Crea el campo de texto y lo posiciona justo a la derecha de su etiqueta

            self._entradas[key] = ent
            # Guarda el Entry en el diccionario usando la clave (ej: "entNombre")

        frameBtns = tk.Frame(self, bg="#f0f4f8")
        frameBtns.pack(pady=6)
        # Contenedor para los botones CRUD

        botones = [
            ("➕ Agregar",    self.agregarCliente,    "#3498db"),
            ("✏ Actualizar", self.actualizarCliente, "#f39c12"),
            ("🗑 Eliminar",   self.eliminarCliente,   "#e74c3c"),
            ("🧹 Limpiar",    self.limpiarFormulario, "#95a5a6"),
        ]
        # Lista de tuplas con texto, función a ejecutar y color de cada botón

        for texto, cmd, color in botones:
            tk.Button(frameBtns, text=texto, command=cmd, bg=color, fg="white",
                      width=13, pady=4, font=("Segoe UI", 9)).pack(side="left", padx=4)
        # Crea cada botón con su color y lo vincula a su función correspondiente

        frameTabla = tk.Frame(self, bg="#f0f4f8")
        frameTabla.pack(fill="both", expand=True, padx=10, pady=6)
        # Contenedor que ocupa todo el espacio restante de la pestaña

        cols = ("ID", "Nombre", "Apellido", "Cédula", "Teléfono", "Email")
        # Nombres de las columnas de la tabla visual

        self.tabla = ttk.Treeview(frameTabla, columns=cols, show="headings", height=12)
        # Crea la tabla visual con esas columnas — show="headings" oculta la columna árbol

        anchos = {"ID": 40, "Nombre": 120, "Apellido": 120,
                  "Cédula": 100, "Teléfono": 100, "Email": 160}
        # Diccionario con el ancho en píxeles de cada columna

        for c in cols:
            self.tabla.heading(c, text=c)
            self.tabla.column(c, width=anchos.get(c, 100), anchor="center")
        # Bucle que configura el encabezado y ancho de cada columna

        sb = ttk.Scrollbar(frameTabla, orient="vertical", command=self.tabla.yview)
        # Crea la barra de desplazamiento vertical vinculada a la tabla

        self.tabla.configure(yscroll=sb.set)
        # Conecta la tabla con la barra para que se muevan juntas

        self.tabla.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        # Posiciona la tabla a la izquierda y la barra a la derecha

        self.tabla.bind("<<TreeviewSelect>>", self._seleccionarFila)
        # Cada vez que el usuario hace clic en una fila llama a _seleccionarFila()

        self.idSeleccionado = None
        # Variable que guarda el ID del cliente seleccionado en la tabla


    def cargarClientes(self):
    # Limpia la tabla y vuelve a cargar todos los clientes desde la BD

        self._limpiarTabla()
        # Borra todas las filas actuales de la tabla visual

        for c in self.ctrl.obtenerClientes():
            self.tabla.insert("", "end", values=(
                c["id"], c["nombre"], c["apellido"],
                c["cedula"], c["telefono"], c["email"]
            ))
        # Bucle que inserta cada cliente como una fila nueva en la tabla


    def buscarCliente(self):
    # Filtra la tabla según el texto escrito en el campo de búsqueda

        texto = self.varBuscar.get().strip()
        # Obtiene el texto actual del campo de búsqueda sin espacios

        self._limpiarTabla()
        resultados = self.ctrl.buscarPorNombre(texto) if texto else self.ctrl.obtenerClientes()
        # Si hay texto busca por nombre/cédula, si está vacío carga todos

        for c in resultados:
            self.tabla.insert("", "end", values=(
                c["id"], c["nombre"], c["apellido"],
                c["cedula"], c["telefono"], c["email"]
            ))
        # Inserta los resultados filtrados en la tabla


    def agregarCliente(self):
    # Se ejecuta al presionar el botón Agregar

        try:
            cliente = self._clienteDesdeFormulario()
            # Crea un objeto Cliente con los datos escritos en el formulario

            ok, msg = self.ctrl.agregarCliente(cliente)
            # Envía el objeto al controlador para guardarlo en la BD

            if ok:
                messagebox.showinfo("Éxito", msg)
                # Muestra ventana de éxito con el mensaje del controlador
                self.limpiarFormulario()
                # Limpia el formulario después de agregar
                self.cargarClientes()
                # Recarga la tabla para mostrar el nuevo cliente
            else:
                messagebox.showerror("Error", msg)
                # Muestra el error si algo falló

        except Exception as e:
            messagebox.showerror("Error inesperado", str(e))
            # Captura errores no previstos y los muestra en pantalla


    def actualizarCliente(self):
    # Se ejecuta al presionar el botón Actualizar

        if not self.idSeleccionado:
            messagebox.showwarning("Aviso", "Seleccione un cliente de la tabla.")
            return
        # Si no hay cliente seleccionado en la tabla, avisa y no hace nada

        try:
            cliente = self._clienteDesdeFormulario()
            # Crea un objeto Cliente con los datos nuevos del formulario

            cliente.idCliente = self.idSeleccionado
            # Le asigna el ID del cliente seleccionado para saber cuál actualizar

            ok, msg = self.ctrl.actualizarCliente(cliente)
            messagebox.showinfo("Resultado", msg) if ok else messagebox.showerror("Error", msg)
            # Muestra éxito o error según el resultado

            self.cargarClientes()
            # Recarga la tabla para reflejar los cambios

        except Exception as e:
            messagebox.showerror("Error", str(e))


    def eliminarCliente(self):
    # Se ejecuta al presionar el botón Eliminar

        if not self.idSeleccionado:
            messagebox.showwarning("Aviso", "Seleccione un cliente.")
            return
        # Si no hay cliente seleccionado, avisa y detiene la operación

        if messagebox.askyesno("Confirmar", "¿Eliminar este cliente?"):
        # Muestra ventana de confirmación Sí/No antes de eliminar

            ok, msg = self.ctrl.eliminarCliente(self.idSeleccionado)
            messagebox.showinfo("Resultado", msg) if ok else messagebox.showerror("Error", msg)
            self.limpiarFormulario()
            self.cargarClientes()
            # Si confirmó, elimina y recarga la tabla


    def limpiarFormulario(self):
    # Borra el contenido de todos los campos del formulario

        for ent in self._entradas.values():
            ent.delete(0, "end")
        # Bucle que recorre todos los Entry y los vacía

        self.idSeleccionado = None
        # Resetea el ID seleccionado para evitar modificar el cliente anterior


    def _clienteDesdeFormulario(self) -> Cliente:
    # Lee los campos del formulario y crea un objeto Cliente con esos datos

        return Cliente(
            nombre   = self._entradas["entNombre"].get(),
            apellido = self._entradas["entApellido"].get(),
            cedula   = self._entradas["entCedula"].get(),
            telefono = self._entradas["entTelefono"].get(),
            email    = self._entradas["entEmail"].get(),
        )
        # .get() obtiene el texto actual de cada campo Entry


    def _seleccionarFila(self, event):
    # Se ejecuta automáticamente cuando el usuario hace clic en una fila

        seleccion = self.tabla.selection()
        if not seleccion:
            return
        # Si no hay nada seleccionado, no hace nada

        valores = self.tabla.item(seleccion[0])["values"]
        # Obtiene los valores de la fila seleccionada como lista

        self.idSeleccionado = valores[0]
        # Guarda el ID (primera columna) del cliente seleccionado

        campos = ["entNombre", "entApellido", "entCedula", "entTelefono", "entEmail"]
        for i, key in enumerate(campos):
            ent = self._entradas[key]
            ent.delete(0, "end")
            ent.insert(0, valores[i + 1])
        # Bucle que rellena cada campo del formulario con los datos de la fila
        # valores[i+1] porque valores[0] es el ID que no se muestra en el form


    def _limpiarTabla(self):
    # Elimina todas las filas visibles de la tabla

        for item in self.tabla.get_children():
            self.tabla.delete(item)
        # get_children() retorna todos los IDs de filas — las elimina una por una