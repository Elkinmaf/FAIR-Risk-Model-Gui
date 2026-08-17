# Modelo FAIR

import tkinter as tk
from tkinter import messagebox
import sys
import subprocess
import os
import webbrowser

def asegurar_pyfair():
    try:
        import pyfair
        return True
    except ImportError:
        respuesta = messagebox.askyesno(
            "Falta un componente",
            "Este programa necesita la librería 'pyfair', que no está "
            "instalada en este equipo.\n\n"
            "¿Deseas instalarla automáticamente ahora?\n"
        )
        if not respuesta:
            messagebox.showerror(
                "Instalación requerida",
                "El programa no puede continuar sin 'pyfair'. \n\n"
                "Puedes instalarla manualmente abiendo una terminal y "
                "escribiendo:\n\npip Install pyfair"
            )
            return False
        
        try:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "pyfair", "--quiet"]
            )
        
        except subprocess.CalledProcessError as e:
            messagebox.showerror(
                "Error de instalación",
                "No se pudo instalar 'pyfair' automáticamente.\n\n"
                f"Detalle técnico: {e}\n\n"
                "Intenta manualmente con: pip install pyfair"
            )
            return False
        
        try:
            import pyfair
            messagebox.showinfo("Listo", "'pyfair' se instaló correctamente.")
            return True
        except ImportError:
            messagebox.showerror(
                "Error",
                "'pyfair' se instaló correctamente pero no se pudo cargar en esta sesión.\n"
                "Cierra este programa y vuelve a abrirlo"
            )
            return False
        
_raiz_temporal = tk.Tk()
_raiz_temporal.withdraw()

if not asegurar_pyfair():
    _raiz_temporal.destroy()
    sys.exit(1)

_raiz_temporal.destroy()

import pyfair

def validar_pert(low, mode, high, nombre_campo):
    # Validar low <= mode <= high y que low > 0.

    if low < 0:
        raise ValueError(
            f"'{nombre_campo}': el valor 'low' no puede ser negativo."
        )
    if not (low <= mode <= high):
        raise ValueError(
            f"'{nombre_campo}': se debe cumplir low <= mode <= high.\n"
            f"Recibido: low={low}, mode={mode}, high={high}"
        )
    
def crear_modelo():
    try:
        nombre = entry_nombre.get().strip()
        if not nombre:
            messagebox.showerror("Error", "Ingresa un nombre para el riesgo.")

            return
        n_sim = int(entry_simulaciones.get())
        if n_sim <= 0:
            raise ValueError ("El número de simulaciones debe ser mayor a 0.")
        modelo = pyfair.FairModel(name=nombre, n_simulations=n_sim)

        # Loss Event Frequency (siempre PERT)
        lef_low = float(entry_lef_low.get())
        lef_mode = float(entry_lef_mode.get())
        lef_high = float(entry_lef_high.get())
        validar_pert(lef_low, lef_mode, lef_high, "Loss Event Frequency")
        modelo.input_data(
            "Loss Event Frequency", low=lef_low, mode=lef_mode, high=lef_high
        )

        # Primary Loss (siempre PERT)
        pl_low = float(entry_pl_low.get())
        pl_mode = float(entry_pl_mode.get())
        pl_high = float(entry_pl_high.get())
        validar_pert(pl_low, pl_mode, pl_high, "Primary Loss")
        modelo.input_data("Primary Loss", low=pl_low, mode=pl_mode, high=pl_high)

        # Secondary Loss (Constante o PERT, según el checkbox)
        if var_sl_constante.get():
            sl_valor = float(entry_sl_constante.get())
            if sl_valor < 0:
                raise ValueError("'Secondary Loss': el valor constante no puede ser negativo.")
            modelo.input_data("Secondary Loss", constant=sl_valor)
        else:
            sl_low = float(entry_sl_low.get())
            sl_mode = float(entry_sl_mode.get())
            sl_high = float(entry_sl_high.get())
            validar_pert(sl_low, sl_mode, sl_high, "Secondary Loss")
            modelo.input_data(
                "Secondary Loss", low=sl_low, mode=sl_mode, high=sl_high
            )
        
        modelo.calculate_all()

        # Guardado

        carpeta_script = os.path.dirname(os.path.abspath(__file__))
        nombre_archivo = f"{nombre.replace(' ', '_')}.html"
        ruta_salida = os.path.join(carpeta_script, nombre_archivo)

        reporte = pyfair.FairSimpleReport([modelo])
        reporte.to_html(ruta_salida)

        messagebox.showinfo("Listo", f"Reporte generado:\n{ruta_salida}")
        webbrowser.open(ruta_salida)

    except ValueError as e:
        mensaje = str(e)



        if "low <=" in mensaje or "no puede ser negativo" in mensaje or "simulaciones debe ser" in mensaje:
            messagebox.showerror("Valores inconsistentes", mensaje)
        else:
            messagebox.showerror(
                "Error", "Revisa que todos los campos numéricos tengan valores válidos."
            )
    except Exception as e:
        messagebox.showerror("Error", f"Ocurrió un error:\n{e}")

