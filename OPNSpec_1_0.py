# Interfaz V1.4

import tkinter as tk
import threading
import serial
import serial.tools.list_ports
from tkinter import ttk, messagebox, filedialog
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import qrcode
from PIL import ImageTk
from datetime import datetime
import os
import time
import webbrowser
import numpy as np
import statistics
#from scipy.signal import savitzky_golay
from scipy.signal import savgol_filter
from scipy import stats
import numpy as np
from PIL import Image, ImageTk

# ======================================================================================== ventana principal

root = tk.Tk()
root.title("OPNSpec V1.3")
root.geometry("1238x795")
root.minsize(650, 625)
root.configure(bg="#333333")

# ======================================================================================== icono de aplicación

try:
    root.iconphoto(False, tk.PhotoImage(file="Quiah.ico"))
except Exception:
    pass

# ======================================================================================== variables globales

ser = None
grabando = False
generando = False
frm =""
frq = 0
datos_x = []
datos_y = []
archivo_actual = None
datos_x_orig = []
datos_y_orig = []
curvas_cargadas = []
curvas_testeadas = []
PALETA = ["#e74c3c", "#3498db", "#9b59b6", "#f39c12", "#1abc9c", "#e67e22", "#2ecc71"]
filtros = ["Filtro", "Mediana", "Media", "Mínimos", "Máximos", "Volatilidad", "Suma móvil", "Savitzky-Golay"]
curvas_suavizadas = []
curvas_editadas = []
ventana_var = tk.IntVar(value=5)   # antes de crear el slider
orden_var   = tk.IntVar(value=2)
tamano_fuente_comentarios = 8
tipo_grafico = "line" 
tipos_grafico = [
    ("Línea", "line"),
    ("Dispersión", "scatter"),
    ("Escalones", "step"),
    ("Barras", "bar"),
    ("Área rellena", "fill"),
    ("Línea + marcadores", "line_markers"),
    ("Histograma", "hist"),  # 👈 NUEVO
]
tipo_ajuste = [
    "Ninguno",
    "Lineal",
    "Cuadrático",
    "Cúbico",
    "Polinomial (grado 4)",
    "Polinomial (grado 5)",
    "Exponencial",
    "Logarítmico",
    "Potencia"
]
tipo_tests = [
    "Test", "Saphiro-Wilk", "Normalidad", "Levene", "Bartlett", "Fligner-Killen",
    "Autocorrelación", "Multicolinealidad",
    "Student", "Mann-Withney", "ANOVA", "Kruskal-Wallis",
    "Chi Sqr", "Pearson", "Spearman", "Logistica",
    "McNemar", "Cochran", "Grubs", "Dixon", "Benford: 1er dígito (1–9)",
    "Benford: 2do dígito (0–9)",
    "Benford: dos dígitos (10–99)",
]
curva_ajuste = None
tipo_test = ""
alpha_var = tk.DoubleVar(value=0.05)
lg = Image.open("Quiah.png")
log = lg.resize((24, 24), Image.Resampling.LANCZOS)
logo = ImageTk.PhotoImage(log)

fnt = ("Arial", 10)

# ======================================================================================== conección serial

def list_ports():
    puertos = [p.device for p in serial.tools.list_ports.comports()]
    combo_puertos["values"] = puertos
    if puertos:
        combo_puertos.current(0)
    else:
        combo_puertos.set("Conecte ESP32")

def conectar():
    casilla_comentarios.insert(tk.END, "# Conectado" + " " + datetime.now().strftime('%Y_%m_%d-%H_%M_%S') + "\n")
    global ser
    puerto = combo_puertos.get()
    if not puerto:
        messagebox.showwarning("Aviso", "Selecciona un puerto.")
        return
    try:
        ser = serial.Serial(puerto, 115200, timeout=1)
        ser.dtr = True
        ser.rts = True
        ser.reset_input_buffer()

        lbl_estado.config(text=f" 📡 Conectado a {puerto}", foreground="green", font=("Arial", 11, "bold") )
        btn_conectar.config(state="disabled")
        btn_desconectar.config(state="normal")
        btn_play.config(state="normal")

        threading.Thread(target=leer_serial, daemon=True).start()
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo conectar:\n{e}")

def leer_serial():
    global ser
    while ser and ser.is_open:
        try:
            if ser.in_waiting:
                linea = ser.readline().decode(errors="ignore").strip()
                if linea:
                    root.after(0, procesar_linea, linea)
        except serial.SerialException as e:
            print("Desconexión detectada:", e)
            root.after(0, desconexion_detectada)
            break
        except Exception as e:
            print("Error lectura:", e)
            break

def desconectar():
    casilla_comentarios.insert(tk.END, "# Desconectado" + " " + datetime.now().strftime('%Y_%m_%d-%H_%M_%S') + "\n")
    global ser, grabando, generando
    if grabando:
        toggle_grabacion()
    else:
        pass
    sndcmd(f"GENFNC:{frm},{0}")
    if ser and ser.is_open:
        ser.close()
    grabando = False
    generando = False
    combo_onda.set("Ninguna")
    ser = None
    lbl_estado.config(text=" 🛸 Desconectado", foreground="red", font=("Arial", 11 , "bold"))
    btn_conectar.config(state="normal")
    btn_desconectar.config(state="disabled")
    btn_play.config(text="▶ Play", bg="#2ecc71", activebackground="#27ae60", state="disabled")
    btn_play.config(state="disabled")

def desconexion_detectada():
    global ser, grabando, led_encendido
    if ser:
        try:
            ser.close()
        except Exception:
            pass
    ser = None
    grabando = False
    led_encendido = False    
    lbl_estado.config(text=" Desconectado (USB)", foreground="red")
    btn_conectar.config(state="normal")
    btn_desconectar.config(state="disabled")
    btn_play.config(state="disabled", text="▶ Iniciar", bg="#2ecc71")

# ======================================================================================== Obtención de datos

def toggle_grabacion():
    global grabando
    if ser is None or not ser.is_open:
        messagebox.showwarning("Aviso", "Conecta ESP32.")
        return
    grabando = not grabando
    if grabando:
        try:
            intervalo = int(spin_intervalo.get())
            if intervalo < 1 or intervalo > 600000:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Intervalo = [1,600000]")
            grabando = False
            return
    if grabando:
        try:
            prom = int(spin_prom.get())
            if prom < 1 or prom > 1000:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Observaciones = [1,1000]")
            grabando = False
            return
    if grabando:
        try:
            prtadca = int(spin_portadca.get())
            if prtadca < 32 or prtadca > 39:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "ADC = [32,39]")
            grabando = False
            return
#    if grabando:
#        try:
#            prtadcb = int(spin_portadcb.get())
#            if prtadcb < 32 or prtadcb > 39:
#                raise ValueError
#        except ValueError:
#            messagebox.showerror("Error", "ADC = [32,39]")
#            grabando = False
#            return
    if grabando:
        try:
            prtdac = int(spin_portdac.get())
            if prtdac < 25 or prtdac > 26:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "DAC = [25,26]")
            grabando = False
            return
    if grabando:
        try:
            potdac = int(spin_powdac.get())
            if potdac < 0 or potdac > 255:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Pot.DAC = [0,255]")
            grabando = False
            return
        datos_x, datos_y = [], []
        replot()
        sndcmd(f"INTERVAL:{intervalo}")
        sndcmd(f"PROMEDIO:{prom}")
        sndcmd(f"PINADCA:{prtadca}")
#        sndcmd(f"PINADCB:{prtadcb}")
        sndcmd(f"PINDAC:{prtdac}")
#        sndcmd(f"VOLDAC:{potdac}")
        sndcmd("START")
        btn_play.config(text="⏹ Alto", bg="#d74c3c", activebackground="#c0392b" )
    else:
        sndcmd("STOP")
        btn_play.config(text="▶ Play", bg="#2ecc71", activebackground="#27ae60" )

def sndcmd(cmd):                                                                                                             # send command
    global ser
    if ser and ser.is_open:
        try:
            ser.write((cmd + "\n").encode())
            print("→ ESP32:", cmd)
        except Exception as e:
            print("Error enviando comando:", e)
    else:
        messagebox.showwarning("Error", "Conecte ESP32.")

def procesar_linea(linea):
    if linea.startswith("#"):
        if   "tem" in linea:
            casilla_comentarios.insert(tk.END, linea + "\n")
        elif "pem" in linea:
            casilla_comentarios.insert(tk.END, linea + "\n")
        elif "padc" in linea:
            casilla_comentarios.insert(tk.END, linea + "\n")
        elif "pdac" in linea:
            casilla_comentarios.insert(tk.END, linea + "\n")
        elif "potdac" in linea:
            casilla_comentarios.insert(tk.END, linea + "\n")
        else:
            casilla_comentarios.insert(tk.END, linea + " " + datetime.now().strftime('%Y_%m_%d-%H_%M_%S') + "\n")
            casilla_comentarios.see(tk.END)
        return
    try:
        partes = linea.replace(";", ",").split(",")
        x = float(partes[0])
        y = float(partes[1])
    except (ValueError, IndexError):
        return
    datos_x.append(x)
    datos_y.append(y)
    casilla_datos.insert(tk.END, f"{x:8.3f}   {y:8.3f}\n")
    casilla_datos.see(tk.END)
    replot()

# ======================================================================================== donar

def mostrar_qr(contenido, titulo="Código QR"):
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=4, )
    qr.add_data(contenido)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white").resize((300, 300))

    # Ventana emergente
    windoge = tk.Toplevel(root)
    try:
        windoge.iconphoto(False, tk.PhotoImage(file="Doge.png"))
    except Exception:
        pass

    windoge.title(titulo)
    windoge.resizable(False, False)
    windoge.configure(bg="white")
    windoge.transient(root)
    windoge.grab_set()
    
    # Mostrar imagen
    photo = ImageTk.PhotoImage(img)
    lbl_img = tk.Label(windoge, image=photo, bg="white")
    lbl_img.image = photo
    lbl_img.pack(padx=20, pady=(20, 10))

    # Texto del contenido (seleccionable)
    lbl_contenido = tk.Label(windoge, text=contenido, bg="white", fg="#333", font=("Courier", 10), wraplength=280, justify="center")
    lbl_contenido.pack(padx=20, pady=(0, 5))

    # Botón para copiar al portapapeles
    btn_copiar = tk.Button(windoge, text="📋 Copiar dirección DOGE", font=("Arial", 10, "bold"), bg="#bb9840", fg="white",
                           command=lambda: copiar_al_portapapeles(contenido, btn_copiar))
    btn_copiar.pack(pady=5, padx=20, fill="x")
    
    btn_APTC = tk.Button(windoge, text="Arduino Para el Trabajo Científico", font=("Arial", 10, "bold"), bg="#356565", fg="white",
                           command=lambda: web_APTC())
    btn_APTC.pack(pady=5, padx=20, fill="x")
    
    btn_TeX = tk.Button(windoge, text="El LaTeXnomicón", font=("Arial", 10, "bold"), bg="#000000", fg="white", command=lambda: web_TeX())
    btn_TeX.pack(pady=5, padx=20, fill="x")

    btn_python = tk.Button(windoge, text="Python_0", font=("Arial", 10, "bold"), bg="#000000", fg="white", command=lambda: web_python())
    btn_python.pack(pady=5, padx=20, fill="x")

    # Botón cerrar
    tk.Button(windoge, text="Cerrar", command=windoge.destroy, font=("Arial", 10, "bold")).pack(pady=(5, 15), padx=20, fill="x")

def copiar_al_portapapeles(texto, boton):
    root.clipboard_clear()
    root.clipboard_append(texto)
    texto_original = boton.cget("text")
    boton.config(text=" ¡ Gracias por tu apoyo, eres lo máximo ! ", bg="#2ecc71")

def web_APTC():
    webbrowser.open("https://www.amazon.com.mx/dp/B0GJG5RVNJ")
def web_TeX():
    webbrowser.open("https://www.amazon.com.mx/dp/B0GJLMB43C")
def web_python():
    webbrowser.open("https://www.amazon.com.mx/dp/B0HKYZQWF7")
def down_driver():
    webbrowser.open("https://www.pololu.com/docs/0j7/all")

# ======================================================================================== guardar datos

def cmd_guardar():
    comentarios = casilla_comentarios.get("1.0", tk.END).strip()
    datos_dat = casilla_datos.get("1.0", tk.END).strip()
    if not datos_dat:
        messagebox.showwarning("Aviso", "No hay datos para guardar.")
        return
    ruta = filedialog.asksaveasfilename(
        defaultextension=".dat",
        filetypes=[("Archivo de texto", "*.dat"), ("Todos", "*.*")],
        initialfile=f"{datetime.now().strftime('%Y_%m_%d-%H_%M_%S')}.dat"
    )
    if not ruta:
        return
    try:
        with open(ruta, "w", encoding="utf-8") as f:
            f.write("# 🎁🎁🎁🎁\n#    OPNSpec   \n# 🚀🚀🚀🚀\n")
            f.write(f"#📅 {datetime.now().strftime('%Y_%m_%d-%H_%M_%S')}\n")
            f.write("# -------------------------------------------\n")
            if comentarios:
                for linea in comentarios.splitlines():
                    f.write(f"# {linea}\n")
            else:
                f.write("# (sin comentarios)\n")
            f.write("# -------------------------------------------\n")
            f.write("# Tiempo(s)    Voltaje(V)\n")
            f.write(datos_dat + "\n")
        messagebox.showinfo("Éxito", f"Archivo guardado en:\n{ruta}")
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo guardar:\n{e}")

def cmd_abrir_espectro():
    global archivo_actual, datos_x_orig, datos_y_orig
    ruta = filedialog.askopenfilename(filetypes=[("Archivo de texto", "*.dat"), ("Todos", "*.*")])
    if not ruta:
        return
    try:
        comentarios, datos = leer_espectro(ruta)
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo leer el archivo:\n{e}")
        return
    if not datos:
        messagebox.showwarning("Aviso", "El archivo no contiene datos numéricos.")
        return
    nombre = os.path.basename(ruta)
    archivo_actual = {"nombre": nombre, "ruta": ruta, "comentarios": comentarios, "x": [p[0] for p in datos], "y": [p[1] for p in datos]}
    datos_x_orig = [p[0] for p in datos]
    datos_y_orig = [p[1] for p in datos]
    casilla_comentarios.delete("1.0", tk.END)
    casilla_datos.delete("1.0", tk.END)
    for x, y in datos:
        casilla_datos.insert(tk.END, f"{x:8.3f}   {y:8.4f}\n")
    casilla_comentarios.insert(tk.END, f"\n# 🪃 {nombre} \n")
    for c in comentarios:
        casilla_comentarios.insert(tk.END, f"# {c}\n")
    casilla_comentarios.see(tk.END)
    graficar_espectro_cargado()
    lbl_archivo_actual.config(text= nombre, font=("Arial",8))
    messagebox.showinfo("Éxito", f"Archivo '{nombre}' cargado.")

