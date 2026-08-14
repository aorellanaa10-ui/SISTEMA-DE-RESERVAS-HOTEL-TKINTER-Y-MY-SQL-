import tkinter as tk
from tkinter import messagebox
from config import USUARIO_SISTEMA, CONTRASENA_SISTEMA


class LoginWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Sistema de Reservas - Login")
        self.root.geometry("380x280")
        self.root.resizable(False, False)
        self.root.configure(bg="#2c3e50")
        self.autenticado = False
        self._construir_ui()
        # Centrar ventana
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth()  // 2) - 190
        y = (self.root.winfo_screenheight() // 2) - 140
        self.root.geometry(f"380x280+{x}+{y}")

    def _construir_ui(self):
        # Título
        tk.Label(self.root, text="🏨 Hotel Reservas",
                 font=("Arial", 18, "bold"),
                 fg="white", bg="#2c3e50").pack(pady=(25, 5))

        tk.Label(self.root, text="Inicia sesión para continuar",
                 font=("Arial", 10), fg="#bdc3c7",
                 bg="#2c3e50").pack(pady=(0, 15))

        # Frame formulario
        form = tk.Frame(self.root, bg="#34495e",
                        padx=20, pady=15)
        form.pack(fill="x", padx=30)

        # Usuario
        tk.Label(form, text="Usuario:", font=("Arial", 10),
                 fg="white", bg="#34495e").grid(row=0, column=0,
                 sticky="w", pady=5)
        self.entry_usuario = tk.Entry(form, width=22,
                                      font=("Arial", 11))
        self.entry_usuario.grid(row=0, column=1, padx=(10,0), pady=5)

        # Contraseña
        tk.Label(form, text="Contraseña:", font=("Arial", 10),
                 fg="white", bg="#34495e").grid(row=1, column=0,
                 sticky="w", pady=5)
        self.entry_pass = tk.Entry(form, width=22,
                                   font=("Arial", 11), show="*")
        self.entry_pass.grid(row=1, column=1, padx=(10,0), pady=5)

        # Botón ingresar
        tk.Button(self.root, text="Ingresar",
                  font=("Arial", 11, "bold"),
                  bg="#27ae60", fg="white",
                  activebackground="#2ecc71",
                  width=20, cursor="hand2",
                  command=self._verificar).pack(pady=15)

        # Enter también inicia sesión
        self.root.bind("<Return>", lambda e: self._verificar())

        # Foco inicial en usuario
        self.entry_usuario.focus()

    def _verificar(self):
        usuario = self.entry_usuario.get().strip()
        contrasena = self.entry_pass.get().strip()

        if usuario == USUARIO_SISTEMA and contrasena == CONTRASENA_SISTEMA:
            self.autenticado = True
            self.root.destroy()
        else:
            messagebox.showerror("Acceso denegado",
                                 "Usuario o contraseña incorrectos.")
            self.entry_pass.delete(0, tk.END)
            self.entry_pass.focus()

    def mostrar(self):
        self.root.mainloop()
        return self.autenticado