def alternar_secondary_loss():
    if var_sl_constante.get():
        frame_sl_pert.pack_forget()
        frame_sl_constante.pack()
    else:
        frame_sl_constante.pack_forget()
        frame_sl_pert.pack()


# Ventana Principal
ventana = tk.Tk()
ventana.title("Generador de Modelo FAIR - PyFAIR")
ventana.geometry("420x640")

tk.Label(ventana, text="Nombre del riesgo:", font=("Arial", 10, "bold")).pack(
    pady=(10, 0)
)
entry_nombre = tk.Entry(ventana, width=40)
entry_nombre.insert(0, "Riesgo Ilustrativo")
entry_nombre.pack()

tk.Label(ventana, text="Número de simulaciones:").pack(pady=(10, 0))
entry_simulaciones = tk.Entry(ventana, width=15)
entry_simulaciones.insert(0, "10000")
entry_simulaciones.pack()



# Loss Event Frequency
tk.Label(
    ventana, text="\nLoss Event Frequency (veces/año)", font=("Arial", 10, "bold")
).pack()
frame_lef = tk.Frame(ventana)
frame_lef.pack()
tk.Label(frame_lef, text="Low").grid(row=0, column=0)
tk.Label(frame_lef, text="Mode").grid(row=0, column=1)
tk.Label(frame_lef, text="High").grid(row=0, column=2)
entry_lef_low = tk.Entry(frame_lef, width=10)
entry_lef_low.grid(row=1, column=0)
entry_lef_mode = tk.Entry(frame_lef, width=10)
entry_lef_mode.grid(row=1, column=1)
entry_lef_high = tk.Entry(frame_lef, width=10)
entry_lef_high.grid(row=1, column=2)

# Primary Loss

tk.Label(ventana, text="\nPrimary Loss ($)", font=("Arial", 10, "bold")).pack()
frame_pl = tk.Frame(ventana)
frame_pl.pack()
tk.Label(frame_pl, text="Low").grid(row=0, column=0)
tk.Label(frame_pl, text="Mode").grid(row=0, column=1)
tk.Label(frame_pl, text="High").grid(row=0, column=2)
entry_pl_low = tk.Entry(frame_pl, width=10)
entry_pl_low.grid(row=1, column=0)
entry_pl_mode = tk.Entry(frame_pl, width=10)
entry_pl_mode.grid(row=1, column=1)
entry_pl_high = tk.Entry(frame_pl, width=10)
entry_pl_high.grid(row=1, column=2)

# Secondary Loss

tk.Label(ventana, text="\nSecondary Loss ($)", font=("Arial", 10, "bold")).pack()
var_sl_constante = tk.BooleanVar(value=True)
tk.Checkbutton(
    ventana,
    text="Usar valor fijo (constante)",
    variable=var_sl_constante,
    command=alternar_secondary_loss,
).pack()

frame_sl_constante = tk.Frame(ventana)
tk.Label(frame_sl_constante, text="Valor constante").pack()
entry_sl_constante = tk.Entry(frame_sl_constante, width=15)
entry_sl_constante.pack()

frame_sl_pert = tk.Frame(ventana)
tk.Label(frame_sl_pert, text="Low").grid(row=0, column=0)
tk.Label(frame_sl_pert, text="Mode").grid(row=0, column=1)
tk.Label(frame_sl_pert, text="High").grid(row=0, column=2)
entry_sl_low = tk.Entry(frame_sl_pert, width=10)
entry_sl_low.grid(row=1, column=0)
entry_sl_mode = tk.Entry(frame_sl_pert, width=10)
entry_sl_mode.grid(row=1, column=1)
entry_sl_high = tk.Entry(frame_sl_pert, width=10)
entry_sl_high.grid(row=1, column=2)

frame_sl_constante.pack()

# Calcular
tk.Button(
    ventana,
    text="Generar modelo y reporte",
    command=crear_modelo,
    bg="#1f77b4",
    fg="white",
    font=("Arial", 11, "bold"),
).pack(pady=20)

ventana.mainloop()