def leer_espectro(ruta):
    comentarios = []
    datos = []
    with open(ruta, "r", encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            if linea.startswith("#"):
                comentarios.append(linea.lstrip("# ").rstrip())
                continue
            try:
                #split() #sin argumentos divide por cualquier espacio en blanco
                partes = linea.split()
                if len(partes) >= 2:
                    x = float(partes[0])
                    y = float(partes[1])
                    datos.append((x, y))
            except (ValueError, IndexError):
                continue
    return comentarios, datos

def graficar_espectro_cargado():
    if archivo_actual is None:
        messagebox.showwarning("Aviso", "Abre un archivo.")
        return
    if any(c["nombre"] == archivo_actual["nombre"] for c in curvas_cargadas):
        messagebox.showinfo("Aviso", f"'{archivo_actual['nombre']}' ya está graficado.")
        return
    color = PALETA[len(curvas_cargadas) % len(PALETA)]
    curvas_cargadas.append({"nombre": archivo_actual["nombre"], "x": archivo_actual["x"], "y": archivo_actual["y"], "color": color})
    replot()

# ======================================================================================== replot

def replot():
    ax.clear()

    def plot_data(x, y, color, label, linewidth=1.5, linestyle="-", alpha=0.75):
        if tipo_grafico == "line":
            ax.plot(x, y, color=color, linewidth=linewidth, linestyle=linestyle, alpha=alpha, label=label)
        elif tipo_grafico == "scatter":
            ax.scatter(x, y, color=color, s=10, alpha=alpha, label=label)
        elif tipo_grafico == "step":
            ax.step(x, y, color=color, linewidth=linewidth, where='post', alpha=alpha, label=label)
        elif tipo_grafico == "bar":
            if len(x) > 100:
                step = len(x) // 100
                x_plot, y_plot = x[::step], y[::step]
            else:
                x_plot, y_plot = x, y
            width = (x_plot[1] - x_plot[0]) * 0.8 if len(x_plot) > 1 else 0.1
            ax.bar(x_plot, y_plot, width=width, color=color, alpha=alpha, label=label)
        elif tipo_grafico == "fill":
            ax.fill_between(x, y, color=color, alpha=0.3, label=label)
            ax.plot(x, y, color=color, linewidth=linewidth, linestyle=linestyle, alpha=alpha)
        elif tipo_grafico == "line_markers":
            ax.plot(x, y, color=color, linewidth=linewidth, linestyle=linestyle, alpha=alpha, marker='o', markersize=3, label=label)
        elif tipo_grafico == "hist":
            ax.hist(y, bins=25, color=color, alpha=alpha, edgecolor='gray', linewidth=0.5, label=label)

    if datos_x and datos_y:
        plot_data(datos_x, datos_y, "#2ecc71", "raw", linewidth=1.5, alpha=0.75)

    for c in curvas_cargadas:
        plot_data(c["x"], c["y"], c["color"], c["nombre"], linewidth=2, alpha=0.75)

    for c in curvas_editadas:
        plot_data(c["x"], c["y"], c["color"], c["nombre"], linewidth=2, alpha=0.75)
    
    for c in curvas_suavizadas:
        plot_data(c["x"], c["y"], c["color"], c["nombre"], linewidth=1.0, linestyle="--", alpha=0.5)

    if curva_ajuste:
        ax.plot(curva_ajuste["x"], curva_ajuste["y"], color="#e74c3c", linewidth=0.75, linestyle="-", alpha=0.75,
                label=f"Ajuste: {curva_ajuste['tipo']} (R²={curva_ajuste['r_squared']:.3f})")
    
    if tipo_grafico == "hist":
        ax.set_xlabel("Voltaje (V)")
        ax.set_ylabel("Frecuencia")
        ax.set_title("Distribución")
    else:
        ax.set_xlabel("Tiempo (s)")
        ax.set_ylabel("Voltaje (V)")
        ax.set_title("Observaciones")

    ax.grid(True, linestyle="--", alpha=0.5)

    if datos_x or curvas_cargadas or curvas_suavizadas or curva_ajuste or curvas_testeadas or curvas_editadas:
        ax.legend(loc="upper left", fontsize=7)

    canvas.draw_idle()
    
# ======================================================================================== limpiar

def cmd_limpiar():
    global datos_x, datos_y, datos_x_orig, datos_y_orig, curvas_cargadas, archivo_actual, curvas_suavizadas, curva_ajuste, curvas_testeadas, curvas_editadas
    hay_datos = (datos_x or datos_y or curvas_cargadas or curvas_suavizadas
                 or archivo_actual or curva_ajuste or curvas_testeadas or curvas_editadas)
    if hay_datos:
        confirmar = messagebox.askyesno("Limpiar", "¿Estás seguro de que quieres limpiar todo?\n\n",
            icon=messagebox.WARNING, default=messagebox.NO)
        if not confirmar:
            return  # Usuario canceló
    archivo_actual = None
    curva_ajuste = None
    datos_x, datos_y = [], []
    lbl_archivo_actual.config(text=" 📂 ", font=("Arial", 10, "bold"))
    datos_x_orig, datos_y_orig = [], []
    curvas_cargadas = []
    curvas_suavizadas = []
    curvas_testeadas = []
    combo_ajuste.set("Ninguno")
    filtro = ["Ninguno"]    
    casilla_comentarios.delete("1.0", tk.END)
    casilla_datos.delete("1.0", tk.END)
    tipo_grafico = "line"
    replot()

# ======================================================================================== funciones filtros

def aplicarplot():
    nombre = combo_tiplot.get()
    mapa = dict(tipos_grafico)          # {"Línea": "line", ...}
    tipo = mapa.get(nombre)
    if tipo is None:
        messagebox.showinfo("Aviso", "Selecciona un tipo de gráfico.")
        return
    global tipo_grafico
    tipo_grafico = tipo
    # Sincroniza el combobox con el nombre legible
    for nombre, clave in tipos_grafico:
        if clave == tipo:
            combo_tiplot.set(nombre)
            break
    replot()

def rolling(datos, w, funcs):
    """Aplica una función de ventana deslizante sobre los datos."""
    n = len(datos)
    mitad = w // 2
    salida = []
    for i in range(n):
        ini = max(0, i - mitad)
        fin = min(n, i + mitad + 1)
        ventana_actual = datos[ini:fin]
        salida.append(funcs(ventana_actual))
    return salida

def aplicar():
    filtro = combo_filtros.get()
    if filtro == "Ninguno":
        messagebox.showinfo("Aviso", "Selecciona un filtro.")
        return 
    if not datos_x_orig or not datos_y_orig:
        messagebox.showwarning("Aviso", "Para filtrar, guarda tus datos. Después abre el archivo.")
        return

    y_array = np.array(datos_y_orig, dtype=float)
    if len(y_array) < 10:
        messagebox.showwarning("Aviso", "Se necesitan al menos 10 puntos de datos.")
        return

    w = ventana_var.get()      # 👈 lee el slider de ventana
    o = orden_var.get()        # 👈 lee el slider de orden

    # Savitzky-Golay exige ventana impar y > orden
    if filtro == "Savitzky-Golay":
        w_sg = w if w % 2 == 1 else w + 1
        if w_sg <= o:
            w_sg = o + 2 if (o + 2) % 2 == 1 else o + 3
        try:
            y_suavizado = savgol_filter(y_array, w_sg, o)
            params = {"window": w_sg, "order": o}
        except Exception as e:
            messagebox.showerror("Error", f"Savitzky-Golay falló:\n{e}")
            return
        nombre = f"SG (w={w_sg}, o={o})"

    elif filtro == "Mediana":
        y_suavizado = rolling(datos_y_orig, w, statistics.median)
        params = {"window": w}
        nombre = f"Mediana (w={w})"

    elif filtro == "Media":
        y_suavizado = rolling(datos_y_orig, w, lambda v: sum(v) / len(v))
        params = {"window": w}
        nombre = f"Media (w={w})"

    elif filtro == "Mínimos":
        y_suavizado = rolling(datos_y_orig, w, min)
        params = {"window": w}
        nombre = f"Mínimos (w={w})"

    elif filtro == "Máximos":
        y_suavizado = rolling(datos_y_orig, w, max)
        params = {"window": w}
        nombre = f"Máximos (w={w})"

    elif filtro == "Volatilidad":
        y_suavizado = rolling(datos_y_orig, w,
                              lambda v: statistics.stdev(v) if len(v) > 1 else 0.0)
        params = {"window": w}
        nombre = f"Volatilidad (w={w})"

    elif filtro == "Suma móvil":
        y_suavizado = rolling(datos_y_orig, w, sum)
        params = {"window": w}
        nombre = f"Suma móvil (w={w})"

    else:
        messagebox.showinfo("Aviso", "Selecciona un filtro válido.")
        return

    color = PALETA[len(curvas_suavizadas) % len(PALETA)]
    curvas_suavizadas.append({"nombre": nombre, "x": list(datos_x_orig), "y": list(y_suavizado), "color": color, "params": params})
    replot()

def guardar_suavizado():
    """Guarda una curva suavizada en un archivo de texto."""
    if not curvas_suavizadas:
        messagebox.showwarning("Aviso", 
            "No hay curvas suavizadas.\nAplica un suavizado primero.")
        return

    # Si hay varias, dejar elegir al usuario
    if len(curvas_suavizadas) == 1:
        curva = curvas_suavizadas[0]
    else:
        curva = elegir_curva_suavizada()
        if curva is None:
            return  # Usuario canceló

    # Diálogo para guardar
    ruta = filedialog.asksaveasfilename(
        defaultextension=".txt",
        filetypes=[("Archivo de texto", "*.txt"), ("Todos", "*.*")],
        initialfile=f"{curva['nombre']}_{datetime.now().strftime('%Y_%m_%d-%H_%M_%S')}.txt"
    )
    if not ruta:
        return

    try:
        with open(ruta, "w", encoding="utf-8") as f:
            # Encabezado
            f.write("# ===== OPN Spec - Datos suavizados =====\n")
            f.write(f"# Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"# Método: {curva['metodo']}\n")
            for k, v in curva['params'].items():
                f.write(f"#   {k}: {v}\n")
            f.write(f"# Puntos: {len(curva['x'])}\n")
            f.write("# -------------------------------------------\n")
            
            # Comentarios del usuario (si los hay)
            comentarios = casilla_comentarios.get("1.0", tk.END).strip()
            if comentarios:
                for linea in comentarios.splitlines():
                    f.write(f"# {linea}\n")
            f.write("# -------------------------------------------\n")
            f.write("# Tiempo(s)    Voltaje(V)_suavizado\n")

            # Datos
            for x, y in zip(curva['x'], curva['y']):
                f.write(f"{x:8.3f}   {y:8.4f}\n")

        messagebox.showinfo("Éxito", 
            f"Suavizado guardado en:\n{ruta}\n\n"
            f"Método: {curva['metodo']}\n"
            f"Puntos: {len(curva['x'])}")
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo guardar:\n{e}")

def cmd_guardar_suavizados():
    if not curvas_suavizadas:
        messagebox.showwarning("Aviso", "No hay curvas suavizadas para guardar.\nAplica un filtro primero.")
        return

    # Preguntar si guardar todas en un archivo o una por archivo
    guardar_todas = messagebox.askyesno(
        "Guardar suavizados",
        f"Hay {len(curvas_suavizadas)} curva(s) suavizada(s).\n\n"
        "¿Guardar TODAS en un solo archivo?\n"
        "(Sí = un archivo | No = un archivo por curva)"
    )

    if guardar_todas:
        _guardar_todas_en_uno()
    else:
        _guardar_una_por_archivo()

def _guardar_todas_en_uno():
    ruta = filedialog.asksaveasfilename(
        defaultextension=".dat",
        filetypes=[("Archivo de texto", "*.dat"), ("Todos", "*.*")],
        initialfile=f"suavizados_{datetime.now().strftime('%Y_%m_%d-%H_%M_%S')}.dat"
    )
    if not ruta:
        return

    try:
        with open(ruta, "w", encoding="utf-8") as f:
            f.write("# 🎁🎁🎁🎁\n#  OPNSpec - Suavizados\n# 🚀🚀🚀🚀\n")
            f.write(f"#📅 {datetime.now().strftime('%Y_%m_%d-%H_%M_%S')}\n")
            f.write("# -------------------------------------------\n")
            for i, c in enumerate(curvas_suavizadas, start=1):
                params = c.get("params", {})
                params_txt = ", ".join(f"{k}={v}" for k, v in params.items())
                f.write(f"# Curva {i}: {c['nombre']}")
                if params_txt:
                    f.write(f"  [{params_txt}]")
                f.write("\n")
            f.write("# -------------------------------------------\n")

            # Escribir en columnas: tiempo | curva1 | curva2 | ...
            f.write("# Tiempo(s)")
            for c in curvas_suavizadas:
                f.write(f"\t{c['nombre']}")
            f.write("\n")

            # Asumimos que todas comparten la misma x (vienen de datos_x_orig)
            x_ref = curvas_suavizadas[0]["x"]
            n = len(x_ref)
            for i in range(n):
                fila = f"{x_ref[i]:10.4f}"
                for c in curvas_suavizadas:
                    y = c["y"][i] if i < len(c["y"]) else float("nan")
                    fila += f"\t{float(y):10.6f}"
                f.write(fila + "\n")

        messagebox.showinfo("Éxito", f"Suavizados guardados en:\n{ruta}")
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo guardar:\n{e}")

def _guardar_una_por_archivo():
    carpeta = filedialog.askdirectory(title="Selecciona carpeta para guardar los suavizados")
    if not carpeta:
        return

    try:
        guardados = 0
        for c in curvas_suavizadas:
            # Nombre seguro: reemplaza caracteres problemáticos
            nombre_limpio = (c["nombre"]
                             .replace(" ", "_")
                             .replace("(", "")
                             .replace(")", "")
                             .replace("=", "")
                             .replace(",", ""))
            nombre_archivo = f"{nombre_limpio}_{datetime.now().strftime('%Y_%m_%d-%H_%M_%S')}.dat"
            ruta = os.path.join(carpeta, nombre_archivo)

            params = c.get("params", {})
            params_txt = ", ".join(f"{k}={v}" for k, v in params.items())

            with open(ruta, "w", encoding="utf-8") as f:
                f.write("# 🎁🎁🎁🎁\n#  OPNSpec - Suavizado\n# 🚀🚀🚀🚀\n")
                f.write(f"#📅 {datetime.now().strftime('%Y_%m_%d-%H_%M_%S')}\n")
                f.write("# -------------------------------------------\n")
                f.write(f"# Filtro: {c['nombre']}\n")
                if params_txt:
                    f.write(f"# Parámetros: {params_txt}\n")
                f.write("# -------------------------------------------\n")
                f.write("# Tiempo(s)    Valor(V)\n")
                for x, y in zip(c["x"], c["y"]):
                    f.write(f"{float(x):10.4f}   {float(y):10.6f}\n")
            guardados += 1

        messagebox.showinfo("Éxito", f"{guardados} archivo(s) guardado(s) en:\n{carpeta}")
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo guardar:\n{e}")

def cmd_quitar_ultimo_suavizado():
    if not curvas_suavizadas:
        messagebox.showinfo("Aviso", "No hay curvas suavizadas que quitar.")
        return
    eliminada = curvas_suavizadas.pop()
    replot()
    messagebox.showinfo("Listo", f"Se quitó: {eliminada['nombre']}")

    tamano_fuente_comentarios = 11

def cmd_quitar_editado():
    if not curvas_editadas:
        return
    eliminada = curvas_editadas.pop()
    replot()

    tamano_fuente_comentarios = 11

def aumentar_fuente():
    global tamano_fuente_comentarios
    tamano_fuente_comentarios = min(13, tamano_fuente_comentarios + 1)
    casilla_comentarios.config(font=("Arial", tamano_fuente_comentarios))
    casilla_datos.config(font=("Arial", tamano_fuente_comentarios))

def disminuir_fuente():
    global tamano_fuente_comentarios
    tamano_fuente_comentarios = max(6, tamano_fuente_comentarios - 1)
    casilla_comentarios.config(font=("Arial", tamano_fuente_comentarios))
    casilla_datos.config(font=("Arial", tamano_fuente_comentarios))

def cmd_estadisticos():
    if not datos_y_orig:
        messagebox.showwarning("Aviso", "No hay datos para analizar.\nPrimero mide o carga un archivo.")
        return

    y = datos_y_orig
    x = datos_x_orig

    n = len(y)
    media = statistics.mean(y)
    mediana = statistics.median(y)
    moda = statistics.mode(y) if len(set(y)) < n else "N/A"
    
    desv_std = statistics.stdev(y) if n > 1 else 0
    varianza = statistics.variance(y) if n > 1 else 0
    coef_var = (desv_std / media * 100) if media != 0 else 0
    
    minimo = min(y)
    maximo = max(y)
    rango = maximo - minimo
    
    y_sorted = sorted(y)
    p25 = y_sorted[n // 4] if n >= 4 else y_sorted[0]
    p50 = y_sorted[n // 2]
    p75 = y_sorted[3 * n // 4] if n >= 4 else y_sorted[-1]
    iqr = p75 - p25  # Rango intercuartílico
    
    error_std = desv_std / (n ** 0.5) if n > 0 else 0
    
    duracion = x[-1] - x[0] if len(x) > 1 else 0
    
    nombre_archivo = archivo_actual["nombre"] if archivo_actual else "Medición en vivo"
    
    reporte = f"""
# ════════════
# ESTADÍSTICOS
# ════════════
# Archivo: {nombre_archivo}
# Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
# Puntos: {n}
# ════════════

#   TENDENCIA CENTRAL
#   Media:           {media:.6f}
#   Mediana:         {mediana:.6f}
#   Moda:            {moda if isinstance(moda, str) else f"{moda:.6f}"}

#   VARIABILIDAD
#   Desv. Estándar:  {desv_std:.6f}
#   Varianza:        {varianza:.6f} ²
#   Coef. Var.:      {coef_var:.2f}%
#   E. Estándar:     {error_std:.6f}

#   RANGO Y DISTRIBUCIÓN
#   Mínimo:          {minimo:.6f}
#   Máximo:          {maximo:.6f}
#   Rango:           {rango:.6f}
#   Percentil 25%:   {p25:.6f}
#   Percentil 50%:   {p50:.6f}
#   Percentil 75%:   {p75:.6f}
#   Rango Interc.:   {iqr:.6f}

#   TIEMPO
#   Duración total:  {duracion:.3f} s
# ════════════
"""
    
    # Mostrar en casilla de comentarios
    casilla_comentarios.insert(tk.END, reporte)
    casilla_comentarios.see(tk.END)
    
    messagebox.showinfo("Análisis completo", 
        f"Estadísticos calculados para {n} puntos.\n"
        f"Revisa la casilla de comentarios.")

# ======================================================================================== ajuste

def ajustar_curva():
    """Ajusta los datos según el tipo seleccionado y muestra parámetros."""
    global curva_ajuste  # 👈 AQUÍ, al inicio de la función
    
    if not datos_x_orig or not datos_y_orig:
        messagebox.showwarning("Aviso", "Carga un archivo")
        return
    
    tipo = combo_ajuste.get()
    
    if tipo == "Ninguno":
        return
    
    x = np.array(datos_x_orig)
    y = np.array(datos_y_orig)
    
    try:
        if tipo == "Lineal":
            # y = mx + b
            coef = np.polyfit(x, y, 1)
            m, b = coef
            y_ajustado = m * x + b
            params = f"y = {m:.6f}x + {b:.6f}"
            
        elif tipo == "Cuadrático":
            # y = ax² + bx + c
            coef = np.polyfit(x, y, 2)
            a, b, c = coef
            y_ajustado = a * x**2 + b * x + c
            params = f"y = {a:.6f}x² + {b:.6f}x + {c:.6f}"
            
        elif tipo == "Cúbico":
            # y = ax³ + bx² + cx + d
            coef = np.polyfit(x, y, 3)
            a, b, c, d = coef
            y_ajustado = a * x**3 + b * x**2 + c * x + d
            params = f"y = {a:.6f}x³ + {b:.6f}x² + {c:.6f}x + {d:.6f}"
            
        elif tipo == "Polinomial 4°":
            coef = np.polyfit(x, y, 4)
            y_ajustado = np.polyval(coef, x)
            params = "Polinomio grado 4 (coeficientes en comentarios)"
            
        elif tipo == "Polinomial 5°":
            coef = np.polyfit(x, y, 5)
            y_ajustado = np.polyval(coef, x)
            params = "Polinomio grado 5 (coeficientes en comentarios)"
            
        elif tipo == "Exponencial":
            # y = a * e^(bx)
            # Linealizar: ln(y) = ln(a) + bx
            if np.any(y <= 0):
                messagebox.showerror("Error", 
                    "El ajuste exponencial requiere valores positivos.")
                return
            coef = np.polyfit(x, np.log(y), 1)
            b, ln_a = coef
            a = np.exp(ln_a)
            y_ajustado = a * np.exp(b * x)
            params = f"y = {a:.6f} · e^({b:.6f}x)"
            
        elif tipo == "Logarítmico":
            # y = a * ln(x) + b
            if np.any(x <= 0):
                messagebox.showerror("Error", 
                    "El ajuste logarítmico requiere x > 0.")
                return
            coef = np.polyfit(np.log(x), y, 1)
            a, b = coef
            y_ajustado = a * np.log(x) + b
            params = f"y = {a:.6f} · ln(x) + {b:.6f}"
            
        elif tipo == "Potencia":
            # y = a * x^b
            # Linealizar: ln(y) = ln(a) + b·ln(x)
            if np.any(x <= 0) or np.any(y <= 0):
                messagebox.showerror("Error", 
                    "El ajuste de potencia requiere x > 0 y y > 0.")
                return
            coef = np.polyfit(np.log(x), np.log(y), 1)
            b, ln_a = coef
            a = np.exp(ln_a)
            y_ajustado = a * x**b
            params = f"y = {a:.6f} · x^({b:.6f})"
        
        # Calcular R² (coeficiente de determinación)
        ss_res = np.sum((y - y_ajustado)**2)
        ss_tot = np.sum((y - np.mean(y))**2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0

        curva_ajuste = {
            "x": x,
            "y": y_ajustado,
            "tipo": tipo,
            "params": params,
            "r_squared": float(r_squared)}
        
        # Mostrar en comentarios
        nombre_archivo = archivo_actual["nombre"] if archivo_actual else "Medición en vivo"
        
        reporte = f"""
# ═══════════════════════════════════════════
# 📈 AJUSTE DE CURVA
# ═══════════════════════════════════════════
# Archivo: {nombre_archivo}
# Tipo: {tipo}
# Ecuación: {params}
# R²: {r_squared:.6f}
# ═══════════════════════════════════════════
"""
        
        # Para polinomios de grado alto, mostrar coeficientes
        if "Polinomial" in tipo:
            grado = 4 if "grado 4" in tipo else 5
            coef = np.polyfit(x, y, grado)
            reporte += "# Coeficientes:\n"
            for i, c in enumerate(coef[::-1]):
                reporte += f"#   a{i} = {c:.6f}\n"
            reporte += "# ═══════════════════════════════════════════\n"
        
        casilla_comentarios.insert(tk.END, reporte)
        casilla_comentarios.see(tk.END)
        
        replot()
        
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo ajustar la curva:\n{e}")

def cmd_quitar_ajuste():
    global curva_ajuste
    if curva_ajuste is None:
        messagebox.showinfo("Aviso", "No hay curva de ajuste que quitar.")
        return
    tipo_eliminado = curva_ajuste["tipo"]
    curva_ajuste = None
    combo_ajuste.set("Ninguno")
    replot()
    messagebox.showinfo("Listo", f"Se quitó el ajuste: {tipo_eliminado}")

# ======================================================================================== Funciónes

def cmd_genfnc():
    global generando, frm, frq
    if ser is None or not ser.is_open:
        messagebox.showwarning("Aviso", "Conecta ESP32.")
        return
    try:
        frq = float(spinbox_onda.get())
        frm = str(combo_onda.get())
        if frq < 0 or frq > 312:
            raise ValueError
    except ValueError:
        messagebox.showerror( "Aviso", " Frecuencia =[0,312] ")
        generando = False
        return
    if frq == 0:
        combo_onda.set("Nunguna")
    print(f"GENFNC:{frm},{frq}")
    sndcmd(f"GENFNC:{frm},{frq}")

# ======================================================================================== plott his
    
def cmd_graficar_desde_casilla():
    """Lee el contenido de casilla_datos, lo parsea y lo agrega como nueva curva cargada."""
    contenido = casilla_datos.get("1.0", tk.END).strip()
    if not contenido:
        messagebox.showwarning("Aviso", "La casilla de datos está vacía.")
        return
    # Parsear líneas: acepta "x y", "x,y", "x;y", "x\ty"
    datos = []
    for num_linea, linea in enumerate(contenido.splitlines(), start=1):
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        # Normalizar separadores
        limpia = linea.replace(";", " ").replace(",", " ").replace("\t", " ")
        partes = limpia.split()
        if len(partes) < 2:
            continue
        try:
            x = float(partes[0])
            y = float(partes[1])
            datos.append((x, y))
        except ValueError:
            # Línea no numérica: la ignoramos silenciosamente
            continue

    if not datos:
        messagebox.showwarning("Aviso", "No se encontraron pares numéricos (x, y) válidos.")
        return

    # Nombre único para la nueva curva
    base_nombre = f"editado_{datetime.now().strftime('%H%M%S')}"
    nombre = base_nombre
    contador = 1
    nombres_existentes = {c["nombre"] for c in curvas_cargadas}
    while nombre in nombres_existentes:
        contador += 1
        nombre = f"{base_nombre}_{contador}"

    color = PALETA[len(curvas_cargadas) % len(PALETA)]

    curvas_editadas.append({
        "nombre": nombre,
        "x": [p[0] for p in datos],
        "y": [p[1] for p in datos],
        "color": color,
    })

    # Actualizar datos "originales" para que filtros/ajustes trabajen sobre esto
    global datos_x_orig, datos_y_orig
    datos_x_orig = [p[0] for p in datos]
    datos_y_orig = [p[1] for p in datos]

    replot()
    messagebox.showinfo("Listo", f"Curva '{nombre}' graficada con {len(datos)} puntos.")

def cmd_xpotTeX():
    casilla_comentarios.insert(tk.END, TeXa + casilla_datos.get("1.0", tk.END).strip() + TeXb)
    casilla_comentarios.see(tk.END)

TeXa = r"""\documentclass[margin=1pt]{standalone}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18, width=10cm, height=6.18cm}
\usepackage{xcolor}
\begin{document}
\begin{tikzpicture}
\begin{axis}
[ xlabel= tiempo (s), ylabel= Voltaje (V) ]
\addplot [] {
"""

TeXb = r"""
};
\end{axis}
\end{tikzpicture}
\end{document}"""

# ======================================================================================== tests

def _parsear_casilla_datos():
    """Devuelve (xs, ys) numéricos a partir de casilla_datos, o (None, None)."""
    contenido = casilla_datos.get("1.0", tk.END).strip()
    if not contenido:
        messagebox.showwarning("Aviso", "La casilla de datos está vacía.")
        return None, None
    xs, ys = [], []
    for linea in contenido.splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        limpia = linea.replace(";", " ").replace(",", " ").replace("\t", " ")
        partes = limpia.split()
        if len(partes) < 2:
            continue
        try:
            xs.append(float(partes[0]))
            ys.append(float(partes[1]))
        except ValueError:
            continue
    if not ys:
        messagebox.showwarning("Aviso", "No se encontraron pares numéricos (x, y) válidos.")
        return None, None
    return np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)


def _reporte_test(titulo, lineas, alpha=None):
    """Escribe un reporte uniforme en casilla_comentarios."""
    alpha_txt = f"# Nivel α:        {alpha}\n" if alpha is not None else ""
    cuerpo = "\n".join(f"# {k:<16}{v}" for k, v in lineas)
    reporte = (
        "\n# ═══════════════════════════════════════════\n"
        f"# 🧪 {titulo}\n"
        "# ═══════════════════════════════════════════\n"
        f"{cuerpo}\n"
        f"{alpha_txt}"
        "# ═══════════════════════════════════════════\n"
    )
    casilla_comentarios.insert(tk.END, reporte)
    casilla_comentarios.see(tk.END)

def _formato_grupos_necesarios(nombre_test, formato):
    """Mensaje uniforme para tests que necesitan otra estructura de datos."""
    messagebox.showinfo(
        f"{nombre_test} — formato requerido",
        f"Este test necesita un formato distinto al par (x, y) actual.\n\n"
        f"Formato esperado:\n{formato}\n\n"
        f"Cuando tengas el archivo con ese formato, ábrelo y vuelve a intentarlo."
    )

def _alpha_actual():
    try:
        a = float(alpha_var.get())
        if a <= 0 or a >= 1:
            return 0.05
        return a
    except Exception:
        return 0.05
    
# ---------- A1. Shapiro-Wilk ----------
def tst_SW(ys, alpha=0.05):
    data = np.asarray(ys, dtype=float)
    data = data[~np.isnan(data)]
    if len(data) < 3:
        messagebox.showwarning("Aviso", "Shapiro-Wilk requiere ≥ 3 observaciones.")
        return
    W, p = stats.shapiro(data)
    normal = p > alpha
    _reporte_test(
        "TEST DE SHAPIRO-WILK",
        [
            ("Muestra",       f"n = {len(data)}"),
            ("Estadístico W", f"{W:.6f}"),
            ("p-valor",       f"{p:.6f}"),
            ("Conclusión",    "NO rechaza normalidad" if normal
                              else "RECHAZA normalidad"),
        ],
        alpha=alpha,
    )


# ---------- A2. Kolmogorov-Smirnov (Lilliefors) ----------
def tst_normalidad(ys, alpha=0.05):
    """K-S con corrección de Lilliefors (media y varianza estimadas)."""
    data = np.asarray(ys, dtype=float)
    data = data[~np.isnan(data)]
    if len(data) < 4:
        messagebox.showwarning("Aviso", "K-S (Lilliefors) requiere ≥ 4 observaciones.")
        return

    # Estandarizar: (x - mean) / std
    mu, sigma = data.mean(), data.std(ddof=1)
    if sigma == 0:
        messagebox.showwarning("Aviso", "La desviación estándar es 0; no se puede aplicar K-S.")
        return
    z = (data - mu) / sigma

    # K-S estándar contra N(0,1)
    D, p = stats.kstest(z, 'norm')

    # Corrección de Lilliefors para p-valor aproximado (tabla de Dallal-Wilkinson)
    n = len(data)
    # Aproximación asintótica de Lilliefors
    if p < 0.20:
        p_lilliefors = np.exp(-7.01256 * D**2 * (n + 2.78019)
                              + 2.99587 * D * np.sqrt(n + 2.78019)
                              - 0.122119 + 0.974598 / np.sqrt(n)
                              + 1.67997 / n)
        p_lilliefors = min(max(p_lilliefors, 0.0), 1.0)
    else:
        p_lilliefors = p

    normal = p_lilliefors > alpha
    _reporte_test(
        "TEST DE KOLMOGOROV-SMIRNOV (Lilliefors)",
        [
            ("Muestra",       f"n = {len(data)}"),
            ("Media",         f"{mu:.6f}"),
            ("Desv. estándar", f"{sigma:.6f}"),
            ("Estadístico D", f"{D:.6f}"),
            ("p-valor (K-S)", f"{p:.6f}"),
            ("p-valor (Lill.)", f"{p_lilliefors:.6f}"),
            ("Conclusión",    "NO rechaza normalidad" if normal
                              else "RECHAZA normalidad"),
        ],
        alpha=alpha,
    )


# ---------- A3. Levene (igualdad de varianzas) ----------
def tst_levene(xs, ys, alpha=0.05):
    """Levene: ¿la varianza de y es igual entre grupos definidos por x?"""
    # Agrupar y por valor de x (cada x distinto = un grupo)
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    mask = ~np.isnan(xs) & ~np.isnan(ys)
    xs, ys = xs[mask], ys[mask]

    grupos = {}
    for xv, yv in zip(xs, ys):
        grupos.setdefault(xv, []).append(yv)

    # Levene con 2 grupos necesita al menos 2 muestras por grupo
    grupos_validos = [g for g in grupos.values() if len(g) >= 2]
    if len(grupos_validos) < 2:
        messagebox.showwarning(
            "Aviso",
            "Levene necesita al menos 2 grupos con ≥ 2 observaciones cada uno.\n"
            "Actualmente hay pocos valores distintos de x o muestras muy pequeñas."
        )
        return

    W, p = stats.levene(*grupos_validos, center='median')
    iguales = p > alpha
    _reporte_test(
        "TEST DE LEVENE (homocedasticidad)",
        [
            ("Grupos",        len(grupos_validos)),
            ("Estadístico W", f"{W:.6f}"),
            ("p-valor",       f"{p:.6f}"),
            ("Conclusión",    "Varianzas iguales" if iguales
                              else "Varianzas distintas"),
        ],
        alpha=alpha,
    )


# ---------- A4. Bartlett (igualdad de varianzas, asume normalidad) ----------
def tst_bartlett(xs, ys, alpha=0.05):
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    mask = ~np.isnan(xs) & ~np.isnan(ys)
    xs, ys = xs[mask], ys[mask]

    grupos = {}
    for xv, yv in zip(xs, ys):
        grupos.setdefault(xv, []).append(yv)

    grupos_validos = [g for g in grupos.values() if len(g) >= 2]
    if len(grupos_validos) < 2:
        messagebox.showwarning(
            "Aviso",
            "Bartlett necesita al menos 2 grupos con ≥ 2 observaciones cada uno."
        )
        return

    T, p = stats.bartlett(*grupos_validos)
    iguales = p > alpha
    _reporte_test(
        "TEST DE BARTLETT (homocedasticidad)",
        [
            ("Grupos",        len(grupos_validos)),
            ("Estadístico T", f"{T:.6f}"),
            ("p-valor",       f"{p:.6f}"),
            ("Conclusión",    "Varianzas iguales" if iguales
                              else "Varianzas distintas"),
        ],
        alpha=alpha,
    )


# ---------- A5. Fligner-Killeen (homocedasticidad robusta) ----------
def tst_fligner(xs, ys, alpha=0.05):
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    mask = ~np.isnan(xs) & ~np.isnan(ys)
    xs, ys = xs[mask], ys[mask]

    grupos = {}
    for xv, yv in zip(xs, ys):
        grupos.setdefault(xv, []).append(yv)

    grupos_validos = [g for g in grupos.values() if len(g) >= 2]
    if len(grupos_validos) < 2:
        messagebox.showwarning(
            "Aviso",
            "Fligner-Killeen necesita al menos 2 grupos con ≥ 2 observaciones cada uno."
        )
        return

    stat, p = stats.fligner(*grupos_validos)
    iguales = p > alpha
    _reporte_test(
        "TEST DE FLIGNER-KILLEEN (homocedasticidad)",
        [
            ("Grupos",        len(grupos_validos)),
            ("Estadístico χ²", f"{stat:.6f}"),
            ("p-valor",       f"{p:.6f}"),
            ("Conclusión",    "Varianzas iguales" if iguales
                              else "Varianzas distintas"),
        ],
        alpha=alpha,
    )

# ---------- B1. Pearson ----------
def tst_pearson(xs, ys, alpha=0.05):
    """Correlación lineal de Pearson entre x e y."""
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    mask = ~np.isnan(xs) & ~np.isnan(ys)
    xs, ys = xs[mask], ys[mask]

    if len(xs) < 3:
        messagebox.showwarning("Aviso", "Pearson requiere ≥ 3 pares válidos.")
        return

    r, p = stats.pearsonr(xs, ys)
    significativa = p <= alpha

    if abs(r) < 0.3:
        fuerza = "débil"
    elif abs(r) < 0.7:
        fuerza = "moderada"
    else:
        fuerza = "fuerte"
    direccion = "positiva" if r > 0 else "negativa"

    _reporte_test(
        "TEST DE CORRELACIÓN DE PEARSON",
        [
            ("Muestra",       f"n = {len(xs)}"),
            ("Coef. r",       f"{r:.6f}"),
            ("r²",            f"{r*r:.6f}"),
            ("p-valor",       f"{p:.6f}"),
            ("Fuerza",        f"{fuerza} {direccion}"),
            ("Conclusión",    "Correlación significativa" if significativa
                              else "Sin correlación significativa"),
        ],
        alpha=alpha,
    )

def tst_spearman(xs, ys, alpha=0.05):
    """Correlación de rangos de Spearman (no paramétrica, monótona)."""
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    mask = ~np.isnan(xs) & ~np.isnan(ys)
    xs, ys = xs[mask], ys[mask]

    if len(xs) < 3:
        messagebox.showwarning("Aviso", "Spearman requiere ≥ 3 pares válidos.")
        return

    rho, p = stats.spearmanr(xs, ys)
    significativa = p <= alpha

    if abs(rho) < 0.3:
        fuerza = "débil"
    elif abs(rho) < 0.7:
        fuerza = "moderada"
    else:
        fuerza = "fuerte"
    direccion = "positiva" if rho > 0 else "negativa"

    _reporte_test(
        "TEST DE CORRELACIÓN DE SPEARMAN",
        [
            ("Muestra",       f"n = {len(xs)}"),
            ("Coef. ρ",       f"{rho:.6f}"),
            ("p-valor",       f"{p:.6f}"),
            ("Fuerza",        f"{fuerza} {direccion}"),
            ("Conclusión",    "Correlación monótona significativa" if significativa
                              else "Sin correlación monótona significativa"),
        ],
        alpha=alpha,
    )

def tst_chi2(xs, ys, alpha=0.05, n_bins=3):
    """
    Chi-cuadrado de independencia.
    Como los datos son continuos (x, y), se discretizan en n_bins
    cuantiles cada uno, formando una tabla n_bins × n_bins.
    """
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    mask = ~np.isnan(xs) & ~np.isnan(ys)
    xs, ys = xs[mask], ys[mask]

    if len(xs) < n_bins * 2:
        messagebox.showwarning(
            "Aviso",
            f"Chi² con {n_bins}×{n_bins} bins requiere ≥ {n_bins*2} pares."
        )
        return

    # Discretizar por cuantiles (qcut manual)
    def _discretizar(arr, k):
        # np.quantile para cortes equiespaciados; evita duplicados
        cortes = np.quantile(arr, np.linspace(0, 1, k + 1)[1:-1])
        cortes = np.unique(cortes)
        if len(cortes) == 0:
            return np.zeros_like(arr, dtype=int)
        return np.digitize(arr, cortes)

    bx = _discretizar(xs, n_bins)
    by = _discretizar(ys, n_bins)

    # Tabla de contingencia
    tabla = np.zeros((n_bins, n_bins), dtype=int)
    for i, j in zip(bx, by):
        tabla[i, j] += 1

    # Si alguna fila/columna es toda cero, chi2_contingency falla
    tabla = tabla[tabla.sum(axis=1) > 0][:, tabla.sum(axis=0) > 0]
    if tabla.shape[0] < 2 or tabla.shape[1] < 2:
        messagebox.showwarning(
            "Aviso",
            "La tabla de contingencia quedó demasiado pequeña (una sola fila o columna).\n"
            "Prueba con más datos o cambia n_bins."
        )
        return

    chi2, p, dof, esperado = stats.chi2_contingency(tabla, correction=False)
    independientes = p > alpha

    lineas = [
        ("Muestra",       f"n = {len(xs)}"),
        ("Tabla",         f"{tabla.shape[0]}×{tabla.shape[1]}"),
        ("χ²",            f"{chi2:.6f}"),
        ("Grados libertad", dof),
        ("p-valor",       f"{p:.6f}"),
        ("Conclusión",    "x e y son independientes" if independientes
                          else "x e y están asociados"),
    ]
    # Advertencia sobre celdas con frecuencia esperada baja
    if (esperado < 5).any():
        lineas.append(("⚠ Advertencia", "Hay celdas con fe < 5 (χ² menos fiable)"))

    _reporte_test("TEST DE CHI-CUADRADO (independencia)", lineas, alpha=alpha)

def tst_durbin_watson(ys, alpha=0.05):
    """
    Durbin-Watson para autocorrelación de primer orden.
    Estadístico DW ∈ [0, 4]:
      ~2  → sin autocorrelación
      <2  → autocorrelación positiva
      >2  → autocorrelación negativa
    """
    ys = np.asarray(ys, dtype=float)
    ys = ys[~np.isnan(ys)]
    n = len(ys)
    if n < 3:
        messagebox.showwarning("Aviso", "Durbin-Watson requiere ≥ 3 observaciones.")
        return

    diffs = np.diff(ys)                # y_t - y_{t-1}
    dw = np.sum(diffs**2) / np.sum(ys**2)

    # Regla aproximada (no es p-valor exacto; Durbin-Watson no da p directo)
    if dw < 1.5:
        interpretacion = "Autocorrelación positiva"
    elif dw > 2.5:
        interpretacion = "Autocorrelación negativa"
    else:
        interpretacion = "Sin autocorrelación apreciable"

    _reporte_test(
        "TEST DE DURBIN-WATSON (autocorrelación)",
        [
            ("Muestra",       f"n = {n}"),
            ("Estadístico DW", f"{dw:.6f}"),
            ("Interpretación", interpretacion),
            ("Nota",          "2.0 ≈ sin autocorrelación (rango 0–4)"),
        ],
        alpha=alpha,
    )

def cmd_tst():
    tipo = combo_tests.get()
    if tipo == "Ninguno":
        return

    # ---- Tests con formato especial (no usan pares x,y) ----
    if tipo == "McNemar":
        tst_mcnemar()
        return
    if tipo == "Cochran":
        tst_cochran()
        return
    if tipo == "VIF":
        tst_vif()
        return
    if tipo == "Logistica":
        tst_logistica()
        return

    # ---- A partir de aquí, sí necesitamos (x, y) ----
    xs, ys = _parsear_casilla_datos()
    if ys is None:
        return

    global curvas_testeadas, datos_x_orig, datos_y_orig
    nombre = f"Testeado_{datetime.now().strftime('%H%M%S')}"
    curvas_testeadas.append({
        "nombre": nombre,
        "x": xs.tolist(),
        "y": ys.tolist(),
    })
    datos_x_orig, datos_y_orig = xs.tolist(), ys.tolist()

    # -------- Despacho normal --------
    if tipo == "Saphiro-Wilk":
        tst_SW(ys)
    elif tipo == "Normalidad":
        tst_normalidad(ys)
    elif tipo == "Levene":
        tst_levene(xs, ys)
    elif tipo == "Bartlett":
        tst_bartlett(xs, ys)
    elif tipo == "Fligner-Killen":
        tst_fligner(xs, ys)
    elif tipo == "Pearson":
        tst_pearson(xs, ys)
    elif tipo == "Spearman":
        tst_spearman(xs, ys)
    elif tipo == "Chi Sqr":
        tst_chi2(xs, ys)
    elif tipo == "Autocorrelación":
        tst_durbin_watson(ys)
    elif tipo == "Student":
        mu0 = _pedir_mu0()
        if mu0 is not None:
            tst_student(ys, mu0)
    elif tipo == "Mann-Withney":
        tst_mann_whitney(xs, ys)
    elif tipo == "ANOVA":
        tst_anova(xs, ys)
    elif tipo == "Kruskal-Wallis":
        tst_kruskal(xs, ys)
    elif tipo == "Grubs":
        modo = _preguntar_iterar_grubbs()
        if modo is not None:
            tst_grubbs(ys, alpha=alpha, iterar=modo)
    elif tipo == "Dixon":
        tst_dixon(ys)
    else:
        messagebox.showinfo("Aviso", f"El test '{tipo}' aún no está implementado.")

def _agrupar_por_x(xs, ys):
    """
    Devuelve un dict {valor_x: [lista_de_y]} ordenado por valor de x.
    Ignora NaN.
    """
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    mask = ~np.isnan(xs) & ~np.isnan(ys)
    xs, ys = xs[mask], ys[mask]

    grupos = {}
    for xv, yv in zip(xs, ys):
        grupos.setdefault(float(xv), []).append(float(yv))
    return dict(sorted(grupos.items()))

def tst_student(ys, mu0, alpha=0.05):
    """t de Student para una muestra: H0: media = mu0."""
    ys = np.asarray(ys, dtype=float)
    ys = ys[~np.isnan(ys)]
    n = len(ys)
    if n < 2:
        messagebox.showwarning("Aviso", "t de Student requiere ≥ 2 observaciones.")
        return

    t_stat, p = stats.ttest_1samp(ys, popmean=mu0)
    media = ys.mean()
    sd = ys.std(ddof=1)
    se = sd / np.sqrt(n)
    gl = n - 1

    # Intervalo de confianza 95 %
    t_crit = stats.t.ppf(1 - alpha/2, gl)
    ic_inf = media - t_crit * se
    ic_sup = media + t_crit * se

    rechaza = p < alpha
    _reporte_test(
        "TEST t DE STUDENT (una muestra)",
        [
            ("Muestra",       f"n = {n}"),
            ("Media",         f"{media:.6f}"),
            ("μ₀ (hipótesis)", f"{mu0:.6f}"),
            ("Desv. estándar", f"{sd:.6f}"),
            ("Error estándar", f"{se:.6f}"),
            ("Estadístico t", f"{t_stat:.6f}"),
            ("Grados libertad", gl),
            ("p-valor",       f"{p:.6f}"),
            ("IC 95 %",       f"[{ic_inf:.4f}, {ic_sup:.4f}]"),
            ("Conclusión",    "Rechaza H₀: media ≠ μ₀" if rechaza
                              else "No rechaza H₀: media ≈ μ₀"),
        ],
        alpha=alpha,
    )


def _pedir_mu0():
    """Diálogo modal para pedir μ₀. Devuelve float o None."""
    dlg = tk.Toplevel(root)
    dlg.title("t de Student — μ₀")
    dlg.transient(root)
    dlg.grab_set()
    dlg.resizable(False, False)

    tk.Label(dlg, text="Valor de μ₀ (media hipotética):", font=("Arial", 10)).pack(padx=12, pady=(12, 4))
    var = tk.StringVar(value="0")
    entry = tk.Entry(dlg, textvariable=var, font=("Arial", 11), width=15, justify="center")
    entry.pack(padx=12, pady=4)
    entry.focus_set()
    entry.select_range(0, tk.END)

    resultado = {"mu0": None}

    def _ok(event=None):
        try:
            resultado["mu0"] = float(var.get())
        except ValueError:
            messagebox.showerror("Error", "Introduce un número válido.", parent=dlg)
            return
        dlg.destroy()

    def _cancelar():
        dlg.destroy()

    frame = tk.Frame(dlg)
    frame.pack(padx=12, pady=(4, 12))
    tk.Button(frame, text="Aceptar", width=10, command=_ok).pack(side="left", padx=4)
    tk.Button(frame, text="Cancelar", width=10, command=_cancelar).pack(side="left", padx=4)

    dlg.bind("<Return>", _ok)
    dlg.bind("<Escape>", lambda e: _cancelar())
    root.wait_window(dlg)
    return resultado["mu0"]

# ---------- C2. Mann-Whitney U ----------
def tst_mann_whitney(xs, ys, alpha=0.05):
    """Mann-Whitney U: compara 2 grupos definidos por x."""
    grupos = _agrupar_por_x(xs, ys)
    if len(grupos) != 2:
        messagebox.showwarning(
            "Aviso",
            f"Mann-Whitney necesita EXACTAMENTE 2 grupos (valores distintos de x).\n"
            f"Actualmente hay {len(grupos)}."
        )
        return

    (g1, v1), (g2, v2) = list(grupos.items())
    if len(v1) < 2 or len(v2) < 2:
        messagebox.showwarning("Aviso", "Cada grupo necesita ≥ 2 observaciones.")
        return

    U, p = stats.mannwhitneyu(v1, v2, alternative='two-sided')
    rechaza = p < alpha

    _reporte_test(
        "TEST DE MANN-WHITNEY U",
        [
            ("Grupo 1",       f"x={g1}, n={len(v1)}, mediana={np.median(v1):.4f}"),
            ("Grupo 2",       f"x={g2}, n={len(v2)}, mediana={np.median(v2):.4f}"),
            ("Estadístico U", f"{U:.6f}"),
            ("p-valor",       f"{p:.6f}"),
            ("Conclusión",    "Diferencias significativas entre grupos" if rechaza
                              else "Sin diferencias significativas"),
        ],
        alpha=alpha,
    )

# ---------- C3. ANOVA de una vía ----------
def tst_anova(xs, ys, alpha=0.05):
    """ANOVA de una vía con post-hoc adaptativo (Tukey o Games-Howell)."""
    grupos = _agrupar_por_x(xs, ys)
    grupos_validos = [(g, v) for g, v in grupos.items() if len(v) >= 2]

    if len(grupos_validos) < 2:
        messagebox.showwarning(
            "Aviso",
            f"ANOVA necesita ≥ 2 grupos con ≥ 2 observaciones.\n"
            f"Actualmente hay {len(grupos_validos)} grupos válidos."
        )
        return

    muestras = [v for _, v in grupos_validos]
    F, p = stats.f_oneway(*muestras)
    rechaza = p < alpha

    # ---- Levene para decidir el post-hoc ----
    varianzas_iguales = True
    levene_p = None
    if len(grupos_validos) >= 2:
        try:
            _, levene_p = stats.levene(*muestras, center='median')
            varianzas_iguales = levene_p > alpha
        except Exception:
            pass

    lineas = [
        ("Grupos",         len(grupos_validos)),
        ("Muestra total",  sum(len(v) for _, v in grupos_validos)),
        ("Estadístico F",  f"{F:.6f}"),
        ("p-valor",        f"{p:.6f}"),
        ("Conclusión",     "Diferencias significativas entre medias" if rechaza
                           else "Sin diferencias significativas"),
    ]
    if levene_p is not None:
        lineas.append(("Levene p", f"{levene_p:.6f} "
                       f"({'varianzas iguales' if varianzas_iguales else 'varianzas distintas'})"))

    for g, v in grupos_validos:
        lineas.append((f"  x={g}", f"n={len(v)}, media={np.mean(v):.4f}, sd={np.std(v, ddof=1):.4f}"))

    # ---- Post-hoc si ANOVA fue significativa ----
    if rechaza and len(grupos_validos) >= 3:
        if varianzas_iguales:
            pares = _posthoc_tukey(grupos_validos, alpha=alpha)
            lineas = _reporte_posthoc(lineas, pares, alpha, "TUKEY HSD (pares)")
        else:
            pares = _posthoc_games_howell(grupos_validos, alpha=alpha)
            lineas = _reporte_posthoc(lineas, pares, alpha, "GAMES-HOWELL (varianzas desiguales)")
    elif rechaza and len(grupos_validos) == 2:
        lineas.append(("", ""))
        lineas.append(("Post-hoc", "Con 2 grupos el ANOVA ya responde; no aplica post-hoc."))

    _reporte_test("ANOVA DE UNA VÍA", lineas, alpha=alpha)

# ---------- C4. Kruskal-Wallis ----------
def tst_kruskal(xs, ys, alpha=0.05):
    """Kruskal-Wallis con post-hoc Dunn (Bonferroni) si resulta significativo."""
    grupos = _agrupar_por_x(xs, ys)
    grupos_validos = [(g, v) for g, v in grupos.items() if len(v) >= 2]

    if len(grupos_validos) < 2:
        messagebox.showwarning(
            "Aviso",
            f"Kruskal-Wallis necesita ≥ 2 grupos con ≥ 2 observaciones.\n"
            f"Actualmente hay {len(grupos_validos)} grupos válidos."
        )
        return

    muestras = [v for _, v in grupos_validos]
    H, p = stats.kruskal(*muestras)
    rechaza = p < alpha

    lineas = [
        ("Grupos",         len(grupos_validos)),
        ("Muestra total",  sum(len(v) for _, v in grupos_validos)),
        ("Estadístico H",  f"{H:.6f}"),
        ("p-valor",        f"{p:.6f}"),
        ("Conclusión",     "Diferencias significativas entre grupos" if rechaza
                           else "Sin diferencias significativas"),
    ]
    for g, v in grupos_validos:
        lineas.append((f"  x={g}", f"n={len(v)}, mediana={np.median(v):.4f}"))

    # ---- Post-hoc Dunn si Kruskal fue significativo ----
    if rechaza and len(grupos_validos) >= 3:
        pares = _posthoc_dunn(grupos_validos, alpha=alpha, correccion="fdr_bh")
        lineas = _reporte_posthoc(lineas, pares, alpha, "DUNN (FDR Benjamini-Hochberg)")
    elif rechaza and len(grupos_validos) == 2:
        lineas.append(("", ""))
        lineas.append(("Post-hoc", "Con 2 grupos Kruskal ya responde; no aplica Dunn."))

    _reporte_test("TEST DE KRUSKAL-WALLIS", lineas, alpha=alpha)

def _parsear_tabla_contingencia():
    """Lee casilla_datos y devuelve una matriz 2D de enteros, o None."""
    contenido = casilla_datos.get("1.0", tk.END).strip()
    if not contenido:
        messagebox.showwarning("Aviso", "La casilla de datos está vacía.")
        return None

    filas = []
    for linea in contenido.splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        limpia = linea.replace(";", " ").replace(",", " ").replace("\t", " ")
        partes = limpia.split()
        try:
            fila = [int(float(p)) for p in partes]   # acepta "1" y "1.0"
        except ValueError:
            continue
        if fila:
            filas.append(fila)

    if not filas:
        messagebox.showwarning("Aviso", "No se encontraron números válidos.")
        return None

    # Reconstruir matriz homogénea
    n_cols = max(len(f) for f in filas)
    matriz = []
    for f in filas:
        if len(f) < n_cols:
            f = f + [0] * (n_cols - len(f))
        matriz.append(f[:n_cols])
    return np.array(matriz, dtype=int)


def _parsear_matriz_binaria():
    """Igual que _parsear_tabla_contingencia pero valida 0/1."""
    m = _parsear_tabla_contingencia()
    if m is None:
        return None
    if not np.isin(m, [0, 1]).all():
        messagebox.showerror(
            "Error",
            "Cochran Q requiere valores binarios (0/1) en cada celda."
        )
        return None
    return m

# ---------- D1. McNemar ----------
def tst_mcnemar(alpha=0.05):
    """
    Test de McNemar para tabla de contingencia 2×2.
    H0: las proporciones marginales son iguales (b == c).
    Usa corrección de continuidad (Edwards) y también reporta p exacto.
    """
    tabla = _parsear_tabla_contingencia()
    if tabla is None:
        return

    if tabla.shape != (2, 2):
        messagebox.showwarning(
            "Aviso",
            "McNemar necesita una tabla 2×2 (2 filas y 2 columnas).\n"
            f"Se recibió una matriz {tabla.shape[0]}×{tabla.shape[1]}."
        )
        return

    a, b = int(tabla[0, 0]), int(tabla[0, 1])
    c, d = int(tabla[1, 0]), int(tabla[1, 1])

    # Caso degenerado: b + c == 0 no hay discordancias
    if b + c == 0:
        messagebox.showinfo(
            "Aviso",
            "La tabla no tiene discordancias (b + c = 0).\n"
            "McNemar no puede aplicarse (no hay variación pareada)."
        )
        return

    # Estadístico con corrección de continuidad
    stat = (abs(b - c) - 1) ** 2 / (b + c)
    p = 1 - stats.chi2.cdf(stat, df=1)

    # Prueba exacta (binomial) opcional
    from math import comb
    n = b + c
    k = min(b, c)
    p_exacta = 2 * sum(comb(n, i) * (0.5 ** n) for i in range(0, k + 1))
    p_exacta = min(p_exacta, 1.0)

    rechaza = p < alpha

    _reporte_test(
        "TEST DE McNEMAR",
        [
            ("Tabla 2×2",       f"[[{a},{b}], [{c},{d}]]"),
            ("Discordancias",   f"b = {b}, c = {c}"),
            ("Estadístico χ²",  f"{stat:.6f}"),
            ("p-valor (χ²)",    f"{p:.6f}"),
            ("p-valor exacto",  f"{p_exacta:.6f}"),
            ("Conclusión",      "Cambio significativo (b ≠ c)" if rechaza
                                else "Sin cambio significativo (b ≈ c)"),
        ],
        alpha=alpha,
    )

# ---------- D2. Cochran Q ----------
def tst_cochran(alpha=0.05):
    """
    Test Q de Cochran para k tratamientos relacionados sobre n sujetos.
    Requiere matriz binaria n×k (n sujetos, k tratamientos ≥ 2).
    """
    m = _parsear_matriz_binaria()
    if m is None:
        return

    n_sujetos, k_trat = m.shape
    if k_trat < 2:
        messagebox.showwarning("Aviso", "Cochran Q requiere ≥ 2 tratamientos (columnas).")
        return
    if n_sujetos < 2:
        messagebox.showwarning("Aviso", "Cochran Q requiere ≥ 2 sujetos (filas).")
        return

    # Totales
    T_j = m.sum(axis=0)             # por tratamiento (columnas)
    R_i = m.sum(axis=1)             # por sujeto (filas)
    T   = m.sum()                   # total global

    # Sujetos sin variación (todos 0 o todos 1) deben excluirse o se
    # recomienda eliminarlos; scipy no lo hace automáticamente, así que
    # seguimos la fórmula clásica con todos.
    suma_Tj2 = np.sum(T_j ** 2)
    suma_Ri2 = np.sum(R_i ** 2)

    Q_num = (k_trat - 1) * (k_trat * suma_Tj2 - T ** 2)
    Q_den = k_trat * T - suma_Ri2
    if Q_den == 0:
        messagebox.showwarning(
            "Aviso",
            "No hay variabilidad en los datos (todos los sujetos iguales). "
            "Cochran Q no puede calcularse."
        )
        return

    Q = Q_num / Q_den
    gl = k_trat - 1
    p = 1 - stats.chi2.cdf(Q, df=gl)
    rechaza = p < alpha

    lineas = [
        ("Sujetos",       n_sujetos),
        ("Tratamientos",  k_trat),
        ("Q",             f"{Q:.6f}"),
        ("Grados libertad", gl),
        ("p-valor",       f"{p:.6f}"),
        ("Conclusión",    "Diferencias significativas entre tratamientos" if rechaza
                          else "Sin diferencias significativas"),
    ]
    # Resumen por tratamiento
    for j, tj in enumerate(T_j, start=1):
        lineas.append((f"  Trat. {j}", f"éxitos = {int(tj)}/{n_sujetos} ({tj/n_sujetos*100:.1f}%)"))

    _reporte_test("TEST Q DE COCHRAN", lineas, alpha=alpha)

# ---------- E1. Grubbs ----------
def tst_grubbs(ys, alpha=0.05, iterar=False):
    """
    Test de Grubbs para detectar UN outlier en una muestra univariada.
    Si iterar=True, elimina el outlier detectado y repite hasta que
    ninguno sea significativo o queden < 3 valores.
    """
    data = np.asarray(ys, dtype=float)
    data = data[~np.isnan(data)]

    n = len(data)
    if n < 3:
        messagebox.showwarning("Aviso", "Grubbs requiere ≥ 3 observaciones.")
        return

    # Valor crítico de Grubbs (tabla aproximada para α = 0.05 y 0.01)
    def _g_crit(n, alpha):
        # Aproximación de la distribución t de Student:
        # G_crit = ((n-1)/sqrt(n)) * sqrt(t² / (n-2+t²))
        # donde t = t_{α/(2n), n-2}
        from scipy.stats import t as t_dist
        t_val = t_dist.ppf(1 - alpha / (2 * n), n - 2)
        return ((n - 1) / np.sqrt(n)) * np.sqrt(t_val**2 / (n - 2 + t_val**2))

    outliers_detectados = []
    trabajo = data.copy()
    iteracion = 0
    max_iter = n - 2 if iterar else 1

    while len(trabajo) >= 3 and iteracion < max_iter:
        iteracion += 1
        m = len(trabajo)
        media = trabajo.mean()
        sd = trabajo.std(ddof=1)
        if sd == 0:
            break

        desv = np.abs(trabajo - media)
        idx_max = int(np.argmax(desv))
        G = desv[idx_max] / sd
        G_crit = _g_crit(m, alpha)

        if G > G_crit:
            outliers_detectados.append({
                "valor": float(trabajo[idx_max]),
                "G":     float(G),
                "G_crit": float(G_crit),
                "n":     m,
                "iter":  iteracion,
            })
            if iterar:
                trabajo = np.delete(trabajo, idx_max)
                continue
        break

    # Construir reporte
    lineas = [
        ("Muestra",       f"n = {n}"),
        ("Media",         f"{data.mean():.6f}"),
        ("Desv. estándar", f"{data.std(ddof=1):.6f}"),
        ("Outliers",      len(outliers_detectados)),
    ]

    if outliers_detectados:
        for k, o in enumerate(outliers_detectados, start=1):
            lineas.append((f"  Outlier {k}",
                           f"valor = {o['valor']:.6f}, G = {o['G']:.4f} "
                           f"> G_crit = {o['G_crit']:.4f} (n={o['n']})"))
        conclusion = "Se detectaron outliers significativos"
    else:
        G_max = np.max(np.abs(data - data.mean())) / data.std(ddof=1) if data.std(ddof=1) > 0 else 0
        G_crit = _g_crit(n, alpha)
        lineas.append(("G máximo", f"{G_max:.6f}"))
        lineas.append(("G crítico", f"{G_crit:.6f}"))
        conclusion = "No se detectaron outliers"

    lineas.append(("Conclusión", conclusion))
    _reporte_test("TEST DE GRUBBS (outliers)", lineas, alpha=alpha)

def _preguntar_iterar_grubbs():
    """Pregunta si iterar Grubbs. Devuelve True, False o None (cancelar)."""
    dlg = tk.Toplevel(root)
    dlg.title("Grubbs — modo")
    dlg.transient(root); dlg.grab_set(); dlg.resizable(False, False)

    tk.Label(dlg, text="¿Cómo aplicar Grubbs?",
             font=("Arial", 11, "bold")).pack(padx=20, pady=(14, 8))

    tk.Label(dlg, justify="left", font=("Arial", 9),
             text=("• Una pasada: detecta solo el outlier más extremo.\n"
                   "• Iterativo: elimina outliers y repite hasta\n"
                   "  que no queden valores significativos.")
             ).pack(padx=20, pady=(0, 10))

    resultado = {"modo": None}

    def _una():
        resultado["modo"] = False
        dlg.destroy()

    def _iter():
        resultado["modo"] = True
        dlg.destroy()

    def _cancel():
        dlg.destroy()

    fr = tk.Frame(dlg); fr.pack(padx=20, pady=(0, 14))
    tk.Button(fr, text="Una pasada", width=12, command=_una).pack(side="left", padx=4)
    tk.Button(fr, text="Iterativo", width=12, command=_iter).pack(side="left", padx=4)
    tk.Button(fr, text="Cancelar", width=10, command=_cancel).pack(side="left", padx=4)

    dlg.bind("<Escape>", lambda e: _cancel())
    root.wait_window(dlg)
    return resultado["modo"]
    
# ---------- E2. Dixon Q ----------
def tst_dixon(ys, alpha=0.05):
    """
    Test Q de Dixon para muestras pequeñas (3 ≤ n ≤ 30).
    Variantes:
      r10: n = 3–7    → (x2 - x1) / (xn - x1)    o simétrico por cola
      r11: n = 8–10   → (x2 - x1) / (x(n-1) - x1)
      r21: n = 11–13  → (x3 - x1) / (x(n-1) - x1)
      r22: n = 14–30  → (x3 - x1) / (x(n-2) - x1)
    """
    data = np.asarray(ys, dtype=float)
    data = data[~np.isnan(data)]
    n = len(data)

    if n < 3:
        messagebox.showwarning("Aviso", "Dixon requiere ≥ 3 observaciones.")
        return
    if n > 30:
        messagebox.showwarning(
            "Aviso",
            "Dixon Q está recomendado para 3 ≤ n ≤ 30.\n"
            "Para n > 30 usa Grubbs."
        )
        return

    xs = np.sort(data)
    x1, x2, x3 = xs[0], xs[1], xs[2]
    xn, xnm1, xnm2 = xs[-1], xs[-2], xs[-3]

    # Estadístico para el extremo inferior y superior, según variante
    if 3 <= n <= 7:
        variante = "r10"
        Q_min = (x2 - x1) / (xn - x1)
        Q_max = (xn - xnm1) / (xn - x1)
    elif 8 <= n <= 10:
        variante = "r11"
        Q_min = (x2 - x1) / (xnm1 - x1)
        Q_max = (xn - xnm1) / (xn - x2)
    elif 11 <= n <= 13:
        variante = "r21"
        Q_min = (x3 - x1) / (xnm1 - x1)
        Q_max = (xn - xnm2) / (xn - x3)
    else:  # 14–30
        variante = "r22"
        Q_min = (x3 - x1) / (xnm2 - x1)
        Q_max = (xn - xnm2) / (xn - x3)

    # Tabla de valores críticos Q_crit (α=0.05) para cada variante
    # Fuente: Rorabacher (1991)
    Q_tabla = {
        "r10": {3:0.970, 4:0.829, 5:0.710, 6:0.625, 7:0.568},
        "r11": {8:0.526, 9:0.493, 10:0.466},
        "r21": {11:0.445, 12:0.427, 13:0.413},
        "r22": {14:0.402, 15:0.392, 16:0.384, 17:0.377, 18:0.371, 19:0.365,
                20:0.360, 21:0.355, 22:0.351, 23:0.347, 24:0.343, 25:0.339,
                26:0.336, 27:0.333, 28:0.330, 29:0.327, 30:0.324},
    }
    Q_crit = Q_tabla[variante].get(n, None)
    if Q_crit is None:
        messagebox.showwarning("Aviso", f"No hay Q crítico tabulado para n={n} (variante {variante}).")
        return

    outlier_min = Q_min > Q_crit
    outlier_max = Q_max > Q_crit

    lineas = [
        ("Muestra",       f"n = {n}"),
        ("Variante",      f"Dixon {variante}"),
        ("Q crítico",     f"{Q_crit:.4f} (α={alpha})"),
        ("Extremo inferior", f"x₁={x1:.4f} → Q={Q_min:.4f} "
                             f"{'OUTLIER' if outlier_min else 'ok'}"),
        ("Extremo superior", f"xₙ={xn:.4f} → Q={Q_max:.4f} "
                             f"{'OUTLIER' if outlier_max else 'ok'}"),
    ]
    if outlier_min or outlier_max:
        conclusion = "Se detectaron outliers"
    else:
        conclusion = "No se detectaron outliers"
    lineas.append(("Conclusión", conclusion))

    _reporte_test("TEST Q DE DIXON (outliers)", lineas, alpha=alpha)

def _parsear_matriz_numerica():
    """Lee casilla_datos como matriz numérica (floats). Devuelve None si falla."""
    contenido = casilla_datos.get("1.0", tk.END).strip()
    if not contenido:
        messagebox.showwarning("Aviso", "La casilla de datos está vacía.")
        return None

    filas = []
    for linea in contenido.splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        limpia = linea.replace(";", " ").replace(",", " ").replace("\t", " ")
        partes = limpia.split()
        try:
            fila = [float(p) for p in partes]
        except ValueError:
            continue
        if fila:
            filas.append(fila)

    if not filas:
        messagebox.showwarning("Aviso", "No se encontraron números válidos.")
        return None

    n_cols = max(len(f) for f in filas)
    # Descartar filas incompletas para no rellenar con ceros (sería engañoso)
    filas = [f for f in filas if len(f) == n_cols]
    if len(filas) < 2:
        messagebox.showwarning(
            "Aviso",
            "Se necesitan al menos 2 filas con el mismo número de columnas."
        )
        return None
    return np.array(filas, dtype=float)

# ---------- F1. VIF ----------
def tst_vif(alpha=0.05):
    """
    Calcula el Factor de Inflación de Varianza (VIF) de cada columna
    respecto a las demás. VIF = 1/(1 - R²_j).

    Interpretación habitual:
      VIF < 5   → sin multicolinealidad problemática
      5 ≤ VIF < 10 → multicolinealidad moderada
      VIF ≥ 10  → multicolinealidad severa
    """
    M = _parsear_matriz_numerica()
    if M is None:
        return

    n, k = M.shape
    if k < 2:
        messagebox.showwarning(
            "Aviso",
            "VIF necesita al menos 2 columnas (variables explicativas).\n"
            f"Se recibieron {k}."
        )
        return
    if n <= k + 1:
        messagebox.showwarning(
            "Aviso",
            f"VIF necesita más filas que columnas+1 (n={n}, k={k}).\n"
            "Añade más filas."
        )
        return

    # Estandarizar cada columna (media 0, sd 1) para estabilidad
    M_std = (M - M.mean(axis=0)) / (M.std(axis=0, ddof=1) + 1e-12)

    vifs = []
    for j in range(k):
        y = M_std[:, j]
        X = np.delete(M_std, j, axis=1)          # las demás columnas
        X_design = np.column_stack([np.ones(n), X])  # intercepto

        # Mínimos cuadrados
        try:
            beta, *_ = np.linalg.lstsq(X_design, y, rcond=None)
            y_hat = X_design @ beta
        except np.linalg.LinAlgError:
            vifs.append(np.inf)
            continue

        ss_res = np.sum((y - y_hat) ** 2)
        ss_tot = np.sum((y - y.mean()) ** 2)
        r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 1.0
        vif = 1.0 / max(1e-12, 1.0 - r2)
        vifs.append(vif)

    vifs = np.array(vifs)
    n_severos = int(np.sum(vifs >= 10))
    n_moderados = int(np.sum((vifs >= 5) & (vifs < 10)))

    lineas = [
        ("Filas",         n),
        ("Variables",     k),
        ("VIF ≥ 10",      n_severos),
        ("VIF ∈ [5,10)",  n_moderados),
        ("Conclusión",    "Multicolinealidad severa" if n_severos > 0
                          else ("Moderada" if n_moderados > 0 else "Sin multicolinealidad")),
    ]
    for j, v in enumerate(vifs, start=1):
        etiqueta = ("⚠ SEVERO" if v >= 10
                    else "⚠ moderado" if v >= 5
                    else "ok")
        lineas.append((f"  x{j}", f"VIF = {v:.4f}  {etiqueta}"))

    _reporte_test("FACTOR DE INFLACIÓN DE VARIANZA (VIF)", lineas, alpha=alpha)

# ---------- F2. Regresión logística ----------
def tst_logistica(alpha=0.05):
    """
    Regresión logística binaria. La PRIMERA columna se toma como Y ∈ {0,1};
    las demás (≥ 1) son las predictoras.
    Usa scipy.optimize.minimize (Newton-CG con gradiente analítico).

    Reporta:
      - Coeficientes β_j y odds-ratios exp(β_j)
      - Errores estándar (Hessiano)
      - z y p-valor aproximados
      - Pseudo-R² de McFadden
      - Exactitud (accuracy) y log-likelihood
    """
    from scipy.optimize import minimize

    M = _parsear_matriz_numerica()
    if M is None:
        return

    n, k_total = M.shape
    if k_total < 2:
        messagebox.showwarning(
            "Aviso",
            "Regresión logística necesita:\n"
            "  columna 1: Y ∈ {0,1}\n"
            "  columnas 2..k: predictoras (≥ 1)\n"
            "Se recibió 1 sola columna."
        )
        return

    y = M[:, 0].astype(int)
    X = M[:, 1:]
    k = X.shape[1]

    if not np.isin(y, [0, 1]).all():
        messagebox.showerror(
            "Error",
            "La primera columna (Y) debe ser binaria 0/1."
        )
        return
    if y.sum() == 0 or y.sum() == n:
        messagebox.showwarning(
            "Aviso",
            "Y tiene una sola clase (todos 0 o todos 1).\n"
            "La regresión logística no es aplicable."
        )
        return
    if n <= k + 1:
        messagebox.showwarning(
            "Aviso",
            f"Se necesitan más observaciones (n={n}) que parámetros (k+1={k+1})."
        )
        return

    # Estandarizar predictoras para estabilidad numérica
    X_mean = X.mean(axis=0)
    X_std  = X.std(axis=0, ddof=1) + 1e-12
    Xs = (X - X_mean) / X_std

    # Diseño con intercepto
    Xd = np.column_stack([np.ones(n), Xs])

    def sigmoide(z):
        return 1.0 / (1.0 + np.exp(-np.clip(z, -500, 500)))

    def neg_log_lik(beta):
        z = Xd @ beta
        p = sigmoide(z)
        # log-verosimilitud con clipping para evitar log(0)
        eps = 1e-12
        ll = np.sum(y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps))
        return -ll

    def grad(beta):
        z = Xd @ beta
        p = sigmoide(z)
        return Xd.T @ (p - y)

    beta0 = np.zeros(k + 1)
    res = minimize(neg_log_lik, beta0, jac=grad, method="BFGS")
    beta = res.x
    
    # Probabilidades ajustadas
    p_hat = sigmoide(Xd @ beta)
    y_pred = (p_hat >= 0.5).astype(int)
    accuracy = np.mean(y_pred == y)

    # Log-likelihood del modelo y del nulo
    eps = 1e-12
    ll_modelo = np.sum(y * np.log(p_hat + eps) + (1 - y) * np.log(1 - p_hat + eps))
    p0 = y.mean()
    ll_nulo = np.sum(y * np.log(p0 + eps) + (1 - y) * np.log(1 - p0 + eps))
    pseudo_r2 = 1 - ll_modelo / ll_nulo if ll_nulo != 0 else 0.0

    # Errores estándar vía Hessiano aproximado
    p_clip = np.clip(p_hat, 1e-9, 1 - 1e-9)
    W = p_clip * (1 - p_clip)
    H = Xd.T @ (Xd * W[:, None])
    try:
        cov = np.linalg.inv(H)
        se = np.sqrt(np.diag(cov))
    except np.linalg.LinAlgError:
        se = np.full(k + 1, np.nan)

    # z y p-valor aproximados
    z_vals = beta / se
    p_vals = 2 * (1 - stats.norm.cdf(np.abs(z_vals)))

# Coeficientes en unidades originales (deshacer estandarización)
    beta_orig = beta.copy()
    beta_orig[0] = beta[0] - np.sum(beta[1:] * X_mean / X_std)
    beta_orig[1:] = beta[1:] / X_std

    se_orig = np.full(k + 1, np.nan)
    if not np.any(np.isnan(se)):
        # Aproximación: SE_orig_j = SE_est_j / sd_j  (j ≥ 1)
        # El intercepto requiere propagación; damos aproximación simple:
        se_orig[1:] = se[1:] / X_std
        se_orig[0] = np.sqrt(se[0]**2 + np.sum((se[1:] * X_mean / X_std)**2))

    z_orig = beta_orig / se_orig
    p_orig = 2 * (1 - stats.norm.cdf(np.abs(z_orig)))
    
    # Reporte
    lineas = [
        ("Muestra",       f"n = {n}"),
        ("Predictoras",   k),
        ("Clase 1",       f"{int(y.sum())}/{n} ({y.mean()*100:.1f}%)"),
        ("Log-L (modelo)", f"{ll_modelo:.4f}"),
        ("Log-L (nulo)",  f"{ll_nulo:.4f}"),
        ("Pseudo-R²",     f"{pseudo_r2:.4f} (McFadden)"),
        ("Accuracy",      f"{accuracy*100:.2f}%"),
    ]
    # --- Coeficientes estandarizados ---
    lineas.append(("", ""))
    lineas.append(("β estandarizado", "sobre X normalizada"))
    for j, (b, s, z, p) in enumerate(zip(beta, se, z_vals, p_vals)):
        nombre = "Intercepto" if j == 0 else f"x{j}"
        sig = " ***" if (not np.isnan(p) and p < alpha) else ""
        lineas.append((f"  {nombre}",
                       f"β={b:+.4f}  OR={np.exp(b):.4f}  "
                       f"SE={s:.4f}  z={z:+.3f}  p={p:.4f}{sig}"))

    # --- Coeficientes en unidades originales ---
    lineas.append(("", ""))
    lineas.append(("β original", "en unidades de X"))
    for j, (b, s, z, p) in enumerate(zip(beta_orig, se_orig, z_orig, p_orig)):
        nombre = "Intercepto" if j == 0 else f"x{j}"
        sig = " ***" if (not np.isnan(p) and p < alpha) else ""
        lineas.append((f"  {nombre}",
                       f"β={b:+.4f}  OR={np.exp(b):.4f}  "
                       f"SE={s:.4f}  z={z:+.3f}  p={p:.4f}{sig}"))
    lineas.append(("", ""))
    lineas.append(("Nota", "Ambos bloques son válidos; usan la misma verosimilitud."))

    _reporte_test("REGRESIÓN LOGÍSTICA BINARIA", lineas, alpha=alpha)

# ======================================================================================== Despachador

def cmd_tst():
    tipo = combo_tests.get()
    if tipo == "Test":
        return
    alpha = _alpha_actual()
    # ---- Tests con formato especial (no usan pares x,y) ----
    if tipo == "McNemar":
        tst_mcnemar(alpha=alpha); return
    if tipo == "Cochran":
        tst_cochran(alpha=alpha); return
    if tipo == "Multicolinealidad":
        tst_vif(alpha=alpha); return
    if tipo == "Logistica":
        tst_logistica(alpha=alpha); return

    # ---- A partir de aquí, sí necesitamos (x, y) ----
    xs, ys = _parsear_casilla_datos()
    if ys is None:
        return

    global curvas_testeadas, datos_x_orig, datos_y_orig
    nombre = f"Testeado_{datetime.now().strftime('%H%M%S')}"
    curvas_testeadas.append({
        "nombre": nombre,
        "x": xs.tolist(),
        "y": ys.tolist(),
    })
    datos_x_orig, datos_y_orig = xs.tolist(), ys.tolist()

    # -------- Despacho normal --------
    if tipo == "Saphiro-Wilk":   tst_SW(ys, alpha=alpha)
    elif tipo == "Normalidad":    tst_normalidad(ys, alpha=alpha)
    elif tipo == "Levene":        tst_levene(xs, ys, alpha=alpha)
    elif tipo == "Bartlett":      tst_bartlett(xs, ys, alpha=alpha)
    elif tipo == "Fligner-Killen":tst_fligner(xs, ys, alpha=alpha)
    elif tipo == "Pearson":       tst_pearson(xs, ys, alpha=alpha)
    elif tipo == "Spearman":      tst_spearman(xs, ys, alpha=alpha)
    elif tipo == "Chi Sqr":       tst_chi2(xs, ys, alpha=alpha)
    elif tipo == "Autocorrelación":tst_durbin_watson(ys, alpha=alpha)
    elif tipo == "Student":
        mu0 = _pedir_mu0()
        if mu0 is not None:
            tst_student(ys, mu0, alpha=alpha)
    elif tipo == "Mann-Withney":  tst_mann_whitney(xs, ys, alpha=alpha)
    elif tipo == "ANOVA":         tst_anova(xs, ys, alpha=alpha)
    elif tipo == "Kruskal-Wallis":tst_kruskal(xs, ys, alpha=alpha)
    elif tipo == "Grubs":
        modo = _preguntar_iterar_grubbs()
        if modo is not None:
            tst_grubbs(ys, alpha=alpha, iterar=modo)
    elif tipo == "Dixon":         tst_dixon(ys, alpha=alpha)
    elif tipo.startswith("Benford"):
        if "1er" in tipo:
            modo = "1"
        elif "2do" in tipo:
            modo = "2"
        else:
            modo = "2d"
        tst_benford(ys, alpha=alpha, modo=modo)
    else:
        messagebox.showinfo("Aviso", f"El test '{tipo}' aún no está implementado.")

def cmd_exportar_tests():
    """Exporta todos los reportes de test acumulados en casilla_comentarios
    a un archivo .txt, o solo los tests si el usuario lo prefiere."""
    contenido = casilla_comentarios.get("1.0", tk.END).strip()
    if not contenido:
        messagebox.showwarning("Aviso", "No hay nada que exportar en comentarios.")
        return

    ruta = filedialog.asksaveasfilename(
        defaultextension=".txt",
        filetypes=[("Texto", "*.txt"), ("Datos", "*.dat"), ("Todos", "*.*")],
        initialfile=f"tests_{datetime.now().strftime('%Y_%m_%d-%H_%M_%S')}.txt"
    )
    if not ruta:
        return
    try:
        with open(ruta, "w", encoding="utf-8") as f:
            f.write("# ═══════════════════════════════════════════\n")
            f.write("# OPNSpec — Reportes de tests estadísticos\n")
            f.write(f"# Exportado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("# ═══════════════════════════════════════════\n\n")
            f.write(contenido + "\n")
        messagebox.showinfo("Éxito", f"Reportes exportados a:\n{ruta}")
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo exportar:\n{e}")

def _posthoc_dunn(grupos_validos, alpha=0.05, correccion="fdr_bh"):
    """
    Prueba de Dunn con corrección múltiple.
    correccion: "bonferroni" | "fdr_bh" (Benjamini-Hochberg, recomendado)
    Devuelve lista de dicts con z, p_bruto, p_ajustado y sig.
    """
    etiquetas = [str(g) for g, _ in grupos_validos]
    muestras = [np.asarray(v, dtype=float) for _, v in grupos_validos]
    k = len(muestras)
    N = sum(len(m) for m in muestras)

    # Rangos globales (con empates promediados)
    todos = np.concatenate(muestras)
    rangos = stats.rankdata(todos)

    # Rango medio por grupo
    rangos_medios = []
    idx = 0
    for m in muestras:
        n_i = len(m)
        rangos_medios.append(np.mean(rangos[idx:idx + n_i]))
        idx += n_i

    # Varianza de los rangos (con corrección por empates)
    _, counts = np.unique(todos, return_counts=True)
    ties = np.sum(counts**3 - counts)
    var_r = (N * (N + 1) / 12) - (ties / (12 * (N - 1))) if N > 1 else 0
    if var_r <= 0:
        return []

    pares = []
    p_brutos = []
    for i in range(k):
        for j in range(i + 1, k):
            n_i, n_j = len(muestras[i]), len(muestras[j])
            dif = rangos_medios[i] - rangos_medios[j]
            denom = np.sqrt(var_r * (1/n_i + 1/n_j))
            if denom == 0:
                continue
            z = dif / denom
            p_bruto = 2 * (1 - stats.norm.cdf(abs(z)))
            pares.append({
                "g1": etiquetas[i], "g2": etiquetas[j],
                "z": float(z),
                "p": float(p_bruto),
            })
            p_brutos.append(p_bruto)

    if not pares:
        return []

    # Aplicar corrección
    if correccion == "bonferroni":
        m = len(p_brutos)
        for pr, p_raw in zip(pares, p_brutos):
            pr["p_ajustado"] = float(min(p_raw * m, 1.0))
            pr["metodo"] = "Bonferroni"
    else:  # fdr_bh
        try:
            p_ajustados = stats.false_discovery_control(p_brutos, method='bh')
            for pr, p_adj in zip(pares, p_ajustados):
                pr["p_ajustado"] = float(p_adj)
                pr["metodo"] = "FDR (Benjamini-Hochberg)"
        except Exception:
            # Fallback si la versión de SciPy es muy antigua
            m = len(p_brutos)
            for pr, p_raw in zip(pares, p_brutos):
                pr["p_ajustado"] = float(min(p_raw * m, 1.0))
                pr["metodo"] = "Bonferroni (fallback)"

    for pr in pares:
        pr["sig"] = pr["p_ajustado"] < alpha
    return pares
    
def cmd_quitar_test():
    global curvas_testeadas
    if not curvas_testeadas:
        messagebox.showinfo("Aviso", "No hay curvas de test que quitar.")
        return
    eliminada = curvas_testeadas.pop()
    replot()
    messagebox.showinfo("Listo", f"Se quitó la curva testeada: {eliminada['nombre']}")

# ======================================================================================== 


# ---------- G1. Ley de Benford ----------
def tst_benford(ys, alpha=0.05, modo="1"):
    """
    modo: "1"  → primer dígito (1–9)
          "2"  → segundo dígito (0–9)
          "2d" → dos dígitos (10–99)
    """
    data = np.asarray(ys, dtype=float)
    data = data[~np.isnan(data)]
    data = data[np.abs(data) > 0]
    data = np.abs(data)

    if len(data) < 30:
        messagebox.showwarning(
            "Aviso",
            "Benford requiere idealmente ≥ 30 valores positivos no nulos.\n"
            f"Actualmente hay {len(data)}."
        )
        return

    # ---- Extraer dígitos ----
    if modo == "1":
        # primer dígito significativo
        digitos = np.array([int(str(v).lstrip("0.")[0]) if v >= 1
                            else int(f"{v:.15e}"[0])
                            for v in data])
        # Mejor: usar log10 para robustez
        digitos = np.floor(data / 10 ** np.floor(np.log10(data))).astype(int)
        etiquetas = list(range(1, 10))
        esperado = np.log10(1 + 1 / np.arange(1, 10))

    elif modo == "2":
        # segundo dígito
        def segundo_digito(v):
            s = f"{v:.15e}"          # notación científica
            mantisa = s.split("e")[0].replace(".", "").lstrip("0")
            return int(mantisa[1]) if len(mantisa) > 1 else 0
        digitos = np.array([segundo_digito(v) for v in data])
        etiquetas = list(range(0, 10))
        esperado = np.array([
            sum(np.log10(1 + 1 / (10 * d + k)) for d in range(1, 10))
            for k in range(10)
        ])

    else:  # "2d"
        # dos primeros dígitos
        digitos = np.floor(
            data / 10 ** (np.floor(np.log10(data)) - 1)
        ).astype(int)
        etiquetas = list(range(10, 100))
        esperado = np.array([np.log10(1 + 1 / d) for d in range(10, 100)])

    # ---- Conteo observado ----
    observado = np.array([np.sum(digitos == d) for d in etiquetas], dtype=float)
    n_total = observado.sum()
    if n_total == 0:
        messagebox.showwarning("Aviso", "No se pudieron extraer dígitos válidos.")
        return

    # ---- χ² de bondad de ajuste ----
    esperado_abs = esperado * n_total
    # Celdas con esperado < 5 → agrupar con la siguiente (aproximación práctica)
    chi2_stat = np.sum((observado - esperado_abs) ** 2 / np.maximum(esperado_abs, 1e-12))
    gl = len(etiquetas) - 1
    p = 1 - stats.chi2.cdf(chi2_stat, df=gl)
    cumple = p > alpha

    # ---- MAD (Nigrini) ----
    freq_obs = observado / n_total
    mad = np.mean(np.abs(freq_obs - esperado))
    if mad < 0.006:
        mad_txt = "Conformidad cercana"
    elif mad < 0.012:
        mad_txt = "Conformidad aceptable"
    elif mad < 0.015:
        mad_txt = "Conformidad marginal"
    else:
        mad_txt = "No conformidad"

    # ---- Reporte ----
    lineas = [
        ("Modo",          {"1":"1er dígito","2":"2do dígito","2d":"Dos dígitos"}[modo]),
        ("Muestra",       f"n = {n_total}"),
        ("χ²",            f"{chi2_stat:.6f}"),
        ("Grados libertad", gl),
        ("p-valor",       f"{p:.6f}"),
        ("MAD",           f"{mad:.6f}  ({mad_txt})"),
        ("Conclusión",    "Los datos SIGUEN la ley de Benford" if cumple
                          else "Los datos NO siguen la ley de Benford"),
        ("", ""),
        ("Dígito",        "Observado vs Esperado"),
    ]
    for d, o, e in zip(etiquetas, observado, esperado_abs):
        lineas.append((f"  {d:>3}",
                       f"{int(o):>5}  vs  {e:8.2f}  "
                       f"(Δ = {o - e:+.2f})"))

    _reporte_test("LEY DE BENFORD", lineas, alpha=alpha)

    # ---- Gráfico dedicado ----
    _graficar_benford(etiquetas, freq_obs, esperado, modo)

def _graficar_benford(etiquetas, freq_obs, freq_esp, modo):
    """Reemplaza el plot actual por el gráfico de Benford."""
    ax.clear()

    x_pos = np.arange(len(etiquetas))
    ax.bar(x_pos, freq_obs, width=0.8, color="#3498db",
           alpha=0.75, label="Observado", edgecolor="black", linewidth=0.5)
    ax.plot(x_pos, freq_esp, color="#e74c3c", marker="o",
            markersize=5, linewidth=1.5, label="Esperado (Benford)")

    ax.set_xticks(x_pos)
    ax.set_xticklabels([str(d) for d in etiquetas],
                       fontsize=7 if len(etiquetas) > 20 else 9)
    ax.set_xlabel("Dígito")
    ax.set_ylabel("Frecuencia relativa")
    titulos = {"1": "1er dígito (1–9)",
           "2": "2do dígito (0–9)",
           "2d": "dos dígitos (10–99)"}
    ax.set_title(f"Ley de Benford — {titulos.get(modo, modo)}")
    ax.grid(True, linestyle="--", alpha=0.4, axis="y")
    ax.legend(loc="upper right", fontsize=8)

    canvas.draw_idle()

def cmd_quitar_coment():
    casilla_comentarios.delete("1.0", tk.END)
def cmd_quitar_datos():
    casilla_datos.delete("1.0", tk.END)
    
def _actualizar_menu_guardar():
    estado_datos = "normal" if casilla_datos.get("1.0", tk.END).strip() else "disabled"
    estado_suav  = "normal" if curvas_suavizadas else "disabled"
    estado_tests = "normal" if casilla_comentarios.get("1.0", tk.END).strip() else "disabled"

    menu_guardar.entryconfig("Guardar datos crudos",       state=estado_datos)
    menu_guardar.entryconfig("Guardar suavizados",         state=estado_suav)
    menu_guardar.entryconfig("Exportar reportes de tests", state=estado_tests)

    menu_guardar.config(postcommand=_actualizar_menu_guardar)

def cmd_xpotTeX():
    contenido = casilla_datos.get("1.0", tk.END).strip()
    if not contenido:
        messagebox.showwarning("Aviso", "No hay datos en la casilla.")
        return
    puntos = []
    for linea in contenido.splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        partes = linea.replace(",", " ").replace(";", " ").split()
        if len(partes) >= 2:
            try:
                puntos.append(f"({float(partes[0]):.4f},{float(partes[1]):.4f})")
            except ValueError:
                continue
    if not puntos:
        messagebox.showwarning("Aviso", "No se encontraron pares numéricos.")
        return

    bloque = (
        r"\documentclass[margin=1pt]{standalone}"
        "\n" r"\usepackage{pgfplots}"
        "\n" r"\pgfplotsset{compat=1.18, width=10cm, height=6.18cm}"
        "\n" r"\begin{document}"
        "\n" r"\begin{tikzpicture}"
        "\n" r"\begin{axis}[xlabel=tiempo (s), ylabel=Voltaje (V)]"
        "\n" r"\addplot[mark=none] coordinates {"
        "\n" + "\n".join(puntos) +
        "\n" r"};"
        "\n" r"\end{axis}"
        "\n" r"\end{tikzpicture}"
        "\n" r"\end{document}"
    )
    casilla_comentarios.insert(tk.END, "\n" + bloque + "\n")
    casilla_comentarios.see(tk.END)

# ---------- Post-hoc: Tukey HSD (después de ANOVA significativa) ----------
def _posthoc_tukey(grupos_validos, alpha=0.05):
    """
    Tukey HSD para comparaciones múltiples tras ANOVA.
    grupos_validos: lista de tuplas (etiqueta, lista_de_valores).
    Devuelve una lista de dicts con los pares significativos.
    """
    etiquetas = [str(g) for g, _ in grupos_validos]
    muestras = [np.asarray(v, dtype=float) for _, v in grupos_validos]
    k = len(muestras)

    try:
        res = stats.tukey_hsd(*muestras)
    except AttributeError:
        # scipy muy antiguo: no hay tukey_hsd
        return None
    except Exception as e:
        return f"Error en Tukey HSD: {e}"

    # res.statistic[i, j] es la diferencia de medias; res.pvalue[i, j] el p-valor
    pares = []
    for i in range(k):
        for j in range(i + 1, k):
            dif = float(res.statistic[i, j])
            p   = float(res.pvalue[i, j])
            pares.append({
                "g1": etiquetas[i], "g2": etiquetas[j],
                "dif": dif, "p": p,
                "sig": p < alpha,
            })
    return pares

# ---------- Post-hoc: Dunn (después de Kruskal-Wallis significativo) ----------
def _posthoc_dunn(grupos_validos, alpha=0.05):
    """
    Prueba de Dunn con corrección de Bonferroni para comparaciones múltiples
    tras Kruskal-Wallis. Implementación directa de la fórmula clásica.

    Devuelve lista de dicts con z, p_bruto, p_bonf y si es significativo.
    """
    etiquetas = [str(g) for g, _ in grupos_validos]
    muestras = [np.asarray(v, dtype=float) for _, v in grupos_validos]
    k = len(muestras)
    N = sum(len(m) for m in muestras)

    # Rangos globales (con empates promediados)
    todos = np.concatenate(muestras)
    rangos = stats.rankdata(todos)

    # Rango medio por grupo
    rangos_medios = []
    idx = 0
    for m in muestras:
        n_i = len(m)
        rangos_medios.append(np.mean(rangos[idx:idx + n_i]))
        idx += n_i

    # Varianza de los rangos (con corrección por empates)
    _, counts = np.unique(todos, return_counts=True)
    ties = np.sum(counts**3 - counts)
    var_r = (N * (N + 1) / 12) - (ties / (12 * (N - 1))) if N > 1 else 0
    if var_r <= 0:
        return []

    pares = []
    for i in range(k):
        for j in range(i + 1, k):
            n_i, n_j = len(muestras[i]), len(muestras[j])
            dif = rangos_medios[i] - rangos_medios[j]
            denom = np.sqrt(var_r * (1/n_i + 1/n_j))
            if denom == 0:
                continue
            z = dif / denom
            p_bruto = 2 * (1 - stats.norm.cdf(abs(z)))
            pares.append({
                "g1": etiquetas[i], "g2": etiquetas[j],
                "z": float(z),
                "p": float(p_bruto),
                "p_bonf": float(min(p_bruto * (k*(k-1)/2), 1.0)),
            })

    # Significancia con Bonferroni
    for pr in pares:
        pr["sig"] = pr["p_bonf"] < alpha
    return pares

def _reporte_posthoc(lineas, pares, alpha, titulo):
    """
    Añade las líneas del post-hoc al reporte. Retorna lineas actualizadas.
    `pares` puede ser None (no disponible), un string (error) o una lista.
    """
    lineas.append(("", ""))
    lineas.append((titulo, f"α = {alpha}"))
    if pares is None:
        lineas.append(("⚠ No disponible", "Versión de scipy sin tukey_hsd"))
        return lineas
    if isinstance(pares, str):
        lineas.append(("⚠ Error", pares))
        return lineas
    if not pares:
        lineas.append(("Sin pares", "No hay grupos comparables"))
        return lineas

    significativos = [p for p in pares if p["sig"]]
    if not significativos:
        lineas.append(("Resultado", "Ningún par con diferencia significativa"))
    else:
        lineas.append(("Pares significativos", f"{len(significativos)} de {len(pares)}"))
        for p in significativos:
            if "z" in p:  # Dunn
                lineas.append((f"  {p['g1']} vs {p['g2']}",
                               f"z={p['z']:+.3f}  p={p['p']:.4f}  "
                               f"p_bonf={p['p_bonf']:.4f}  *"))
            else:         # Tukey
                lineas.append((f"  {p['g1']} vs {p['g2']}",
                               f"Δ={p['dif']:+.4f}  p={p['p']:.4f}  *"))
    return lineas

def _reporte_posthoc(lineas, pares, alpha, titulo):
    lineas.append(("", ""))
    lineas.append((titulo, f"α = {alpha}"))
    if pares is None:
        lineas.append(("⚠ No disponible", "Versión de scipy sin tukey_hsd"))
        return lineas
    if isinstance(pares, str):
        lineas.append(("⚠ Error", pares))
        return lineas
    if not pares:
        lineas.append(("Sin pares", "No hay grupos comparables"))
        return lineas

    significativos = [p for p in pares if p["sig"]]
    if not significativos:
        lineas.append(("Resultado", "Ningún par con diferencia significativa"))
    else:
        lineas.append(("Pares significativos", f"{len(significativos)} de {len(pares)}"))
        for p in significativos:
            if "z" in p:  # Dunn
                metodo = p.get("metodo", "ajustado")
                lineas.append((f"  {p['g1']} vs {p['g2']}",
                               f"z={p['z']:+.3f}  p={p['p']:.4f}  "
                               f"p_ajust={p['p_ajustado']:.4f}  [{metodo}] *"))
            else:         # Tukey
                lineas.append((f"  {p['g1']} vs {p['g2']}",
                               f"Δ={p['dif']:+.4f}  p={p['p']:.4f}  *"))
    return lineas

# ---------- Post-hoc: Games-Howell (ANOVA con varianzas desiguales) ----------
def _posthoc_games_howell(grupos_validos, alpha=0.05):
    """
    Games-Howell usando statsmodels (use_var='unequal').
    Robusto a varianzas desiguales y tamaños de muestra distintos.
    """
    try:
        from statsmodels.stats.multicomp import pairwise_tukeyhsd
    except ImportError:
        return "statsmodels no instalado. Ejecuta: pip install statsmodels"

    etiquetas = []
    valores = []
    for g, v in grupos_validos:
        for y in v:
            etiquetas.append(str(g))
            valores.append(float(y))

    try:
        res = pairwise_tukeyhsd(
            endog=np.array(valores),
            groups=np.array(etiquetas),
            alpha=alpha,
            use_var="unequal",
        )
    except Exception as e:
        return f"Error en Games-Howell: {e}"

    # Extraer los pares del summary_frame
    df = res.summary_frame()
    pares = []
    for _, row in df.iterrows():
        g1 = str(row["group1"])
        g2 = str(row["group2"])
        # statsmodels devuelve "meandiff", "p-adj", "reject"
        dif = float(row["meandiff"])
        p_adj = float(row["p-adj"])
        sig = bool(row["reject"])
        pares.append({
            "g1": g1, "g2": g2,
            "dif": dif, "p": p_adj, "sig": sig,
            "metodo": "Games-Howell",
        })
    return pares

def _posthoc_games_howell_manual(grupos_validos, alpha=0.05):
    """Implementación manual de Games-Howell (sin statsmodels)."""
    etiquetas = [str(g) for g, _ in grupos_validos]
    muestras = [np.asarray(v, dtype=float) for _, v in grupos_validos]
    k = len(muestras)

    medias = [m.mean() for m in muestras]
    varianzas = [m.var(ddof=1) for m in muestras]
    ns = [len(m) for m in muestras]

    pares = []
    for i in range(k):
        for j in range(i + 1, k):
            se2 = varianzas[i]/ns[i] + varianzas[j]/ns[j]
            if se2 <= 0:
                continue
            t = (medias[i] - medias[j]) / np.sqrt(se2)

            # Welch-Satterthwaite
            num = se2 ** 2
            den = ((varianzas[i]/ns[i])**2 / (ns[i]-1) +
                   (varianzas[j]/ns[j])**2 / (ns[j]-1))
            if den <= 0:
                continue
            gl = num / den

            # p-valor con rango estudentizado
            # q = t * sqrt(2);  p = 1 - CDF(q, k, gl)
            q = abs(t) * np.sqrt(2)
            try:
                p_bruto = 1 - stats.studentized_range.cdf(q, k, gl)
            except Exception:
                p_bruto = 2 * (1 - stats.t.cdf(abs(t), gl))

            pares.append({
                "g1": etiquetas[i], "g2": etiquetas[j],
                "dif": float(medias[i] - medias[j]),
                "t": float(t), "gl": float(gl),
                "p": float(p_bruto),
                "sig": p_bruto < alpha,
                "metodo": "Games-Howell",
            })
    return pares

root.bind("<Control-plus>", lambda e: aumentar_fuente())
root.bind("<Control-minus>", lambda e: disminuir_fuente())
root.bind("<Control-o>", lambda e: cmd_abrir_espectro())


# ======================================================================================================================= layout

frame_puertos = ttk.LabelFrame(root, text=" Serial")
frame_puertos.pack(fill="x", padx=(4,4), pady=(4, 2))

frame_params = ttk.LabelFrame(root, text=" Parámetros")
frame_params.pack(fill="x", padx=(4,4), pady=(2,2))

main = tk.Frame(root, bg="#333333")
main.pack(fill="both", expand=True, padx=(2,2), pady=(2,2))

frame_botones = ttk.LabelFrame(main, width=150, text=" Control")
frame_botones.pack(side="left", fill="y", expand=False, padx=(2,2), pady=(2,2))

frame_plot = ttk.LabelFrame(main, text=" Plots")
frame_plot.pack(side="left", fill="both", expand=True, padx=(4,4), pady=(2,2))

frame_monitor = ttk.LabelFrame(main, width=250)
frame_monitor.pack(side="left", fill="y", padx=(2, 4), pady=(2,2))
frame_monitor.pack_propagate(False)

# ===============================================================

frame_btncmd = ttk.LabelFrame(frame_botones, text=" Observar")
frame_btncmd.pack(side="top", fill="x", padx=(4,4), pady=(0,4))

frame_filtro = ttk.LabelFrame(frame_botones, text=" Filtro")
frame_filtro.pack(side="top", fill="x", padx=(4,4), pady=(2,2))

frame_stats = ttk.LabelFrame(frame_botones, text=" Estadísticos")
frame_stats.pack(side="top", fill="x", expand=False, padx=(4,4), pady=(4,2))

frame_fit = ttk.LabelFrame(frame_botones, text=" Ajuste")
frame_fit.pack(side="top", fill="both", expand=False, padx=(4,4), pady=(4,2))

frame_clean = ttk.LabelFrame(frame_botones, text="Limpiar")
frame_clean.pack(side="top", fill="both", expand=False, padx=(4,4), pady=(4,2))

frame_tests = ttk.LabelFrame(frame_botones, text="Tests")
frame_tests.pack(side="top", fill="both", expand=False, padx=(0,0), pady=(1,0))

# ===============================================================

frame_file = ttk.Frame(frame_filtro)
frame_file.pack(side="top", fill="x", padx=(4,4), pady=(1,1))

frame_wincomb = tk.Frame(frame_filtro)
frame_wincomb.pack(side="top", fill="x", pady=(4,5), padx=(1,1))

frame_ventana = tk.Frame(frame_filtro)
frame_ventana.pack(side="top", fill="x", pady=(5,5), padx=(1,1))

frame_orden = tk.Frame(frame_filtro)
frame_orden.pack(side="top", fill="x", pady=(5,5), padx=(1,1))

# ===============================================================

frame_coment = ttk.LabelFrame(frame_monitor, text="Comentarios")
frame_coment.pack(fill="both", pady=(0, 2) )

frame_datos = ttk.LabelFrame(frame_monitor, text="Datos (x , y, z)")
frame_datos.pack(fill="both", expand=True, padx=(0,0), pady=(2, 4))

frame_btndts = tk.Frame(frame_datos)
frame_btndts.pack(side="bottom", fill="x", padx=(4,4), pady=(2, 0))

# ======================================================================================== botones serial

combo_puertos = ttk.Combobox(frame_puertos, state="readonly", width=25)
combo_puertos.pack(side="left", padx=(4,4), pady=(1,1))

ttk.Button(frame_puertos, text="⟳", width=5, command=list_ports).pack(side="left", padx=(4,4), pady=(1,1))

btn_conectar = ttk.Button(frame_puertos, text="Conectar", command=conectar)
btn_conectar.pack(side="left", padx=(4,4), pady=(1,1))

btn_desconectar = ttk.Button(frame_puertos, text="Desconectar", command=desconectar, state="disabled")
btn_desconectar.pack(side="left", padx=(4,4), pady=(1,1))

btn_driver = ttk.Button(frame_puertos, text="⇓", width=5, command=down_driver, state="normal")
btn_driver.pack(side="left", padx=(4,4), pady=(1,1))

lbl_estado = ttk.Label(frame_puertos, text=" 🛸 Desconectado", font=("Arial", 10 , "bold"), foreground="red" )
lbl_estado.pack(side="right", padx=(4,4), pady=(1,1))

# ======================================================================================== botones parámetros

lbl_intervalo = tk.Label(frame_params, text=" Lapso :", font=fnt)
lbl_intervalo.pack(side="left", padx=(4, 0), pady=(1,1))

spin_intervalo = tk.Spinbox(frame_params, from_=1, to=60_000, increment=1000, width=5, font=fnt, justify="right")
spin_intervalo.delete(0, tk.END)
spin_intervalo.insert(0, "1000")
spin_intervalo.pack(side="left", padx=(0,2))

tk.Label(frame_params, text="ms.", font=fnt).pack(side="left", padx=(0,2), pady=(1,1))

lbl_prom = tk.Label(frame_params, text=" Promedio :", font=("Arial", 10))
lbl_prom.pack(side="left", padx=(4, 0))

spin_prom = tk.Spinbox(frame_params, from_=1, to=1000, increment=100, width=4, font=("Arial", 10), justify="right")
spin_prom.delete(0, tk.END)
spin_prom.insert(0, "10")
spin_prom.pack(side="left", padx=(0,4))

tk.Label(frame_params, text=" Obs.", font=fnt).pack(side="left", padx=(0,4))

lbl_portadca = tk.Label(frame_params, text="ADC A :", font=fnt)
lbl_portadca.pack(side="left", padx=(4, 0))

spin_portadca = tk.Spinbox(frame_params, from_=34, to=39, increment=1, width=4, font=fnt, justify="right")
spin_portadca.delete(0, tk.END)
spin_portadca.insert(0, "34")
spin_portadca.pack(side="left", padx=(4,4))
tk.Label(frame_params, text=".", font=("Arial", 10)).pack(side="right", padx=(0,0))

lbl_portadcb = tk.Label(frame_params, text="ADC B: ", font=fnt)
lbl_portadcb.pack(side="left", padx=(4, 0))

spin_portadcb = tk.Spinbox(frame_params, from_=34, to=39, increment=1, width=4, font=fnt, justify="right")
spin_portadcb.delete(0, tk.END)
spin_portadcb.insert(0, "35")
spin_portadcb.pack(side="left", padx=(0,0))
tk.Label(frame_params, text=".", font=("Arial", 10)).pack(side="left", padx=(0,4))

lbl_portdac = tk.Label(frame_params, text="DAC: ", font=("Arial", 10))
lbl_portdac.pack(side="left", padx=(0, 4))

spin_portdac = tk.Spinbox(frame_params, from_=25, to=26, increment=1, width=4, font=("Arial", 10), justify="right")
spin_portdac.delete(0, tk.END)
spin_portdac.insert(0, "25")
spin_portdac.pack(side="left", padx=(4,4))
tk.Label(frame_params, text=".", font=("Arial", 10)).pack(side="left", padx=(0,4))

lbl_powdac = tk.Label(frame_params, text="I.DAC: ", font=("Arial", 10), justify="right")
lbl_powdac.pack(side="left", padx=(4, 4))

spin_powdac = tk.Spinbox(frame_params, from_=0, to=255, increment=1, width=4, font=("Arial", 10), justify="right")
spin_powdac.delete(0, tk.END)
spin_powdac.insert(0, "0")
spin_powdac.pack(side="left", padx=(4,4))
tk.Label(frame_params, text="bits", font=("Arial", 10)).pack(side="left", padx=(2,4))

combo_onda = ttk.Combobox(frame_params, state="readonly", font=fnt, width=8, justify="right")
combo_onda["values"] = ["Función", "Seno", "Cuadrada", "Triangular", "Sierra"]
combo_onda.set("Función")
combo_onda.pack(side="left", padx=(5,1))

lbl_Frecuencia = tk.Label(frame_params, text="Frq", font=fnt, justify="right")
lbl_Frecuencia.pack(side="left", padx=(4, 4))

spinbox_onda = tk.Spinbox(frame_params, from_=0, to=312, increment=1, width=4, font=("Arial", 10), justify="right")
spinbox_onda.delete(0, tk.END)
spinbox_onda.insert(0, "1")
spinbox_onda.pack(side="left", padx=(4,4))

tk.Label(frame_params, text="Hz.", font=("Arial", 10)).pack(side="left", padx=(2,4))

btn_onda = tk.Button(frame_params, text="🎵 ", width=2, anchor="w", font=("Arial", 12), command=cmd_genfnc)                                 #        🎵
btn_onda.pack(side="left", fill="x", padx=(5,1), pady=(1,1))

btn_mas = tk.Button(frame_params, text="A+", command=aumentar_fuente, width=4, height=1)
btn_mas.pack(pady=(4, 4), padx=(5,5), side="right")

btn_menos = tk.Button(frame_params, text="A-", command=disminuir_fuente, width=4, height=1)
btn_menos.pack(pady=(4, 4), padx=(5,5), side="right")

# ================================================================================================================================================ botones medición 📏

frm_playa = tk.Frame(frame_btncmd, width=10)
frm_playa.pack(side="top")

frm_playb = tk.Frame(frame_btncmd, width=10)
frm_playb.pack(side="top")

frm_playc = tk.Frame(frame_btncmd, width=10)
frm_playc.pack(side="top")

btn_play = tk.Button(frm_playa, text="▶ Play", width=12, bg="#2ecc71", activebackground="#27ae60", command=toggle_grabacion, state="disabled")
btn_play.pack(padx=(1,1), pady=(4,2), side="left")

btn_playa = tk.Button(frm_playa, text=" ⏸️ ", width=4, bg="#2ecc71", activebackground="#27ae60", command=toggle_grabacion, state="disabled")
btn_playa.pack(padx=(1,1), pady=(4,2), side="right")

btn_dona = tk.Button(frm_playb, text=" Ayudar ", width=16, anchor="w", font=("Arial", 10, "bold"),
                     command=lambda: mostrar_qr(contenido="DA3Q9SGF7QYk8LQtSTxBTeKYRy3Jp9mJgt", titulo=" DOGE Coin :"),)
btn_dona.pack(padx=(1,1), pady=(2,2), side="top")

btn_guardar = tk.Menubutton(frm_playb, text=" Guardar", width=16, anchor="w", font=("Arial", 10, "bold"), bg="#ecf0f1", relief="raised")
btn_guardar.pack(side="top", padx=(1,1), pady=(2,2), fill="x")

menu_guardar = tk.Menu(btn_guardar, tearoff=0)
btn_guardar.config(menu=menu_guardar)

menu_guardar.add_command(label="Guardar datos crudos",   command=cmd_guardar)
menu_guardar.add_command(label="Guardar suavizados",     command=cmd_guardar_suavizados)
menu_guardar.add_separator()
menu_guardar.add_command(label="Exportar reportes de tests", command=cmd_exportar_tests)

btn_open = tk.Button(frm_playb, text=" Abrir ", width=16, anchor="w", font=("Arial", 10, "bold"), command=cmd_abrir_espectro)
btn_open.pack(padx=(1,1), pady=(2,2))

combo_tiplot = ttk.Combobox(frm_playc, values= [nombre for nombre, _ in tipos_grafico], width=10, state="readonly", font=("Arial", 10))
combo_tiplot.set(" Línea")
combo_tiplot.pack(side="left",  padx=(1,1), pady=5)

btn_applot = tk.Button(frm_playc, text=" 🚀", width=4, command=aplicarplot, state="normal") #activebackground="white", 
btn_applot.pack(padx=(1,1), pady=(1,1), side="right")

# ================================================================================================================================================ botones filtro

frm_fit = tk.Frame(frame_file, width=10)
frm_fit.pack(side="top")

lbl_archivo_actual = tk.Label(frm_fit, text=" 📁 ", width=16, bg="#333333", fg="#ecf0f1", font=fnt, wraplength=100, justify="left")
lbl_archivo_actual.pack(padx=(4,2), pady=(1, 1))

frm_ftr = tk.Frame(frame_file, width=10)
frm_ftr.pack(side="top")

combo_filtros = ttk.Combobox(frm_ftr, values=filtros, width=10, state="readonly", font=("Arial", 10))
combo_filtros.set("Filtro")
combo_filtros.pack(side="left", padx=(5,1), pady=(1,1) )

btn_apfiltro = tk.Button(frm_ftr, text=" 🚀", width=3, command=aplicar, state="normal") #activebackground="white", 
btn_apfiltro.pack(padx=(5,1), pady=(1,1), side="right")

frm_wina = tk.Frame(frame_file, width=10)
frm_wina.pack(side="top")

tk.Label(frm_wina, text=" Ventana:", width=10, font=("Arial", 10), anchor="w").pack(side="left", padx=(1, 1), pady=(1,1))

spin_ventana = tk.Spinbox(frm_wina, from_=1, to=20, increment=1, width=4, font=("Arial", 10), justify="right", textvariable=ventana_var)
spin_ventana.pack(side="right", padx=(5, 1), pady=(1,1), fill="x")

frm_winb = tk.Frame(frame_file, width=10)
frm_winb.pack(side="top")

tk.Label(frm_winb, text=" Orden:", width=10, font=("Arial", 10), anchor="w").pack(side="left", padx=(1,1), pady=(1,1))

spin_orden = tk.Spinbox(frm_winb, from_=1, to=5, increment=1, width=4, font=("Arial", 10), justify="right", textvariable=orden_var)
spin_orden.pack(side="right", padx=(5, 1), pady=(1,1))

frm_winc = tk.Frame(frame_file, width=10)
frm_winc.pack(side="top")

#btn_save_suav = tk.Button(frm_winc, text=" Guardar suavizado ", width=15, anchor="c", font=("Arial", 10), command=cmd_guardar_suavizados)
#btn_save_suav.pack(padx=(5,1), pady=(1,1), side="top")

# ================================================================================================================================================ botones stats

btn_stats = tk.Button(frame_stats, text=" Estimar ", width=15, anchor="c", font=("Arial", 10), command=cmd_estadisticos)
btn_stats.pack(padx=(1,1), pady=(2,2), side="top")

# ================================================================================================================================================ botones ajuste ⚙️

frm_adj = tk.Frame(frame_fit, width=16)
frm_adj.pack(side="top")

combo_ajuste = ttk.Combobox(frm_adj, values=tipo_ajuste, state="readonly", width=10, font=("Arial", 10))
combo_ajuste.set(" Ajuste ")
combo_ajuste.pack(side="left", padx=(1,1))

btn_ajustar = tk.Button(frm_adj, text="🚀", width=3, anchor="e", font=("Arial", 10), command=ajustar_curva)
btn_ajustar.pack(side="right", padx=(1,1), pady=(1,1))

# ================================================================================================================================================ botones limpiar 🧹

frm_cln = tk.Frame(frame_clean, width=16)
frm_cln.pack(side="top")

btn_eliminar = tk.Menubutton(frm_cln, text=" Limpiar", width=16, anchor="c", font=("Arial", 10), relief="raised")
btn_eliminar.pack(fill="x", padx=(5,1), pady=(4, 4))

menu_eliminar = tk.Menu(btn_eliminar, tearoff=0)
btn_eliminar.config(menu=menu_eliminar)

menu_eliminar.add_command(label="Quitar filtro", command=cmd_quitar_ultimo_suavizado)
menu_eliminar.add_command(label="Quitar editado", command=cmd_quitar_editado)
menu_eliminar.add_command(label="Quitar ajuste", command=cmd_quitar_ajuste)
menu_eliminar.add_command(label="Quitar test", command=cmd_quitar_test)
menu_eliminar.add_command(label="Quitar coment", command=cmd_quitar_coment)
menu_eliminar.add_command(label="Quitar datos", command=cmd_quitar_datos)
menu_eliminar.add_command(label="Limpiar todo", command=cmd_limpiar)

# ================================================================================================================================================ botones tests

frame_prmtst = ttk.Frame(frame_tests)
frame_prmtst.pack(side="top", padx=(1,4), pady=(1,1))

combo_tests = ttk.Combobox(frame_prmtst, values= tipo_tests, state="readonly", width=16, font=("Arial", 10), justify="left")
combo_tests.set(" Test ")
combo_tests.pack(side="top", padx=(1, 1))

frm_tsta = tk.Frame(frame_tests, width=16)
frm_tsta.pack(side="top")

tk.Label(frm_tsta, text="α:", width=3, font=("Arial", 10), anchor="w").pack(side="left", padx=(1, 1))

combo_alpha = ttk.Combobox(frm_tsta, state="readonly", width=4, values=["0.01", "0.05", "0.10"], font=("Arial", 10))
combo_alpha.set("0.05")
combo_alpha.pack(side="left", padx=(1, 1))

def _sync_alpha(event=None):
    try:
        alpha_var.set(float(combo_alpha.get()))
    except ValueError:
        pass
combo_alpha.bind("<<ComboboxSelected>>", _sync_alpha)

btn_test = tk.Button(frm_tsta, text="🚀", width=3, anchor="c", font=("Arial", 10), command=cmd_tst)
btn_test.pack(side="right", padx=(1, 1), pady=(2, 2))

# ======================================================================================== plot

fig = Figure(figsize=(5, 4))
ax = fig.add_subplot(111)
ax.set_xlabel("Tiempo (s)", c="#333333")
ax.set_ylabel("F(t)", c="#333333")
ax.set_facecolor('#f5f5f5')
ax.grid(True, linestyle="--", alpha=0.9, linewidth=1.5)

canvas = FigureCanvasTkAgg(fig, master=frame_plot)
canvas.get_tk_widget().pack(fill="both", expand=True, padx=(0,0), pady=(0,0))

# ======================================================================================== monitor

scroll_comentarios = tk.Scrollbar(frame_coment)
scroll_comentarios.pack(side="right", fill="y")

casilla_comentarios = tk.Text(frame_coment, font=("Arial", tamano_fuente_comentarios), wrap=tk.WORD, yscrollcommand=scroll_comentarios.set, bg="#dddddd", height=10)
casilla_comentarios.pack(side="top", fill="both", expand=True, padx=(2,4), pady=(2,0))

scroll_comentarios.config(command=casilla_comentarios.yview)

scroll_datos = tk.Scrollbar(frame_datos)
scroll_datos.pack(side="right", fill="y")

casilla_datos = tk.Text(frame_datos, font=("Courier New", tamano_fuente_comentarios), wrap="none", yscrollcommand=scroll_datos.set, bg="#dddddd", height=15)
casilla_datos.pack(side="top", fill="both", expand=True, padx=4, pady=4)

scroll_datos.config(command=casilla_datos.yview)

btn_pltths = tk.Button(frame_btndts, text=" Plt ", width=4, anchor="c", font=("Arial", 10), command=cmd_graficar_desde_casilla)
btn_pltths.pack(side="left", padx=(1,1), pady=(1,1))

btn_TeX = tk.Button(frame_btndts, text=" TeX ", width=4, anchor="c", font=("Arial", 10), command=cmd_xpotTeX)
btn_TeX.pack(side="left", padx=(1,1), pady=(1,1))

btn_a = tk.Button(frame_btndts, text=" a ", width=4, anchor="c", font=("Arial", 10))
btn_a.pack(side="left", padx=(1,1), pady=(1,1))

btn_b = tk.Button(frame_btndts, text=" b ", width=4, anchor="c", font=("Arial", 10))
btn_b.pack(side="left", padx=(1,1), pady=(1,1))

btn_c = tk.Button(frame_btndts, text=" c ", width=4, anchor="c", font=("Arial", 10))
btn_c.pack(side="left", padx=(1,1), pady=(1,1))

# ======================================================================================== ejecución




# ======================================================================================== ejecución

list_ports()
root.mainloop()
