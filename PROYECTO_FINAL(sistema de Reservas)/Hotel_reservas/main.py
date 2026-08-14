import sys, os
sys.path.append(os.path.dirname(__file__))

from gui.login import LoginWindow          # ← importar el login
from gui.ventanaPrincipal import VentanaPrincipal


def iniciarAplicacion():
    try:
        # ── 1. Mostrar login primero ──────────────────────────────────
        login = LoginWindow()
        autenticado = login.mostrar()

        if not autenticado:
            sys.exit(0)
        # Si el usuario cierra la ventana sin ingresar, el programa termina

        # ── 2. Abrir el sistema principal ─────────────────────────────
        app = VentanaPrincipal()
        app.protocol("WM_DELETE_WINDOW", app.on_closing)
        app.mainloop()

    except KeyboardInterrupt:
        print("\nAplicación cerrada.")

    except Exception as e:
        print(f"Error crítico: {e}")
        sys.exit(1)


if __name__ == "__main__":
    iniciarAplicacion()