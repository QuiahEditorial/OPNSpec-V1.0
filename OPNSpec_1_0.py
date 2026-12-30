# Interfaz V1.0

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
import sys
import time
import webbrowser
import numpy as np
import statistics
from scipy.signal import savgol_filter
from scipy import stats
import numpy as np
import re
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt

# ======================================================================================== ventana principal

root = tk.Tk()
root.title("OPNSpec V1.0")
root.geometry("1238x875")
root.minsize(900, 875)
root.configure(bg="#333333")

# ======================================================================================== icono de aplicación

def ruta_recurso(relativa):
    """Obtiene la ruta absoluta al recurso, funciona en desarrollo y en PyInstaller."""
    base = getattr(sys, '_MEIPASS', os.path.abspath("."))
    return os.path.join(base, relativa)
try:
    root.iconbitmap(ruta_recurso("Quiah.ico"))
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
curvas_suavizadas = []
curvas_editadas = []
ventana_var = tk.IntVar(value=5)   # antes de crear el slider
orden_var   = tk.IntVar(value=2)
tamano_fuente_comnt = 8
tipo_grafico = "line" 
tipos_grafico = [(" Línea", "line"), ("Dispersión", "scatter"), ("Escalones", "step"), ("Barras", "bar"), ("Área rellena", "fill"), ("Línea + marcadores", "line_markers"), ("Histograma", "hist"),
                 ("Histograma 2d","h2d"),  ("Hexbin", "hexbin"), ("Contour", "contour"), ("Heat Map", "imshow"), ("Boxplot", "boxplot"), ("Violín", "violin"), ("ECDF", "ecdf"), ("Stem", "stem"),
                 ("Errorbar", "errorbar"),  ("Eventplot", "eventplot"), ("pcolormesh", "colmesh"), ("Correlación", "corr"), ("GPS", "gps_route"), (" Confusión", "confusion"),]
tipos_ajuste = [" Ajuste", "Regresión", "Exponencial", "Logarítmico", "Potencia", "Aditivo" ]
tipo_tests = [" Test", "Saphiro-Wilk", "Normalidad", "Levene", "Bartlett", "Fligner-Killen", "Autocorrelación", "Multicolinealidad", "Student", "Mann-Withney", "ANOVA", "Kruskal-Wallis",
    "Chi Sqr", "Pearson", "Spearman", "Logistica", "McNemar", "Cochran", "Grubs", "Dixon", "Benford: 1er dígito (1–9)", "Benford: 2do dígito (0–9)", "Benford: dos dígitos (10–99)"]
filtros = [" Filtro", "Mediana", "Media", "Mínimos", "Máximos", "Volatilidad", "Suma móvil", "Savitzky-Golay", "Convolución", "Deconvolución Gaussiana"]
Sistemas = [" Sistema", "Termómetro", "Espectrómetro", "Horno" ]
tipos_regresion = ["Lineal (OLS)", "Múltiple (OLS)", "Ridge (L2)", "Lasso (L1)", "Elastic Net", "Polinomial", "Splines", "GAM", "PLS", "Kernel Ridge", "GPR", "MLP", "XGBoost", "Robusta (Huber)",
    "Robusta (RANSAC)", "Theil-Sen", "Cuantiles", "SVR", "KNN", "Poisson", "Logística", "Stepwise", "Bayesiana"]
tipos_clasificacion = ["Método", "KNN", "Naive Bayes", "Decision Tree", "Random Forest", "SVM", "LDA", "QDA", "Gradient Boosting", "HistGradientBoosting", "MLP", "XGBoost"]

curva_ajuste = None
curva_regresion = None
curva_clasificacion = None
curva_calculo = None
tipos_calculo = [" Calcular", " 1° Derivada", " 2° Derivada", " Integral"]

grado_reg_var = tk.IntVar(value=1)
alpha_reg_var = tk.DoubleVar(value=1.0)
tipo_test = ""
alpha_var = tk.DoubleVar(value=0.05)

fnt = ("Arial", 10)
Ve = 3.292
Vs = 0
hay_cambios_sin_guardar = False
_escribiendo_programaticamente = False
#titulo_grafico_var = tk.StringVar(value="")
bins_hist_var = tk.IntVar(value=25)
sistema = " Sistema"

xlim_var = [None, None]
ylim_var = [None, None]

kernel_conv_var = tk.StringVar(value="1, 2, 1")

gauss_n_var = tk.IntVar(value=2)
gauss_filas = []

k_clf_var = tk.IntVar(value=5)
weights_clf_var = tk.StringVar(value="uniform")
cv_clf_var = tk.BooleanVar(value=False)

depth_clf_var = tk.IntVar(value=5)
criterion_clf_var = tk.StringVar(value="gini")
n_estimators_clf_var = tk.IntVar(value=100)
kernel_svm_clf_var = tk.StringVar(value="rbf")
c_svm_clf_var = tk.DoubleVar(value=1.0)
n_estimators_gb_var = tk.IntVar(value=100)
learning_rate_gb_var = tk.DoubleVar(value=0.1)
depth_gb_var = tk.IntVar(value=3)
hidden_layers_mlp_var = tk.StringVar(value="10")
activation_mlp_var = tk.StringVar(value="relu")
alpha_mlp_var = tk.DoubleVar(value=0.0001)
max_iter_hgb_var = tk.IntVar(value=100)
lr_hgb_var = tk.DoubleVar(value=0.1)
depth_hgb_var = tk.IntVar(value=5)
_drag = {"activo": False, "x0": None, "y0": None, "xlim": None, "ylim": None}

l1_ratio_var = tk.DoubleVar(value=0.5)
epsilon_reg_var = tk.DoubleVar(value=1.35)
umbral_reg_var = tk.DoubleVar(value=0.0)   # 0 = auto (mediana)
tau_reg_var = tk.DoubleVar(value=0.5)
nudos_spline_var = tk.IntVar(value=5)
grado_spline_var = tk.IntVar(value=3)
kernel_svr_var = tk.StringVar(value="rbf")
c_svr_var = tk.DoubleVar(value=1.0)
eps_svr_var = tk.DoubleVar(value=0.1)
k_knn_var = tk.IntVar(value=5)
weights_knn_var = tk.StringVar(value="uniform")
alpha_poisson_var = tk.DoubleVar(value=1e-4)
nudos_gam_var = tk.IntVar(value=5)
n_components_pls_var = tk.IntVar(value=2)
kernel_kr_var = tk.StringVar(value="rbf")
alpha_kr_var = tk.DoubleVar(value=1.0)
nudos_gam_var = tk.IntVar(value=5)
cv_auto_reg_var = tk.BooleanVar(value=False)
cv_reg_var = tk.BooleanVar(value=False)
kernel_gpr_var = tk.StringVar(value="RBF")
alpha_gpr_var = tk.DoubleVar(value=1e-10)
hidden_layers_mlpreg_var = tk.StringVar(value="20,10")
activation_mlpreg_var = tk.StringVar(value="relu")
alpha_mlpreg_var = tk.DoubleVar(value=0.0001)
n_estimators_xgb_var = tk.IntVar(value=100)
lr_xgb_var = tk.DoubleVar(value=0.1)
depth_xgb_var = tk.IntVar(value=6)

tipos_outlier = [" Detectar", " Z-score", " IQR"]
outliers_detectados = None
_cbar = None
# ======================================================================================== guardadr cambios

def ruta_recurso(ruta_relativa):
    base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, ruta_relativa)

def _actualizar_titulo():
    base = "OPNSpec V1.0"
    if hay_cambios_sin_guardar:
        root.title(f"{base} 📹 ")
    else:
        root.title(base)

def _marcar_cambio():
    global hay_cambios_sin_guardar
    hay_cambios_sin_guardar = True
    _actualizar_titulo()

def _marcar_guardado():
    global hay_cambios_sin_guardar
    hay_cambios_sin_guardar = False
    _actualizar_titulo()

def _al_cerrar_ventana():
    global hay_cambios_sin_guardar
    if hay_cambios_sin_guardar:
        respuesta = messagebox.askyesnocancel("Hay cambios sin guardar", " 🥸 ¿ Guardar cambios ? 🥸\n\n", icon=messagebox.WARNING, default=messagebox.YES)
        if respuesta is None:        # Cancelar
            return                    # no cerrar
        if respuesta:                 # Sí → guardar
            cmd_guardar()
            if hay_cambios_sin_guardar:
                return
    root.destroy()

def _al_modificar_datos(event=None):
    if casilla_datos.edit_modified():
        _marcar_cambio()
        casilla_datos.edit_modified(False)  # resetear la bandera interna
    casilla_comnt.bind("<<Modified>>", _al_modificar_datos)
    casilla_datos.bind("<<Modified>>", _al_modificar_datos)

def _insertar_comentario(texto):
    """Inserta texto en casilla_comentarios SIN marcar cambio del usuario."""
    global _escribiendo_programaticamente
    _escribiendo_programaticamente = True
    try:
        casilla_comnt.insert(tk.END, texto)
        casilla_comnt.see(tk.END)
    finally:
        _escribiendo_programaticamente = False

def _insertar_dato(texto):
    global _escribiendo_programaticamente
    _escribiendo_programaticamente = True
    try:
        casilla_datos.insert(tk.END, texto)
        casilla_datos.see(tk.END)
    finally:
        _escribiendo_programaticamente = False

def _al_modificar_casilla(event=None, widget=None):
    """Detecta edición manual del usuario (no programática)."""
    if widget is None:
        return
    # edit_modified() devuelve True la primera vez que cambió
    if widget.edit_modified():
        # resetear el flag interno para que el próximo cambio vuelva a disparar
        widget.edit_modified(False)
        if not _escribiendo_programaticamente:
            _marcar_cambio()

def _limpiar_comentarios():
    global _escribiendo_programaticamente
    _escribiendo_programaticamente = True
    try:
        casilla_comentarios.delete("1.0", tk.END)
    finally:
        _escribiendo_programaticamente = False

def cmd_ajuste_aditivo():
    """Ajuste por suma de modelos sucesivos sobre el residuo."""
    global curva_ajuste

    if not datos_x_orig or not datos_y_orig:
        messagebox.showwarning("Aviso", "Carga o mide datos primero.")
        return

    x = np.array(datos_x_orig, dtype=float)
    y = np.array(datos_y_orig, dtype=float)

    # Ordenar por x para que el ajuste tenga sentido
    orden = np.argsort(x)
    x, y = x[orden], y[orden]

    biblioteca = {
        "Exponencial":       _modelo_exponencial,
        "Polinomial (1)":    _modelo_polinomial(1),
        "Polinomial (2)":    _modelo_polinomial(2),
        "Polinomial (3)":    _modelo_polinomial(3),
        "Polinomial (4)":    _modelo_polinomial(4),
        "Polinomial (5)":    _modelo_polinomial(5),
        "Logarítmico":       _modelo_logaritmico,
        "Potencia":          _modelo_potencia,
    }

    # ---- Estado de la iteración ----
    y_actual = y.copy()              # lo que queda por explicar
    modelos_aplicados = []           # lista de (nombre, params_str, r2_etapa)
    y_total = np.zeros_like(y)       # suma acumulada de predicciones
    r2_anterior = -np.inf
    max_etapas = 10
    umbral_mejora = 1e-4

    for etapa in range(1, max_etapas + 1):
        # Probar todos los modelos sobre el residuo actual
        resultados = []
        for nombre, fit_fn in biblioteca.items():
            pred, params_str, r2, params = fit_fn(x, y_actual)
            if pred is None:
                continue
            resultados.append({
                "nombre": nombre,
                "pred": pred,
                "params_str": params_str,
                "r2_etapa": r2,
                "params": params,
            })

        if not resultados:
            break

        # Elegir el mejor
        mejor = max(resultados, key=lambda r: r["r2_etapa"])

        # ¿Vale la pena aplicarlo?
        if mejor["r2_etapa"] < umbral_mejora:
            break

        # Aplicar
        y_actual = y_actual - mejor["pred"](x)
        y_total = y_total + mejor["pred"](x)
        modelos_aplicados.append({
            "etapa": etapa,
            "nombre": mejor["nombre"],
            "params_str": mejor["params_str"],
            "r2_etapa": mejor["r2_etapa"],
        })

        # R² global del modelo acumulado
        r2_global = _r2(y, y_total)
        mejora = r2_global - r2_anterior
        modelos_aplicados[-1]["r2_global"] = r2_global
        modelos_aplicados[-1]["mejora"] = mejora

        if mejora < umbral_mejora:
            break
        r2_anterior = r2_global

    # ---- Reporte ----
    if not modelos_aplicados:
        messagebox.showinfo("Aviso", "Ningún modelo base pudo ajustarse.")
        return

    reporte = f"""
# ═════════════════════════════
# 🔧 AJUSTE ADITIVO POR ETAPAS
# ═════════════════════════════
# Archivo: {archivo_actual["nombre"] if archivo_actual else "Medición en vivo"}
# Puntos: {len(x)}
# Etapas aplicadas: {len(modelos_aplicados)}
# ═════════════════════════════
"""
    for m in modelos_aplicados:
        reporte += (
            f"# Etapa {m['etapa']}: {m['nombre']}\n"
            f"#   {m['params_str']}\n"
            f"#   R² etapa = {m['r2_etapa']:.6f}   "
            f"R² global = {m['r2_global']:.6f}   "
            f"(+{m['mejora']:.6f})\n"
        )
    reporte += "# ═══════════════════════════════════════════\n"
    reporte += "# Modelo final: y = " + " + ".join(
        f"[{m['nombre']}]" for m in modelos_aplicados
    ) + "\n"
    reporte += "# ═══════════════════════════════════════════\n"

    _insertar_comentario(reporte)

    # ---- Guardar para graficar ----
    # La curva total es y_total, pero ojo: y_total fue construida sobre x ordenado
    # y el modelo suma predicciones. Para graficar suave, evaluamos sobre una
    # malla fina.
    x_fino = np.linspace(x.min(), x.max(), 500)

    # Necesitamos reconstruir la suma evaluando cada modelo sobre x_fino.
    # Como guardamos los params, podemos re-evaluar:
    # (más simple: guardar las funciones callable en modelos_aplicados, no solo strings)
    # Aquí, por simplicidad, aproximamos con la y_total original.
    curva_ajuste = {
        "x": x.tolist(),
        "y": y_total.tolist(),
        "tipo": "Aditivo (" + str(len(modelos_aplicados)) + " etapas)",
        "params": f"{len(modelos_aplicados)} modelos sumados",
        "r_squared": float(modelos_aplicados[-1]["r2_global"]),
    }

    replot()
    _marcar_cambio()
    messagebox.showinfo(
        "Listo",
        f"Ajuste aditivo completado en {len(modelos_aplicados)} etapas.\n"
        f"R² final: {modelos_aplicados[-1]['r2_global']:.6f}\n"
        f"Revisa la casilla de comentarios."
    )

# ======================================================================================== Ajuste aditivo

def _modelo_exponencial(x, y):
    """y = a·exp(b·x) + c"""
    from scipy.optimize import curve_fit
    def f(x, a, b, c):
        return a * np.exp(b * x) + c
    try:
        # Estimación inicial robusta
        p0 = [y[0] - y[-1], -0.01, y[-1]]
        popt, _ = curve_fit(f, x, y, p0=p0, maxfev=10000)
        y_hat = f(x, *popt)
        r2 = _r2(y, y_hat)
        params_str = f"{popt[0]:.4f}·exp({popt[1]:.6f}·x) + {popt[2]:.4f}"
        return (lambda xv: f(xv, *popt)), params_str, r2, popt
    except Exception:
        return None, None, -np.inf, None

def _modelo_polinomial(grado):
    def fit(x, y):
        try:
            coef = np.polyfit(x, y, grado)
            y_hat = np.polyval(coef, x)
            r2 = _r2(y, y_hat)
            # Construir string legible
            terminos = []
            for i, c in enumerate(coef[::-1]):
                pot = grado - i
                if abs(c) < 1e-12:
                    continue
                if pot == 0:
                    terminos.append(f"{c:.4f}")
                elif pot == 1:
                    terminos.append(f"{c:.4f}·x")
                else:
                    terminos.append(f"{c:.4f}·x^{pot}")
            params_str = " + ".join(terminos) if terminos else "0"
            return (lambda xv: np.polyval(coef, xv)), params_str, r2, coef
        except Exception:
            return None, None, -np.inf, None
    return fit

def _r2(y_true, y_pred):
    ss_res = np.sum((y_true - y_pred)**2)
    ss_tot = np.sum((y_true - np.mean(y_true))**2)
    return 1 - ss_res/ss_tot if ss_tot > 0 else 0

def _modelo_logaritmico(x, y):
    """y = a·ln(x) + b"""
    from scipy.optimize import curve_fit
    mask = x > 0
    if not mask.all():
        return None, None, -np.inf, None
    def f(x, a, b):
        return a * np.log(x) + b
    try:
        popt, _ = curve_fit(f, x, y, p0=[1.0, y.mean()], maxfev=10000)
        y_hat = f(x, *popt)
        r2 = _r2(y, y_hat)
        params_str = f"{popt[0]:.4f}·ln(x) + {popt[1]:.4f}"
        return (lambda xv: f(xv, *popt)), params_str, r2, popt
    except Exception:
        return None, None, -np.inf, None

def _modelo_potencia(x, y):
    """y = a·x^b"""
    from scipy.optimize import curve_fit
    mask = (x > 0) & (y > 0)
    if not mask.all():
        return None, None, -np.inf, None
    def f(x, a, b):
        return a * np.power(x, b)
    try:
        popt, _ = curve_fit(f, x, y, p0=[1.0, -1.0], maxfev=10000)
        y_hat = f(x, *popt)
        r2 = _r2(y, y_hat)
        params_str = f"{popt[0]:.4f}·x^({popt[1]:.4f})"
        return (lambda xv: f(xv, *popt)), params_str, r2, popt
    except Exception:
        return None, None, -np.inf, None

# ======================================================================================== Graficadora

def _parsear_expresion(texto):
    texto = texto.strip()
    if not texto:
        return None, None
    if "=" in texto:
        partes = texto.split("=", 1)
        lhs = partes[0].strip()
        if lhs in ("y", "Y", "f(x)", "f"):
            texto = partes[1].strip()
        else:
            messagebox.showerror(
                "Error",
                f"El lado izquierdo de '=' debe ser 'y' o 'f(x)'.\n"
                f"Recibido: '{lhs}'"
            )
            return None, None
    permitidos = set("abcdefghijklmnopqrstuvwxyz"
                     "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
                     "0123456789"
                     "+-*/%**()., _")
    if not all(c in permitidos for c in texto):
        messagebox.showerror(
            "Error",
            "La expresión contiene caracteres no permitidos.\n"
            "Usa solo letras, números, + - * / % ** ( ) . , _"
        )
        return None, None
    import re
    nombres = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", texto))
    return texto, nombres

def _evaluar_expresion(expr_str, xs):
    """
    Evalúa expr_str sobre el array xs.
    Devuelve un numpy array o None si falla.
    """
    # Namespace restringido: solo funciones y constantes seguras
    namespace = {
        "x":      xs,
        "pi":     np.pi,
        "e":      np.e,
        "tau":    2 * np.pi,
        "inf":    np.inf,
        "nan":    np.nan,
        # trigonométricas
        "sin":    np.sin,
        "cos":    np.cos,
        "tan":    np.tan,
        "arcsin": np.arcsin,
        "arccos": np.arccos,
        "arctan": np.arctan,
        "arctan2": np.arctan2,
        "sinh":   np.sinh,
        "cosh":   np.cosh,
        "tanh":   np.tanh,
        # exponenciales y logaritmos
        "exp":    np.exp,
        "log":    np.log,          # logaritmo natural
        "log10":  np.log10,
        "log2":   np.log2,
        "sqrt":   np.sqrt,
        # valor absoluto, signo, redondeo
        "abs":    np.abs,
        "sign":   np.sign,
        "floor":  np.floor,
        "ceil":   np.ceil,
        "round":  np.round,
        # otras
        "min":    np.minimum,
        "max":    np.maximum,
        "where":  np.where,
        "clip":   np.clip,
    }

    _safe_globals = {"__builtins__": {}}

    try:
        y = eval(expr_str, _safe_globals, namespace)
    except Exception as e:
        messagebox.showerror("Error al evaluar", f"{type(e).__name__}: {e}")
        return None
    try:
        y = np.asarray(y, dtype=float)
        y = np.broadcast_to(y, xs.shape)
    except Exception as e:
        messagebox.showerror(
            "Error",
            f"La expresión no se pudo convertir a un array:\n{e}"
        )
        return None

    return y

def cmd_graficar_expresion():
    """Lee la expresión de la casilla, parsea rangos [x,a,b] y grafica."""
    contenido = casilla_datos.get("1.0", tk.END).strip()
    if not contenido:
        casilla_comnt.insert(tk.END, "# Ingresa : y=f(x) [x,min,max] [y, min,max] [n,N]")
        messagebox.showwarning("Aviso", "Escribe una expresión en la casilla de datos.")
        return
    lineas = [l.strip() for l in contenido.splitlines() if l.strip()]
    if not lineas:
        return
    expr_linea = next((l for l in lineas if "=" in l), lineas[0])
    expr_sin_bloques, opciones = _parsear_bloques_rango(expr_linea)
    expr_str, _ = _parsear_expresion(expr_sin_bloques)
    if expr_str is None:
        return
    if "xmin" in opciones and "xmax" in opciones:
        x_min, x_max = opciones["xmin"], opciones["xmax"]
    elif datos_x:
        x_min = float(np.min(datos_x))
        x_max = float(np.max(datos_x))
        if x_min == x_max:
            x_min, x_max = x_min - 1, x_max + 1
    else:
        x_min, x_max = -10.0, 10.0
    n_puntos = opciones.get("n_puntos", 400)
    xs = np.linspace(x_min, x_max, n_puntos)
    ys = _evaluar_expresion(expr_str, xs)
    if ys is None:
        return
    nombre = f"f(x)={expr_str[:20]}{'…' if len(expr_str) > 20 else ''}"
    nombres_existentes = {c["nombre"] for c in curvas_editadas + curvas_cargadas}
    base = nombre
    contador = 1
    while nombre in nombres_existentes:
        contador += 1
        nombre = f"{base} ({contador})"
    color = PALETA[len(curvas_editadas) % len(PALETA)]
    curvas_editadas.append({
        "nombre": nombre,
        "x": xs.tolist(),
        "y": ys.tolist(),
        "color": color,
    })
    replot()
    if "ymin" in opciones and "ymax" in opciones:
        ax.set_ylim(opciones["ymin"], opciones["ymax"])
        canvas.draw_idle()
    _marcar_cambio()
    rango_txt = f"[{x_min:.3f}, {x_max:.3f}]"
    extra = ""
    if "ymin" in opciones and "ymax" in opciones:
        extra += f"  y ∈ [{opciones['ymin']:.3f}, {opciones['ymax']:.3f}]"
    if "n_puntos" in opciones:
        extra += f"  n = {n_puntos}"
    _insertar_comentario(
        f"\n# 📈 f(x) = {expr_str}\n"
        f"#   x ∈ {rango_txt}{extra}\n"
    )

def _parsear_bloques_rango(texto):
    """
    Extrae bloques de rango del texto.
      [x, a, b]  → rango de la variable independiente
      [y, c, d]  → límites del eje Y
      [z, e, f]  → reservado (ignorado por ahora)
      [n, g]     → número de puntos a graficar
    Devuelve (expr_limpia, dict_opciones).
    """
    opciones = {}

    def _a_float(expr_num):
        """Convierte '2*pi', '1e-3', etc. a float de forma segura."""
        ns = {
            "pi": np.pi, "e": np.e, "tau": 2*np.pi,
            "sqrt": np.sqrt, "exp": np.exp,
            "abs": abs, "inf": np.inf,
        }
        try:
            return float(eval(expr_num, {"__builtins__": {}}, ns))
        except Exception:
            return None

    # ---- 1) Bloques de dos elementos: [n, g] ----
    patron_2 = re.compile(r"\[\s*n\s*,\s*([^,\]]+)\s*\]", re.IGNORECASE)

    def _reemplazar_n(m):
        g = _a_float(m.group(1))
        if g is not None:
            opciones["n_puntos"] = int(max(2, g))
        return ""

    texto = patron_2.sub(_reemplazar_n, texto)

    # ---- 2) Bloques de tres elementos: [letra, a, b] ----
    patron_3 = re.compile(
        r"\[\s*([a-zA-Z])\s*,\s*([^,\]]+)\s*,\s*([^,\]]+)\s*\]"
    )

    def _reemplazar_3(m):
        letra = m.group(1).lower()
        a = _a_float(m.group(2))
        b = _a_float(m.group(3))
        if a is None or b is None:
            return m.group(0)  # dejar intacto si no se entiende
        if letra == "x":
            opciones["xmin"] = min(a, b)
            opciones["xmax"] = max(a, b)
        elif letra == "y":
            opciones["ymin"] = min(a, b)
            opciones["ymax"] = max(a, b)
        elif letra == "n":
            # Aceptamos también [n, a, b] por si el usuario lo escribe así,
            # interpretando b como número de puntos (a se ignora).
            opciones["n_puntos"] = int(max(2, abs(b) if b else abs(a)))
        # z y otros: se ignoran
        return ""

    expr_limpia = patron_3.sub(_reemplazar_3, texto).strip()
    return expr_limpia, opciones

    expr_limpia = patron.sub(_reemplazar, texto).strip()
    return expr_limpia, opciones

# ======================================================================================== conección serial

def list_ports():
    puertos = [p.device for p in serial.tools.list_ports.comports()]
    cmb_puertos["values"] = puertos
    if puertos:
        cmb_puertos.current(0)
    else:
        cmb_puertos.set("➕ Sistema Mínimo")

def conectar():
    casilla_comnt.insert(tk.END, "# Conectado" + " " + datetime.now().strftime('%Y_%m_%d-%H_%M_%S') + "\n")
    global ser
    puerto = cmb_puertos.get()
    if not puerto:
        messagebox.showwarning("Aviso", "Selecciona un puerto.")
        return
    try:
        ser = serial.Serial(puerto, 115200, timeout=1)
        ser.dtr = True
        ser.rts = True
        ser.reset_input_buffer()

        lbl_estado.config(text=f" 📡 Conectado a {puerto}", foreground="green", font=("Arial", 11, "bold") )
        btn_conct.config(state="disabled")
        btn_dscon.config(state="normal")
        btn_play.config(state="normal")
        btn_playa.config(state="normal")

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
    sndcmd(f"GENFNC:{frm},{0}")
    global ser, grabando, generando
    if grabando:
        toggle_grabacion()
    else:
        pass
    if ser and ser.is_open:
        ser.close()
    ser = None
    grabando = False
    generando = False
    cmb_onda.set(" Señal")
    lbl_estado.config(text=" 🛸 Desconectado", foreground="red", font=("Arial", 11 , "bold"))
    btn_conct.config(state="normal")
    btn_dscon.config(state="disabled")
    btn_play.config(text="▶ Play", bg="#2ecc71", activebackground="#27ae60", state="disabled")
    btn_playa.config(state="disabled")
    casilla_comnt.insert(tk.END, "# Desconectado" + " " + datetime.now().strftime('%Y_%m_%d-%H_%M_%S') + "\n")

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
    btn_conct.config(state="normal")
    btn_dscon.config(state="disabled")
    btn_play.config(state="disabled", text="▶ Iniciar", bg="#2ecc71")

# ======================================================================================== Obtención de datos

def sndcmd(cmd):
    global ser
    if ser and ser.is_open:
        try:
            ser.write((cmd + "\n").encode("utf-8"))
            print("PC → ESP32:", cmd)
        except Exception as e:
            print("Error enviando comando:", e)
    else:
        messagebox.showwarning("Error", "Conecta Sistema Mínimo.")
    
def toggle_grabacion():
    global grabando, sistema, tipo
    sistema = str(cmb_sistm.get())
    if ser is None or not ser.is_open:
        messagebox.showwarning("Aviso", "Conecta ESP32.")
        return
    grabando = not grabando
    if grabando:
        try:
            intervalo = int(spn_intervalo.get())
            if intervalo < 1 or intervalo > 600000:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Intervalo = [1,600000]")
            grabando = False
            return
    if grabando:
        try:
            prom = int(spn_prom.get())
            if prom < 1 or prom > 1000:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Observaciones = [1,1000]")
            grabando = False
            return
    if grabando:
        try:
            prtadca = int(spn_portadca.get())
            if prtadca < 32 or prtadca > 39:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "ADC = [32,39]")
            grabando = False
            return
    if grabando:
        try:
            prtdac = int(spn_portdac.get())
            if prtdac not in (0, 25, 26):
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "DAC = [25,26]")
            grabando = False
            return
    if grabando:
        try:
            potdac = int(spn_powdac.get())
            if potdac < 0 or potdac > 255:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Pot.DAC = [0,255]")
            grabando = False
            return
        if prtdac != 0 and potdac > 0:
            sndcmd(f"VOLDAC:{prtdac},{potdac}")
    if grabando:
        datos_x, datos_y = [], []
        replot()
        sndcmd(f"INTERVAL:{intervalo}")
        sndcmd(f"PROMEDIO:{prom}")

        if sistema == " Sistema":
            sndcmd("START")
        elif sistema == "Termómetro" and termo_tipo_var.get() == "NTC":
            sndcmd("IICSTART")
        elif sistema == "Termómetro" and termo_tipo_var.get() == "PT100":
            sndcmd("IICSTART")
        elif sistema == "Termómetro" and termo_tipo_var.get() == "Tipo_K":
            sndcmd("TKSTART")
        else:
            sndcmd("START") 
        btn_play.config(text="⏹ Alto", bg="#d74c3c", activebackground="#c0392b" )
        btn_playa.config(state="disabled")

    else:
        if sistema == " Sistema":
            sndcmd("STOP")
        elif sistema == "Termómetro" and termo_tipo_var.get() == "NTC":
            sndcmd("IICSTOP")
        elif sistema == "Termómetro" and termo_tipo_var.get() == "PT100":
            sndcmd("IICSTOP")
        if sistema == "Termómetro" and termo_tipo_var.get() == "Tipo_K":
            sndcmd("TKSTOP")
        else:
            sndcmd("STOP")
        btn_play.config(text="▶ Play", bg="#2ecc71", activebackground="#27ae60" )
        btn_playa.config(state="normal")

def cmd_single_rec():
    global grabando, sistema
    grabando = True 
    sistema = str(cmb_sistm.get())
    if grabando:
        try:
            prom = int(spn_prom.get())
            if prom < 1 or prom > 1000:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Observaciones = [1,1000]")
            grabando = False
            return
#    if grabando:
#        try:
#            prtadca = int(spn_portadca.get())
#            if prtadca < 32 or prtadca > 39:
#                raise ValueError
#        except ValueError:
#            messagebox.showerror("Error", "ADC = [32,39]")
#            grabando = False
#            return
        casilla_comnt.insert(tk.END, "#" + datetime.now().strftime('%Y_%m_%d-%H_%M_%S'))
        casilla_comnt.see(tk.END)
        
        datos_x, datos_y = [], []
        replot()

        sndcmd(f"PROMEDIO:{prom}")

        if sistema == " Sistema":
            sndcmd("SINGLE")
        elif sistema == "Termómetro" and termo_tipo_var.get() == "Tipo_K": 
            sndcmd("SINGLETK")
        elif sistema == "Termómetro" and termo_tipo_var.get() == "PT100": 
            sndcmd("SINGLEIIC")
        else:
            sndcmd("SINGLE")
        grabando = not grabando

def procesar_linea(linea):
    if linea.startswith("#"):
        if   "tem" in linea:
            casilla_comnt.insert(tk.END, linea + "\n")
        elif "pem" in linea:
            casilla_comnt.insert(tk.END, linea + "\n")
        elif "padc" in linea:
            casilla_comnt.insert(tk.END, linea + "\n")
        elif "pdac" in linea:
            casilla_comnt.insert(tk.END, linea + "\n")
        elif "potdac" in linea:
            casilla_comnt.insert(tk.END, linea + "\n")
        else:
            casilla_comnt.insert(tk.END, linea + " " + datetime.now().strftime('%Y_%m_%d-%H_%M_%S') + "\n")
            casilla_comnt.see(tk.END)
        return
    try:
        partes = linea.replace(";", ",").split(",")
        x = float(partes[0])
        y = float(partes[1])
    except (ValueError, IndexError):
        return
    Vs = y
    y = _transformar_lectura(Vs)
    datos_x.append(x)
    datos_y.append(y)
    casilla_datos.insert(tk.END, f"{x:8.3f}   {y:8.3f} \n")
    casilla_datos.see(tk.END)
    _marcar_cambio()
    replot()

def _transformar_lectura(Vs):
    sistema = cmb_sistm.get()
    if sistema == " Sistema":
        return Vs
    elif sistema == "Termómetro" and termo_tipo_var.get() == "NTC":
        try:
            A = float(ntc_A.get())
            B = float(ntc_B.get())
            C = float(ntc_C.get())
            R1= float(ntc_R1.get())
        except (ValueError, tk.TclError, AttributeError):
            return Vs
        if A == 0 and B == 0 and C == 0:
            return Vs
        T = v_to_temp_ntc(Vs, A, B, C, R1, Ve)
        return T if T is not None else Vs
    elif sistema == "Termómetro" and termo_tipo_var.get() == "PT100":
        try:
            T = v_to_temp_pt100(Vs, R1pt100_str, Ve)
            return T if T is not None else Vs
        except (ValueError, tk.TclError, AttributeError):
            return Vs
    elif sistema == "Termómetro" and termo_tipo_var.get() == "Tipo_K":
        T = v_to_temp_tipok(Vs)
        return T if T is not None else Vs
    else:
        return Vs

# ======================================================================================== Calcular Temperatura
    
def v_to_temp_ntc(Vs, A, B, C, ntc_R1, Ve):
    if Vs <= 0 or Vs >= Ve:
        return None
    R_ntc = ntc_R1 * Vs / (Ve - Vs)
    if R_ntc <= 0:
        return None
    lnR = np.log(R_ntc)
    invT = A + B * lnR + C * (lnR ** 3)
    if invT <= 0:
        return None
    T_K = 1.0 / invT
    T_C = T_K - 273.15
    if T_C < -100 or T_C > 500:
        return None
    return T_C

def v_to_temp_pt100(Vs, R1pt100_str, Ve):
    if Vs <= 0 or Vs >= Ve:
        return None
    R1 = float(R1pt100_str.get().replace(",", "."))
    D1 =float(Dpt100_str.get().replace(",", "."))
    R_pt100 = ( (R1 * Vs) / (Ve - Vs) ) + D1
    T_C = (0.001178 * R_pt100**2) + (2.314297 * R_pt100) -243.386346
    return T_C

def v_to_temp_tipok(Vs):
    T_C = Vs * 0.25
    return T_C

# ======================================================================================== donar

def mostrar_qr(contenido, titulo="Código QR"):
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=4, )
    qr.add_data(contenido)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white").resize((300, 300))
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

    photo = ImageTk.PhotoImage(img)
    lbl_img = tk.Label(windoge, image=photo, bg="white")
    lbl_img.image = photo
    lbl_img.pack(padx=20, pady=(20, 10))

    lbl_contenido = tk.Label(windoge, text=contenido, bg="white", fg="#333", font=("Courier", 10), wraplength=280, justify="center")
    lbl_contenido.pack(padx=20, pady=(0, 5))

    btn_copiar = tk.Button(windoge, text="📋 Copiar dirección DOGE", font=("Arial", 10, "bold"), bg="#bb9840", fg="white", command=lambda: copiar_al_portapapeles(contenido, btn_copiar))
    btn_copiar.pack(pady=5, padx=20, fill="x")
    
    btn_APTC = tk.Button(windoge, text="Arduino Para el Trabajo Científico", font=("Arial", 10, "bold"), bg="#356565", fg="white", command=lambda: web_APTC())
    btn_APTC.pack(pady=5, padx=20, fill="x")
    
    btn_TeX = tk.Button(windoge, text="El LaTeXnomicón", font=("Arial", 10, "bold"), bg="#000000", fg="white", command=lambda: web_TeX())
    btn_TeX.pack(pady=5, padx=20, fill="x")

    btn_python = tk.Button(windoge, text="Python_0", font=("Arial", 10, "bold"), bg="#000000", fg="white", command=lambda: web_python())
    btn_python.pack(pady=5, padx=20, fill="x")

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
    comentarios = casilla_comnt.get("1.0", tk.END).strip()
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
            #titulo = titulo_grafico_var.get().strip()
            if titulo:
                f.write(f"# Título: {titulo}\n")            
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
    casilla_comnt.delete("1.0", tk.END)
    casilla_datos.delete("1.0", tk.END)
    for x, y in datos:
        casilla_datos.insert(tk.END, f"{x:8.3f}   {y:8.4f}\n")
    casilla_comnt.insert(tk.END, f"\n# 🗃️ {nombre} \n")
    for c in comentarios:
        casilla_comnt.insert(tk.END, f"# {c}\n")
    casilla_comnt.see(tk.END)
    graficar_espectro_cargado()
    lbl_archivo_actual.config(text= nombre, font=("Arial",8))
    messagebox.showinfo("Éxito", f"Archivo '{nombre}' cargado.")
    _tomar_vista_actual()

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

# ======================================================================================== área de graficación

def _aplicar_limites():
    def _leer(entry):
        txt = entry.get().strip().replace(",", ".")
        if not txt:
            return None
        try:
            return float(txt)
        except ValueError:
            return None
    xmin = _leer(ent_xmin)
    xmax = _leer(ent_xmax)
    ymin = _leer(ent_ymin)
    ymax = _leer(ent_ymax)
    if xmin is not None and xmax is not None and xmin >= xmax:
        messagebox.showwarning("Límites", "xmin debe ser menor que xmax.")
        return
    if ymin is not None and ymax is not None and ymin >= ymax:
        messagebox.showwarning("Límites", "ymin debe ser menor que ymax.")
        return
    xlim_var[0], xlim_var[1] = xmin, xmax
    ylim_var[0], ylim_var[1] = ymin, ymax
    if xmin is not None and xmax is not None:
        ax.set_xlim(xmin, xmax)
    if ymin is not None and ymax is not None:
        ax.set_ylim(ymin, ymax)
    canvas.draw_idle()

def _on_scroll(event):
    if event.inaxes != ax:
        return
    if event.button in ("up", 4):
        factor = 0.9
    elif event.button in ("down", 5):
        factor = 1.1
    else:
        return
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    xc, yc = event.xdata, event.ydata
    nx0 = xc + (x0 - xc) * factor
    nx1 = xc + (x1 - xc) * factor
    ny0 = yc + (y0 - yc) * factor
    ny1 = yc + (y1 - yc) * factor
    ax.set_xlim(nx0, nx1)
    ax.set_ylim(ny0, ny1)
    _sincronizar_entries(nx0, nx1, ny0, ny1)
    canvas.draw_idle()

def _sincronizar_entries(x0, x1, y0, y1):
    def _set(entry, val):
        entry.delete(0, tk.END)
        entry.insert(0, f"{val:.4g}")
    _set(ent_xmin, x0)
    _set(ent_xmax, x1)
    _set(ent_ymin, y0)
    _set(ent_ymax, y1)
    xlim_var[0], xlim_var[1] = x0, x1
    ylim_var[0], ylim_var[1] = y0, y1

def _on_press(event):
    if event.inaxes != ax or event.button != 1:
        return
    _drag["activo"] = True
    _drag["x0"] = event.xdata
    _drag["y0"] = event.ydata
    _drag["xlim"] = ax.get_xlim()
    _drag["ylim"] = ax.get_ylim()
    canvas.get_tk_widget().config(cursor="fleur")     # Cambia el cursor para indicar que se puede arrastrar

def _on_drag(event):
    if not _drag["activo"] or event.inaxes != ax:
        return
    if event.xdata is None or event.ydata is None:
        return
    dx = event.xdata - _drag["x0"]
    dy = event.ydata - _drag["y0"]
    x0, x1 = _drag["xlim"]
    y0, y1 = _drag["ylim"]
    nx0, nx1 = x0 - dx, x1 - dx
    ny0, ny1 = y0 - dy, y1 - dy
    ax.set_xlim(nx0, nx1)
    ax.set_ylim(ny0, ny1)
    _sincronizar_entries(nx0, nx1, ny0, ny1)
    canvas.draw_idle()

def _on_release(event):
    if not _drag["activo"]:
        return
    _drag["activo"] = False
    _drag["x0"] = _drag["y0"] = None
    _drag["xlim"] = _drag["ylim"] = None
    canvas.get_tk_widget().config(cursor="")
    
def _autoscale_ejes():
    xlim_var[0] = xlim_var[1] = None
    ylim_var[0] = ylim_var[1] = None
    for e in (ent_xmin, ent_xmax, ent_ymin, ent_ymax):
        e.delete(0, tk.END)
    ax.relim()
    ax.autoscale()
    canvas.draw_idle()
    _tomar_vista_actual()

def _tomar_vista_actual():
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    for entry, val in zip((ent_xmin, ent_xmax, ent_ymin, ent_ymax),
                          (x0, x1, y0, y1)):
        entry.delete(0, tk.END)
        entry.insert(0, f"{val:.4g}")
    _aplicar_limites()

def _set_entry(entry, val):
    entry.delete(0, tk.END)
    entry.insert(0, f"{val:.4g}")
    _set_entry(ent_xmin, nx0)
    _set_entry(ent_xmax, nx1)
    _set_entry(ent_ymin, ny0)
    _set_entry(ent_ymax, ny1)
    xlim_var[0], xlim_var[1] = nx0, nx1
    ylim_var[0], ylim_var[1] = ny0, ny1

def _tomar_vista_actual():
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    for entry, val in zip((ent_xmin, ent_xmax, ent_ymin, ent_ymax), (x0, x1, y0, y1)):
        entry.delete(0, tk.END)
        entry.insert(0, f"{val:.4g}")
    _aplicar_limites()

def _es_grados(xh, yh):
    """Devuelve True si las coordenadas parecen estar en grados (WGS84)."""
    xh = np.asarray(xh, float)
    yh = np.asarray(yh, float)
    return bool(np.all(np.abs(xh) <= 180) and np.all(np.abs(yh) <= 90))

def replot():
    global _cbar
    if _cbar is not None:
        try:
            _cbar.remove()
        except Exception:
            pass
        _cbar = None

    ax.clear()
    ax.grid(True, linestyle="--", alpha=0.5)

    def getdata(need_x=True, need_y=True):
        xh = datos_x if datos_x else (datos_x_orig if 'datos_x_orig' in globals() else [])
        yh = datos_y if datos_y else (datos_y_orig if 'datos_y_orig' in globals() else [])
        if need_x and not xh:
            return None, None
        if need_y and not yh:
            return None, None
        return xh, yh

     # ── Outliers detectados (círculos rojos) ──
    if outliers_detectados:
        ox = [p[0] for p in outliers_detectados]
        oy = [p[1] for p in outliers_detectados]
        ax.scatter(ox, oy, s=70, facecolors="none", edgecolors="#e74c3c",
                   linewidths=2.0, zorder=10,
                   label=f"Outliers ({len(outliers_detectados)})")
    
    if tipo_grafico == "h2d":
        xh, yh = getdata()
        if not xh or not yh:
            return
        bins = int(bins_hist_var.get()) if 'bins_hist_var' in globals() else 30
        ax.hist2d(xh, yh, bins=bins, cmap='viridis', alpha=0.8)
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_title("Histograma 2D")
        _cbar = ax.figure.colorbar(ax.collections[0], ax=ax)
        canvas.draw_idle()
        return

    if tipo_grafico == "hexbin":
        xh, yh = getdata()
        if not xh or not yh:
            return
        gridsize = int(bins_hist_var.get()) if 'bins_hist_var' in globals() else 30
        hb = ax.hexbin(xh, yh, gridsize=gridsize, cmap='plasma', alpha=0.8)
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_title("Hexbin")
        _cbar = ax.figure.colorbar(hb, ax=ax)
        canvas.draw_idle()
        return

    if tipo_grafico == "contour":
        xh, yh = getdata()
        if not xh or not yh:
            return
        bins = int(bins_hist_var.get()) if 'bins_hist_var' in globals() else 30
        # Calcular densidad 2D (matriz Z)
        H, xedges, yedges = np.histogram2d(xh, yh, bins=bins)
        # Centros de las celdas para los ejes
        xcentros = 0.5 * (xedges[:-1] + xedges[1:])
        ycentros = 0.5 * (yedges[:-1] + yedges[1:])
        # contourf (relleno) + contour (líneas)
        cf = ax.contourf(xcentros, ycentros, H.T, levels=10, cmap='magma', alpha=0.8)
        ax.contour(xcentros, ycentros, H.T, levels=10, colors='k', linewidths=0.5, alpha=0.5)
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_title("Contour (densidad 2D)")
        ax.grid(True, linestyle="--", alpha=0.5)
        _cbar = ax.figure.colorbar(cf, ax=ax)
        canvas.draw_idle()
        return

    if tipo_grafico == "imshow":
        xh, yh = getdata()
        if not xh or not yh:
            return
        bins = int(bins_hist_var.get()) if 'bins_hist_var' in globals() else 30
        # Calcular densidad 2D
        H, xedges, yedges = np.histogram2d(xh, yh, bins=bins)
        # imshow espera la matriz con origen en la esquina inferior izquierda
        # y la extensión [xmin, xmax, ymin, ymax]
        extent = [xedges[0], xedges[-1], yedges[0], yedges[-1]]
        im = ax.imshow(H.T, origin="lower", aspect="auto", extent=extent, cmap="inferno", interpolation="nearest")
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_title("Mapa de calor (densidad 2D)")
        ax.grid(True, linestyle="--", alpha=0.5)
        _cbar = ax.figure.colorbar(im, ax=ax)
        canvas.draw_idle()
        return

    if tipo_grafico == "boxplot":
        _, yh = getdata(need_x=False)
        if not yh:
            messagebox.showwarning("Aviso", "Carga datos para el boxplot")
            return
        # Convertir a array de NumPy (por si viene como lista)
        yh = np.asarray(yh, float)
        # Boxplot vertical con caja rellena
        bp = ax.boxplot(yh, patch_artist=True, tick_labels=["datos_y"],
                        showfliers=True)
        # Colorear la caja
        for box in bp['boxes']:
            box.set_facecolor("#3498db")
            box.set_alpha(0.6)
        for whisker in bp['whiskers']:
            whisker.set_color("#2c3e50")
            whisker.set_linewidth(1.2)
        for cap in bp['caps']:
            cap.set_color("#2c3e50")
            cap.set_linewidth(1.2)
        for median in bp['medians']:
            median.set_color("#e74c3c")
            median.set_linewidth(2.0)
        for flier in bp['fliers']:
            flier.set_marker("o")
            flier.set_markerfacecolor("#e74c3c")
            flier.set_markeredgecolor("#e74c3c")
            flier.set_markersize(6)
            flier.set_alpha(0.8)
        ax.set_ylabel("Valor")
        ax.set_title("Boxplot de datos_y")
        ax.grid(True, linestyle="--", alpha=0.5)
        canvas.draw_idle()
        return

    if tipo_grafico == "violin":
        _, yh = getdata(need_x=False)
        if not yh:
            messagebox.showwarning("Aviso", "Carga datos para el violín")
            return
        yh = np.asarray(yh, float)
        # Violín con media, mediana y extremos
        parts = ax.violinplot(yh, positions=[1], widths=0.6,
                              showmeans=True, showmedians=True,
                              showextrema=True, points=100)
        # Colorear el cuerpo del violín
        for body in parts["bodies"]:
            body.set_facecolor("#9b59b6")
            body.set_edgecolor("#6c3483")
            body.set_alpha(0.6)
        # Colorear las líneas internas
        for key in ("cmeans", "cmedians", "cmins", "cmaxes", "cbars"):
            if key in parts:
                parts[key].set_color("#2c3e50")
                parts[key].set_linewidth(1.5)
        ax.set_xticks([1])
        ax.set_xticklabels(["datos_y"])
        ax.set_ylabel("Valor")
        ax.set_title("Violín de datos_y")
        ax.grid(True, linestyle="--", alpha=0.5)
        canvas.draw_idle()
        return
 
    if tipo_grafico == "ecdf":
        _, yh = getdata(need_x=False)
        if not yh:
            messagebox.showwarning("Aviso", "Carga datos para el ECDF")
            return
        yh = np.asarray(yh, float)
        # ECDF manual (compatible con cualquier versión de Matplotlib)
        y_sorted = np.sort(yh)
        n = len(y_sorted)
        # Probabilidad acumulada: 1/n, 2/n, ..., 1
        y_cdf = np.arange(1, n + 1) / n
        ax.step(y_sorted, y_cdf, where="post", color="#8e44ad",
                linewidth=2.0, label="ECDF")
        # Línea horizontal en 0.5 (mediana) y vertical en la mediana
        mediana = float(np.median(y_sorted))
        ax.axhline(0.5, color="#7f8c8d", linestyle="--", linewidth=1.0, alpha=0.6)
        ax.axvline(mediana, color="#7f8c8d", linestyle="--", linewidth=1.0, alpha=0.6)
        ax.text(mediana, 0.52, f" mediana = {mediana:.4g}", fontsize=8,
                color="#2c3e50", va="bottom")
        ax.set_xlabel("datos_y")
        ax.set_ylabel("Probabilidad acumulada")
        ax.set_title("ECDF (distribución acumulada empírica)")
        ax.set_ylim(0, 1.05)
        ax.grid(True, linestyle="--", alpha=0.5)
        canvas.draw_idle()
        return
 
    if tipo_grafico == "stem":
        xh, yh = getdata()
        if not xh or not yh:
            return
        xh = np.asarray(xh, float)
        yh = np.asarray(yh, float)
        # Stem con líneas azules, marcadores rojos y línea base tenue
        markerline, stemlines, baseline = ax.stem(
            xh, yh,
            linefmt="-", markerfmt="o", basefmt="-",
            bottom=0.0
        )
        # Colorear las líneas verticales
        stemlines.set_color("#3498db")
        stemlines.set_linewidth(1.2)
        stemlines.set_alpha(0.7)
        # Colorear los marcadores
        markerline.set_color("#e74c3c")
        markerline.set_markerfacecolor("#e74c3c")
        markerline.set_markeredgecolor("#c0392b")
        markerline.set_markersize(5)
        # Línea base tenue
        baseline.set_color("#7f8c8d")
        baseline.set_linewidth(0.8)
        baseline.set_alpha(0.5)
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_title("Stem (señal discreta)")
        ax.grid(True, linestyle="--", alpha=0.5)
        canvas.draw_idle()
        return
 
    if tipo_grafico == "errorbar":
        xh, yh = getdata()
        if not xh or not yh:
            return
        xh = np.asarray(xh, float)
        yh = np.asarray(yh, float)
        # Error: desviación estándar de y (constante para todos los puntos)
        yerr = float(np.std(yh))
        # Errorbar con marcadores rojos, líneas azules y tapas
        ax.errorbar(xh, yh, yerr=yerr, fmt="o",
                    color="#e74c3c", ecolor="#3498db",
                    elinewidth=1.2, capsize=4, capthick=1.2,
                    markersize=5, alpha=0.8)
        # Línea de referencia en la media
        media = float(np.mean(yh))
        ax.axhline(media, color="#7f8c8d", linestyle="--",
                   linewidth=1.0, alpha=0.6, label=f"media = {media:.4g}")
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_title(f"Errorbar (yerr = σ = {yerr:.4g})")
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend(loc="upper left", fontsize=7)
        canvas.draw_idle()
        return

    if tipo_grafico == "eventplot":
        xh, yh = getdata()
        if not xh or not yh:
            return
        xh = np.asarray(xh, float)
        yh = np.asarray(yh, float)
        # Detectar eventos: puntos donde y supera media + σ
        umbral = float(np.mean(yh) + np.std(yh))
        eventos_idx = np.where(yh > umbral)[0]
        if len(eventos_idx) == 0:
            messagebox.showinfo("Aviso", "No se detectaron eventos (y > media + σ)")
            return
        posiciones = xh[eventos_idx]
        # Eventplot horizontal: líneas verticales en cada evento
        ax.eventplot(posiciones, orientation="horizontal",
                     lineoffsets=0.5, linelengths=0.8,
                     colors="#e74c3c", linewidths=1.8, alpha=0.8)
        # Línea de referencia del umbral (informativa)
        ax.axhline(0.5, color="#7f8c8d", linestyle=":", linewidth=1.0, alpha=0.5)
        ax.set_xlabel("X (posición del evento)")
        ax.set_ylabel("")
        ax.set_yticks([])
        ax.set_title(f"Eventplot ({len(eventos_idx)} eventos, y > {umbral:.4g})")
        ax.grid(True, linestyle="--", alpha=0.5, axis="x")
        canvas.draw_idle()
        return

    if tipo_grafico == "colmesh":
        xh, yh = getdata()
        if not xh or not yh:
            return
        xh = np.asarray(xh, float)
        yh = np.asarray(yh, float)
        bins = int(bins_hist_var.get()) if 'bins_hist_var' in globals() else 30
        # Calcular densidad 2D
        H, xedges, yedges = np.histogram2d(xh, yh, bins=bins)
        # Centros de las celdas
        xcentros = 0.5 * (xedges[:-1] + xedges[1:])
        ycentros = 0.5 * (yedges[:-1] + yedges[1:])
        # meshgrid para pcolormesh
        X, Y = np.meshgrid(xcentros, ycentros)
        # pcolormesh: Z debe tener forma (len(y), len(x))
        mesh = ax.pcolormesh(X, Y, H.T, cmap="twilight", shading="auto")
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_title("Pcolormesh (densidad 2D)")
        ax.grid(True, linestyle="--", alpha=0.5)
        _cbar = ax.figure.colorbar(mesh, ax=ax)
        canvas.draw_idle()
        return

    if tipo_grafico == "confusion":
        if not curva_clasificacion:
            messagebox.showwarning("Aviso", "Aplica un clasificador primero")
            return
        y_real = np.asarray(curva_clasificacion.get("y", []))
        y_pred = np.asarray(curva_clasificacion.get("y_pred", []))
        clases = np.asarray(curva_clasificacion.get("clases", []))
        if len(y_real) == 0 or len(y_pred) == 0 or len(clases) == 0:
            messagebox.showwarning("Aviso", "No hay datos de clasificación")
            return

        # Recalcular la matriz de confusión
        from sklearn.metrics import confusion_matrix
        cm = confusion_matrix(y_real, y_pred, labels=clases)

        # Visualizar con imshow
        im = ax.imshow(cm, cmap="Blues", aspect="auto",
                       interpolation="nearest")
        # Anotaciones (conteos en cada celda)
        for i in range(len(clases)):
            for j in range(len(clases)):
                ax.text(j, i, f"{cm[i, j]}",
                        ha="center", va="center",
                        color="white" if cm[i, j] > cm.max() / 2 else "black",
                        fontsize=10, fontweight="bold")
        ax.set_xticks(range(len(clases)))
        ax.set_yticks(range(len(clases)))
        ax.set_xticklabels([str(c) for c in clases], fontsize=9)
        ax.set_yticklabels([str(c) for c in clases], fontsize=9)
        ax.set_xlabel("Predicho")
        ax.set_ylabel("Real")
        ax.set_title(f"Matriz de confusión · {curva_clasificacion.get('tipo', '')}")
        ax.grid(False)  # sin rejilla (la matriz ya tiene celdas)

        # Reporte en casilla_comnt
        lineas = ["# Matriz de confusión:"]
        lineas.append("# " + " " * 10 + "  ".join(f"{str(c):>6}" for c in clases))
        for i, c in enumerate(clases):
            fila = " ".join(f"{cm[i, j]:>6d}" for j in range(len(clases)))
            lineas.append(f"# Real {str(c):<4} {fila}")
        rep = "\n".join(lineas) + "\n"
        casilla_comnt.insert(tk.END, rep)
        casilla_comnt.see(tk.END)
        canvas.draw_idle()
        return

    if tipo_grafico == "gps_route":
        xh = datos_x if datos_x else (datos_x_orig if 'datos_x_orig' in globals() else [])
        yh = datos_y if datos_y else (datos_y_orig if 'datos_y_orig' in globals() else [])
        if not xh or not yh:
            messagebox.showwarning("Aviso", "Carga datos GPS (longitud, latitud)")
            return
        xh = np.asarray(xh, float)
        yh = np.asarray(yh, float)
        if len(xh) < 2:
            messagebox.showwarning("Aviso", "Se necesitan al menos 2 puntos para la ruta")
            return

        es_grados = _es_grados(xh, yh)
        mapa_cargado = False

        try:
            import geopandas as gpd
            import contextily as cx
            from shapely.geometry import LineString

            if es_grados:
                crs_datos = "EPSG:4326"
                crs_mapa = "EPSG:4326"
                unidad_txt = "grados (WGS84, ejes en lon/lat)"
            else:
                crs_datos = "EPSG:3857"
                crs_mapa = "EPSG:3857"
                unidad_txt = "metros (Web Mercator)"

            # 1. GeoDataFrame de puntos (para CRS y marcadores)
            gdf_pts = gpd.GeoDataFrame(
                geometry=gpd.points_from_xy(xh, yh),
                crs=crs_datos
            )

            # 2. GeoDataFrame de línea (la ruta)
            gdf_line = gpd.GeoDataFrame(
                geometry=[LineString(list(zip(xh, yh)))],
                crs=crs_datos
            )

            # 3. Dibujar la LÍNEA de la ruta (con ax=ax, sin ventana extra)
            gdf_line.plot(ax=ax, color="#3498db", linewidth=2.5,
                          zorder=5, label="Ruta")

            # 4. Dibujar los marcadores de inicio/fin
            coords = gdf_pts.geometry.iloc[0].coords[0]
            ax.scatter([coords[0]], [coords[1]], color="#2ecc71", s=80,
                       edgecolors="white", linewidths=1.5, zorder=10, label="Inicio")
            coords = gdf_pts.geometry.iloc[-1].coords[0]
            ax.scatter([coords[0]], [coords[1]], color="#e74c3c", s=80,
                       edgecolors="white", linewidths=1.5, zorder=10, label="Fin")

            # 5. Mapa base
            cx.add_basemap(
                ax,
                crs=crs_mapa,
                source=cx.providers.OpenStreetMap.Mapnik,
                zoom=16,
                headers={"User-Agent": "OPNSpec/1.0 (proyecto personal)"}
            )
            mapa_cargado = True

        except ImportError:
            unidad_txt = "sin geopandas/contextily → fondo neutro"
        except Exception as e:
            print(f"Mapa no disponible: {e}")
            unidad_txt = f"error al cargar mapa ({e}) → fondo neutro"

        if not mapa_cargado:
            # Fallback: ruta sobre fondo neutro
            ax.plot(xh, yh, color="#3498db", linewidth=2.0, label="Ruta", zorder=5)
            ax.scatter([xh[0]], [yh[0]], color="#2ecc71", s=80,
                       edgecolors="white", linewidths=1.5, zorder=10, label="Inicio")
            ax.scatter([xh[-1]], [yh[-1]], color="#e74c3c", s=80,
                       edgecolors="white", linewidths=1.5, zorder=10, label="Fin")
            ax.set_xlabel("Longitud")
            ax.set_ylabel("Latitud")
            ax.grid(True, linestyle="--", alpha=0.5)
            ax.legend(loc="upper left", fontsize=7)

        # Reporte
        rep = f"""
# ═══════════════════════════════════════════
# 🗺️ RUTA GPS
# ═══════════════════════════════════════════
# Puntos       : {len(xh)}
# Unidades     : {unidad_txt}
# Mapa cargado : {'sí' if mapa_cargado else 'no (fondo neutro)'}
# ═══════════════════════════════════════════
"""
        casilla_comnt.insert(tk.END, rep)
        casilla_comnt.see(tk.END)
        canvas.draw_idle()
        return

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
            binss = int(bins_hist_var.get())
            ax.hist(y, bins=binss, color=color, alpha=alpha, edgecolor='gray', linewidth=0.5, label=label)

    if datos_x and datos_y:
        plot_data(datos_x, datos_y, "gray", "raw", linewidth=1.5, alpha=0.75)

    for c in curvas_cargadas:
        plot_data(c["x"], c["y"], c["color"], c["nombre"], linewidth=2, alpha=0.75)

    for c in curvas_editadas:
        plot_data(c["x"], c["y"], c["color"], c["nombre"], linewidth=2, alpha=0.75)

    for c in curvas_suavizadas:
        plot_data(c["x"], c["y"], c["color"], c["nombre"], linewidth=1.0, linestyle="--", alpha=0.5)

    if curva_ajuste:
        ax.plot(curva_ajuste["x"], curva_ajuste["y"], color="#e74c3c", linewidth=0.75, linestyle="-", alpha=0.75,
                label=f"Ajuste: {curva_ajuste['tipo']} (R²={curva_ajuste['r_squared']:.3f})")

    if curva_calculo:
        ax.plot(curva_calculo["x"], curva_calculo["y"],
                color=curva_calculo["color"], linewidth=2.2,
                linestyle="-",
                label=curva_calculo["tipo"], zorder=6)

    if (curva_regresion
            and not curva_regresion.get("es_logistica")
            and not curva_regresion.get("es_multiple")
            and not curva_regresion.get("es_bayesiana")
            and not curva_regresion.get("es_theilsen")
            and not curva_regresion.get("es_cuantiles")
            and not curva_regresion.get("es_splines")
            and not curva_regresion.get("es_svr")
            and not curva_regresion.get("es_knn")
            and not curva_regresion.get("es_poisson")
            and not curva_regresion.get("es_gam") 
            and not curva_regresion.get("es_pls")
            and not curva_regresion.get("es_kr")
            and not curva_regresion.get("es_gpr")
            and not curva_regresion.get("es_mlp_reg")
            and not curva_regresion.get("es_xgb")
       ):
       ax.plot(curva_regresion["x"], curva_regresion["y"],
                color="#e67e22", linewidth=2.0, linestyle="--",
                label=f"{curva_regresion['tipo']} (R²={curva_regresion['r_squared']:.3f})")

       # Outliers de RANSAC (resaltado)
       outs = curva_regresion.get("outliers_xy", [])
       if outs:
           ox = [p[0] for p in outs]
           oy = [p[1] for p in outs]
           ax.scatter(ox, oy,
                       s=70, facecolors="none", edgecolors="#e74c3c",
                       linewidths=2.0, zorder=10,
                       label=f"Outliers ({len(outs)})")
 
       # ── Cuantiles: línea magenta ──
    if curva_regresion and curva_regresion.get("es_cuantiles"):
        tau = curva_regresion.get("tau", 0.5)
        ax.plot(curva_regresion["x"], curva_regresion["y"], color="#c0392b", linewidth=2.2, linestyle="-.", label=f"Cuantiles τ={tau:g} (R²={curva_regresion['r_squared']:.3f})", zorder=5)

     # ── SVR: línea púrpura ──
    if curva_regresion and curva_regresion.get("es_svr"):
        ax.plot(curva_regresion["x"], curva_regresion["y"],
                color="#8e44ad", linewidth=2.2, linestyle="-",
                label=f"SVR (R²={curva_regresion['r_squared']:.3f})",
                zorder=5)

    # ── KNN: línea verde oliva ──
    if curva_regresion and curva_regresion.get("es_knn"):
        ax.plot(curva_regresion["x"], curva_regresion["y"],
                color="#27ae60", linewidth=2.2, linestyle="-",
                label=f"KNN (R²={curva_regresion['r_squared']:.3f})",
                zorder=5)

    # ── Poisson: línea naranja quemado ──
    if curva_regresion and curva_regresion.get("es_poisson"):
        ax.plot(curva_regresion["x"], curva_regresion["y"],
                color="#d35400", linewidth=2.2, linestyle="-",
                label=f"Poisson (pseudo-R²={curva_regresion['r_squared']:.3f})",
                zorder=5)
    
    if curva_regresion and curva_regresion.get("es_theilsen"):
        ax.plot(curva_regresion["x"], curva_regresion["y"],
                color="#16a085", linewidth=2.2, linestyle="-",
                label=f"Theil-Sen (R²={curva_regresion['r_squared']:.3f})",
                zorder=5)

    # ── Splines: línea azul claro ──
    if curva_regresion and curva_regresion.get("es_splines"):
        ax.plot(curva_regresion["x"], curva_regresion["y"],
                color="#2980b9", linewidth=2.2, linestyle="-",
                label=f"Splines (R²={curva_regresion['r_squared']:.3f})",
                zorder=5)
    
    # ── Bayesiana: banda de incertidumbre + línea central ──
    if curva_regresion and curva_regresion.get("es_bayesiana"):
        ax.fill_between(curva_regresion["x"],
                        curva_regresion["y_lo"],
                        curva_regresion["y_hi"],
                        color="#3498db", alpha=0.20,
                        label="IC 95% bayesiano", zorder=3)
        ax.plot(curva_regresion["x"], curva_regresion["y"],
                color="#2980b9", linewidth=2.2,
                label="Bayesiana (media)", zorder=5)
    
    # ── Regresión Logística: sigmoide + puntos binarios + umbral ──
    if curva_regresion and curva_regresion.get("es_logistica"):
        # Sigmoide
        ax.plot(curva_regresion["x"], curva_regresion["y"],
                color="#9b59b6", linewidth=2.2, label="Sigmoide", zorder=5)
        
        # Puntos binarios
        pts = curva_regresion.get("puntos_binarios", [])
        if pts:
            px0 = [p[0] for p in pts if p[1] == 0]
            py0 = [p[1] for p in pts if p[1] == 0]
            px1 = [p[0] for p in pts if p[1] == 1]
            py1 = [p[1] for p in pts if p[1] == 1]
            ax.scatter(px0, py0, s=45, color="#3498db",
                       edgecolors="white", linewidths=0.8,
                       label="y=0", zorder=8)
            ax.scatter(px1, py1, s=45, color="#2ecc71",
                       edgecolors="white", linewidths=0.8,
                       label="y=1", zorder=8)

        # Línea de decisión y = 0.5
        ax.axhline(0.5, color="#7f8c8d", linestyle=":",
                   linewidth=1.2, label="umbral 0.5", zorder=3)

    # ── GAM: línea azul verdoso ──
    if curva_regresion and curva_regresion.get("es_gam"):
        ax.plot(curva_regresion["x"], curva_regresion["y"],
                color="#16a085", linewidth=2.2, linestyle="-",
                label=f"GAM (R²={curva_regresion['r_squared']:.3f})",
                zorder=5)

    # ── PLS: línea verde oscuro ──
    if curva_regresion and curva_regresion.get("es_pls"):
        ax.plot(curva_regresion["x"], curva_regresion["y"],
                color="#1e8449", linewidth=2.2, linestyle="-",
                label=f"PLS (R²={curva_regresion['r_squared']:.3f})",
                zorder=5)

    # ── Kernel Ridge: línea azul índigo ──
    if curva_regresion and curva_regresion.get("es_kr"):
        ax.plot(curva_regresion["x"], curva_regresion["y"],
                color="#4a69bd", linewidth=2.2, linestyle="-",
                label=f"Kernel Ridge (R²={curva_regresion['r_squared']:.3f})",
                zorder=5)

    # ── GPR: banda de incertidumbre + línea central ──
    if curva_regresion and curva_regresion.get("es_gpr"):
        ax.fill_between(curva_regresion["x"],
                        curva_regresion["y_lo"],
                        curva_regresion["y_hi"],
                        color="#3498db", alpha=0.20,
                        label="IC 95% GPR", zorder=3)
        ax.plot(curva_regresion["x"], curva_regresion["y"],
                color="#2980b9", linewidth=2.2,
                label=f"GPR (R²={curva_regresion['r_squared']:.3f})",
                zorder=5)

    # ── MLP: línea púrpura oscuro ──
    if curva_regresion and curva_regresion.get("es_mlp_reg"):
        ax.plot(curva_regresion["x"], curva_regresion["y"],
                color="#6c3483", linewidth=2.2, linestyle="-",
                label=f"MLP (R²={curva_regresion['r_squared']:.3f})",
                zorder=5)
    
    if curva_clasificacion:
        xv = curva_clasificacion["x"]
        yv = curva_clasificacion["y"]
        yp = curva_clasificacion["y_pred"]
        clases = curva_clasificacion["clases"]
        colores = ["#3498db", "#2ecc71", "#e74c3c", "#f39c12",
                   "#9b59b6", "#1abc9c", "#e67e22", "#34495e"]
        
        for i, c in enumerate(clases):
            idx = [j for j, yj in enumerate(yv) if yj == c]
            xs_c = [xv[j] for j in idx]
            ys_c = [yv[j] for j in idx]
            ax.scatter(xs_c, ys_c, s=45,
                       color=colores[i % len(colores)],
                       edgecolors="white", linewidths=0.8,
                       label=f"Clase {c}", zorder=8)

    # ── XGBoost: línea naranja intenso ──
    if curva_regresion and curva_regresion.get("es_xgb"):
        ax.plot(curva_regresion["x"], curva_regresion["y"],
                color="#e67e22", linewidth=2.2, linestyle="-",
                label=f"XGBoost (R²={curva_regresion['r_squared']:.3f})",
                zorder=5)
    
    # ── Naive Bayes: gaussianas por clase (opcional) ──
    if curva_clasificacion and curva_clasificacion.get("es_nb_clf"):
        mus = curva_clasificacion.get("mu_por_clase", [])
        sigs = curva_clasificacion.get("sigma_por_clase", [])
        clases = curva_clasificacion.get("clases", [])
        colores = ["#3498db", "#2ecc71", "#e74c3c", "#f39c12",
                   "#9b59b6", "#1abc9c", "#e67e22", "#34495e"]
        xv = np.asarray(curva_clasificacion["x"], float)
        xs_g = np.linspace(xv.min(), xv.max(), 300)
        for i, c in enumerate(clases):
            mu = mus[i]; sig = sigs[i]
            if sig > 0:
                pdf = (1.0 / (sig * np.sqrt(2 * np.pi))) * \
                      np.exp(-0.5 * ((xs_g - mu) / sig) ** 2)
                # Escalar para que se vea en el plot (no es densidad real en y)
                pdf_scaled = pdf * 0.5  # ajusta según tu escala
                ax.plot(xs_g, pdf_scaled,
                        color=colores[i % len(colores)],
                        linewidth=1.5, linestyle=":",
                        alpha=0.7,
                        label=f"Gauss {c}", zorder=4)

     # ── Decision Tree: líneas verticales en umbrales ──
    if curva_clasificacion and curva_clasificacion.get("es_tree_clf"):
        for u in curva_clasificacion.get("umbrales", []):
            ax.axvline(u, color="#7f8c8d", linestyle="--",
                       linewidth=1.0, alpha=0.6, zorder=3)   

    # ── Fronteras de decisión (todos los clasificadores) ──
    if curva_clasificacion and curva_clasificacion.get("fronteras"):
        for f in curva_clasificacion["fronteras"]:
            ax.axvline(f, color="#7f8c8d", linestyle="--",
                       linewidth=1.2, alpha=0.7, zorder=3)
    
    if tipo_grafico == "hist": 
        ax.set_xlabel("Voltaje (V)")
        ax.set_ylabel("Frecuencia")
        ax.set_title("Distribución")
    else:
        ax.set_xlabel("Tiempo (s)")
        ax.set_ylabel("f (t)")
        ax.set_title("Observaciones")

    #titulo = titulo_grafico_var.get().strip()
    #if titulo:
        #ax.set_title(titulo)
    if tipo_grafico == "hist":
        ax.set_title("Distribución")
    else:
        ax.set_title("Observaciones")

    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(loc="upper left", fontsize=7)

    canvas.draw_idle()

# ================================================================================================================== limpiar

def cmd_limpiar_todo():
    global datos_x, datos_y, datos_x_orig, datos_y_orig, archivo_actual, curvas_cargadas, curvas_suavizadas, curva_ajuste, curvas_testeadas, curvas_editadas, curva_regresion, curva_calculo, outliers_detectados
    hay_datos = (datos_x or datos_y or curvas_cargadas or curvas_suavizadas or archivo_actual or curva_ajuste or curvas_testeadas or curvas_editadas or curva_regresion or curva_calculo)
    if hay_datos:
        confirmar = messagebox.askyesno("Limpiar", "¿ Limpiar todo ?\n\n", icon=messagebox.WARNING, default=messagebox.NO)
        if not confirmar:
            return
    tipo_grafico = " Línea"
    archivo_actual = None
    lbl_archivo_actual.config(text=" 📂 ", font=("Arial", 10, "bold"))
    cmb_ajuste.set(" Ajuste")
    cmb_filtros.set = (" Filtro")
    cmb_tiplot.set(" Línea") 
    curva_ajuste = None 
    curvas_cargadas = []
    curva_calculo=[]
    curvas_suavizadas = []
    curvas_testeadas = []
    curvas_editadas = []
    curva_regresion = None
    datos_x_orig, datos_y_orig = [], []
    datos_x, datos_y = [], []
    outliers_detectados = None
    casilla_comnt.delete("1.0", tk.END)
    casilla_datos.delete("1.0", tk.END)
    _marcar_guardado()
    replot()

def cmd_limpiar_plot():
    ax.clear()
    global datos_x, datos_y, datos_x_orig, datos_y_orig, archivo_actual, curvas_cargadas, curvas_suavizadas, curva_ajuste, curvas_testeadas, curvas_editadas, curva_calculo, outliers_detectados
    hay_datos = (datos_x or datos_y or curvas_cargadas or curvas_suavizadas or archivo_actual or curva_ajuste or curvas_testeadas or curvas_editadas or curva_calculo)
    curva_ajuste = None 
    curvas_cargadas = []
    curvas_suavizadas = []
    curvas_testeadas = []
    curvas_editadas = []
    curva_calculo = []
    ax.grid(True, linestyle="--", alpha=0.5)
    canvas.draw_idle()
    return

def cmd_quitar_datos():
    hay_datos = (datos_x or datos_y or curvas_cargadas or curvas_suavizadas or archivo_actual or curva_ajuste or curvas_testeadas or curvas_editadas)
    if hay_datos:
        confirmar = messagebox.askyesno("Limpiar", "¿ Limpiar datos ?\n\n",
            icon=messagebox.WARNING, default=messagebox.NO)
        if not confirmar:
            return
        casilla_datos.delete("1.0", tk.END)

def cmd_quitar_ultimo_suavizado():
    eliminada = curvas_suavizadas.pop()
    replot()
    messagebox.showinfo("Listo", f"Se quitó: {eliminada['nombre']}")

def cmd_quitar_editado():
    if not curvas_editadas:
        return
    eliminada = curvas_editadas.pop()
    replot()

def cmd_quitar_calculo():
    global curva_calculo
    if curva_calculo is None:
        messagebox.showinfo("Aviso", "No hay cálculo que borrar")
        return
    curva_calculo = None
    replot()

def cmd_quitar_test():
    global curvas_testeadas
    if not curvas_testeadas:
        return
    eliminada = curvas_testeadas.pop()
    replot()
    messagebox.showinfo("Listo", f"Se quitó la curva testeada: {eliminada['nombre']}")

def cmd_quitar_coment():
    casilla_comnt.delete("1.0", tk.END)

def cmd_quitar_ajuste():
    global curva_ajuste
    if curva_ajuste is None:
        return
    tipo_eliminado = curva_ajuste["tipo"]
    curva_ajuste = None
    cmb_ajuste.set("Ninguno")
    replot()
    messagebox.showinfo("Listo", f"Se quitó el ajuste: {tipo_eliminado}")

def cmd_quitar_regresion():
    """Borra la última curva de regresión del plot."""
    global curva_regresion
    if curva_regresion is None:
        messagebox.showinfo("Aviso", "No hay regresión que borrar")
        return
    curva_regresion = None
    replot()

def cmd_quitar_clasificacion():
    global curva_clasificacion
    if curva_clasificacion is None:
        messagebox.showinfo("Aviso", "No hay clasificación que borrar")
        return
    curva_clasificacion = None
    replot()

# ======================================================================================== funciones filtros

def aplicarplot():
    nombre = cmb_tiplot.get()
    mapa = dict(tipos_grafico)
    tipo = mapa.get(nombre)
    if tipo is None:
        messagebox.showinfo("Aviso", "Selecciona un tipo de gráfico.")
        return
    global tipo_grafico
    tipo_grafico = tipo
    # Sincroniza el combobox con el nombre legible
    for nombre, clave in tipos_grafico:
        if clave == tipo:
            cmb_tiplot.set(nombre)
            break
    replot()

def rolling(datos, w, funcs):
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
    filtro = cmb_filtros.get()
    if filtro == " Filtro":
        messagebox.showinfo("Aviso", "Selecciona un filtro.")
        return
    if not datos_x_orig or not datos_y_orig:
        messagebox.showwarning("Aviso", "Para filtrar, guarda tus datos. Después abre el archivo.")
        return
    y_array = np.array(datos_y_orig, dtype=float)
    if len(y_array) < 10:
        messagebox.showwarning("Aviso", "Se necesitan al menos 10 puntos de datos.")
        return
    w = ventana_var.get()
    o = orden_var.get()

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

    elif filtro == "Convolución":
        kernel, modo = _leer_kernel_de_entry()
        if kernel is None:
            return

        y_arr = np.asarray(datos_y_orig, dtype=float)
        x_arr = np.asarray(datos_x_orig, dtype=float)

        try:
            y_conv = np.convolve(y_arr, kernel, mode=modo)

            if modo == "same":
                x_out = x_arr
                y_out = y_conv
            elif modo == "valid":
                x_out = x_arr[:len(y_conv)]
                y_out = y_conv
            else:  # full
                dx = (x_arr[-1] - x_arr[0]) / max(len(x_arr) - 1, 1)
                x_out = np.linspace(x_arr[0],
                                    x_arr[-1] + dx * (len(kernel) - 1),
                                    len(y_conv))
                y_out = y_conv
        except Exception as e:
            messagebox.showerror("Error", f"Convolución falló:\n{e}")
            return

        params = {
            "kernel": np.array2string(kernel, precision=4, separator=", "),
            "mode": modo,
        }
        nombre = f"Convolución (k={len(kernel)}, {modo})"
        color = PALETA[len(curvas_suavizadas) % len(PALETA)]

        curvas_suavizadas.append({
            "nombre": nombre,
            "x": x_out.tolist(),
            "y": y_out.tolist(),
            "color": color,
            "params": params,
            "metodo": "convolución",
        })

        _insertar_comentario(
            f"\n# 🌊 Convolución\n"
            f"#   kernel = {np.array2string(kernel, precision=4)}\n"
            f"#   modo   = {modo}\n"
            f"#   N_out  = {len(y_out)}\n"
        )
        replot()
        _marcar_cambio()
        return

    elif filtro == "Deconvolución Gaussiana":
        n_comp, semillas = _leer_gaussianas_de_filas()
        if semillas is None:
            return
        x_arr = np.asarray(datos_x_orig, dtype=float)
        y_arr = np.asarray(datos_y_orig, dtype=float)
        componentes, y_total, info = _ajustar_gaussianas(x_arr, y_arr, semillas)
        if componentes is None:
            messagebox.showerror("Error", f"Deconvolución falló:\n{info}")
            return
        color = PALETA[len(curvas_suavizadas) % len(PALETA)]
        curvas_suavizadas.append({
            "nombre": f"Deconv. total (N={n_comp}, R²={info['r2']:.4f})",
            "x": x_arr.tolist(),
            "y": y_total.tolist(),
            "color": color,
            "params": {
                "N": n_comp,
                "R2": info["r2"],
                "RMSE": info["rmse"],
                "componentes": componentes,
            },
            "metodo": "deconvolución",
        })
        for i, c in enumerate(componentes):
            y_i = c["A"] * np.exp(-((x_arr - c["mu"]) ** 2) /
                                  (2.0 * c["sigma"] ** 2))
            color_i = PALETA[len(curvas_suavizadas) % len(PALETA)]
            curvas_suavizadas.append({
                "nombre": f"  G{i+1} (μ={c['mu']:.4g}, σ={c['sigma']:.4g})",
                "x": x_arr.tolist(),
                "y": y_i.tolist(),
                "color": color_i,
                "params": {"A": c["A"], "mu": c["mu"], "sigma": c["sigma"]},
                "metodo": "deconvolución-componente",
            })
        lineas = [f"\n# 🔬 Deconvolución Gaussiana (N={n_comp})",
                  f"#   R² = {info['r2']:.6f}   RMSE = {info['rmse']:.6g}"]
        for i, c in enumerate(componentes):
            lineas.append(
                f"#   G{i+1}: A = {c['A']:.6g} ± {c['A_err']:.3g}, "
                f"μ = {c['mu']:.6g} ± {c['mu_err']:.3g}, "
                f"σ = {c['sigma']:.6g} ± {c['sigma_err']:.3g}"
            )
        _insertar_comentario("\n".join(lineas) + "\n")
        replot()
        _marcar_cambio()
        return    
    else:
        messagebox.showinfo("Aviso", "Selecciona un filtro válido.")
        return
    color = PALETA[len(curvas_suavizadas) % len(PALETA)]
    curvas_suavizadas.append({"nombre": nombre, "x": list(datos_x_orig), "y": list(y_suavizado), "color": color, "params": params})
    replot()

def _leer_kernel_de_entry():
    texto = kernel_conv_var.get().strip()
    if not texto:
        messagebox.showwarning("Aviso", "Escribe el kernel, p. ej.: 1, 2, 3, 2, 1")
        return None, None
    try:
        partes = texto.replace(";", ",").replace(" ", ",").split(",")
        kernel = np.array([float(p) for p in partes if p.strip() != ""], dtype=float)
        if kernel.size == 0:
            raise ValueError("kernel vacío")
    except Exception as e:
        messagebox.showerror("Error", f"Kernel inválido:\n{e}")
        return None, None
    suma = float(np.sum(kernel))
    if abs(suma) < 1e-12:
        messagebox.showerror(
            "Error",
            "La suma de los coeficientes del kernel es 0.\n"
            "No se puede normalizar (el resultado sería todo ceros)."
        )
        return None, None
    kernel = kernel / suma
    modo = "same"
    return kernel, modo

def _pedir_kernel_convolucion():
    dlg = tk.Toplevel(root)
    dlg.title("Convolución — kernel")
    dlg.transient(root)
    dlg.grab_set()
    dlg.resizable(False, False)

    tk.Label(dlg, text="Kernel (lista de números):",
             font=fnt).pack(padx=12, pady=(12, 2))
    var = tk.StringVar(value="[1, 2, 3, 2, 1]")
    entry = tk.Entry(dlg, textvariable=var, font=("Courier", 11),
                     width=32, justify="center")
    entry.pack(padx=12, pady=4)
    entry.focus_set()
    entry.select_range(0, tk.END)

    tk.Label(dlg, text="Modo:", font=fnt).pack(padx=12, pady=(8, 2))
    cmb_modo = ttk.Combobox(dlg, values=["same", "full", "valid"],
                            state="readonly", width=10)
    cmb_modo.set("same")
    cmb_modo.pack(padx=12, pady=4)

    normalizar_var = tk.BooleanVar(value=True)
    tk.Checkbutton(dlg, text="Normalizar kernel (suma = 1)",
                   variable=normalizar_var, font=("Arial", 9)
                   ).pack(padx=12, pady=(4, 0))

    tk.Label(dlg,
             text="same  → igual longitud que los datos\n"
                  "full  → N + K - 1 puntos\n"
                  "valid → N - K + 1 puntos",
             font=("Arial", 8), justify="left", fg="#666"
             ).pack(padx=12, pady=(0, 8))

    resultado = {"kernel": None, "modo": "same"}

    def _ok(event=None):
        k = _parsear_kernel(var.get())
        if k is None or len(k) == 0:
            return
        if normalizar_var.get():
            s = k.sum()
            if s != 0:
                k = k / s
        resultado["kernel"] = k
        resultado["modo"] = cmb_modo.get()   # ← se lee ANTES de destruir
        dlg.destroy()

    def _cancel():
        dlg.destroy()

    fr = tk.Frame(dlg)
    fr.pack(padx=12, pady=(0, 12))
    tk.Button(fr, text="Aceptar",  width=10, command=_ok).pack(side="left", padx=4)
    tk.Button(fr, text="Cancelar", width=10, command=_cancel).pack(side="left", padx=4)

    dlg.bind("<Return>", _ok)
    dlg.bind("<Escape>", lambda e: _cancel())
    root.wait_window(dlg)
    return resultado["kernel"], resultado["modo"]

    
def _parsear_kernel(texto):
    texto = texto.strip()
    if not texto:
        return None
    if texto.startswith("[") and texto.endswith("]"):
        texto = texto[1:-1]
    partes = re.split(r"[,\s;]+", texto.strip())
    vals = []
    for p in partes:
        p = p.strip()
        if not p:
            continue
        ns = {"pi": np.pi, "e": np.e, "sqrt": np.sqrt,
              "exp": np.exp, "abs": abs}
        try:
            vals.append(float(eval(p, {"__builtins__": {}}, ns)))
        except Exception:
            messagebox.showerror(
                "Kernel inválido",
                f"No pude interpretar el valor: '{p}'\n"
                "Usa números separados por comas, por ejemplo: [1, 2, 3, 2, 1]"
            )
            return None
    if not vals:
        return None
    return np.asarray(vals, dtype=float)

# =================================================================================================== Guardar

def guardar_suavizado():
    if not curvas_suavizadas:
        messagebox.showwarning("Aviso", "No hay curvas suavizadas.\nAplica un suavizado primero.")
        return
    if len(curvas_suavizadas) == 1:
        curva = curvas_suavizadas[0]
    else:
        curva = elegir_curva_suavizada()
        if curva is None:
            return
    ruta = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Archivo de texto", "*.txt"), ("Todos", "*.*")], initialfile=f"{curva['nombre']}_{datetime.now().strftime('%Y_%m_%d-%H_%M_%S')}.txt")
    if not ruta:
        return
    try:
        with open(ruta, "w", encoding="utf-8") as f:
            f.write("# ===== OPN Spec - Datos suavizados =====\n")
            f.write(f"# Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"# Método: {curva['metodo']}\n")
            for k, v in curva['params'].items():
                f.write(f"#   {k}: {v}\n")
            f.write(f"# Puntos: {len(curva['x'])}\n")
            f.write("# -------------------------------------------\n")
            
            # Comentarios del usuario (si los hay)
            comentarios = casilla_comnt.get("1.0", tk.END).strip()
            if comentarios:
                for linea in comentarios.splitlines():
                    f.write(f"# {linea}\n")
            f.write("# -------------------------------------------\n")
            f.write("# Tiempo(s)    Voltaje(V)_suavizado\n")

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
    guardar_todas = messagebox.askyesno("Guardar suavizados", f"Hay {len(curvas_suavizadas)} curva(s) suavizada(s).\n\n"
                                        "¿Guardar TODAS en un solo archivo?\n" "(Sí = un archivo | No = un archivo por curva)")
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

            f.write("# Tiempo(s)")
            for c in curvas_suavizadas:
                f.write(f"\t{c['nombre']}")
            f.write("\n")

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

# =================================================================================================== Funciones 

def aumentar_fuente():
    global tamano_fuente_comnt
    tamano_fuente_comnt = min(13, tamano_fuente_comnt + 1)
    casilla_comnt.config(font=("Arial", tamano_fuente_comnt))
    casilla_datos.config(font=("Arial", tamano_fuente_comnt))

def disminuir_fuente():
    global tamano_fuente_comnt
    tamano_fuente_comnt = max(6, tamano_fuente_comnt - 1)
    casilla_comnt.config(font=("Arial", tamano_fuente_comnt))
    casilla_datos.config(font=("Arial", tamano_fuente_comnt))

def cmd_estadisticos():
    if not datos_y_orig:
        messagebox.showwarning("Aviso", "No hay datos para analizar.\nPrimero mide o carga un archivo.")
        return

    y = np.asarray(datos_y_orig, float)
    x = np.asarray(datos_x_orig, float)
    n = len(y)

    # ── Tendencia central ──
    media = float(np.mean(y))
    mediana = float(np.median(y))

    # Moda: solo si hay valores repetidos
    from collections import Counter
    counts = Counter(y)
    max_count = max(counts.values()) if counts else 0
    if max_count > 1:
        modas = [v for v, c in counts.items() if c == max_count]
        moda = modas[0] if len(modas) == 1 else f"{modas} (multimodal)"
    else:
        moda = "N/A (sin repeticiones)"

    # ── Variabilidad ──
    desv_std = float(np.std(y, ddof=1)) if n > 1 else 0.0
    varianza = float(np.var(y, ddof=1)) if n > 1 else 0.0
    if abs(media) < 1e-10:
        coef_var_txt = "N/A (media ≈ 0)"
    else:
        coef_var = desv_std / abs(media) * 100
        coef_var_txt = f"{coef_var:.2f}%"
    sem = desv_std / (n ** 0.5) if n > 0 else 0.0

    # ── Rango y distribución ──
    minimo = float(np.min(y))
    maximo = float(np.max(y))
    rango = maximo - minimo
    p25 = float(np.percentile(y, 25))
    p50 = float(np.percentile(y, 50))
    p75 = float(np.percentile(y, 75))
    iqr = p75 - p25

    # ── Tiempo ──
    duracion = float(np.max(x) - np.min(x)) if len(x) > 1 else 0.0

    nombre_archivo = archivo_actual["nombre"] if archivo_actual else "Medición en vivo"

    reporte = f"""
# ════════════
# ESTADÍSTICOS
# ════════════
# Archivo: {nombre_archivo}
# Fecha:   {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
# Puntos:  {n}
# ════════════

#   TENDENCIA CENTRAL
#   Media:           {media:.6f}
#   Mediana:         {mediana:.6f}
#   Moda:            {moda}

#   VARIABILIDAD
#   Desv. Estándar:  {desv_std:.6f}
#   Varianza:        {varianza:.6f} ²
#   Coef. Var.:      {coef_var_txt}
#   E. Estándar:     {sem:.6f}   (de la media)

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
    casilla_comnt.insert(tk.END, reporte)
    casilla_comnt.see(tk.END)
    messagebox.showinfo("Análisis completo",
        f"Estadísticos calculados para {n} puntos.\n"
        f"Revisa la casilla de comentarios.")

# ======================================================================================== ajuste

def ajustar_curva():
    global curva_ajuste
    if not datos_x_orig or not datos_y_orig:
        messagebox.showwarning("Aviso", "Carga un archivo")
        return
    tipo = cmb_ajuste.get()
    if tipo == " Ajuste":
        return
    if tipo == "Aditivo":
            cmd_ajuste_aditivo()
            return
    x = np.array(datos_x_orig)
    y = np.array(datos_y_orig)
    try:
        if tipo == "Regresión":
            # y = mx + b
            coef = np.polyfit(x, y, 1)
            m, b = coef
            y_ajustado = m * x + b
            params = f"y = {m:.6f}x + {b:.6f}"            
        elif tipo == "Exponencial":
            # y = a * e^(bx)
            # Linealizar: ln(y) = ln(a) + bx
            if np.any(y <= 0):
                messagebox.showerror("Error", "El ajuste exponencial requiere valores positivos.")
                return
            coef = np.polyfit(x, np.log(y), 1)
            b, ln_a = coef
            a = np.exp(ln_a)
            y_ajustado = a * np.exp(b * x)
            params = f"y = {a:.6f} · e^({b:.6f}x)"
            
        elif tipo == "Logarítmico":
            # y = a * ln(x) + b
            if np.any(x <= 0):
                messagebox.showerror("Error", "El ajuste logarítmico requiere x > 0.")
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
        ss_res = np.sum((y - y_ajustado)**2)
        ss_tot = np.sum((y - np.mean(y))**2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0

        curva_ajuste = {"x": x, "y": y_ajustado, "tipo": tipo, "params": params, "r_squared": float(r_squared)}
        nombre_archivo = archivo_actual["nombre"] if archivo_actual else "Medición en vivo"
        #titulo = titulo_grafico_var.get().strip() or "(sin título)"
        reporte = f"""
# ═══════════════════
# 📈 AJUSTE DE CURVA
# ═══════════════════
# Archivo: {titulo}
# Tipo: {tipo}
# Ecuación: {params}
# R²: {r_squared:.6f}
# ═══════════════════
"""
        if "Polinomial" in tipo:
            grado = 4 if "grado 4" in tipo else 5
            coef = np.polyfit(x, y, grado)
            reporte += "# Coeficientes:\n"
            for i, c in enumerate(coef[::-1]):
                reporte += f"#   a{i} = {c:.6f}\n"
            reporte += "# ══════════════════════════\n"

        casilla_comnt.insert(tk.END, reporte)
        casilla_comnt.see(tk.END)
        replot()

    except Exception as e:
        messagebox.showerror("Error", f"No se pudo ajustar la curva:\n{e}")

def aplicar_regresion():
    metodo = cmb_reg.get().strip()
    if metodo in ("", "Método"):
        return
    if not datos_x_orig or not datos_y_orig:
        messagebox.showwarning("Aviso", "Carga datos primero")
        return
    x = np.asarray(datos_x_orig, dtype=float)
    y = np.asarray(datos_y_orig, dtype=float)
    try:
        if   metodo == "Lineal (OLS)":       reg_ols(x, y)
        elif metodo == "Múltiple (OLS)":     reg_multiple(x, y)
        elif metodo == "Ridge (L2)":         reg_ridge(x, y)
        elif metodo == "Lasso (L1)":         reg_lasso(x, y)
        elif metodo == "Elastic Net":        reg_elastic_net(x, y)
        elif metodo == "Polinomial":         reg_polinomial(x, y)
        elif metodo == "Splines":            reg_splines(x, y)
        elif metodo == "GAM":                reg_gam(x, y)
        elif metodo == "PLS":                reg_pls(x, y)
        elif metodo == "Kernel Ridge":       reg_kernel_ridge(x, y)
        elif metodo == "GPR":                reg_gpr(x, y)
        elif metodo == "MLP":                reg_mlp(x, y)
        elif metodo == "XGBoost":            reg_xgboost(x, y)
        elif metodo == "Robusta (Huber)":    reg_huber(x, y)
        elif metodo == "Robusta (RANSAC)":   reg_ransac(x, y)
        elif metodo == "Theil-Sen":          reg_theilsen(x, y)
        elif metodo == "Cuantiles":          reg_cuantiles(x, y)
        elif metodo == "SVR":                reg_svr(x, y)
        elif metodo == "KNN":                reg_knn(x, y)
        elif metodo == "Poisson":            reg_poisson(x, y)
        elif metodo == "Logística":          reg_logistica(x, y)
        elif metodo == "Stepwise":           reg_stepwise(x, y)
        elif metodo == "Bayesiana":          reg_bayesiana(x, y)
        else:
            messagebox.showinfo("Aviso", f"'{metodo}' aún no implementado")
    except Exception as e:
        messagebox.showerror("Error", f"Regresión falló:\n{e}")

def _ols_estadisticos(x, y):
    """OLS y = b0 + b1*x con SE, t, p, IC95%, R², R²adj, RMSE, F."""
    from scipy import stats as st

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 3:
        raise ValueError("Se necesitan al menos 3 puntos para OLS.")

    X = np.column_stack([np.ones(n), x])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)     # [b0, b1]
    y_hat = X @ beta
    resid = y - y_hat
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean())**2).sum())
    r2     = 1.0 - ss_res/ss_tot if ss_tot > 0 else 0.0
    r2_adj = 1.0 - (1.0 - r2)*(n - 1)/(n - 2) if n > 2 else float("nan")
    rmse   = float(np.sqrt(ss_res/n))
    dof    = n - 2
    sigma2 = ss_res/dof if dof > 0 else float("nan")

    try:
        cov = sigma2 * np.linalg.inv(X.T @ X)
        se  = np.sqrt(np.diag(cov))
    except np.linalg.LinAlgError:
        se = np.full(2, np.nan)

    with np.errstate(divide="ignore", invalid="ignore"):
        tval = beta/se
    pval = 2.0 * st.t.sf(np.abs(tval), dof)
    tcrit = st.t.ppf(0.975, dof)
    ic_lo = beta - tcrit*se
    ic_hi = beta + tcrit*se

    if dof > 0 and r2 < 1.0:
        F  = (r2/1.0) / ((1.0 - r2)/dof)
        pF = st.f.sf(F, 1, dof)
    else:
        F, pF = float("nan"), float("nan")

    return dict(n=n, beta=beta, se=se, t=tval, p=pval,
                ic_lo=ic_lo, ic_hi=ic_hi, r2=r2, r2_adj=r2_adj,
                rmse=rmse, F=F, pF=pF, y_hat=y_hat, dof=dof)


def reg_ols(x, y):
    global curva_regresion
    r = _ols_estadisticos(x, y)
    b0, b1 = r["beta"]
    params = f"y = {b1:.6f}·x + {b0:.6f}"
    idx = np.argsort(x)
    curva_regresion = {
        "x": list(map(float, x[idx])),
        "y": list(map(float, np.asarray(r["y_hat"])[idx])),
        "tipo": "Regresión Lineal OLS",
        "params": params,
        "r_squared": float(r["r2"]),
    }

    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN LINEAL (OLS)
# ═══════════════════════════════════════════
# Ecuación : {params}
# n        = {r['n']}
# R²       = {r['r2']:.6f}
# R² adj   = {r['r2_adj']:.6f}
# RMSE     = {r['rmse']:.6f}
# F(1,{r['dof']}) = {r['F']:.4f}   p = {r['pF']:.3e}
# ─── Coeficientes ───────────────────────────
#         β          SE         t          p          IC95% [lo, hi]
# b0 {b0:10.6f} {r['se'][0]:10.6f} {r['t'][0]:9.3f} {r['p'][0]:10.3e}  [{r['ic_lo'][0]:.4f}, {r['ic_hi'][0]:.4f}]
# b1 {b1:10.6f} {r['se'][1]:10.6f} {r['t'][1]:9.3f} {r['p'][1]:10.3e}  [{r['ic_lo'][1]:.4f}, {r['ic_hi'][1]:.4f}]
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def _construir_polinomio(x, grado):
    x = np.asarray(x, float)
    cols = [np.ones_like(x)]
    nombres = ["b0"]
    for g in range(1, grado + 1):
        cols.append(x ** g)
        nombres.append(f"x^{g}" if g > 1 else "x")
    return np.column_stack(cols), nombres

#def _metricas_regresion(y, y_hat):
#    """R², R²adj, RMSE, n."""
#    y = np.asarray(y, float); y_hat = np.asarray(y_hat, float)
#    n = len(y)
#    ss_res = float(((y - y_hat) ** 2).sum())
#    ss_tot = float(((y - y.mean()) ** 2).sum())
#    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
#    p = X_grados = None  # placeholder para evitar lints (no se usa aquí)
#    r2_adj = float("nan")
#    rmse = float(np.sqrt(ss_res / n))
#    return dict(n=n, r2=r2, r2_adj=r2_adj, rmse=rmse)

def reg_ridge(x, y):
    global curva_regresion
    from sklearn.linear_model import Ridge
    from sklearn.preprocessing import StandardScaler
    from scipy import stats as st

    idx = np.argsort(x)    
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    g = max(1, int(grado_reg_var.get()))
    alpha = float(alpha_reg_var.get())
    if alpha < 0:
        raise ValueError("α debe ser ≥ 0.")

    # Matriz polinomial SIN columna de unos (StandardScaler centra)
    Xp = np.column_stack([x ** k for k in range(1, g + 1)])  # n×g
    scaler = StandardScaler(with_mean=True, with_std=True)
    Xs = scaler.fit_transform(Xp)

    #model = Ridge(alpha=alpha, fit_intercept=True)
    #model.fit(Xs, y)
    #y_hat = model.predict(Xs)

    # CV automática: elegir α óptimo por validación cruzada
    if cv_auto_reg_var.get():
        from sklearn.model_selection import GridSearchCV, KFold
        alphas_cv = [0.001, 0.01, 0.1, 1.0, 10.0, 100.0]
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        grid = GridSearchCV(
            Ridge(fit_intercept=True),
            param_grid={"alpha": alphas_cv},
            cv=cv,
            scoring="neg_mean_squared_error",
            n_jobs=1,
        )
        grid.fit(Xs, y)
        alpha = float(grid.best_params_["alpha"])
        model = grid.best_estimator_
        cv_score = float(-grid.best_score_)  # neg_mean_squared_error → MSE
        cv_alpha_msg = f"α óptimo (CV 5-fold) = {alpha:g}   MSE CV = {cv_score:.6f}"
    else:
        model = Ridge(alpha=alpha, fit_intercept=True)
        model.fit(Xs, y)
        cv_alpha_msg = ""

    y_hat = model.predict(Xs)
    
    # Coeficientes en escala original:
    # y = b0 + Σ (coef_s[i]/scale[i]) · (x^i − mean[i])
    coef_orig = model.coef_ / scaler.scale_
    b0_orig = float(model.intercept_ - np.sum(coef_orig * scaler.mean_))

     # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.linear_model import Ridge as RidgeCV

        # Pipeline: estandarizar + Ridge (evita fugas de datos)
        pipe_cv = make_pipeline(
            StandardScaler(),
            RidgeCV(alpha=alpha, fit_intercept=True)
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores  # neg_mean_squared_error → MSE positivo
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    # Métricas
    ss_res = float(((y - y_hat) ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / (n - g - 1) if n > g + 1 else float("nan")
    rmse = float(np.sqrt(ss_res / n))
    dof = max(n - g - 1, 1)

    # t/p/IC sobre coeficientes estandarizados (aproximación clásica de Ridge)
    resid = y - y_hat
    sigma2 = float((resid @ resid) / dof)
    XtX = Xs.T @ Xs + alpha * np.eye(g)
    try:
        cov_s = sigma2 * np.linalg.inv(XtX)
        se_s = np.sqrt(np.diag(cov_s))
    except np.linalg.LinAlgError:
        se_s = np.full(g, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        t_s = model.coef_ / se_s
    p_s = 2.0 * st.t.sf(np.abs(t_s), dof)
    tcrit = st.t.ppf(0.975, dof)
    ic_lo = model.coef_ - tcrit * se_s
    ic_hi = model.coef_ + tcrit * se_s

    # Ecuación legible
    terminos = [f"{b0_orig:.6f}"]
    for i, c in enumerate(coef_orig, start=1):
        signo = "+" if c >= 0 else "−"
        pot = "x" if i == 1 else f"x^{i}"
        terminos.append(f"{signo} {abs(c):.6f}·{pot}")
    params = "y = " + " ".join(terminos)

    idx = np.argsort(x)
    curva_regresion = {
        "x": list(map(float, x[idx])),
        "y": list(map(float, y_hat[idx])),
        "tipo": f"Ridge (L2) · grado {g} · α={alpha:g}",
        "params": params,
        "r_squared": float(r2),
    }

    # Tabla de coeficientes
    filas = [
        f"# b0             {b0_orig:10.6f}",
    ]
    for i in range(1, g + 1):
        pot = "x" if i == 1 else f"x^{i}"
        filas.append(
            f"# {pot:<8}   orig {coef_orig[i-1]:10.6f}   "
            f"std {model.coef_[i-1]:10.6f}   "
            f"t {t_s[i-1]:8.3f}   p {p_s[i-1]:9.3e}   "
            f"IC95% [{ic_lo[i-1]:.4f}, {ic_hi[i-1]:.4f}]"
        )

    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN RIDGE (L2)
# ═══════════════════════════════════════════
# Ecuación : {params}
# Grado    = {g}
# α (L2)   = {alpha:g}
# {cv_alpha_msg}{cv_msg}
# n        = {n}
# R²       = {r2:.6f}
# R² adj   = {r2_adj:.6f}
# RMSE     = {rmse:.6f}
# ─── Coeficientes (orig / std) ──────────────
{chr(10).join(filas)}
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def reg_lasso(x, y):
    global curva_regresion
    from sklearn.linear_model import Lasso
    from sklearn.preprocessing import StandardScaler

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    g = max(1, int(grado_reg_var.get()))
    alpha = float(alpha_reg_var.get())
    if alpha < 0:
        raise ValueError("α debe ser ≥ 0.")

    # Base polinomial (sin columna de unos; StandardScaler centra)
    Xp = np.column_stack([x ** k for k in range(1, g + 1)])
    scaler = StandardScaler(with_mean=True, with_std=True)
    Xs = scaler.fit_transform(Xp)

    model = Lasso(alpha=alpha, fit_intercept=True, max_iter=100_000)
    model.fit(Xs, y)
    y_hat = model.predict(Xs)

    # Coeficientes en escala original
    coef_orig = model.coef_ / scaler.scale_
    b0_orig = float(model.intercept_ - np.sum(coef_orig * scaler.mean_))

    # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.linear_model import Lasso as LassoCV

        pipe_cv = make_pipeline(
            StandardScaler(),
            LassoCV(alpha=alpha, fit_intercept=True, max_iter=100_000)
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    # Métricas
    ss_res = float(((y - y_hat) ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / (n - g - 1) if n > g + 1 else float("nan")
    rmse = float(np.sqrt(ss_res / n))

    # Ecuación legible (omite términos con coef exactamente 0)
    terminos = [f"{b0_orig:.6f}"]
    n_zeros = 0
    for i, c in enumerate(coef_orig, start=1):
        if abs(c) < 1e-12 and abs(model.coef_[i-1]) < 1e-12:
            n_zeros += 1
            continue
        signo = "+" if c >= 0 else "−"
        pot = "x" if i == 1 else f"x^{i}"
        terminos.append(f"{signo} {abs(c):.6f}·{pot}")
    params = "y = " + " ".join(terminos) if len(terminos) > 1 else f"y = {b0_orig:.6f}  (todos los coefs = 0)"

    # Aviso si todos los coeficientes quedaron en 0
    aviso_alpha = ""
    if n_zeros == g:
        aviso_alpha = (
            "# ⚠️  TODOS los coeficientes quedaron en 0.\n"
            "#    α probablemente es demasiado grande para la escala\n"
            "#    de tus datos. Prueba con α más pequeño (1e-3, 1e-4...).\n"
        )
    
    idx = np.argsort(x)
    curva_regresion = {
        "x": list(map(float, x[idx])),
        "y": list(map(float, y_hat[idx])),
        "tipo": f"Lasso (L1) · grado {g} · α={alpha:g}",
        "params": params,
        "r_squared": float(r2),
    }

    # Tabla de coeficientes
    filas = [f"# b0             orig {b0_orig:10.6f}"]
    for i in range(1, g + 1):
        pot = "x" if i == 1 else f"x^{i}"
        activo = "  ← 0" if (abs(coef_orig[i-1]) < 1e-12 and abs(model.coef_[i-1]) < 1e-12) else ""
        filas.append(
            f"# {pot:<8}   orig {coef_orig[i-1]:10.6f}   "
            f"std {model.coef_[i-1]:10.6f}{activo}"
        )

    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN LASSO (L1)
# ═══════════════════════════════════════════
# Ecuación : {params}
# Grado    = {g}
# α (L1)   = {alpha:g}
# n        = {n}
# R²       = {r2:.6f}
# R² adj   = {r2_adj:.6f}
# RMSE     = {rmse:.6f}
# Coefs en 0 : {n_zeros} / {g}
{aviso_alpha}{cv_msg}# ─── Coeficientes (orig / std) ──────────────
{chr(10).join(filas)}

# ─── Nota ───────────────────────────────────
# Lasso introduce sesgo por la penalización L1;
# los estadísticos t/p/IC clásicos NO son válidos
# y por eso no se reportan. Para inferencia usa
# post-Lasso (OLS sobre variables activas).
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def reg_elastic_net(x, y):
    global curva_regresion
    from sklearn.linear_model import ElasticNet
    from sklearn.preprocessing import StandardScaler

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    g = max(1, int(grado_reg_var.get()))
    alpha = float(alpha_reg_var.get())
    rho   = float(l1_ratio_var.get())
    if alpha < 0:
        raise ValueError("α debe ser ≥ 0.")
    if not (0.0 <= rho <= 1.0):
        raise ValueError("ρ (l1_ratio) debe estar en [0, 1].")

    Xp = np.column_stack([x ** k for k in range(1, g + 1)])
    scaler = StandardScaler(with_mean=True, with_std=True)
    Xs = scaler.fit_transform(Xp)

    model = ElasticNet(alpha=alpha, l1_ratio=rho,
                       fit_intercept=True, max_iter=100_000)
    model.fit(Xs, y)
    y_hat = model.predict(Xs)

    coef_orig = model.coef_ / scaler.scale_
    b0_orig = float(model.intercept_ - np.sum(coef_orig * scaler.mean_))

    # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.linear_model import ElasticNet as ElasticNetCV

        pipe_cv = make_pipeline(
            StandardScaler(),
            ElasticNetCV(alpha=alpha, l1_ratio=rho,
                         fit_intercept=True, max_iter=100_000)
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    ss_res = float(((y - y_hat) ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / (n - g - 1) if n > g + 1 else float("nan")
    rmse = float(np.sqrt(ss_res / n))

    terminos = [f"{b0_orig:.6f}"]
    n_zeros = 0
    for i, c in enumerate(coef_orig, start=1):
        if abs(c) < 1e-12 and abs(model.coef_[i-1]) < 1e-12:
            n_zeros += 1
            continue
        signo = "+" if c >= 0 else "−"
        pot = "x" if i == 1 else f"x^{i}"
        terminos.append(f"{signo} {abs(c):.6f}·{pot}")
    params = ("y = " + " ".join(terminos)) if len(terminos) > 1 \
             else f"y = {b0_orig:.6f}  (todos los coefs = 0)"

    # Aviso si todos los coeficientes quedaron en 0
    aviso_alpha = ""
    if n_zeros == g:
        aviso_alpha = (
            "# ⚠️  TODOS los coeficientes quedaron en 0.\n"
            "#    α probablemente es demasiado grande para la escala\n"
            "#    de tus datos. Prueba con α más pequeño (1e-3, 1e-4...).\n"
        )
    
    # Etiqueta del régimen según ρ
    if rho == 0.0:
        regimen = "Ridge puro"
    elif rho == 1.0:
        regimen = "Lasso puro"
    else:
        regimen = "mixto"

    curva_regresion = {
        "x": list(map(float, x)),
        "y": list(map(float, y_hat)),
        "tipo": f"Elastic Net · grado {g} · α={alpha:g} · ρ={rho:g}",
        "params": params,
        "r_squared": float(r2),
    }

    filas = [f"# b0             orig {b0_orig:10.6f}"]
    for i in range(1, g + 1):
        pot = "x" if i == 1 else f"x^{i}"
        activo = "  ← 0" if (abs(coef_orig[i-1]) < 1e-12 and abs(model.coef_[i-1]) < 1e-12) else ""
        filas.append(
            f"# {pot:<8}   orig {coef_orig[i-1]:10.6f}   "
            f"std {model.coef_[i-1]:10.6f}{activo}"
        )

    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN ELASTIC NET
# ═══════════════════════════════════════════
# Ecuación : {params}
# Grado    = {g}
# α        = {alpha:g}
# ρ (l1)   = {rho:g}   →  {regimen}
# n        = {n}
# R²       = {r2:.6f}
# R² adj   = {r2_adj:.6f}
# RMSE     = {rmse:.6f}
# Coefs en 0 : {n_zeros} / {g}
{aviso_alpha}
# Coefs en 0 : {n_zeros} / {g}
{aviso_alpha}{cv_msg}# ─── Coeficientes (orig / std) ──────────────
# ─── Nota ───────────────────────────────────
# Elastic Net combina L1 (selección) y L2 (estabilidad).
# Con ρ=1 equivale a Lasso; con ρ=0 equivale a Ridge.
# Los t/p/IC clásicos no son válidos (sesgo L1).
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def _fmt_aic(v):
    if np.isneginf(v) or v < -1e5:
        return "-∞ (ajuste perfecto)"
    return f"{v:.4f}"

def reg_polinomial(x, y):
    """Regresión Polinomial por OLS (sin penalización) con estadísticos completos."""
    global curva_regresion
    from scipy import stats as st

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    g = max(1, int(grado_reg_var.get()))
    if n <= g + 1:
        raise ValueError(f"Se necesitan más de {g+1} puntos para grado {g}.")

    # Matriz de diseño [1, x, x², ..., x^g]
    X = np.column_stack([x ** k for k in range(0, g + 1)])  # n×(g+1)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    y_hat = X @ beta
    resid = y - y_hat

     # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import PolynomialFeatures
        from sklearn.linear_model import LinearRegression

        pipe_cv = make_pipeline(
            PolynomialFeatures(degree=g, include_bias=False),
            LinearRegression(fit_intercept=True)
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")    
    
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    dof = n - (g + 1)
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / dof if dof > 0 else float("nan")
    rmse = float(np.sqrt(ss_res / n))
    sigma2 = ss_res / dof if dof > 0 else float("nan")

    # AIC / BIC (asumiendo residuos gaussianos)
    k = g + 1
    if ss_res > 0:
        ll = n * np.log(ss_res / n) + n * (1 + np.log(2 * np.pi))
    else:
        ll = -np.inf
    aic = 2 * k - 2 * ll
    bic = k * np.log(n) - 2 * ll

    # Estadísticos de los coeficientes
    try:
        cov = sigma2 * np.linalg.inv(X.T @ X)
        se = np.sqrt(np.diag(cov))
    except np.linalg.LinAlgError:
        se = np.full(k, np.nan)

    with np.errstate(divide="ignore", invalid="ignore"):
        t_val = beta / se
    p_val = 2.0 * st.t.sf(np.abs(t_val), dof) if dof > 0 else np.full(k, np.nan)
    t_crit = st.t.ppf(0.975, dof) if dof > 0 else float("nan")
    ic_lo = beta - t_crit * se
    ic_hi = beta + t_crit * se

    # F global (modelo vs solo intercepto)
    if dof > 0 and ss_tot > 0:
        F = ((ss_tot - ss_res) / g) / (ss_res / dof)
        pF = st.f.sf(F, g, dof)
    else:
        F, pF = float("nan"), float("nan")

    # Ecuación legible
    terminos = [f"{beta[0]:.6f}"]
    for i, c in enumerate(beta[1:], start=1):
        signo = "+" if c >= 0 else "−"
        pot = "x" if i == 1 else f"x^{i}"
        terminos.append(f"{signo} {abs(c):.6f}·{pot}")
    params = "y = " + " ".join(terminos)

    idx = np.argsort(x)
    curva_regresion = {
        "x": list(map(float, x[idx])),
        "y": list(map(float, y_hat[idx])),
        "tipo": f"Polinomial · grado {g}",
        "params": params,
        "r_squared": float(r2),
    }

    # Tabla de coeficientes
    filas = []
    for i in range(k):
        nombre = "b0" if i == 0 else ("x" if i == 1 else f"x^{i}")
        filas.append(
            f"# {nombre:<6} {beta[i]:10.6f} {se[i]:10.6f} "
            f"{t_val[i]:9.3f} {p_val[i]:10.3e} "
            f"[{ic_lo[i]:.4f}, {ic_hi[i]:.4f}]"
        )

    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN POLINOMIAL (OLS)
# ═══════════════════════════════════════════
# Ecuación : {params}
# Grado    = {g}
# n        = {n}
# R²       = {r2:.6f}
# R² adj   = {r2_adj:.6f}
# RMSE     = {rmse:.6f}
# AIC      = {_fmt_aic(aic)}
# BIC      = {_fmt_aic(bic)}
{cv_msg}# F({g},{dof}) = {F:.4f}   p = {pF:.3e}
# F({g},{dof}) = {F:.4f}   p = {pF:.3e}
# ─── Coeficientes ───────────────────────────
#        β          SE         t          p          IC95% [lo, hi]
{chr(10).join(filas)}
# ─── Nota ───────────────────────────────────
# AIC y BIC permiten comparar entre grados:
# menor valor = mejor modelo (balance ajuste/complejidad).
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def reg_splines(x, y):
    global curva_regresion
    from sklearn.preprocessing import SplineTransformer
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import make_pipeline
    from scipy import stats as st

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 10:
        raise ValueError("Se necesitan al menos 10 puntos para Splines.")

    n_knots = max(2, int(nudos_spline_var.get()))
    degree = max(1, int(grado_spline_var.get()))

    X = x.reshape(-1, 1)
    # alpha muy pequeña para que sea esencialmente OLS sobre la base spline
    model = make_pipeline(
        SplineTransformer(n_knots=n_knots, degree=degree, include_bias=False),
        Ridge(alpha=1e-6, fit_intercept=True)
    )
    model.fit(X, y)
    y_hat = model.predict(X)

    # Número de coeficientes de la base spline
    n_basis = n_knots + degree - 1

    # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import SplineTransformer
        from sklearn.linear_model import Ridge

        pipe_cv = make_pipeline(
            SplineTransformer(n_knots=n_knots, degree=degree, include_bias=False),
            Ridge(alpha=1e-6, fit_intercept=True)
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    # Métricas
    resid = y - y_hat
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    k_params = n_basis + 1  # +1 por el intercepto
    dof = n - k_params
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / dof if dof > 0 else float("nan")
    rmse = float(np.sqrt(ss_res / n))

    # AIC/BIC
    if ss_res > 1e-10 * ss_tot if ss_tot > 0 else False:
        ll = n * np.log(ss_res / n) + n * (1 + np.log(2 * np.pi))
        aic = 2 * k_params - 2 * ll
        bic = k_params * np.log(n) - 2 * ll
    else:
        aic = -1e6 + 2 * k_params
        bic = -1e6 + k_params * np.log(n)

    # Curva suave para el plot
    xs = np.linspace(x.min(), x.max(), 300)
    ys = model.predict(xs.reshape(-1, 1))

    # Guardar
    curva_regresion = {
        "x": list(map(float, xs)),
        "y": list(map(float, ys)),
        "tipo": f"Splines (nudos={n_knots}, grado={degree})",
        "params": f"B-spline base con {n_basis} funciones + intercepto",
        "r_squared": float(r2),
        "es_splines": True,
    }

    # Reporte
    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN CON SPLINES (B-SPLINE)
# ═══════════════════════════════════════════
# Modelo : {curva_regresion['params']}
# Nudos  = {n_knots}    Grado = {degree}
# Coeficientes totales (incl. intercepto) = {k_params}
# n      = {n}
# R²     = {r2:.6f}
# R² adj = {r2_adj:.6f}
# RMSE   = {rmse:.6f}
# AIC    = {_fmt_aic(aic)}
# BIC    = {_fmt_aic(bic)}
{cv_msg}# ─── Nota ───────────────────────────────────
# ─── Nota ───────────────────────────────────
# Los splines ajustan polinomios por segmentos,
# empalmados suavemente en los nudos. Evitan las
# oscilaciones de los polinomios de alto grado.
# Aumenta "Nudos" para más flexibilidad.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def reg_gam(x, y):
    global curva_regresion
    from sklearn.preprocessing import SplineTransformer
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import make_pipeline
    from sklearn.model_selection import GridSearchCV, KFold

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 10:
        raise ValueError("Se necesitan al menos 10 puntos para GAM.")

    n_knots = max(2, int(nudos_gam_var.get()))
    degree = 3  # cúbico, estándar

    # Rejilla de α para CV (penalización L2 sobre la base spline)
    alphas = [0.001, 0.01, 0.1, 1.0, 10.0, 100.0]
    cv = KFold(n_splits=5, shuffle=True, random_state=42)

    pipe = make_pipeline(
        SplineTransformer(n_knots=n_knots, degree=degree, include_bias=False),
        Ridge(fit_intercept=True)
    )
    grid = GridSearchCV(
        pipe,
        param_grid={"ridge__alpha": alphas},
        cv=cv,
        scoring="neg_mean_squared_error",
        n_jobs=1,
    )
    grid.fit(x.reshape(-1, 1), y)

    best_alpha = float(grid.best_params_["ridge__alpha"])
    model = grid.best_estimator_
    y_hat = model.predict(x.reshape(-1, 1))

    # Número de coeficientes de la base spline
    n_basis = n_knots + degree - 1
    k_params = n_basis + 1

    # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import SplineTransformer
        from sklearn.linear_model import Ridge

        pipe_cv = make_pipeline(
            SplineTransformer(n_knots=n_knots, degree=3, include_bias=False),
            Ridge(alpha=best_alpha, fit_intercept=True)
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    # Métricas
    resid = y - y_hat
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    dof = n - k_params
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / dof if dof > 0 else float("nan")
    rmse = float(np.sqrt(ss_res / n))

    # AIC/BIC (aproximados, mismo criterio que los demás)
    ss_res_ef = ss_res if (ss_tot > 0 and ss_res > 1e-10 * ss_tot) else 0.0
    if ss_res_ef > 0:
        ll = n * np.log(ss_res_ef / n) + n * (1 + np.log(2 * np.pi))
        aic = 2 * k_params - 2 * ll
        bic = k_params * np.log(n) - 2 * ll
    else:
        aic = -1e6 + 2 * k_params
        bic = -1e6 + k_params * np.log(n)

    # Curva suave para el plot
    xs = np.linspace(x.min(), x.max(), 300)
    ys = model.predict(xs.reshape(-1, 1))

    # Guardar
    idx = np.argsort(xs)
    curva_regresion = {
        "x": list(map(float, xs[idx])),
        "y": list(map(float, ys[idx])),
        "tipo": f"GAM (nudos={n_knots}, α={best_alpha:g})",
        "params": f"y = f(x) + ε   (base spline con {n_basis} funciones)",
        "r_squared": float(r2),
        "es_gam": True,
    }

    # Reporte
    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN GAM (Generalized Additive Model)
# ═══════════════════════════════════════════
# Modelo : {curva_regresion['params']}
# Nudos  = {n_knots}    Grado spline = {degree}
# α óptimo (por CV 5-fold) = {best_alpha:g}
# Coeficientes totales (incl. intercepto) = {k_params}
# n      = {n}
# R²     = {r2:.6f}
# R² adj = {r2_adj:.6f}
# RMSE   = {rmse:.6f}
# AIC    = {_fmt_aic(aic)}
# BIC    = {_fmt_aic(bic)}
{cv_msg}# ─── Nota ───────────────────────────────────
# ─── Nota ───────────────────────────────────
# GAM = SplineTransformer + Ridge con α elegido
# automáticamente por validación cruzada.
# α grande → curva más suave (más lineal).
# α pequeño → curva más flexible (más pegada a datos).
# Es la versión "automática" de Splines: el usuario
# no tiene que adivinar el α, lo elige la CV.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def reg_pls(x, y):
    global curva_regresion
    from sklearn.cross_decomposition import PLSRegression
    from sklearn.preprocessing import StandardScaler

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 10:
        raise ValueError("Se necesitan al menos 10 puntos para PLS.")

    g = max(1, int(grado_reg_var.get()))
    n_comp = max(1, int(n_components_pls_var.get()))
    if n_comp > g:
        raise ValueError(
            f"n_components={n_comp} no puede ser mayor que grado={g}."
        )

    # Base polinómica
    Xp = np.column_stack([x ** k for k in range(1, g + 1)])
    scaler = StandardScaler()
    Xs = scaler.fit_transform(Xp)

    # PLS
    model = PLSRegression(n_components=n_comp, scale=False)
    model.fit(Xs, y)
    y_hat = model.predict(Xs).ravel()

    # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.cross_decomposition import PLSRegression

        pipe_cv = make_pipeline(
            StandardScaler(),
            PLSRegression(n_components=n_comp, scale=False)
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, Xp, y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    # Métricas
    resid = y - y_hat
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    k_params = n_comp + 1
    dof = n - k_params
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / dof if dof > 0 else float("nan")
    rmse = float(np.sqrt(ss_res / n))

    # Varianza explicada por componente (en X y en y)
    # model.x_scores_ son las componentes latentes
    # Varianza de cada componente en X:
    x_scores = model.x_scores_
    var_x = np.var(x_scores, axis=0)
    var_x_pct = var_x / var_x.sum() * 100 if var_x.sum() > 0 else var_x
    # Varianza explicada en y (aprox: correlación al cuadrado con y)
    var_y_pct = []
    for j in range(n_comp):
        t = x_scores[:, j]
        corr = np.corrcoef(t, y)[0, 1]
        var_y_pct.append(float(corr ** 2 * 100))

    # AIC/BIC
    ss_res_ef = ss_res if (ss_tot > 0 and ss_res > 1e-10 * ss_tot) else 0.0
    if ss_res_ef > 0:
        ll = n * np.log(ss_res_ef / n) + n * (1 + np.log(2 * np.pi))
        aic = 2 * k_params - 2 * ll
        bic = k_params * np.log(n) - 2 * ll
    else:
        aic = -1e6 + 2 * k_params
        bic = -1e6 + k_params * np.log(n)

    # Curva suave para el plot
    xs = np.linspace(x.min(), x.max(), 300)
    Xp_grid = np.column_stack([xs ** k for k in range(1, g + 1)])
    Xs_grid = scaler.transform(Xp_grid)
    ys = model.predict(Xs_grid).ravel()

    # Guardar
    idx = np.argsort(xs)
    curva_regresion = {
        "x": list(map(float, xs[idx])),
        "y": list(map(float, ys[idx])),
        "tipo": f"PLS (grado={g}, componentes={n_comp})",
        "params": f"y = Σ β_i · t_i   ({n_comp} componentes latentes de {g} potencias)",
        "r_squared": float(r2),
        "es_pls": True,
    }

    # Reporte
    lineas_comp = []
    for j in range(n_comp):
        lineas_comp.append(
            f"# Comp {j+1}: var(X)={var_x_pct[j]:6.2f}%   "
            f"corr²(y)={var_y_pct[j]:6.2f}%"
        )

    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN PLS (Partial Least Squares)
# ═══════════════════════════════════════════
# Modelo : {curva_regresion['params']}
# Grado  = {g}    Componentes = {n_comp}
# n      = {n}
# R²     = {r2:.6f}
# R² adj = {r2_adj:.6f}
# RMSE   = {rmse:.6f}
# AIC    = {_fmt_aic(aic)}
# BIC    = {_fmt_aic(bic)}
{cv_msg}
# ─── Componentes latentes ───────────────────
{chr(10).join(lineas_comp)}
# ─── Nota ───────────────────────────────────
# PLS construye componentes latentes (combinaciones
# lineales de las potencias de x) que maximizan la
# covarianza con y. Útil cuando hay multicolinealidad.
# Más componentes → más flexible (riesgo de sobreajuste).
# Menos componentes → más estable (riesgo de subajuste).
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def reg_kernel_ridge(x, y):
    global curva_regresion
    from sklearn.kernel_ridge import KernelRidge
    from sklearn.preprocessing import StandardScaler

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 5:
        raise ValueError("Se necesitan al menos 5 puntos para Kernel Ridge.")

    kernel = kernel_kr_var.get().strip() or "rbf"
    alpha = float(alpha_kr_var.get())
    if alpha <= 0:
        raise ValueError("α debe ser > 0.")

    # Estandarizar X (crítico para kernels)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    model = KernelRidge(kernel=kernel, alpha=alpha)
    model.fit(Xs, y)
    y_hat = model.predict(Xs)

    # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.kernel_ridge import KernelRidge

        pipe_cv = make_pipeline(
            StandardScaler(),
            KernelRidge(kernel=kernel, alpha=alpha)
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    # Métricas
    resid = y - y_hat
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    dof = n - 2   # aproximación (Kernel Ridge no tiene dof clásico)
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / dof if dof > 0 else float("nan")
    rmse = float(np.sqrt(ss_res / n))

    # AIC/BIC aproximados
    ss_res_ef = ss_res if (ss_tot > 0 and ss_res > 1e-10 * ss_tot) else 0.0
    if ss_res_ef > 0:
        ll = n * np.log(ss_res_ef / n) + n * (1 + np.log(2 * np.pi))
        aic = 2 * 2 - 2 * ll
        bic = 2 * np.log(n) - 2 * ll
    else:
        aic = -1e6 + 4
        bic = -1e6 + 2 * np.log(n)

    # Curva suave para el plot
    xs = np.linspace(x.min(), x.max(), 300)
    xs_std = scaler.transform(xs.reshape(-1, 1))
    ys = model.predict(xs_std)

    # Guardar
    idx = np.argsort(xs)
    curva_regresion = {
        "x": list(map(float, xs[idx])),
        "y": list(map(float, ys[idx])),
        "tipo": f"Kernel Ridge (kernel={kernel}, α={alpha:g})",
        "params": f"Kernel Ridge con kernel {kernel} (no tiene forma explícita)",
        "r_squared": float(r2),
        "es_kr": True,
    }

    # Reporte
    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN KERNEL RIDGE
# ═══════════════════════════════════════════
# Modelo : {curva_regresion['params']}
# Kernel = {kernel}
# α      = {alpha:g}
# n      = {n}
# R²     = {r2:.6f}
# R² adj = {r2_adj:.6f}   (aprox., Kernel Ridge no tiene dof clásico)
# RMSE   = {rmse:.6f}
# AIC    = {_fmt_aic(aic)}   (aprox.)
# BIC    = {_fmt_aic(bic)}   (aprox.)
# {cv_msg}
# ─── Nota ───────────────────────────────────
# Kernel Ridge = Ridge con kernel (RBF, poly, etc.).
# El kernel define la "forma" de la función (no lineal
# si RBF, lineal si linear, etc.).
# α grande → más regularización (curva más suave).
# α pequeño → menos regularización (curva más flexible).
# Es el "primo" de SVR: ambos usan kernels, pero
# Kernel Ridge minimiza MSE + penalización L2.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def reg_xgboost(x, y):
    global curva_regresion
    from xgboost import XGBRegressor

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 10:
        raise ValueError("Se necesitan al menos 10 puntos para XGBoost.")

    n_iter = max(10, int(n_estimators_xgb_var.get()))
    lr = float(lr_xgb_var.get())
    depth = max(1, int(depth_xgb_var.get()))
    if lr <= 0 or lr > 1:
        raise ValueError("Learning rate debe estar en (0, 1].")

    X = x.reshape(-1, 1)
    model = XGBRegressor(
        n_estimators=n_iter,
        learning_rate=lr,
        max_depth=depth,
        objective="reg:squarederror",
        tree_method="hist",
        random_state=42,
        n_jobs=1,
    )
    model.fit(X, y)
    y_hat = model.predict(X)

    # Métricas
    resid = y - y_hat
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    dof = n - 2
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / dof if dof > 0 else float("nan")
    rmse = float(np.sqrt(ss_res / n))

    # AIC/BIC aproximados
    ss_res_ef = ss_res if (ss_tot > 0 and ss_res > 1e-10 * ss_tot) else 0.0
    if ss_res_ef > 0:
        ll = n * np.log(ss_res_ef / n) + n * (1 + np.log(2 * np.pi))
        aic = 2 * 2 - 2 * ll
        bic = 2 * np.log(n) - 2 * ll
    else:
        aic = -1e6 + 4
        bic = -1e6 + 2 * np.log(n)

    # Curva suave para el plot
    xs = np.linspace(x.min(), x.max(), 300)
    ys = model.predict(xs.reshape(-1, 1))

    # Guardar
    idx = np.argsort(xs)
    curva_regresion = {
        "x": list(map(float, xs[idx])),
        "y": list(map(float, ys[idx])),
        "tipo": f"XGBoost (iter={n_iter}, LR={lr:g}, prof={depth})",
        "params": f"XGBoost con {n_iter} árboles (no tiene forma explícita)",
        "r_squared": float(r2),
        "es_xgb": True,
    }

    # Importancia de features
    importancias = model.feature_importances_

    rep = f"""
# ═════════════════════
# 📈 REGRESIÓN XGBOOST
# ═════════════════════
# Modelo : {curva_regresion['params']}
# Iteraciones = {n_iter}    LR = {lr:g}    Profundidad = {depth}
# n      = {n}
# R²     = {r2:.6f}
# R² adj = {r2_adj:.6f}   (aprox., XGBoost no tiene dof clásico)
# RMSE   = {rmse:.6f}
# AIC    = {_fmt_aic(aic)}   (aprox.)
# BIC    = {_fmt_aic(bic)}   (aprox.)
# ─── Importancia de features ────────────────
# x = {importancias[0]:.6f}
# ─── Nota ───────────────────────────────────
# XGBoost es una implementación optimizada de
# Gradient Boosting: usa histogramas, paralelización
# y regularización incorporada (L1/L2).
# Es el "estado del arte" en datos tabulares.
# LR pequeño → más árboles necesarios, mejor generalización.
# Profundidad alta → árboles más complejos (riesgo de sobreajuste).
# ═════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def reg_huber(x, y):
    global curva_regresion
    from sklearn.linear_model import HuberRegressor, LinearRegression

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 3:
        raise ValueError("Se necesitan al menos 3 puntos para Huber.")
    epsilon = float(epsilon_reg_var.get())
    if epsilon <= 0:
        raise ValueError("ε (epsilon) debe ser > 0.")

    X = x.reshape(-1, 1)

    # 1) OLS de referencia
    ols = LinearRegression().fit(X, y)
    y_hat_ols = ols.predict(X)

    # 2) Huber
    hub = HuberRegressor(epsilon=epsilon, alpha=1e-4, max_iter=1000)
    hub.fit(X, y)
    y_hat_hub = hub.predict(X)

    b0 = float(hub.intercept_)
    b1 = float(hub.coef_[0])
    params = f"y = {b1:.6f}·x + {b0:.6f}"

    # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.linear_model import HuberRegressor

        pipe_cv = make_pipeline(
            StandardScaler(),
            HuberRegressor(epsilon=epsilon, alpha=1e-4, max_iter=1000)
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    def _metricas(y_true, y_pred):
        ss_res = float(((y_true - y_pred) ** 2).sum())
        ss_tot = float(((y_true - y_true.mean()) ** 2).sum())
        r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
        rmse = float(np.sqrt(ss_res / len(y_true)))
        return r2, rmse

    r2_hub,  rmse_hub  = _metricas(y, y_hat_hub)
    r2_ols,  rmse_ols  = _metricas(y, y_hat_ols)

    # 3) Detección de outliers (residuo Huber > k·sigma robusta)
    resid = y - y_hat_hub
    mad = float(np.median(np.abs(resid - np.median(resid))))
    sigma_rob = 1.4826 * mad if mad > 0 else float(np.std(resid))
    umbral = epsilon * sigma_rob if sigma_rob > 0 else float("inf")
    mask_out = np.abs(resid) > umbral
    n_out = int(mask_out.sum())

    # R² adj de Huber (aproximado, k=2 parámetros)
    dof = n - 2
    r2_hub_adj = 1.0 - (1.0 - r2_hub) * (n - 1) / dof if dof > 0 else float("nan")

    curva_regresion = {
        "x": list(map(float, x)),
        "y": list(map(float, y_hat_hub)),
        "tipo": f"Robusta (Huber) · ε={epsilon:g}",
        "params": params,
        "r_squared": float(r2_hub),
    }

    # Tabla: coeficientes Huber vs OLS
    b0_ols = float(ols.intercept_); b1_ols = float(ols.coef_[0])
    filas = [
        f"# b0    Huber {b0:10.6f}    OLS {b0_ols:10.6f}    Δ {b0-b0_ols:+.6f}",
        f"# b1    Huber {b1:10.6f}    OLS {b1_ols:10.6f}    Δ {b1-b1_ols:+.6f}",
    ]

    rep = f"""
# ═════════════════════════════
# 📈 REGRESIÓN ROBUSTA (HUBER)
# ═════════════════════════════
# Ecuación : {params}
# ε        = {epsilon:g}
# n        = {n}
# R²       = {r2_hub:.6f}
# R² adj   = {r2_hub_adj:.6f}
# RMSE     = {rmse_hub:.6f}
{cv_msg}# ─── Comparación con OLS ────────────────────
# R² OLS   = {r2_ols:.6f}    RMSE OLS = {rmse_ols:.6f}
# Outliers detectados: {n_out} / {n}   (|resid| > ε·σ_rob, σ_rob={sigma_rob:.4f})
# ─── Coeficientes (Huber vs OLS) ────────────
{chr(10).join(filas)}
# ─── Nota ───────────────────────────────────
# Huber reduce la influencia de outliers: residuos
# pequeños pesan cuadrático, residuos grandes pesan lineal.
# ε pequeño → más robusto; ε grande → más parecido a OLS.
# ═════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()
 
def reg_ransac(x, y):
    global curva_regresion
    from sklearn.linear_model import RANSACRegressor, LinearRegression

    idx = np.argsort(x)
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 3:
        raise ValueError("Se necesitan al menos 3 puntos para RANSAC.")

    X = x.reshape(-1, 1)

    # OLS de referencia
    ols = LinearRegression().fit(X, y)
    y_hat_ols = ols.predict(X)

    # RANSAC con semilla fija → reproducible
    ransac = RANSACRegressor(
        estimator=LinearRegression(),
        residual_threshold=None,   # estimación automática por MAD
        max_trials=200,
        random_state=42,
    )
    ransac.fit(X, y)
    y_hat = ransac.predict(X)
    inlier_mask = ransac.inlier_mask_
    outlier_mask = ~inlier_mask

    n_in  = int(inlier_mask.sum())
    n_out = int(outlier_mask.sum())

    b0 = float(ransac.estimator_.intercept_)
    b1 = float(ransac.estimator_.coef_[0])
    params = f"y = {b1:.6f}·x + {b0:.6f}"

     # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.linear_model import RANSACRegressor, LinearRegression

        pipe_cv = make_pipeline(
            StandardScaler(),
            RANSACRegressor(
                estimator=LinearRegression(),
                residual_threshold=None,
                max_trials=200,
                random_state=42,
            )
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    def _metricas(y_true, y_pred):
        ss_res = float(((y_true - y_pred) ** 2).sum())
        ss_tot = float(((y_true - y_true.mean()) ** 2).sum())
        r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
        rmse = float(np.sqrt(ss_res / len(y_true)))
        return r2, rmse

    r2_ransac, rmse_ransac = _metricas(y, y_hat)
    r2_ols,    rmse_ols    = _metricas(y, y_hat_ols)

    # R² adj (k=2)
    dof = n - 2
    r2_adj = 1.0 - (1.0 - r2_ransac) * (n - 1) / dof if dof > 0 else float("nan")

    # R² calculado SOLO sobre inliers (más representativo del ajuste real)
    if n_in > 2:
        y_in = y[inlier_mask]; y_hat_in = y_hat[inlier_mask]
        ss_res_in = float(((y_in - y_hat_in) ** 2).sum())
        ss_tot_in = float(((y_in - y_in.mean()) ** 2).sum())
        r2_in = 1.0 - ss_res_in / ss_tot_in if ss_tot_in > 0 else 0.0
    else:
        r2_in = float("nan")

    # Coordenadas de outliers para resaltarlos en el plot
    outliers_xy = [(float(x[i]), float(y[i])) for i in np.where(outlier_mask)[0]]
    inliers_xy  = [(float(x[i]), float(y[i])) for i in np.where(inlier_mask)[0]]

    curva_regresion = {
        "x": list(map(float, x[idx])),
        "y": list(map(float, y_hat[idx])),
        "tipo": f"Robusta (RANSAC) · {n_in} inliers / {n_out} outliers",
        "params": params,
        "r_squared": float(r2_ransac),
        "outliers_xy": outliers_xy,
        "inliers_xy":  inliers_xy,
    }

    # Lista de outliers detectados
    if n_out > 0:
        idx_out = np.where(outlier_mask)[0]
        lista_out = ", ".join(
            f"({x[i]:.4g},{y[i]:.4g})" for i in idx_out[:15]
        )
        if n_out > 15:
            lista_out += f" … (+{n_out-15} más)"
        linea_out = f"# Outliers: {lista_out}"
    else:
        linea_out = "# Outliers: ninguno detectado"

    b0_ols = float(ols.intercept_); b1_ols = float(ols.coef_[0])
    filas = [
        f"# b0    RANSAC {b0:10.6f}    OLS {b0_ols:10.6f}    Δ {b0-b0_ols:+.6f}",
        f"# b1    RANSAC {b1:10.6f}    OLS {b1_ols:10.6f}    Δ {b1-b1_ols:+.6f}",
    ]

    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN ROBUSTA (RANSAC)
# ═══════════════════════════════════════════
# Ecuación : {params}
# n        = {n}
# Inliers  = {n_in}
# Outliers = {n_out}
# R² (todos)   = {r2_ransac:.6f}
# R² (inliers) = {r2_in:.6f}   ← ajuste "limpio"
# R² adj       = {r2_adj:.6f}
# RMSE         = {rmse_ransac:.6f}
{cv_msg}# ─── Comparación con OLS ────────────────────
# R² OLS   = {r2_ols:.6f}    RMSE OLS = {rmse_ols:.6f}
# ─── Outliers detectados ────────────────────
{linea_out}
# ─── Coeficientes (RANSAC vs OLS) ───────────
{chr(10).join(filas)}
# ─── Nota ───────────────────────────────────
# RANSAC ajusta repetidamente a subconjuntos aleatorios
# y elige el modelo con más inliers. Después reajusta
# sólo con ellos → la recta ignora los outliers.
# Semilla fija (42) → resultado reproducible.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def _binarizar_y(y, umbral_ui):
    """
    Devuelve (y_bin, umbral_usado, modo).
    - Si y ya es binaria (sólo {0,1}), modo='auto', umbral=None.
    - Si umbral_ui > 0, usa ese umbral, modo='manual'.
    - Si umbral_ui == 0, usa mediana(y), modo='mediana'.
    """
    y = np.asarray(y, float)
    uniq = np.unique(y)
    if len(uniq) <= 2 and set(np.round(uniq, 12)).issubset({0.0, 1.0}):
        return y.astype(int), None, "auto (datos ya binarios)"
    if umbral_ui > 0:
        return (y > umbral_ui).astype(int), float(umbral_ui), "manual"
    umbral = float(np.median(y))
    return (y > umbral).astype(int), umbral, "automático (mediana)"

def reg_theilsen(x, y):
    global curva_regresion
    from scipy.stats import theilslopes

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 4:
        raise ValueError("Se necesitan al menos 4 puntos para Theil-Sen.")

    # Theil-Sen vía scipy: devuelve slope, intercept, IC95% de la pendiente
    res = theilslopes(y, x, alpha=0.95)
    b1 = float(res.slope)
    b0 = float(res.intercept)
    lo_slope = float(res.low_slope)
    hi_slope = float(res.high_slope)

    # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.linear_model import TheilSenRegressor

        pipe_cv = make_pipeline(
            StandardScaler(),
            TheilSenRegressor(random_state=42, max_subpopulation=10000)
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    # Predicciones y métricas
    y_hat = b0 + b1 * x
    resid = y - y_hat
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    dof = n - 2
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / dof if dof > 0 else float("nan")
    rmse = float(np.sqrt(ss_res / n))

    # AIC/BIC (aproximados, mismo criterio que los demás)
    k = 2
    ss_res_ef = ss_res if (ss_tot > 0 and ss_res > 1e-10 * ss_tot) else 0.0
    if ss_res_ef > 0:
        ll = n * np.log(ss_res_ef / n) + n * (1 + np.log(2 * np.pi))
        aic = 2 * k - 2 * ll
        bic = k * np.log(n) - 2 * ll
    else:
        aic = -1e6 + 2 * k
        bic = -1e6 + k * np.log(n)

    # Ecuación
    signo = "+" if b1 >= 0 else "−"
    params = f"y = {b0:.6f} {signo} {abs(b1):.6f}·x"

    # Guardar
    idx = np.argsort(x)
    curva_regresion = {
        "x": list(map(float, x[idx])),
        "y": list(map(float, y_hat[idx])),
        "tipo": "Theil-Sen (robusta)",
        "params": params,
        "r_squared": float(r2),
        "es_theilsen": True,
    }

    # Reporte
    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN ROBUSTA (THEIL-SEN)
# ═══════════════════════════════════════════
# Ecuación : {params}
# n        = {n}
# R²       = {r2:.6f}
# R² adj   = {r2_adj:.6f}
# RMSE     = {rmse:.6f}
# AIC      = {_fmt_aic(aic)}
# BIC      = {_fmt_aic(bic)}
# ─── Pendiente (IC95%) ──────────────────────
# b1 = {b1:.6f}   IC95%: [{lo_slope:.6f}, {hi_slope:.6f}]
# b0 = {b0:.6f}
# ─── Nota ───────────────────────────────────
# Theil-Sen calcula la mediana de las pendientes
# entre TODOS los pares de puntos. Es no paramétrico
# y tolera hasta ~29% de outliers sin romperse.
# A diferencia de RANSAC, es determinista (no usa azar).
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def reg_cuantiles(x, y):
    """Regresión de Cuantiles (Quantile Regression) — predice un percentil."""
    global curva_regresion
    from sklearn.linear_model import QuantileRegressor

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 5:
        raise ValueError("Se necesitan al menos 5 puntos para Cuantiles.")

    tau = float(tau_reg_var.get())
    if not (0.0 < tau < 1.0):
        raise ValueError("τ (cuantil) debe estar en (0, 1).")

    X = x.reshape(-1, 1)
    # alpha=0 → sin regularización (queremos quantile puro)
    model = QuantileRegressor(quantile=tau, alpha=0.0, solver="highs")
    model.fit(X, y)
    b0 = float(model.intercept_)
    b1 = float(model.coef_[0])
    y_hat = model.predict(X)

    # Pinball loss (métrica natural de quantile regression)
    resid = y - y_hat
    pinball = float(np.mean(np.maximum(tau * resid, (tau - 1) * resid)))

    # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.linear_model import QuantileRegressor

        pipe_cv = make_pipeline(
            StandardScaler(),
            QuantileRegressor(quantile=tau, alpha=0.0, solver="highs")
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    # R² clásico (para comparar con otros métodos)
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    dof = n - 2
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / dof if dof > 0 else float("nan")
    rmse = float(np.sqrt(ss_res / n))

    # AIC/BIC aproximados
    k = 2
    ss_res_ef = ss_res if (ss_tot > 0 and ss_res > 1e-10 * ss_tot) else 0.0
    if ss_res_ef > 0:
        ll = n * np.log(ss_res_ef / n) + n * (1 + np.log(2 * np.pi))
        aic = 2 * k - 2 * ll
        bic = k * np.log(n) - 2 * ll
    else:
        aic = -1e6 + 2 * k
        bic = -1e6 + k * np.log(n)

    # Ecuación
    signo = "+" if b1 >= 0 else "−"
    params = f"y = {b0:.6f} {signo} {abs(b1):.6f}·x"

    # Guardar
    idx = np.argsort(x)
    curva_regresion = {
        "x": list(map(float, x[idx])),
        "y": list(map(float, y_hat[idx])),
        "tipo": f"Cuantiles τ={tau:g}",
        "params": params,
        "r_squared": float(r2),
        "es_cuantiles": True,   # ← marca para replot (color propio)
        "tau": tau,
    }

    # Reporte
    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN DE CUANTILES (τ = {tau:g})
# ═══════════════════════════════════════════
# Ecuación : {params}
# Cuantil τ = {tau:g}   ({tau*100:.1f}° percentil)
# n        = {n}
# Pinball  = {pinball:.6f}   ← métrica natural del cuantil
# R²       = {r2:.6f}   (referencia; no es la métrica óptima aquí)
# R² adj   = {r2_adj:.6f}
# RMSE     = {rmse:.6f}
# AIC      = {_fmt_aic(aic)}
# BIC      = {_fmt_aic(bic)}
{cv_msg}# ─── Coeficientes ───────────────────────────
# b0 = {b0:.6f}
# b1 = {b1:.6f}
# ─── Nota ───────────────────────────────────
# τ = 0.5 → mediana (robusta a outliers).
# τ = 0.9 → percentil 90 (útil para "peor caso").
# τ pequeño/grande → cuantiles extremos.
# Pinball loss es la función objetivo minimizada.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def reg_svr(x, y):
    global curva_regresion
    from sklearn.svm import SVR
    from sklearn.preprocessing import StandardScaler

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 5:
        raise ValueError("Se necesitan al menos 5 puntos para SVR.")

    kernel = kernel_svr_var.get().strip() or "rbf"
    C = float(c_svr_var.get())
    eps = float(eps_svr_var.get())
    if C <= 0:
        raise ValueError("C debe ser > 0.")
    if eps < 0:
        raise ValueError("ε debe ser ≥ 0.")

    # Estandarizar X (crítico para SVR con kernel)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    model = SVR(kernel=kernel, C=C, epsilon=eps, gamma="scale")
    model.fit(Xs, y)
    y_hat = model.predict(Xs)

    # Métricas
    resid = y - y_hat
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    k_params = n  # SVR no tiene "parámetros" en el sentido OLS; aproximamos
    dof = n - 2  # para R²adj usamos 2 como aproximación
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / dof if dof > 0 else float("nan")
    rmse = float(np.sqrt(ss_res / n))

     # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.svm import SVR

        pipe_cv = make_pipeline(
            StandardScaler(),
            SVR(kernel=kernel, C=C, epsilon=eps, gamma="scale")
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    # AIC/BIC aproximados (SVR no tiene likelihood natural)
    ss_res_ef = ss_res if (ss_tot > 0 and ss_res > 1e-10 * ss_tot) else 0.0
    if ss_res_ef > 0:
        ll = n * np.log(ss_res_ef / n) + n * (1 + np.log(2 * np.pi))
        aic = 2 * 2 - 2 * ll
        bic = 2 * np.log(n) - 2 * ll
    else:
        aic = -1e6 + 4
        bic = -1e6 + 2 * np.log(n)

    # Curva suave para el plot
    xs = np.linspace(x.min(), x.max(), 300)
    xs_std = scaler.transform(xs.reshape(-1, 1))
    ys = model.predict(xs_std)

    # Guardar
    idx = np.argsort(xs)
    curva_regresion = {
        "x": list(map(float, xs[idx])),
        "y": list(map(float, ys[idx])),
        "tipo": f"SVR (kernel={kernel}, C={C:g}, ε={eps:g})",
        "params": f"SVR con kernel {kernel} (no tiene forma explícita)",
        "r_squared": float(r2),
        "es_svr": True,
    }

    # Reporte
    n_sv = len(model.support_)
    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN SVR (Support Vector Regression)
# ═══════════════════════════════════════════
# Modelo : {curva_regresion['params']}
# Kernel = {kernel}
# C      = {C:g}
# ε      = {eps:g}
# Vectores de soporte = {n_sv} / {n}
# n      = {n}
# R²     = {r2:.6f}
# R² adj = {r2_adj:.6f}   (aprox., SVR no tiene dof clásico)
# RMSE   = {rmse:.6f}
# AIC    = {_fmt_aic(aic)}   (aprox.)
# BIC    = {_fmt_aic(bic)}   (aprox.)
{cv_msg}# ─── Nota ───────────────────────────────────
# SVR busca una función que se desvíe ≤ ε de los
# valores reales, penalizando desviaciones mayores con C.
# El kernel {kernel} controla la forma de la función.
# C grande → más ajuste (riesgo de sobreajuste).
# C pequeño → más suave (riesgo de subajuste).
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def reg_knn(x, y):
    global curva_regresion
    from sklearn.neighbors import KNeighborsRegressor
    from sklearn.preprocessing import StandardScaler

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 5:
        raise ValueError("Se necesitan al menos 5 puntos para KNN.")

    k = max(1, int(k_knn_var.get()))
    if k > n:
        raise ValueError(f"k={k} no puede ser mayor que n={n}.")
    weights = weights_knn_var.get().strip() or "uniform"

    # Estandarizar X (KNN es sensible a la escala)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    model = KNeighborsRegressor(n_neighbors=k, weights=weights)
    model.fit(Xs, y)
    y_hat = model.predict(Xs)

    # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.neighbors import KNeighborsRegressor

        pipe_cv = make_pipeline(
            StandardScaler(),
            KNeighborsRegressor(n_neighbors=k, weights=weights)
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    # Métricas
    resid = y - y_hat
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    dof = n - 2   # aproximación (KNN no tiene dof clásico)
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / dof if dof > 0 else float("nan")
    rmse = float(np.sqrt(ss_res / n))

    # AIC/BIC aproximados
    ss_res_ef = ss_res if (ss_tot > 0 and ss_res > 1e-10 * ss_tot) else 0.0
    if ss_res_ef > 0:
        ll = n * np.log(ss_res_ef / n) + n * (1 + np.log(2 * np.pi))
        aic = 2 * 2 - 2 * ll
        bic = 2 * np.log(n) - 2 * ll
    else:
        aic = -1e6 + 4
        bic = -1e6 + 2 * np.log(n)

    # Curva suave para el plot (evaluar en grid)
    xs = np.linspace(x.min(), x.max(), 300)
    xs_std = scaler.transform(xs.reshape(-1, 1))
    ys = model.predict(xs_std)

    # Guardar
    curva_regresion = {
        "x": list(map(float, xs)),
        "y": list(map(float, ys)),
        "tipo": f"KNN (k={k}, pesos={weights})",
        "params": f"KNN con k={k} y pesos {weights} (no tiene forma explícita)",
        "r_squared": float(r2),
        "es_knn": True,
    }

    # Reporte
    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN KNN (K-Nearest Neighbors)
# ═══════════════════════════════════════════
# Modelo : {curva_regresion['params']}
# k      = {k}
# Pesos  = {weights}
# n      = {n}
# R²     = {r2:.6f}
# R² adj = {r2_adj:.6f}   (aprox., KNN no tiene dof clásico)
# RMSE   = {rmse:.6f}
# AIC    = {_fmt_aic(aic)}   (aprox.)
# BIC    = {_fmt_aic(bic)}   (aprox.)
{cv_msg}# ─── Nota ───────────────────────────────────
# KNN predice el promedio de los k vecinos más
# cercanos. No asume forma funcional.
# k pequeño → muy flexible (riesgo de sobreajuste).
# k grande  → muy suave (riesgo de subajuste).
# Pesos "distance" → vecinos más cercanos pesan más.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def reg_poisson(x, y):
    """Regresión de Poisson (para datos de conteo)."""
    global curva_regresion
    from sklearn.linear_model import PoissonRegressor
    from scipy import stats as st

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 5:
        raise ValueError("Se necesitan al menos 5 puntos para Poisson.")

    # Validaciones de Poisson
    if np.any(y < 0):
        raise ValueError("Poisson requiere y ≥ 0 (datos de conteo).")
    if not np.allclose(y, np.round(y), atol=1e-6):
        messagebox.showwarning(
            "Aviso",
            "Poisson está pensado para conteos enteros. Tus y no son enteros.\n"
            "Se ajustará igual, pero interpreta los resultados con cuidado."
        )

    alpha = float(alpha_poisson_var.get())
    if alpha < 0:
        raise ValueError("α debe ser ≥ 0.")

    X = x.reshape(-1, 1)
    model = PoissonRegressor(alpha=alpha, max_iter=1000)
    model.fit(X, y)
    b0 = float(model.intercept_)
    b1 = float(model.coef_[0])
    y_hat = model.predict(X)   # = exp(b0 + b1*x)

    # Devianza de Poisson
    eps = 1e-12
    y_safe = np.maximum(y, eps)
    yh_safe = np.maximum(y_hat, eps)
    dev = 2.0 * float(np.sum(y_safe * np.log(y_safe / yh_safe) - (y - y_hat)))

    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.linear_model import PoissonRegressor

        pipe_cv = make_pipeline(
            StandardScaler(),
            PoissonRegressor(alpha=alpha, max_iter=1000)
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    # Pseudo-R² de McFadden
    y_mean = float(y.mean())
    y_null = np.full_like(y, y_mean)
    y_null_safe = np.maximum(y_null, eps)
    dev_null = 2.0 * float(np.sum(y_safe * np.log(y_safe / y_null_safe) - (y - y_null)))
    pseudo_r2 = 1.0 - dev / dev_null if dev_null > 0 else float("nan")

    # R² clásico (referencia)
    ss_res = float(((y - y_hat) ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    rmse = float(np.sqrt(ss_res / n))

    # Estadísticos de coeficientes (asintóticos)
    # Covarianza ≈ (X^T W X)^-1 con W = diag(y_hat)
    W = y_hat
    try:
        XtWX = np.array([[W.sum(), (W * x).sum()],
                         [(W * x).sum(), (W * x * x).sum()]])
        cov = np.linalg.inv(XtWX)
        se = np.sqrt(np.diag(cov))
    except np.linalg.LinAlgError:
        se = np.full(2, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        z_val = np.array([b0, b1]) / se
    p_val = 2.0 * st.norm.sf(np.abs(z_val))
    z_crit = 1.959964
    ic_lo = np.array([b0, b1]) - z_crit * se
    ic_hi = np.array([b0, b1]) + z_crit * se

    # AIC/BIC (basados en devianza)
    k = 2
    aic = dev + 2 * k
    bic = dev + k * np.log(n)

    # Ecuación
    signo = "+" if b1 >= 0 else "−"
    params = f"log(λ) = {b0:.6f} {signo} {abs(b1):.6f}·x"

    # Curva suave para el plot
    xs = np.linspace(x.min(), x.max(), 300)
    ys = np.exp(b0 + b1 * xs)

    # Guardar
    idx = np.argsort(xs)
    curva_regresion = {
        "x": list(map(float, xs[idx])),
        "y": list(map(float, ys[idx])),
        "tipo": f"Poisson (α={alpha:g})",
        "params": params,
        "r_squared": float(pseudo_r2),   # usamos pseudo-R² como "bondad"
        "es_poisson": True,
    }

    # Reporte
    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN DE POISSON (conteos)
# ═══════════════════════════════════════════
# Modelo : {params}
# α (L2) = {alpha:g}
# n      = {n}
# ─── Métricas ───────────────────────────────
# Devianza       = {dev:.6f}   (menor = mejor)
# Pseudo-R²      = {pseudo_r2:.6f}   (McFadden)
# R² (referencia)= {r2:.6f}
# RMSE           = {rmse:.6f}
# AIC            = {_fmt_aic(aic)}
# BIC            = {_fmt_aic(bic)}
{cv_msg}# ─── Coeficientes ───────────────────────────
#        β           SE         z          p          IC95% [lo, hi]
# b0 {b0:11.6f} {se[0]:10.6f} {z_val[0]:9.3f} {p_val[0]:10.3e}  [{ic_lo[0]:.4f}, {ic_hi[0]:.4f}]
# b1 {b1:11.6f} {se[1]:10.6f} {z_val[1]:9.3f} {p_val[1]:10.3e}  [{ic_lo[1]:.4f}, {ic_hi[1]:.4f}]
# ─── Nota ───────────────────────────────────
# Poisson modela la TASA de eventos: y_hat = exp(b0 + b1·x).
# Requiere y ≥ 0 (idealmente entera).
# Devianza es la métrica principal (análogo de SSE).
# Pseudo-R² de McFadden: >0.2 razonable, >0.4 bueno.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def reg_logistica(x, y):
    global curva_regresion
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import (accuracy_score, precision_score,
                                 recall_score, f1_score,
                                 confusion_matrix, roc_auc_score)
    from scipy import stats as st

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 5:
        raise ValueError("Se necesitan al menos 5 puntos para Logística.")

    y_bin, umbral_usado, modo = _binarizar_y(y, float(umbral_reg_var.get()))
    if len(np.unique(y_bin)) < 2:
        raise ValueError("La binarización produjo una sola clase. Ajusta el umbral.")

    # Ajuste
    X = x.reshape(-1, 1)
    model = LogisticRegression(solver="lbfgs", max_iter=1000)
    model.fit(X, y_bin)
    b0 = float(model.intercept_[0])
    b1 = float(model.coef_[0][0])

    # Predicciones
    y_prob = model.predict_proba(X)[:, 1]
    y_pred = (y_prob >= 0.5).astype(int)

    # Métricas
    acc  = accuracy_score(y_bin, y_pred)
    prec = precision_score(y_bin, y_pred, zero_division=0)
    rec  = recall_score(y_bin, y_pred, zero_division=0)
    f1   = f1_score(y_bin, y_pred, zero_division=0)
    try:
        auc = roc_auc_score(y_bin, y_prob)
    except ValueError:
        auc = float("nan")
    cm = confusion_matrix(y_bin, y_pred, labels=[0, 1])
    TN, FP, FN, TP = cm.ravel() if cm.size == 4 else (0, 0, 0, 0)

    # Estadísticos asintóticos (z, p, OR)
    p_hat = y_prob
    W = p_hat * (1 - p_hat)
    try:
        XtWX = (X * W[:, None]).T @ X
        XtWX = np.array([[W.sum(), (W * x).sum()],
                         [(W * x).sum(), (W * x * x).sum()]])
        cov = np.linalg.inv(XtWX)
        se = np.sqrt(np.diag(cov))
    except np.linalg.LinAlgError:
        se = np.full(2, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        z_val = np.array([b0, b1]) / se
    p_val = 2.0 * st.norm.sf(np.abs(z_val))
    OR = np.exp([b0, b1])

    # Curva sigmoide para el plot
    xs = np.linspace(x.min(), x.max(), 300)
    ys_sig = 1.0 / (1.0 + np.exp(-(b0 + b1 * xs)))

    # Guardar en curva_regresion (con extras para replot)
    idx = np.argsort(x)
    curva_regresion = {
        "x": list(map(float, xs)),
        "y": list(map(float, ys_sig)),
        "tipo": f"Logística · umbral: {modo}",
        "params": f"P(y=1) = 1 / (1 + e^−({b1:.6f}·x + {b0:.6f}))",
        "r_squared": float(auc),          # usamos AUC como "bondad"
        "es_logistica": True,
        "puntos_binarios": [(float(xi), int(ybi)) for xi, ybi in zip(x, y_bin)],
        "umbral_y": 0.5,
    }

    # Reporte
    umbral_txt = (f"{umbral_usado:.6f} ({modo})"
                  if umbral_usado is not None else modo)

    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN LOGÍSTICA
# ═══════════════════════════════════════════
# Modelo : {curva_regresion['params']}
# Binarización : {umbral_txt}
# n = {n}    n(0) = {int((y_bin==0).sum())}    n(1) = {int((y_bin==1).sum())}
# ─── Métricas de clasificación ──────────────
# Accuracy  = {acc:.4f}
# Precisión = {prec:.4f}
# Recall    = {rec:.4f}
# F1        = {f1:.4f}
# AUC       = {auc:.4f}
# ─── Matriz de confusión ────────────────────
#              Pred 0    Pred 1
#   Real 0    {TN:7d}   {FP:7d}
#   Real 1    {FN:7d}   {TP:7d}
# ─── Coeficientes ───────────────────────────
#        β           SE         z          p          OR (e^β)
# b0 {b0:11.6f} {se[0]:10.6f} {z_val[0]:9.3f} {p_val[0]:10.3e}  {OR[0]:.6f}
# b1 {b1:11.6f} {se[1]:10.6f} {z_val[1]:9.3f} {p_val[1]:10.3e}  {OR[1]:.6f}
# ─── Nota ───────────────────────────────────
# OR = odds ratio: cuánto se multiplican las probabilidades
# de y=1 por cada unidad de x. OR>1 aumenta, OR<1 reduce.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def _ajustar_ols_columnas(x, y, indices):
    n = len(x)
    cols = [np.ones(n)] + [x ** k for k in indices]
    X = np.column_stack(cols)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    y_hat = X @ beta
    ss_res = float(((y - y_hat) ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    k_params = len(indices) + 1
    dof = n - k_params
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / dof if dof > 0 else float("nan")
    rmse = float(np.sqrt(ss_res / n))

    # AIC/BIC (residuos gaussianos)
    # Tratar como "ajuste perfecto" si ss_res es despreciable frente a ss_tot.
    ss_res_efectivo = ss_res
    if ss_tot > 0 and ss_res < 1e-10 * ss_tot:
        ss_res_efectivo = 0.0
    if ss_res_efectivo > 0:
        ll = n * np.log(ss_res_efectivo / n) + n * (1 + np.log(2 * np.pi))
        aic = 2 * k_params - 2 * ll
        bic = k_params * np.log(n) - 2 * ll
    else:
        # Ajuste perfecto: valor muy negativo pero finito, para que el desempate
        # funcione por número de parámetros (menos parámetros = mejor).
        aic = -1e6 + 2 * k_params
        bic = -1e6 + k_params * np.log(n)
    return dict(beta=beta, y_hat=y_hat, r2=r2, r2_adj=r2_adj,
                rmse=rmse, aic=aic, bic=bic, k=k_params, indices=indices)


def reg_stepwise(x, y):
    global curva_regresion

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    g = max(1, int(grado_reg_var.get()))
    direccion = cmb_reg_dir.get().strip()

    if n <= g + 1:
        raise ValueError(f"Se necesitan más de {g+1} puntos para grado {g}.")

    todos = list(range(1, g + 1))
    camino = []   # lista de (paso, accion, variable, AIC)

    if direccion == "Forward":
        actuales = []
        mejor = _ajustar_ols_columnas(x, y, actuales)   # sólo intercepto
        aic_act = mejor["aic"]
        camino.append((0, "inicio", "—", aic_act))
        paso = 1
        mejorando = True
        while mejorando and len(actuales) < g:
            mejorando = False
            candidatos = [v for v in todos if v not in actuales]
            mejor_aic, mejor_var, mejor_modelo = aic_act, None, None
            for v in candidatos:
                prueba = sorted(actuales + [v])
                m = _ajustar_ols_columnas(x, y, prueba)
                if m["aic"] < mejor_aic - 1e-9:
                    mejor_aic, mejor_var, mejor_modelo = m["aic"], v, m
            if mejor_var is not None:
                actuales = sorted(actuales + [mejor_var])
                aic_act = mejor_aic
                mejor = mejor_modelo
                camino.append((paso, "+", f"x^{mejor_var}", aic_act))
                paso += 1
                mejorando = True
    else:  # Backward
        actuales = todos[:]
        mejor = _ajustar_ols_columnas(x, y, actuales)
        aic_act = mejor["aic"]
        camino.append((0, "inicio", "todas", aic_act))
        paso = 1
        mejorando = True
        while mejorando and len(actuales) > 0:
            mejorando = False
            mejor_aic, mejor_var, mejor_modelo = aic_act, None, None
            for v in actuales:
                prueba = [u for u in actuales if u != v]
                m = _ajustar_ols_columnas(x, y, prueba)
                if m["aic"] < mejor_aic - 1e-9:
                    mejor_aic, mejor_var, mejor_modelo = m["aic"], v, m
            if mejor_var is not None:
                actuales = [u for u in actuales if u != mejor_var]
                aic_act = mejor_aic
                mejor = mejor_modelo
                camino.append((paso, "−", f"x^{mejor_var}", aic_act))
                paso += 1
                mejorando = True

    # Modelo final
    beta = mejor["beta"]
    indices = mejor["indices"]
    y_hat = mejor["y_hat"]
    r2 = mejor["r2"]; r2_adj = mejor["r2_adj"]; rmse = mejor["rmse"]
    aic = mejor["aic"]; bic = mejor["bic"]

    # Ecuación
    terminos = [f"{beta[0]:.6f}"]
    for j, k in enumerate(indices, start=1):
        c = beta[j]
        signo = "+" if c >= 0 else "−"
        pot = "x" if k == 1 else f"x^{k}"
        terminos.append(f"{signo} {abs(c):.6f}·{pot}")
    params = "y = " + " ".join(terminos) if len(terminos) > 1 else f"y = {beta[0]:.6f}"

    idx = np.argsort(x)
    curva_regresion = {
        "x": list(map(float, x[idx])),
        "y": list(map(float, np.asarray(r["y_hat"])[idx])),
        "tipo": f"Stepwise {direccion} (R²={r2:.3f})",
        "params": params,
        "r_squared": float(r2),
    }

    # Camino de selección
    lineas_camino = []
    for (paso_i, accion, var, a) in camino:
        if paso_i == 0:
            lineas_camino.append(f"# Paso 0   inicio       {var:<10}  AIC = {_fmt_aic(a)}")
        else:
            lineas_camino.append(f"# Paso {paso_i:<2}  {accion} {var:<10}  AIC = {_fmt_aic(a)}")

    # Tabla de coeficientes finales
    nombres = ["b0"] + [("x" if k == 1 else f"x^{k}") for k in indices]
    filas = [f"# {nombres[j]:<6} {beta[j]:10.6f}" for j in range(len(beta))]

    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN STEPWISE ({direccion})
# ═══════════════════════════════════════════
# Ecuación : {params}
# Grado máx = {g}
# Variables seleccionadas : {", ".join(('x' if k==1 else f'x^{k}') for k in indices) or 'ninguna'}
# n        = {n}
# R²       = {r2:.6f}
# R² adj   = {r2_adj:.6f}
# RMSE     = {rmse:.6f}
# AIC      = {_fmt_aic(aic)}
# BIC      = {_fmt_aic(bic)}
# ─── Camino de selección (criterio AIC) ─────
{chr(10).join(lineas_camino)}
# ─── Coeficientes finales ───────────────────
{chr(10).join(filas)}
# ─── Nota ───────────────────────────────────
# AIC penaliza complejidad: menor AIC = mejor balance
# ajuste/complejidad. Cada paso añade (Forward) o quita
# (Backward) la variable que más reduce el AIC.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def reg_multiple(x, y):
    global curva_regresion
    from scipy import stats as st

    # 1) Intentar modo múltiple desde la casilla
    X_mat, y_vec, nombres = _parsear_casilla_multicol()

    if X_mat is None or X_mat.shape[1] < 2:
        # Fallback: usar sólo x, y del despachador (modo 2 columnas)
        X_mat = np.asarray(x, float).reshape(-1, 1)
        y_vec = np.asarray(y, float)
        nombres = ["X1", "y"]
        messagebox.showinfo(
            "Aviso",
            "Modo Múltiple necesita ≥3 columnas en la casilla (X1 … Xp, y).\n"
            "Se ajustará con una sola variable (equivale a OLS simple)."
        )

    n, p = X_mat.shape
    if n <= p + 1:
        raise ValueError(
            f"Se necesitan más de {p+1} filas para {p} predictores."
        )

    # 2) Ajuste OLS
    X = np.column_stack([np.ones(n), X_mat])
    beta, *_ = np.linalg.lstsq(X, y_vec, rcond=None)
    y_hat = X @ beta

    resid = y_vec - y_hat
    ss_res = float(resid @ resid)
    ss_tot = float(((y_vec - y_vec.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    dof = n - (p + 1)
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / dof if dof > 0 else float("nan")
    rmse = float(np.sqrt(ss_res / n))
    sigma2 = ss_res / dof if dof > 0 else float("nan")

    # 3) Covarianza de coeficientes y estadísticos
    try:
        cov = sigma2 * np.linalg.inv(X.T @ X)
        se = np.sqrt(np.diag(cov))
    except np.linalg.LinAlgError:
        se = np.full(p + 1, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        t_val = beta / se
    p_val = 2.0 * st.t.sf(np.abs(t_val), dof) if dof > 0 else np.full(p + 1, np.nan)
    t_crit = st.t.ppf(0.975, dof) if dof > 0 else float("nan")
    ic_lo = beta - t_crit * se
    ic_hi = beta + t_crit * se

    # 4) F global
    if dof > 0 and ss_tot > 0:
        F = ((ss_tot - ss_res) / p) / (ss_res / dof)
        pF = st.f.sf(F, p, dof)
    else:
        F, pF = float("nan"), float("nan")

    # 5) AIC / BIC
    k = p + 1
    ss_res_ef = ss_res if ss_res > 1e-10 * ss_tot else 0.0
    if ss_res_ef > 0:
        ll = n * np.log(ss_res_ef / n) + n * (1 + np.log(2 * np.pi))
        aic = 2 * k - 2 * ll
        bic = k * np.log(n) - 2 * ll
    else:
        aic = -1e6 + 2 * k
        bic = -1e6 + k * np.log(n)

    # 6) VIF (multicolinealidad) — excluye intercepto
    vif = []
    for j in range(p):
        otros = [i for i in range(p) if i != j]
        if not otros:
            vif.append(1.0)
            continue
        Xj = X_mat[:, otros]
        Xj1 = np.column_stack([np.ones(n), Xj])
        bj, *_ = np.linalg.lstsq(Xj1, X_mat[:, j], rcond=None)
        rj = X_mat[:, j] - Xj1 @ bj
        ss_r = float(rj @ rj)
        ss_t = float(((X_mat[:, j] - X_mat[:, j].mean()) ** 2).sum())
        r2j = 1.0 - ss_r / ss_t if ss_t > 0 else 0.0
        vif.append(1.0 / (1.0 - r2j) if r2j < 1.0 else float("inf"))

    # 7) Ecuación
    terminos = [f"{beta[0]:.6f}"]
    for j in range(p):
        c = beta[j + 1]
        signo = "+" if c >= 0 else "−"
        terminos.append(f"{signo} {abs(c):.6f}·{nombres[j]}")
    params = "y = " + " ".join(terminos)

    # 8) Gráfico: y_real vs y_predicho + diagonal y=x
    #    Se dibuja como una "curva" en el plot usando (x_plot, y_plot)
    #    = (y_hat, y_real) — la diagonal de referencia la añadimos en replot.
    idx = np.argsort(x)
    curva_regresion = {
        "x": list(map(float, y_hat)),          # eje X = predicho
        "y": list(map(float, y_vec)),          # eje Y = real
        "tipo": "Múltiple OLS · y real vs y predicho",
        "params": params,
        "r_squared": float(r2),
        "es_multiple": True,                    # ← marca para replot
        "es_scatter": True,                     # ← replot debe pintar scatter, no línea
        "y_pred": list(map(float, y_hat)),
        "y_real": list(map(float, y_vec)),
    }

    # 9) Reporte
    filas = []
    nombres_coef = ["b0"] + nombres[:-1]
    for j in range(p + 1):
        filas.append(
            f"# {nombres_coef[j]:<6} {beta[j]:10.6f} {se[j]:10.6f} "
            f"{t_val[j]:9.3f} {p_val[j]:10.3e} "
            f"[{ic_lo[j]:.4f}, {ic_hi[j]:.4f}]"
        )

    filas_vif = []
    for j in range(p):
        v = vif[j]
        vtxt = "∞" if np.isinf(v) else f"{v:.3f}"
        alerta = "  ⚠ colinealidad alta" if v > 10 else ""
        filas_vif.append(f"# {nombres[j]:<6} VIF = {vtxt}{alerta}")

    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN LINEAL MÚLTIPLE (OLS)
# ═══════════════════════════════════════════
# Ecuación : {params}
# n        = {n}    predictores = {p}
# R²       = {r2:.6f}
# R² adj   = {r2_adj:.6f}
# RMSE     = {rmse:.6f}
# F({p},{dof}) = {F:.4f}   p = {pF:.3e}
# AIC      = {_fmt_aic(aic)}
# BIC      = {_fmt_aic(bic)}
# ─── Coeficientes ───────────────────────────
#        β          SE         t          p          IC95% [lo, hi]
{chr(10).join(filas)}
# ─── Multicolinealidad (VIF) ────────────────
{chr(10).join(filas_vif)}
# ─── Nota ───────────────────────────────────
# VIF > 10 indica colinealidad alta entre predictores.
# En el plot: y real vs y predicho (ideal = diagonal).
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def reg_bayesiana(x, y):
    global curva_regresion
    from sklearn.linear_model import BayesianRidge
    from sklearn.preprocessing import StandardScaler

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 5:
        raise ValueError("Se necesitan al menos 5 puntos para Bayesiana.")

    # Estandarizar X (no y) para estabilidad numérica
    scaler = StandardScaler(with_mean=True, with_std=True)
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    model = BayesianRidge(
        compute_score=True,
        max_iter=500,
        tol=1e-6,
    )
    model.fit(Xs, y)
    y_hat = model.predict(Xs)

    # Coeficientes en escala original
    coef_std = model.coef_[0]
    coef_orig = coef_std / scaler.scale_[0]
    b0_orig = float(model.intercept_ - coef_orig * scaler.mean_[0])

    # Incertidumbre de los coeficientes (varianza posterior)
    # model.coef_ ~ N(media, sigma2) donde sigma2 = 1/lambda_post
    # Usamos la traza de la covarianza posterior si está disponible.
    # BayesianRidge NO expone la covarianza directamente; aproximamos con
    # la varianza del coeficiente estandarizado dividida por scale^2.
    # (Aproximación estándar; para exactitud total haría falta la Hessiana.)
    try:
        cov_post = np.linalg.inv(model.sigma_ * 0)  # placeholder
    except Exception:
        pass

    # Intervalo creíble del 95% (aproximación normal asintótica)
    # desviación estándar del coef estandarizado ≈ sqrt(1 / (alpha * ||X||^2))
    alpha_post = float(model.alpha_)   # precisión del ruido
    lambda_post = float(model.lambda_) # precisión de los coeficientes
    # Aproximación de la varianza de β_j: 1 / lambda_post (posterior)
    sigma_beta = np.sqrt(1.0 / lambda_post) if lambda_post > 0 else float("nan")
    sigma_beta_orig = sigma_beta / scaler.scale_[0]
    z95 = 1.959964
    ic_lo = coef_orig - z95 * sigma_beta_orig
    ic_hi = coef_orig + z95 * sigma_beta_orig

    # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.linear_model import BayesianRidge

        pipe_cv = make_pipeline(
            StandardScaler(),
            BayesianRidge(compute_score=True, max_iter=500, tol=1e-6)
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    # Métricas
    resid = y - y_hat
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    dof = n - 2
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / dof if dof > 0 else float("nan")
    rmse = float(np.sqrt(ss_res / n))

    # AIC/BIC (aproximados)
    k = 2
    if ss_res > 1e-10 * ss_tot if ss_tot > 0 else False:
        ll = n * np.log(ss_res / n) + n * (1 + np.log(2 * np.pi))
        aic = 2 * k - 2 * ll
        bic = k * np.log(n) - 2 * ll
    else:
        aic = -1e6 + 2 * k
        bic = -1e6 + k * np.log(n)

    # Banda de incertidumbre (percentiles de la predicción)
    # Aproximación: y ± z95 * sqrt(sigma2_ruido + varianza_coef * x²)
    sigma2_ruido = 1.0 / alpha_post if alpha_post > 0 else 0.0
    xs = np.linspace(x.min(), x.max(), 300)
    xs_std = (xs - scaler.mean_[0]) / scaler.scale_[0]
    y_sig = b0_orig + coef_orig * xs
    # varianza de la predicción: ruido + varianza del coef
    var_pred = sigma2_ruido + (sigma_beta_orig * xs) ** 2
    y_lo = y_sig - z95 * np.sqrt(np.maximum(var_pred, 0))
    y_hi = y_sig + z95 * np.sqrt(np.maximum(var_pred, 0))

    # Ecuación
    signo = "+" if coef_orig >= 0 else "−"
    params = f"y = {b0_orig:.6f} {signo} {abs(coef_orig):.6f}·x"

    # Guardar
    idx = np.argsort(xs)
    curva_regresion = {
        "x": list(map(float, xs[idx])),
        "y": list(map(float, y_sig[idx])),
        "tipo": "Bayesiana (Bayesian Ridge)",
        "params": params,
        "r_squared": float(r2),
        "es_bayesiana": True,
        "y_lo": list(map(float, y_lo[idx])),
        "y_hi": list(map(float, y_hi[idx])),
        "hiperparams": {"alpha": alpha_post, "lambda": lambda_post},
    }

    # Reporte
    def _fmt_ic(lo, hi):
        return f"[{lo:.6f}, {hi:.6f}]"

    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN BAYESIANA (Bayesian Ridge)
# ═══════════════════════════════════════════
# Ecuación : {params}
# n        = {n}
# R²       = {r2:.6f}
# R² adj   = {r2_adj:.6f}
# RMSE     = {rmse:.6f}
# AIC      = {_fmt_aic(aic)}
# BIC      = {_fmt_aic(bic)}
{cv_msg}# ─── Hiperparámetros aprendidos ─────────────
# α (precisión del ruido)       = {alpha_post:.6f}
# λ (precisión de coeficientes) = {lambda_post:.6f}
# σ² ruido = {sigma2_ruido:.6f}
# ─── Coeficientes (posterior) ──────────────
#        media          σ         IC95% creíble
# b0 {b0_orig:11.6f} {sigma_beta_orig:10.6f}  {_fmt_ic(b0_orig - z95*sigma_beta_orig, b0_orig + z95*sigma_beta_orig)}
# x  {coef_orig:11.6f} {sigma_beta_orig:10.6f}  {_fmt_ic(ic_lo, ic_hi)}
# ─── Nota ───────────────────────────────────
# Intervalo creíble: con 95% de probabilidad, el
# coeficiente verdadero está dentro del rango.
# La banda gris en el plot muestra esta incertidumbre.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def _fronteras_de_clase(model, scaler, x_min, x_max, n_grid=300):
    xs = np.linspace(x_min, x_max, n_grid)
    Xs = scaler.transform(xs.reshape(-1, 1))
    preds = model.predict(Xs)
    fronteras = []
    for i in range(1, len(preds)):
        if preds[i] != preds[i-1]:
            # Punto medio entre xs[i-1] y xs[i]
            fronteras.append(float((xs[i-1] + xs[i]) / 2.0))
    return fronteras

def reg_gpr(x, y):
    global curva_regresion
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import RBF, Matern, RationalQuadratic
    from sklearn.preprocessing import StandardScaler

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 5:
        raise ValueError("Se necesitan al menos 5 puntos para GPR.")

    kernel_nombre = kernel_gpr_var.get().strip() or "RBF"
    alpha = float(alpha_gpr_var.get())
    if alpha < 0:
        raise ValueError("Ruido α debe ser ≥ 0.")

    # Estandarizar X (crítico para kernels)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    # Construir kernel
    if kernel_nombre == "RBF":
        kernel = 1.0 * RBF(length_scale=1.0, length_scale_bounds=(1e-2, 1e2))
    elif kernel_nombre == "Matern":
        kernel = 1.0 * Matern(length_scale=1.0, length_scale_bounds=(1e-2, 1e2), nu=1.5)
    elif kernel_nombre == "RationalQuadratic":
        kernel = 1.0 * RationalQuadratic(length_scale=1.0, alpha=0.1,
                                          alpha_bounds=(1e-5, 1e15))
    else:
        raise ValueError(f"Kernel '{kernel_nombre}' no soportado.")

    # Ajustar GPR (n_restarts_optimizer para evitar óptimos locales)
    model = GaussianProcessRegressor(
        kernel=kernel,
        alpha=alpha,
        n_restarts_optimizer=3,
        normalize_y=True,
        random_state=42,
    )
    model.fit(Xs, y)

    # Predicciones en los datos de entrenamiento
    y_hat, y_std = model.predict(Xs, return_std=True)

    # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.gaussian_process import GaussianProcessRegressor
        from sklearn.gaussian_process.kernels import RBF, Matern, RationalQuadratic

        # Reconstruir el kernel (mismo que el modelo principal)
        if kernel_nombre == "RBF":
            kernel_cv = 1.0 * RBF(length_scale=1.0, length_scale_bounds=(1e-2, 1e2))
        elif kernel_nombre == "Matern":
            kernel_cv = 1.0 * Matern(length_scale=1.0, length_scale_bounds=(1e-2, 1e2), nu=1.5)
        elif kernel_nombre == "RationalQuadratic":
            kernel_cv = 1.0 * RationalQuadratic(length_scale=1.0, alpha=0.1,
                                                alpha_bounds=(1e-5, 1e15))
        else:
            kernel_cv = 1.0 * RBF(length_scale=1.0, length_scale_bounds=(1e-2, 1e2))

        pipe_cv = make_pipeline(
            StandardScaler(),
            GaussianProcessRegressor(
                kernel=kernel_cv,
                alpha=alpha,
                n_restarts_optimizer=1,  # 1 en CV (más rápido)
                normalize_y=True,
                random_state=42,
            )
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    # Métricas
    resid = y - y_hat
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    dof = n - 2   # aproximación (GPR no tiene dof clásico)
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / dof if dof > 0 else float("nan")
    rmse = float(np.sqrt(ss_res / n))

    # AIC/BIC aproximados
    ss_res_ef = ss_res if (ss_tot > 0 and ss_res > 1e-10 * ss_tot) else 0.0
    if ss_res_ef > 0:
        ll = n * np.log(ss_res_ef / n) + n * (1 + np.log(2 * np.pi))
        aic = 2 * 2 - 2 * ll
        bic = 2 * np.log(n) - 2 * ll
    else:
        aic = -1e6 + 4
        bic = -1e6 + 2 * np.log(n)

    # Curva suave para el plot + banda de incertidumbre
    xs = np.linspace(x.min(), x.max(), 300)
    xs_std = scaler.transform(xs.reshape(-1, 1))
    ys_mean, ys_std = model.predict(xs_std, return_std=True)
    ys_lo = ys_mean - 1.96 * ys_std
    ys_hi = ys_mean + 1.96 * ys_std

    # Guardar
    idx = np.argsort(xs)
    curva_regresion = {
        "x": list(map(float, xs[idx])),
        "y": list(map(float, ys_mean[idx])),
        "tipo": f"GPR (kernel={kernel_nombre}, α={alpha:g})",
        "params": f"GPR con kernel {kernel_nombre} (media + incertidumbre)",
        "r_squared": float(r2),
        "es_gpr": True,
        "y_lo": list(map(float, ys_lo[idx])),
        "y_hi": list(map(float, ys_hi[idx])),
    }

    # Reporte
    kernel_opt = str(model.kernel_)
    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN GPR (Gaussian Process Regression)
# ═══════════════════════════════════════════
# Modelo : {curva_regresion['params']}
# Kernel = {kernel_nombre}
# Kernel óptimo (aprendido) = {kernel_opt}
# Ruido α = {alpha:g}
# n      = {n}
# R²     = {r2:.6f}
# R² adj = {r2_adj:.6f}   (aprox., GPR no tiene dof clásico)
# RMSE   = {rmse:.6f}
# AIC    = {_fmt_aic(aic)}   (aprox.)
# BIC    = {_fmt_aic(bic)}   (aprox.)
{cv_msg}# ─── Nota ───────────────────────────────────
# GPR es un método bayesiano no paramétrico: define
# una distribución sobre funciones. La predicción es
# la media de esa distribución, y la banda gris es
# la incertidumbre (IC 95%).
# La banda se ensancha donde hay pocos datos o
# cerca de los bordes → ¡información valiosa!
# Kernel RBF → funciones muy suaves.
# Kernel Matern → funciones menos suaves (más flexibles).
# Ruido α → varianza del ruido en los datos.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def reg_mlp(x, y):
    global curva_regresion
    from sklearn.neural_network import MLPRegressor
    from sklearn.preprocessing import StandardScaler

    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 10:
        raise ValueError("Se necesitan al menos 10 puntos para MLP.")

    # Parsear capas ocultas: "10" -> (10,), "20,10" -> (20, 10)
    try:
        capas_txt = hidden_layers_mlpreg_var.get().strip() 
        hidden_layers = tuple(int(s.strip()) for s in capas_txt.split(",") if s.strip())
        if not hidden_layers:
            raise ValueError
    except Exception:
        raise ValueError(
            "Capas debe ser '10' o '20,10' (números separados por coma)."
        )

    activation = activation_mlpreg_var.get().strip() or "relu"
    alpha = float(alpha_mlpreg_var.get())
    if alpha < 0:
        raise ValueError("α debe ser ≥ 0.")

    # Estandarizar X (crítico para MLP)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    model = MLPRegressor(
        hidden_layer_sizes=hidden_layers,
        activation=activation,
        alpha=alpha,
        max_iter=2000,
        random_state=42,
    )
    model.fit(Xs, y)
    y_hat = model.predict(Xs)

     # ── CV 5-fold (opcional) ──
    cv_msg = ""
    if cv_reg_var.get():
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.neural_network import MLPRegressor

        pipe_cv = make_pipeline(
            StandardScaler(),
            MLPRegressor(
                hidden_layer_sizes=hidden_layers,
                activation=activation,
                alpha=alpha,
                max_iter=2000,
                random_state=42,
            )
        )
        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipe_cv, x.reshape(-1, 1), y,
                                 cv=cv, scoring="neg_mean_squared_error")
        mse_scores = -scores
        cv_msg = (f"# CV 5-fold MSE = {mse_scores.mean():.6f} "
                  f"± {mse_scores.std():.6f}\n")
    
    # Métricas
    resid = y - y_hat
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    dof = n - 2   # aproximación (MLP no tiene dof clásico)
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / dof if dof > 0 else float("nan")
    rmse = float(np.sqrt(ss_res / n))

    # AIC/BIC aproximados
    ss_res_ef = ss_res if (ss_tot > 0 and ss_res > 1e-10 * ss_tot) else 0.0
    if ss_res_ef > 0:
        ll = n * np.log(ss_res_ef / n) + n * (1 + np.log(2 * np.pi))
        aic = 2 * 2 - 2 * ll
        bic = 2 * np.log(n) - 2 * ll
    else:
        aic = -1e6 + 4
        bic = -1e6 + 2 * np.log(n)

    # Curva suave para el plot
    xs = np.linspace(x.min(), x.max(), 300)
    xs_std = scaler.transform(xs.reshape(-1, 1))
    ys = model.predict(xs_std)

    # Guardar
    idx = np.argsort(xs)
    curva_regresion = {
        "x": list(map(float, xs[idx])),
        "y": list(map(float, ys[idx])),
        "tipo": f"MLP (capas={hidden_layers}, act={activation}, α={alpha:g})",
        "params": f"MLP con capas {hidden_layers} (no tiene forma explícita)",
        "r_squared": float(r2),
        "es_mlp_reg": True,
    }

    # Reporte
    convergio = model.n_iter_ < 2000
    conv_txt = (f"# Iteraciones = {model.n_iter_}  (convergió ✅)"
                if convergio else
                f"# Iteraciones = {model.n_iter_}  (⚠️ no convergió)")

    rep = f"""
# ═══════════════════════════════════════════
# 📈 REGRESIÓN MLP (Multi-Layer Perceptron)
# ═══════════════════════════════════════════
# Modelo : {curva_regresion['params']}
# Capas ocultas = {hidden_layers}    Activación = {activation}
# α (L2) = {alpha:g}
{conv_txt}
# n      = {n}
# R²     = {r2:.6f}
# R² adj = {r2_adj:.6f}   (aprox., MLP no tiene dof clásico)
# RMSE   = {rmse:.6f}
# AIC    = {_fmt_aic(aic)}   (aprox.)
# BIC    = {_fmt_aic(bic)}   (aprox.)
{cv_msg}# ─── Nota ───────────────────────────────────
# MLPRegressor es una red neuronal con capas ocultas
# totalmente conectadas. Con suficientes neuronas y
# datos, puede aproximar cualquier función.
# Capas = "10" (una capa) o "20,10" (dos capas).
# Activación: relu (rápida), tanh (suave), logistic.
# α regula la complejidad (más α = más regularización).
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

# ======================================================================================== tests

def _parsear_casilla_datos():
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

def _parsear_casilla_multicol():
    """
    Lee la casilla de datos y devuelve (X, y, nombres) donde:
      - X: ndarray (n, p) con las p primeras columnas
      - y: ndarray (n,)   con la última columna
      - nombres: lista de nombres de columnas ["X1", ..., "Xp", "y"]
    Devuelve (None, None, None) si hay error o menos de 3 columnas.
    Usa el mismo criterio que _parsear_casilla_datos: reemplaza , y ; por espacio.
    """
    try:
        texto = casilla_datos.get("1.0", tk.END).strip()
        if not texto:
            return None, None, None
        filas = []
        for linea in texto.splitlines():
            linea = linea.strip()
            if not linea or linea.startswith("#"):
                continue
            partes = linea.replace(",", " ").replace(";", " ").split()
            if len(partes) < 3:
                return None, None, None
            filas.append([float(p) for p in partes])
        if not filas:
            return None, None, None
        ncols = len(filas[0])
        if any(len(f) != ncols for f in filas):
            raise ValueError("Todas las filas deben tener el mismo número de columnas.")
        arr = np.asarray(filas, dtype=float)
        X = arr[:, :-1]
        y = arr[:, -1]
        nombres = [f"X{i+1}" for i in range(X.shape[1])] + ["y"]
        return X, y, nombres
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo parsear la matriz:\n{e}")
        return None, None, None
    
def _reporte_test(titulo, lineas, alpha=None):
    """Escribe un reporte uniforme en casilla_comnt."""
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
    casilla_comnt.insert(tk.END, reporte)
    casilla_comnt.see(tk.END)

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
    lbl_archivo_actual.config(text= "Datos", font=("Arial",8))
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
    lbl_archivo_actual.config(text= "Datos", font=("Arial",8))
#    lbl_archivo_actual.config(text= "Datos", font=("Arial",8))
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
    tipo = cmb_tests.get()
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

    tk.Label(dlg, text="Valor de μ₀ (media hipotética):", font=fnt).pack(padx=12, pady=(12, 4))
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
    lbl_archivo_actual.config(text= "Datos", font=("Arial",8))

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
    lbl_archivo_actual.config(text= "Datos", font=("Arial",8))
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
    tipo = cmb_tests.get()
    if tipo == " Test":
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
    if   tipo == "Saphiro-Wilk":  tst_SW(ys, alpha=alpha)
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
    """Exporta todos los reportes de test acumulados en casilla_comnt
    a un archivo .txt, o solo los tests si el usuario lo prefiere."""
    contenido = casilla_comnt.get("1.0", tk.END).strip()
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
    lbl_archivo_actual.config(text= "Datos", font=("Arial",8))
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
    
def _actualizar_mnu_guardar():
    estado_datos = "normal" if casilla_datos.get("1.0", tk.END).strip() else "disabled"
    estado_suav  = "normal" if curvas_suavizadas else "disabled"
    estado_tests = "normal" if casilla_comnt.get("1.0", tk.END).strip() else "disabled"

    mnu_guardar.entryconfig("Guardar datos crudos",       state=estado_datos)
    mnu_guardar.entryconfig("Guardar suavizados",         state=estado_suav)
    mnu_guardar.entryconfig("Exportar reportes de tests", state=estado_tests)

    mnu_guardar.config(postcommand=_actualizar_mnu_guardar)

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
    casilla_comnt.insert(tk.END, "\n" + bloque + "\n")
    casilla_comnt.see(tk.END)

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

# ======================================================================================== Funciónes

def cmd_genfnc():
    global generando, frm, frq
    if ser is None or not ser.is_open:
        messagebox.showwarning("Aviso", "Conecta ESP32.")
        return
    try:
        frq = float(spn_onda.get())
        frm = str(cmb_onda.get())
        if frq < 0 or frq > 312:
            raise ValueError
    except ValueError:
        messagebox.showerror( "Aviso", " Frecuencia =[0,312] ")
        generando = False
        return
    if frq == 0:
        cmb_onda.set(" Señal")
    sndcmd(f"GENFNC:{frm},{frq}")

# ======================================================================================== plott this

def cmd_graficar_desde_casilla():
    contenido = casilla_datos.get("1.0", tk.END).strip()
    if not contenido:
        return
    datos = []     # Parsear líneas: acepta "x y", "x,y", "x;y", "x\ty"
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

    base_nombre = f"editado_{datetime.now().strftime('%H%M%S')}"
    nombre = base_nombre
    contador = 1
    nombres_existentes = {c["nombre"] for c in curvas_cargadas}
    while nombre in nombres_existentes:
        contador += 1
        nombre = f"{base_nombre}_{contador}"
    color = PALETA[len(curvas_cargadas) % len(PALETA)]
    curvas_editadas.append({"nombre": nombre, "x": [p[0] for p in datos], "y": [p[1] for p in datos], "color": color})
    
    global datos_x_orig, datos_y_orig
    datos_x_orig = [p[0] for p in datos]
    datos_y_orig = [p[1] for p in datos]    
    lbl_archivo_actual.config(text=" Datos ", font=("Arial", 10, "bold"))
    _marcar_cambio()
    replot()
    messagebox.showinfo("Listo", f"Curva '{nombre}' graficada con {len(datos)} puntos.")

def cmd_xpotTeX():
    casilla_comnt.insert(tk.END, TeXa + casilla_datos.get("1.0", tk.END).strip() + TeXb)
    casilla_comnt.see(tk.END)

TeXa = r"""\documentclass[margin=1pt]{standalone}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18, width=10cm, height=6.18cm}
\usepackage{xcolor}
\begin{document}
\begin{tikzpicture}
\begin{axis}
[ xlabel= tiempo (s), ylabel= $f(t)$ ]
\addplot [] {
"""

TeXb = r"""
};
\end{axis}
\end{tikzpicture}
\end{document}"""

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

# ===================================================================================== Clasificación

def aplicar_clasificacion():
    metodo = cmb_clf.get().strip()
    if metodo in ("", "Método"): 
        return
    if not datos_x_orig or not datos_y_orig:
        messagebox.showwarning("Aviso", "Carga datos primero")
        return
    x = np.asarray(datos_x_orig, dtype=float)
    y = np.asarray(datos_y_orig)
    try:
        if   metodo == "KNN":                clf_knn(x, y)
        elif metodo == "Naive Bayes":        clf_naive_bayes(x, y)
        elif metodo == "Decision Tree":      clf_decision_tree(x, y)
        elif metodo == "Random Forest":      clf_random_forest(x, y)
        elif metodo == "SVM":                clf_svm(x, y)
        elif metodo == "LDA":                clf_lda(x, y)
        elif metodo == "QDA":                clf_qda(x, y)
        elif metodo == "Gradient Boosting":  clf_gradient_boosting(x, y)
        elif metodo == "MLP":                clf_mlp(x, y)
        elif metodo == "HistGradientBoosting":clf_hist_gradient_boosting(x, y)
        elif metodo == "XGBoost":            clf_xgboost(x, y)
        else:
            messagebox.showinfo("Aviso", f"'{metodo}' aún no implementado")
    except Exception as e:
        messagebox.showerror("Error", f"Clasificación falló:\n{e}")

def clf_knn(x, y):
    """Clasificador K-Nearest Neighbors."""
    global curva_clasificacion
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import cross_val_score, StratifiedKFold
    from sklearn.metrics import (accuracy_score, precision_score,
                                 recall_score, f1_score,
                                 confusion_matrix, classification_report)

    x = np.asarray(x, float)
    y = np.asarray(y)
    n = len(x)

    # Detectar clases
    clases = np.unique(y)
    n_clases = len(clases)
    if n_clases < 2:
        raise ValueError("Se necesitan al menos 2 clases en y.")
    if n < 5 * n_clases:
        raise ValueError(
            f"Con {n_clases} clases, se recomiendan al menos "
            f"{5*n_clases} puntos (tienes {n})."
        )

    k = max(1, int(k_clf_var.get()))
    if k > n:
        raise ValueError(f"k={k} no puede ser mayor que n={n}.")
    weights = weights_clf_var.get().strip() or "uniform"

    # Estandarizar X (KNN sensible a escala)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    model = KNeighborsClassifier(n_neighbors=k, weights=weights)
    model.fit(Xs, y)
    y_pred = model.predict(Xs)

    # Métricas
    acc = accuracy_score(y, y_pred)
    prec = precision_score(y, y_pred, average="macro", zero_division=0)
    rec = recall_score(y, y_pred, average="macro", zero_division=0)
    f1 = f1_score(y, y_pred, average="macro", zero_division=0)
    cm = confusion_matrix(y, y_pred, labels=clases)

    # Validación cruzada opcional
    cv_score = None
    cv_std = None
    if cv_clf_var.get():
        try:
            cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
            scores = cross_val_score(
                KNeighborsClassifier(n_neighbors=k, weights=weights),
                Xs, y, cv=cv, scoring="accuracy"
            )
            cv_score = float(scores.mean())
            cv_std = float(scores.std())
        except Exception as e:
            cv_score = float("nan")
            cv_std = float("nan")
            messagebox.showwarning("Aviso", f"No se pudo hacer CV:\n{e}")

    fronteras = _fronteras_de_clase(model, scaler, float(x.min()), float(x.max()))
    
    # Guardar para el plot
    curva_clasificacion = {
        "x": list(map(float, x)),
        "y": list(map(float, y)),
        "y_pred": list(map(float, y_pred)),
        "clases": list(map(float, clases)),
        "tipo": f"KNN clasificador (k={k}, pesos={weights})",
        "accuracy": float(acc),
        "es_knn_clf": True,
        "fronteras": fronteras,
    }

    # Reporte
    lineas_cm = []
    encabezado = "Real\\Pred " + " ".join(f"{c:>6}" for c in clases)
    lineas_cm.append(f"# {encabezado}")
    for i, c in enumerate(clases):
        fila = " ".join(f"{cm[i,j]:>6d}" for j in range(n_clases))
        lineas_cm.append(f"# {str(c):>8} {fila}")

    cv_txt = ""
    if cv_score is not None:
        cv_txt = f"# CV 5-fold accuracy = {cv_score:.4f} ± {cv_std:.4f}\n"

    rep = f"""
# ═══════════════════════════════════════════
# 🎯 CLASIFICACIÓN KNN
# ═══════════════════════════════════════════
# Modelo : {curva_clasificacion['tipo']}
# n = {n}    clases = {n_clases} ({', '.join(str(c) for c in clases)})
# ─── Métricas (train) ───────────────────────
# Accuracy  = {acc:.4f}
# Precisión = {prec:.4f}   (macro)
# Recall    = {rec:.4f}   (macro)
# F1        = {f1:.4f}   (macro)
{cv_txt}# ─── Matriz de confusión ────────────────────
{chr(10).join(lineas_cm)}
# ─── Nota ───────────────────────────────────
# KNN clasifica por voto mayoritario de los k vecinos.
# k pequeño → fronteras complejas (sobreajuste).
# k grande  → fronteras suaves (subajuste).
# CV 5-fold da una estimación más honesta del rendimiento.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def clf_naive_bayes(x, y):
    """Clasificador Naive Bayes Gaussiano (1D)."""
    global curva_clasificacion
    from sklearn.naive_bayes import GaussianNB
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import cross_val_score, StratifiedKFold
    from sklearn.metrics import (accuracy_score, precision_score,
                                 recall_score, f1_score,
                                 confusion_matrix)

    x = np.asarray(x, float)
    y = np.asarray(y)
    n = len(x)

    clases = np.unique(y)
    n_clases = len(clases)
    if n_clases < 2:
        raise ValueError("Se necesitan al menos 2 clases en y.")
    if n < 5 * n_clases:
        raise ValueError(
            f"Con {n_clases} clases, se recomiendan al menos "
            f"{5*n_clases} puntos (tienes {n})."
        )

    # Estandarizar X (aunque GaussianNB escala internamente, ayuda con varianzas)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    model = GaussianNB()
    model.fit(Xs, y)
    y_pred = model.predict(Xs)

    # Métricas
    acc = accuracy_score(y, y_pred)
    prec = precision_score(y, y_pred, average="macro", zero_division=0)
    rec = recall_score(y, y_pred, average="macro", zero_division=0)
    f1 = f1_score(y, y_pred, average="macro", zero_division=0)
    cm = confusion_matrix(y, y_pred, labels=clases)

    # Validación cruzada opcional
    cv_score = None
    cv_std = None
    if cv_clf_var.get():
        try:
            cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
            scores = cross_val_score(GaussianNB(), Xs, y, cv=cv, scoring="accuracy")
            cv_score = float(scores.mean())
            cv_std = float(scores.std())
        except Exception as e:
            cv_score = float("nan")
            cv_std = float("nan")
            messagebox.showwarning("Aviso", f"No se pudo hacer CV:\n{e}")

    # Parámetros aprendidos (μ y σ por clase, en escala original)
    # GaussianNB guarda theta_ (medias) y var_ (varianzas) en escala estandarizada
    mu_por_clase = []
    sigma_por_clase = []
    for i, c in enumerate(clases):
        mu_std = model.theta_[i, 0]
        sig_std = np.sqrt(model.var_[i, 0])
        # Des-estandarizar
        mu_orig = mu_std * scaler.scale_[0] + scaler.mean_[0]
        sig_orig = sig_std * scaler.scale_[0]
        mu_por_clase.append(float(mu_orig))
        sigma_por_clase.append(float(sig_orig))

    fronteras = _fronteras_de_clase(model, scaler, float(x.min()), float(x.max()))
    
    # Guardar para el plot
    curva_clasificacion = {
        "x": list(map(float, x[idx])),
        "y": list(map(float, y_hat[idx])),
        "y_pred": list(map(float, y_pred)),
        "clases": list(map(float, clases)),
        "tipo": "Naive Bayes (Gaussian)",
        "accuracy": float(acc),
        "es_nb_clf": True,
        "mu_por_clase": mu_por_clase,
        "sigma_por_clase": sigma_por_clase,
        "fronteras": fronteras,
    }

    # Reporte
    lineas_cm = []
    encabezado = "Real\\Pred " + " ".join(f"{c:>6}" for c in clases)
    lineas_cm.append(f"# {encabezado}")
    for i, c in enumerate(clases):
        fila = " ".join(f"{cm[i,j]:>6d}" for j in range(n_clases))
        lineas_cm.append(f"# {str(c):>8} {fila}")

    lineas_gauss = []
    for i, c in enumerate(clases):
        lineas_gauss.append(
            f"# Clase {c}:  μ = {mu_por_clase[i]:10.6f}   σ = {sigma_por_clase[i]:10.6f}"
        )

    cv_txt = ""
    if cv_score is not None:
        cv_txt = f"# CV 5-fold accuracy = {cv_score:.4f} ± {cv_std:.4f}\n"

    rep = f"""
# ═══════════════════════════════════════════
# 🎯 CLASIFICACIÓN NAIVE BAYES (Gaussian)
# ═══════════════════════════════════════════
# Modelo : {curva_clasificacion['tipo']}
# n = {n}    clases = {n_clases} ({', '.join(str(c) for c in clases)})
# ─── Métricas (train) ───────────────────────
# Accuracy  = {acc:.4f}
# Precisión = {prec:.4f}   (macro)
# Recall    = {rec:.4f}   (macro)
# F1        = {f1:.4f}   (macro)
{cv_txt}# ─── Gaussianas aprendidas por clase ────────
{chr(10).join(lineas_gauss)}
# ─── Matriz de confusión ────────────────────
{chr(10).join(lineas_cm)}
# ─── Nota ───────────────────────────────────
# Naive Bayes asume que cada clase sigue una
# gaussiana N(μ_c, σ_c²) y que las features son
# independientes. Clasifica por P(clase|x) máxima.
# Muy rápido y con pocos datos, pero asume forma
# gaussiana: si las clases no son gaussianas, falla.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def _arbol_a_texto(tree_model, feature_names, class_names):
    """Convierte un árbol de sklearn a texto legible (indentado)."""
    tree = tree_model.tree_
    lineas = []

    def recorrer(node, profundidad=0):
        indent = "  " * profundidad
        if tree.feature[node] != -2:  # -2 = hoja
            nombre = feature_names[tree.feature[node]]
            umbral = tree.threshold[node]
            lineas.append(f"{indent}├─ si {nombre} < {umbral:.4f}:")
            recorrer(tree.children_left[node], profundidad + 1)
            lineas.append(f"{indent}└─ si no:")
            recorrer(tree.children_right[node], profundidad + 1)
        else:
            # Hoja: clase mayoritaria
            valores = tree.value[node][0]
            idx = int(np.argmax(valores))
            clase = class_names[idx]
            n_total = int(valores.sum())
            lineas.append(f"{indent}→ clase {clase}  (n={n_total})")

    recorrer(0)
    return lineas

    x = np.asarray(x, float)
    y = np.asarray(y)
    n = len(x)

    # Extraer umbrales del árbol (en escala original)
    tree = model.tree_
    umbrales_orig = []
    for node in range(tree.node_count):
        if tree.feature[node] != -2:  # nodo interno
            u_std = tree.threshold[node]
            u_orig = u_std * scaler.scale_[0] + scaler.mean_[0]
            umbrales_orig.append(float(u_orig))

    # Guardar para el plot
    curva_clasificacion = {
        "x": list(map(float, x)),
        "y": list(map(float, y)),
        "y_pred": list(map(float, y_pred)),
        "clases": list(map(float, clases)),
        "tipo": f"Decision Tree (prof={depth}, crit={criterion})",
        "accuracy": float(acc),
        "es_tree_clf": True,
        "umbrales": umbrales_orig,
    }

    depth = max(1, int(depth_clf_var.get()))
    criterion = criterion_clf_var.get().strip() or "gini"

    # Estandarizar X (útil aunque los árboles son invariantes a escala;
    # mantiene consistencia con los otros clasificadores)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    model = DecisionTreeClassifier(
        max_depth=depth,
        criterion=criterion,
        random_state=42,
    )
    model.fit(Xs, y)
    y_pred = model.predict(Xs)

    # Métricas
    acc = accuracy_score(y, y_pred)
    prec = precision_score(y, y_pred, average="macro", zero_division=0)
    rec = recall_score(y, y_pred, average="macro", zero_division=0)
    f1 = f1_score(y, y_pred, average="macro", zero_division=0)
    cm = confusion_matrix(y, y_pred, labels=clases)

    # CV opcional
    cv_score = None
    cv_std = None
    if cv_clf_var.get():
        try:
            cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
            scores = cross_val_score(
                DecisionTreeClassifier(max_depth=depth, criterion=criterion, random_state=42),
                Xs, y, cv=cv, scoring="accuracy"
            )
            cv_score = float(scores.mean())
            cv_std = float(scores.std())
        except Exception as e:
            cv_score = float("nan")
            cv_std = float("nan")
            messagebox.showwarning("Aviso", f"No se pudo hacer CV:\n{e}")
 
    # Texto del árbol
    lineas_arbol = _arbol_a_texto(model, ["x"], list(clases))
    profundidad_real = model.get_depth()
    n_hojas = model.get_n_leaves()

    def clf_decision_tree(x, y):
        """Clasificador Decision Tree."""
        global curva_clasificacion
        from sklearn.tree import DecisionTreeClassifier
        from sklearn.preprocessing import StandardScaler
        from sklearn.model_selection import cross_val_score, StratifiedKFold
        from sklearn.metrics import (accuracy_score, precision_score,
                                 recall_score, f1_score,
                                 confusion_matrix)

    fronteras = _fronteras_de_clase(model, scaler, float(x.min()), float(x.max()))
    
    # Guardar para el plot
    curva_clasificacion = {
        "x": list(map(float, x)),
        "y": list(map(float, y)),
        "y_pred": list(map(float, y_pred)),
        "clases": list(map(float, clases)),
        "tipo": f"Decision Tree (prof={depth}, crit={criterion})",
        "accuracy": float(acc),
        "es_tree_clf": True,
        "umbrales": umbrales_orig,
        "fronteras": fronteras,
    }

    # Reporte
    lineas_cm = []
    encabezado = "Real\\Pred " + " ".join(f"{c:>6}" for c in clases)
    lineas_cm.append(f"# {encabezado}")
    for i, c in enumerate(clases):
        fila = " ".join(f"{cm[i,j]:>6d}" for j in range(n_clases))
        lineas_cm.append(f"# {str(c):>8} {fila}")

    cv_txt = ""
    if cv_score is not None:
        cv_txt = f"# CV 5-fold accuracy = {cv_score:.4f} ± {cv_std:.4f}\n"

    rep = f"""
# ═══════════════════════════════════════════
# 🎯 CLASIFICACIÓN DECISION TREE
# ═══════════════════════════════════════════
# Modelo : {curva_clasificacion['tipo']}
# n = {n}    clases = {n_clases} ({', '.join(str(c) for c in clases)})
# Profundidad real = {profundidad_real}    Hojas = {n_hojas}
# ─── Métricas (train) ───────────────────────
# Accuracy  = {acc:.4f}
# Precisión = {prec:.4f}   (macro)
# Recall    = {rec:.4f}   (macro)
# F1        = {f1:.4f}   (macro)
{cv_txt}# ─── Árbol de decisión ──────────────────────
{chr(10).join("# " + l for l in lineas_arbol)}
# ─── Matriz de confusión ────────────────────
{chr(10).join(lineas_cm)}
# ─── Nota ───────────────────────────────────
# El árbol divide el espacio de x con umbrales:
# "si x < u → rama izquierda, si no → derecha".
# Cada hoja es una clase. Profundidad alta → sobreajuste.
# Profundidad baja → subajuste. Criterio gini/entropy
# controla la "impureza" que se minimiza en cada split.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def clf_random_forest(x, y):
    """Clasificador Random Forest."""
    global curva_clasificacion
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import cross_val_score, StratifiedKFold
    from sklearn.metrics import (accuracy_score, precision_score,
                                 recall_score, f1_score,
                                 confusion_matrix)

    x = np.asarray(x, float)
    y = np.asarray(y)
    n = len(x)

    clases = np.unique(y)
    n_clases = len(clases)
    if n_clases < 2:
        raise ValueError("Se necesitan al menos 2 clases en y.")
    if n < 5 * n_clases:
        raise ValueError(
            f"Con {n_clases} clases, se recomiendan al menos "
            f"{5*n_clases} puntos (tienes {n})."
        )

    n_trees = max(10, int(n_estimators_clf_var.get()))
    depth = max(1, int(depth_clf_var.get()))
    criterion = criterion_clf_var.get().strip() or "gini"

    # Estandarizar X
    scaler = StandardScaler()
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    model = RandomForestClassifier(
        n_estimators=n_trees,
        max_depth=depth,
        criterion=criterion,
        random_state=42,
    )
    model.fit(Xs, y)
    y_pred = model.predict(Xs)

    # Métricas
    acc = accuracy_score(y, y_pred)
    prec = precision_score(y, y_pred, average="macro", zero_division=0)
    rec = recall_score(y, y_pred, average="macro", zero_division=0)
    f1 = f1_score(y, y_pred, average="macro", zero_division=0)
    cm = confusion_matrix(y, y_pred, labels=clases)

    # CV opcional
    cv_score = None
    cv_std = None
    if cv_clf_var.get():
        try:
            cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
            scores = cross_val_score(
                RandomForestClassifier(n_estimators=n_trees, max_depth=depth,
                                       criterion=criterion, random_state=42),
                Xs, y, cv=cv, scoring="accuracy"
            )
            cv_score = float(scores.mean())
            cv_std = float(scores.std())
        except Exception as e:
            cv_score = float("nan")
            cv_std = float("nan")
            messagebox.showwarning("Aviso", f"No se pudo hacer CV:\n{e}")

    # Importancia de features (en 1D es trivial, pero es didáctico)
    importancias = model.feature_importances_

    fronteras = _fronteras_de_clase(model, scaler, float(x.min()), float(x.max()))
    
    # Guardar para el plot
    curva_clasificacion = {
        "x": list(map(float, x[idx])),
        "y": list(map(float, np.asarray(r["y_hat"])[idx])),
        "y_pred": list(map(float, y_pred)),
        "clases": list(map(float, clases)),
        "tipo": f"Random Forest (árboles={n_trees}, prof={depth}, crit={criterion})",
        "accuracy": float(acc),
        "es_rf_clf": True,
        "fronteras": fronteras,
    }

    # Reporte
    lineas_cm = []
    encabezado = "Real\\Pred " + " ".join(f"{c:>6}" for c in clases)
    lineas_cm.append(f"# {encabezado}")
    for i, c in enumerate(clases):
        fila = " ".join(f"{cm[i,j]:>6d}" for j in range(n_clases))
        lineas_cm.append(f"# {str(c):>8} {fila}")

    lineas_imp = [f"# x = {importancias[0]:.6f}"]

    cv_txt = ""
    if cv_score is not None:
        cv_txt = f"# CV 5-fold accuracy = {cv_score:.4f} ± {cv_std:.4f}\n"

    rep = f"""
# ═══════════════════════════════════════════
# 🎯 CLASIFICACIÓN RANDOM FOREST
# ═══════════════════════════════════════════
# Modelo : {curva_clasificacion['tipo']}
# n = {n}    clases = {n_clases} ({', '.join(str(c) for c in clases)})
# Árboles = {n_trees}    Profundidad = {depth}    Criterio = {criterion}
# ─── Métricas (train) ───────────────────────
# Accuracy  = {acc:.4f}
# Precisión = {prec:.4f}   (macro)
# Recall    = {rec:.4f}   (macro)
# F1        = {f1:.4f}   (macro)
{cv_txt}# ─── Importancia de features ────────────────
{chr(10).join(lineas_imp)}
# ─── Matriz de confusión ────────────────────
{chr(10).join(lineas_cm)}
# ─── Nota ───────────────────────────────────
# Random Forest entrena muchos árboles con muestras
# aleatorias (bootstrap) y combina sus votos.
# Resultado: más preciso y menos sobreajustado que
# un solo árbol. Más árboles → más estable (y más lento).
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def clf_svm(x, y):
    """Clasificador SVM (Support Vector Machine)."""
    global curva_clasificacion
    from sklearn.svm import SVC
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import cross_val_score, StratifiedKFold
    from sklearn.metrics import (accuracy_score, precision_score,
                                 recall_score, f1_score,
                                 confusion_matrix)

    x = np.asarray(x, float)
    y = np.asarray(y)
    n = len(x)

    clases = np.unique(y)
    n_clases = len(clases)
    if n_clases < 2:
        raise ValueError("Se necesitan al menos 2 clases en y.")
    if n < 5 * n_clases:
        raise ValueError(
            f"Con {n_clases} clases, se recomiendan al menos "
            f"{5*n_clases} puntos (tienes {n})."
        )

    kernel = kernel_svm_clf_var.get().strip() or "rbf"
    C = float(c_svm_clf_var.get())
    if C <= 0:
        raise ValueError("C debe ser > 0.")

    # Estandarizar X (crítico para SVM)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    model = SVC(kernel=kernel, C=C, gamma="scale", probability=False)
    model.fit(Xs, y)
    y_pred = model.predict(Xs)

    # Métricas
    acc = accuracy_score(y, y_pred)
    prec = precision_score(y, y_pred, average="macro", zero_division=0)
    rec = recall_score(y, y_pred, average="macro", zero_division=0)
    f1 = f1_score(y, y_pred, average="macro", zero_division=0)
    cm = confusion_matrix(y, y_pred, labels=clases)

    # CV opcional
    cv_score = None
    cv_std = None
    if cv_clf_var.get():
        try:
            cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
            scores = cross_val_score(
                SVC(kernel=kernel, C=C, gamma="scale"),
                Xs, y, cv=cv, scoring="accuracy"
            )
            cv_score = float(scores.mean())
            cv_std = float(scores.std())
        except Exception as e:
            cv_score = float("nan")
            cv_std = float("nan")
            messagebox.showwarning("Aviso", f"No se pudo hacer CV:\n{e}")

    # Número de vectores de soporte
    n_sv = len(model.support_)

    fronteras = _fronteras_de_clase(model, scaler, float(x.min()), float(x.max()))
    
    # Guardar para el plot
    curva_clasificacion = {
        "x": list(map(float, x)),
        "y": list(map(float, y)),
        "y_pred": list(map(float, y_pred)),
        "clases": list(map(float, clases)),
        "tipo": f"SVM (kernel={kernel}, C={C:g})",
        "accuracy": float(acc),
        "es_svm_clf": True,
        "fronteras": fronteras,
    }

    # Reporte
    lineas_cm = []
    encabezado = "Real\\Pred " + " ".join(f"{c:>6}" for c in clases)
    lineas_cm.append(f"# {encabezado}")
    for i, c in enumerate(clases):
        fila = " ".join(f"{cm[i,j]:>6d}" for j in range(n_clases))
        lineas_cm.append(f"# {str(c):>8} {fila}")

    cv_txt = ""
    if cv_score is not None:
        cv_txt = f"# CV 5-fold accuracy = {cv_score:.4f} ± {cv_std:.4f}\n"

    rep = f"""
# ═══════════════════════════════════════════
# 🎯 CLASIFICACIÓN SVM (Support Vector Machine)
# ═══════════════════════════════════════════
# Modelo : {curva_clasificacion['tipo']}
# n = {n}    clases = {n_clases} ({', '.join(str(c) for c in clases)})
# Kernel = {kernel}    C = {C:g}
# Vectores de soporte = {n_sv} / {n}
# ─── Métricas (train) ───────────────────────
# Accuracy  = {acc:.4f}
# Precisión = {prec:.4f}   (macro)
# Recall    = {rec:.4f}   (macro)
# F1        = {f1:.4f}   (macro)
{cv_txt}# ─── Matriz de confusión ────────────────────
{chr(10).join(lineas_cm)}
# ─── Nota ───────────────────────────────────
# SVM busca el hiperplano de máximo margen que
# separa las clases. El kernel {kernel} controla
# la forma de la frontera. C grande → más ajuste
# (sobreajuste). C pequeño → más margen (subajuste).
# Los "vectores de soporte" son los puntos críticos
# que definen la frontera.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def clf_lda(x, y):
    """Clasificador LDA (Linear Discriminant Analysis)."""
    global curva_clasificacion
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import cross_val_score, StratifiedKFold
    from sklearn.metrics import (accuracy_score, precision_score,
                                 recall_score, f1_score,
                                 confusion_matrix)

    x = np.asarray(x, float)
    y = np.asarray(y)
    n = len(x)

    clases = np.unique(y)
    n_clases = len(clases)
    if n_clases < 2:
        raise ValueError("Se necesitan al menos 2 clases en y.")
    if n < 5 * n_clases:
        raise ValueError(
            f"Con {n_clases} clases, se recomiendan al menos "
            f"{5*n_clases} puntos (tienes {n})."
        )

    # Estandarizar X
    scaler = StandardScaler()
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    model = LinearDiscriminantAnalysis()
    model.fit(Xs, y)
    y_pred = model.predict(Xs)

    # Métricas
    acc = accuracy_score(y, y_pred)
    prec = precision_score(y, y_pred, average="macro", zero_division=0)
    rec = recall_score(y, y_pred, average="macro", zero_division=0)
    f1 = f1_score(y, y_pred, average="macro", zero_division=0)
    cm = confusion_matrix(y, y_pred, labels=clases)

    # CV opcional
    cv_score = None
    cv_std = None
    if cv_clf_var.get():
        try:
            cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
            scores = cross_val_score(
                LinearDiscriminantAnalysis(),
                Xs, y, cv=cv, scoring="accuracy"
            )
            cv_score = float(scores.mean())
            cv_std = float(scores.std())
        except Exception as e:
            cv_score = float("nan")
            cv_std = float("nan")
            messagebox.showwarning("Aviso", f"No se pudo hacer CV:\n{e}")

    # Parámetros aprendidos: μ por clase (en escala original)
    mu_por_clase = []
    for i, c in enumerate(clases):
        # model.means_ está en escala estandarizada
        mu_std = model.means_[i, 0]
        mu_orig = mu_std * scaler.scale_[0] + scaler.mean_[0]
        mu_por_clase.append(float(mu_orig))

    # Fronteras
    fronteras = _fronteras_de_clase(model, scaler, float(x.min()), float(x.max()))

    # Guardar para el plot
    curva_clasificacion = {
        "x": list(map(float, x)),
        "y": list(map(float, y)),
        "y_pred": list(map(float, y_pred)),
        "clases": list(map(float, clases)),
        "tipo": "LDA (Linear Discriminant Analysis)",
        "accuracy": float(acc),
        "es_lda_clf": True,
        "fronteras": fronteras,
        "mu_por_clase": mu_por_clase,
    }

    # Reporte
    lineas_cm = []
    encabezado = "Real\\Pred " + " ".join(f"{c:>6}" for c in clases)
    lineas_cm.append(f"# {encabezado}")
    for i, c in enumerate(clases):
        fila = " ".join(f"{cm[i,j]:>6d}" for j in range(n_clases))
        lineas_cm.append(f"# {str(c):>8} {fila}")

    lineas_mu = []
    for i, c in enumerate(clases):
        lineas_mu.append(f"# Clase {c}:  μ = {mu_por_clase[i]:10.6f}")

    cv_txt = ""
    if cv_score is not None:
        cv_txt = f"# CV 5-fold accuracy = {cv_score:.4f} ± {cv_std:.4f}\n"

    rep = f"""
# ═══════════════════════════════════════════
# 🎯 CLASIFICACIÓN LDA (Linear Discriminant Analysis)
# ═══════════════════════════════════════════
# Modelo : {curva_clasificacion['tipo']}
# n = {n}    clases = {n_clases} ({', '.join(str(c) for c in clases)})
# ─── Métricas (train) ───────────────────────
# Accuracy  = {acc:.4f}
# Precisión = {prec:.4f}   (macro)
# Recall    = {rec:.4f}   (macro)
# F1        = {f1:.4f}   (macro)
{cv_txt}# ─── Parámetros aprendidos ─────────────────
{chr(10).join(lineas_mu)}
# ─── Matriz de confusión ────────────────────
{chr(10).join(lineas_cm)}
# ─── Nota ───────────────────────────────────
# LDA asume que cada clase sigue una gaussiana con
# la MISMA covarianza. Encuentra la frontera lineal
# que mejor separa las clases.
# Con 2 clases: una línea (punto de corte en 1D).
# Con 3+ clases: varias líneas.
# Es más estable que Naive Bayes con pocos datos,
# pero asume que las covarianzas son iguales.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def clf_qda(x, y):
    """Clasificador QDA (Quadratic Discriminant Analysis)."""
    global curva_clasificacion
    from sklearn.discriminant_analysis import QuadraticDiscriminantAnalysis
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import cross_val_score, StratifiedKFold
    from sklearn.metrics import (accuracy_score, precision_score,
                                 recall_score, f1_score,
                                 confusion_matrix)

    x = np.asarray(x, float)
    y = np.asarray(y)
    n = len(x)

    clases = np.unique(y)
    n_clases = len(clases)
    if n_clases < 2:
        raise ValueError("Se necesitan al menos 2 clases en y.")
    if n < 5 * n_clases:
        raise ValueError(
            f"Con {n_clases} clases, se recomiendan al menos "
            f"{5*n_clases} puntos (tienes {n})."
        )

    # Estandarizar X
    scaler = StandardScaler()
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    # QDA necesita al menos 2 puntos por clase para estimar varianza
    for c in clases:
        n_c = int((y == c).sum())
        if n_c < 2:
            raise ValueError(
                f"La clase {c} tiene sólo {n_c} punto(s). "
                "QDA necesita al menos 2 por clase."
            )

    model = QuadraticDiscriminantAnalysis(store_covariance=True)
    model.fit(Xs, y)
    y_pred = model.predict(Xs)

    # Métricas
    acc = accuracy_score(y, y_pred)
    prec = precision_score(y, y_pred, average="macro", zero_division=0)
    rec = recall_score(y, y_pred, average="macro", zero_division=0)
    f1 = f1_score(y, y_pred, average="macro", zero_division=0)
    cm = confusion_matrix(y, y_pred, labels=clases)

    # CV opcional
    cv_score = None
    cv_std = None
    if cv_clf_var.get():
        try:
            cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
            scores = cross_val_score(
                QuadraticDiscriminantAnalysis(),
                Xs, y, cv=cv, scoring="accuracy"
            )
            cv_score = float(scores.mean())
            cv_std = float(scores.std())
        except Exception as e:
            cv_score = float("nan")
            cv_std = float("nan")
            messagebox.showwarning("Aviso", f"No se pudo hacer CV:\n{e}")

    # Parámetros aprendidos: μ y σ por clase (en escala original)
    mu_por_clase = []
    sigma_por_clase = []
    for i, c in enumerate(clases):
        mu_std = model.means_[i, 0]
        # Según tu versión de sklearn:
        # - moderna: model.covariance_[i][0, 0]
        # - antigua: model.covariances_[i][0, 0]
        sig_std = np.sqrt(model.covariance_[i][0, 0])   # ← ajusta si es antigua
        mu_orig = mu_std * scaler.scale_[0] + scaler.mean_[0]
        sig_orig = sig_std * scaler.scale_[0]
        mu_por_clase.append(float(mu_orig))
        sigma_por_clase.append(float(sig_orig))

    # Fronteras
    fronteras = _fronteras_de_clase(model, scaler, float(x.min()), float(x.max()))

    # Guardar para el plot
    curva_clasificacion = {
        "x": list(map(float, x)),
        "y": list(map(float, y)),
        "y_pred": list(map(float, y_pred)),
        "clases": list(map(float, clases)),
        "tipo": "QDA (Quadratic Discriminant Analysis)",
        "accuracy": float(acc),
        "es_qda_clf": True,
        "fronteras": fronteras,
        "mu_por_clase": mu_por_clase,
        "sigma_por_clase": sigma_por_clase,
    }

    # Reporte
    lineas_cm = []
    encabezado = "Real\\Pred " + " ".join(f"{c:>6}" for c in clases)
    lineas_cm.append(f"# {encabezado}")
    for i, c in enumerate(clases):
        fila = " ".join(f"{cm[i,j]:>6d}" for j in range(n_clases))
        lineas_cm.append(f"# {str(c):>8} {fila}")

    lineas_mu = []
    for i, c in enumerate(clases):
        lineas_mu.append(
            f"# Clase {c}:  μ = {mu_por_clase[i]:10.6f}   σ = {sigma_por_clase[i]:10.6f}"
        )

    cv_txt = ""
    if cv_score is not None:
        cv_txt = f"# CV 5-fold accuracy = {cv_score:.4f} ± {cv_std:.4f}\n"

    rep = f"""
# ═══════════════════════════════════════════
# 🎯 CLASIFICACIÓN QDA (Quadratic Discriminant Analysis)
# ═══════════════════════════════════════════
# Modelo : {curva_clasificacion['tipo']}
# n = {n}    clases = {n_clases} ({', '.join(str(c) for c in clases)})
# ─── Métricas (train) ───────────────────────
# Accuracy  = {acc:.4f}
# Precisión = {prec:.4f}   (macro)
# Recall    = {rec:.4f}   (macro)
# F1        = {f1:.4f}   (macro)
{cv_txt}# ─── Parámetros aprendidos ─────────────────
{chr(10).join(lineas_mu)}
# ─── Matriz de confusión ────────────────────
{chr(10).join(lineas_cm)}
# ─── Nota ───────────────────────────────────
# QDA asume que cada clase sigue una gaussiana con
# SU PROPIA covarianza (a diferencia de LDA, que
# asume covarianza compartida).
# Eso hace la frontera cuadrática (curva) en vez de
# lineal → más flexible, pero necesita más datos.
# Con pocos datos por clase, QDA puede sobreajustar.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def clf_gradient_boosting(x, y):
    """Clasificador Gradient Boosting."""
    global curva_clasificacion
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import cross_val_score, StratifiedKFold
    from sklearn.metrics import (accuracy_score, precision_score,
                                 recall_score, f1_score,
                                 confusion_matrix)

    x = np.asarray(x, float)
    y = np.asarray(y)
    n = len(x)

    clases = np.unique(y)
    n_clases = len(clases)
    if n_clases < 2:
        raise ValueError("Se necesitan al menos 2 clases en y.")
    if n < 5 * n_clases:
        raise ValueError(
            f"Con {n_clases} clases, se recomiendan al menos "
            f"{5*n_clases} puntos (tienes {n})."
        )

    n_trees = max(10, int(n_estimators_gb_var.get()))
    lr = float(learning_rate_gb_var.get())
    depth = max(1, int(depth_gb_var.get()))
    if lr <= 0 or lr > 1:
        raise ValueError("Learning rate debe estar en (0, 1].")

    # Estandarizar X (no es crítico para árboles, pero consistente)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    model = GradientBoostingClassifier(
        n_estimators=n_trees,
        learning_rate=lr,
        max_depth=depth,
        random_state=42,
    )
    model.fit(Xs, y)
    y_pred = model.predict(Xs)

    # Métricas
    acc = accuracy_score(y, y_pred)
    prec = precision_score(y, y_pred, average="macro", zero_division=0)
    rec = recall_score(y, y_pred, average="macro", zero_division=0)
    f1 = f1_score(y, y_pred, average="macro", zero_division=0)
    cm = confusion_matrix(y, y_pred, labels=clases)

    # CV opcional
    cv_score = None
    cv_std = None
    if cv_clf_var.get():
        try:
            cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
            scores = cross_val_score(
                GradientBoostingClassifier(n_estimators=n_trees, learning_rate=lr,
                                           max_depth=depth, random_state=42),
                Xs, y, cv=cv, scoring="accuracy"
            )
            cv_score = float(scores.mean())
            cv_std = float(scores.std())
        except Exception as e:
            cv_score = float("nan")
            cv_std = float("nan")
            messagebox.showwarning("Aviso", f"No se pudo hacer CV:\n{e}")

    # Importancia de features
    importancias = model.feature_importances_

    # Fronteras
    fronteras = _fronteras_de_clase(model, scaler, float(x.min()), float(x.max()))

    # Guardar para el plot
    curva_clasificacion = {
        "x": list(map(float, x)),
        "y": list(map(float, y)),
        "y_pred": list(map(float, y_pred)),
        "clases": list(map(float, clases)),
        "tipo": f"Gradient Boosting (árboles={n_trees}, LR={lr:g}, prof={depth})",
        "accuracy": float(acc),
        "es_gb_clf": True,
        "fronteras": fronteras,
    }

    # Reporte
    lineas_cm = []
    encabezado = "Real\\Pred " + " ".join(f"{c:>6}" for c in clases)
    lineas_cm.append(f"# {encabezado}")
    for i, c in enumerate(clases):
        fila = " ".join(f"{cm[i,j]:>6d}" for j in range(n_clases))
        lineas_cm.append(f"# {str(c):>8} {fila}")

    lineas_imp = [f"# x = {importancias[0]:.6f}"]

    cv_txt = ""
    if cv_score is not None:
        cv_txt = f"# CV 5-fold accuracy = {cv_score:.4f} ± {cv_std:.4f}\n"

    rep = f"""
# ═══════════════════════════════════════════
# 🎯 CLASIFICACIÓN GRADIENT BOOSTING
# ═══════════════════════════════════════════
# Modelo : {curva_clasificacion['tipo']}
# n = {n}    clases = {n_clases} ({', '.join(str(c) for c in clases)})
# Árboles = {n_trees}    LR = {lr:g}    Profundidad = {depth}
# ─── Métricas (train) ───────────────────────
# Accuracy  = {acc:.4f}
# Precisión = {prec:.4f}   (macro)
# Recall    = {rec:.4f}   (macro)
# F1        = {f1:.4f}   (macro)
{cv_txt}# ─── Importancia de features ────────────────
{chr(10).join(lineas_imp)}
# ─── Matriz de confusión ────────────────────
{chr(10).join(lineas_cm)}
# ─── Nota ───────────────────────────────────
# Gradient Boosting entrena árboles SECUENCIALMENTE:
# cada árbol corrige los errores del anterior.
# Learning rate pequeño → más árboles necesarios,
# pero mejor generalización. Learning rate grande →
# converge rápido, pero puede sobreajustar.
# Profundidad baja (3) → árboles débiles que se
# complementan. Profundidad alta → árboles fuertes,
# riesgo de sobreajuste.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def clf_mlp(x, y):
    """Clasificador MLP (Multi-Layer Perceptron)."""
    global curva_clasificacion
    from sklearn.neural_network import MLPClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import cross_val_score, StratifiedKFold
    from sklearn.metrics import (accuracy_score, precision_score,
                                 recall_score, f1_score,
                                 confusion_matrix)

    x = np.asarray(x, float)
    y = np.asarray(y)
    n = len(x)

    clases = np.unique(y)
    n_clases = len(clases)
    if n_clases < 2:
        raise ValueError("Se necesitan al menos 2 clases en y.")
    if n < 5 * n_clases:
        raise ValueError(
            f"Con {n_clases} clases, se recomiendan al menos "
            f"{5*n_clases} puntos (tienes {n})."
        )

    # Parsear capas ocultas: "10" -> (10,), "20,10" -> (20, 10)
    try:
        capas_txt = hidden_layers_mlp_var.get().strip()
        hidden_layers = tuple(int(s.strip()) for s in capas_txt.split(",") if s.strip())
        if not hidden_layers:
            raise ValueError
    except Exception:
        raise ValueError(
            "Capas debe ser '10' o '20,10' (números separados por coma)."
        )

    activation = activation_mlp_var.get().strip() or "relu"
    alpha = float(alpha_mlp_var.get())
    if alpha < 0:
        raise ValueError("α debe ser ≥ 0.")

    # Estandarizar X (crítico para MLP)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    model = MLPClassifier(
        hidden_layer_sizes=hidden_layers,
        activation=activation,
        alpha=alpha,
        max_iter=2000,
        random_state=42,
    )
    model.fit(Xs, y)
    y_pred = model.predict(Xs)

    # Métricas
    acc = accuracy_score(y, y_pred)
    prec = precision_score(y, y_pred, average="macro", zero_division=0)
    rec = recall_score(y, y_pred, average="macro", zero_division=0)
    f1 = f1_score(y, y_pred, average="macro", zero_division=0)
    cm = confusion_matrix(y, y_pred, labels=clases)

    # CV opcional
    cv_score = None
    cv_std = None
    if cv_clf_var.get():
        try:
            cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
            scores = cross_val_score(
                MLPClassifier(hidden_layer_sizes=hidden_layers,
                              activation=activation, alpha=alpha,
                              max_iter=2000, random_state=42),
                Xs, y, cv=cv, scoring="accuracy"
            )
            cv_score = float(scores.mean())
            cv_std = float(scores.std())
        except Exception as e:
            cv_score = float("nan")
            cv_std = float("nan")
            messagebox.showwarning("Aviso", f"No se pudo hacer CV:\n{e}")

    # Fronteras
    fronteras = _fronteras_de_clase(model, scaler, float(x.min()), float(x.max()))

    # Guardar para el plot
    curva_clasificacion = {
        "x": list(map(float, x)),
        "y": list(map(float, y)),
        "y_pred": list(map(float, y_pred)),
        "clases": list(map(float, clases)),
        "tipo": f"MLP (capas={hidden_layers}, act={activation}, α={alpha:g})",
        "accuracy": float(acc),
        "es_mlp_clf": True,
        "fronteras": fronteras,
    }

    # Reporte
    lineas_cm = []
    encabezado = "Real\\Pred " + " ".join(f"{c:>6}" for c in clases)
    lineas_cm.append(f"# {encabezado}")
    for i, c in enumerate(clases):
        fila = " ".join(f"{cm[i,j]:>6d}" for j in range(n_clases))
        lineas_cm.append(f"# {str(c):>8} {fila}")

    convergio = model.n_iter_ < 2000
    conv_txt = (f"# Iteraciones = {model.n_iter_}  (convergió ✅)"
                if convergio else
                f"# Iteraciones = {model.n_iter_}  (⚠️ no convergió)")

    cv_txt = ""
    if cv_score is not None:
        cv_txt = f"# CV 5-fold accuracy = {cv_score:.4f} ± {cv_std:.4f}\n"

    rep = f"""
# ═══════════════════════════════════════════
# 🎯 CLASIFICACIÓN MLP (Multi-Layer Perceptron)
# ═══════════════════════════════════════════
# Modelo : {curva_clasificacion['tipo']}
# n = {n}    clases = {n_clases} ({', '.join(str(c) for c in clases)})
# Capas ocultas = {hidden_layers}    Activación = {activation}
# α (L2) = {alpha:g}
{conv_txt}
# ─── Métricas (train) ───────────────────────
# Accuracy  = {acc:.4f}
# Precisión = {prec:.4f}   (macro)
# Recall    = {rec:.4f}   (macro)
# F1        = {f1:.4f}   (macro)
{cv_txt}# ─── Matriz de confusión ────────────────────
{chr(10).join(lineas_cm)}
# ─── Nota ───────────────────────────────────
# MLP es una red neuronal con capas ocultas totalmente
# conectadas. Con suficientes neuronas y datos, puede
# aproximar cualquier función (teorema universal).
# Capas = "10" (una capa) o "20,10" (dos capas).
# Activación: relu (rápida), tanh (suave), logistic (sigmoide).
# α regula la complejidad (más α = más regularización).
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def clf_hist_gradient_boosting(x, y):
    """Clasificador HistGradientBoosting (boosting rápido por histogramas)."""
    global curva_clasificacion
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import cross_val_score, StratifiedKFold
    from sklearn.metrics import (accuracy_score, precision_score,
                                 recall_score, f1_score,
                                 confusion_matrix)

    x = np.asarray(x, float)
    y = np.asarray(y)
    n = len(x)

    clases = np.unique(y)
    n_clases = len(clases)
    if n_clases < 2:
        raise ValueError("Se necesitan al menos 2 clases en y.")
    if n < 5 * n_clases:
        raise ValueError(
            f"Con {n_clases} clases, se recomiendan al menos "
            f"{5*n_clases} puntos (tienes {n})."
        )

    n_iter = max(10, int(max_iter_hgb_var.get()))
    lr = float(lr_hgb_var.get())
    depth = max(1, int(depth_hgb_var.get()))
    if lr <= 0 or lr > 1:
        raise ValueError("Learning rate debe estar en (0, 1].")

    # Estandarizar X (consistente con los demás)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    model = HistGradientBoostingClassifier(
        max_iter=n_iter,
        learning_rate=lr,
        max_depth=depth,
        random_state=42,
    )
    model.fit(Xs, y)
    y_pred = model.predict(Xs)

    # Métricas
    acc = accuracy_score(y, y_pred)
    prec = precision_score(y, y_pred, average="macro", zero_division=0)
    rec = recall_score(y, y_pred, average="macro", zero_division=0)
    f1 = f1_score(y, y_pred, average="macro", zero_division=0)
    cm = confusion_matrix(y, y_pred, labels=clases)

    # CV opcional
    cv_score = None
    cv_std = None
    if cv_clf_var.get():
        try:
            cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
            scores = cross_val_score(
                HistGradientBoostingClassifier(max_iter=n_iter, learning_rate=lr,
                                               max_depth=depth, random_state=42),
                Xs, y, cv=cv, scoring="accuracy"
            )
            cv_score = float(scores.mean())
            cv_std = float(scores.std())
        except Exception as e:
            cv_score = float("nan")
            cv_std = float("nan")
            messagebox.showwarning("Aviso", f"No se pudo hacer CV:\n{e}")

    # Fronteras
    fronteras = _fronteras_de_clase(model, scaler, float(x.min()), float(x.max()))

    # Guardar para el plot
    curva_clasificacion = {
        "x": list(map(float, x)),
        "y": list(map(float, y)),
        "y_pred": list(map(float, y_pred)),
        "clases": list(map(float, clases)),
        "tipo": f"HistGradientBoosting (iter={n_iter}, LR={lr:g}, prof={depth})",
        "accuracy": float(acc),
        "es_hgb_clf": True,
        "fronteras": fronteras,
    }

    # Reporte
    lineas_cm = []
    encabezado = "Real\\Pred " + " ".join(f"{c:>6}" for c in clases)
    lineas_cm.append(f"# {encabezado}")
    for i, c in enumerate(clases):
        fila = " ".join(f"{cm[i,j]:>6d}" for j in range(n_clases))
        lineas_cm.append(f"# {str(c):>8} {fila}")

    cv_txt = ""
    if cv_score is not None:
        cv_txt = f"# CV 5-fold accuracy = {cv_score:.4f} ± {cv_std:.4f}\n"

    rep = f"""
# ═══════════════════════════════════════════
# 🎯 CLASIFICACIÓN HISTGRADIENTBOOSTING
# ═══════════════════════════════════════════
# Modelo : {curva_clasificacion['tipo']}
# n = {n}    clases = {n_clases} ({', '.join(str(c) for c in clases)})
# Iteraciones = {n_iter}    LR = {lr:g}    Profundidad = {depth}
# ─── Métricas (train) ───────────────────────
# Accuracy  = {acc:.4f}
# Precisión = {prec:.4f}   (macro)
# Recall    = {rec:.4f}   (macro)
# F1        = {f1:.4f}   (macro)
{cv_txt}# ─── Matriz de confusión ────────────────────
{chr(10).join(lineas_cm)}
# ─── Nota ───────────────────────────────────
# HistGradientBoosting es la versión OPTIMIZADA
# de Gradient Boosting en sklearn: usa histogramas
# para acelerar el entrenamiento (inspirado en LightGBM).
# Es más rápido que GradientBoostingClassifier y maneja
# valores faltantes de forma nativa.
# Mismos hiperparámetros clave: iteraciones, LR, profundidad.
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

def clf_xgboost(x, y):
    """Clasificador XGBoost (eXtreme Gradient Boosting)."""
    global curva_clasificacion
    from xgboost import XGBClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import cross_val_score, StratifiedKFold
    from sklearn.metrics import (accuracy_score, precision_score,
                                 recall_score, f1_score,
                                 confusion_matrix)

    x = np.asarray(x, float)
    y = np.asarray(y)
    n = len(x)

    clases = np.unique(y)
    n_clases = len(clases)
    if n_clases < 2:
        raise ValueError("Se necesitan al menos 2 clases en y.")
    if n < 5 * n_clases:
        raise ValueError(
            f"Con {n_clases} clases, se recomiendan al menos "
            f"{5*n_clases} puntos (tienes {n})."
        )

    n_iter = max(10, int(n_estimators_xgb_var.get()))
    lr = float(lr_xgb_var.get())
    depth = max(1, int(depth_xgb_var.get()))
    if lr <= 0 or lr > 1:
        raise ValueError("Learning rate debe estar en (0, 1].")

    # Estandarizar X (consistente con los demás)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(x.reshape(-1, 1))

    model = XGBClassifier(
        n_estimators=n_iter,
        learning_rate=lr,
        max_depth=depth,
        objective="multi:softprob" if n_clases > 2 else "binary:logistic",
        tree_method="hist",
        random_state=42,
        n_jobs=1,
    )
    model.fit(Xs, y)
    y_pred = model.predict(Xs)

    # Métricas
    acc = accuracy_score(y, y_pred)
    prec = precision_score(y, y_pred, average="macro", zero_division=0)
    rec = recall_score(y, y_pred, average="macro", zero_division=0)
    f1 = f1_score(y, y_pred, average="macro", zero_division=0)
    cm = confusion_matrix(y, y_pred, labels=clases)

    # CV opcional
    cv_score = None
    cv_std = None
    if cv_clf_var.get():
        try:
            cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
            scores = cross_val_score(
                XGBClassifier(n_estimators=n_iter, learning_rate=lr,
                              max_depth=depth, tree_method="hist",
                              random_state=42, n_jobs=1),
                Xs, y, cv=cv, scoring="accuracy"
            )
            cv_score = float(scores.mean())
            cv_std = float(scores.std())
        except Exception as e:
            cv_score = float("nan")
            cv_std = float("nan")
            messagebox.showwarning("Aviso", f"No se pudo hacer CV:\n{e}")

    # Fronteras
    fronteras = _fronteras_de_clase(model, scaler, float(x.min()), float(x.max()))

    # Guardar para el plot
    curva_clasificacion = {
        "x": list(map(float, x)),
        "y": list(map(float, y)),
        "y_pred": list(map(float, y_pred)),
        "clases": list(map(float, clases)),
        "tipo": f"XGBoost (iter={n_iter}, LR={lr:g}, prof={depth})",
        "accuracy": float(acc),
        "es_xgb_clf": True,
        "fronteras": fronteras,
    }

    # Reporte
    lineas_cm = []
    encabezado = "Real\\Pred " + " ".join(f"{c:>6}" for c in clases)
    lineas_cm.append(f"# {encabezado}")
    for i, c in enumerate(clases):
        fila = " ".join(f"{cm[i,j]:>6d}" for j in range(n_clases))
        lineas_cm.append(f"# {str(c):>8} {fila}")

    cv_txt = ""
    if cv_score is not None:
        cv_txt = f"# CV 5-fold accuracy = {cv_score:.4f} ± {cv_std:.4f}\n"

    rep = f"""
# ═══════════════════════════════════════════
# 🎯 CLASIFICACIÓN XGBOOST
# ═══════════════════════════════════════════
# Modelo : {curva_clasificacion['tipo']}
# n = {n}    clases = {n_clases} ({', '.join(str(c) for c in clases)})
# Iteraciones = {n_iter}    LR = {lr:g}    Profundidad = {depth}
# ─── Métricas (train) ───────────────────────
# Accuracy  = {acc:.4f}
# Precisión = {prec:.4f}   (macro)
# Recall    = {rec:.4f}   (macro)
# F1        = {f1:.4f}   (macro)
{cv_txt}# ─── Matriz de confusión ────────────────────
{chr(10).join(lineas_cm)}
# ─── Nota ───────────────────────────────────
# XGBoost es una implementación optimizada de
# Gradient Boosting: usa histogramas, paralelización
# y regularización incorporada (L1/L2).
# Es el "estado del arte" en datos tabulares.
# LR pequeño → más árboles necesarios, mejor generalización.
# Profundidad alta → árboles más complejos (riesgo de sobreajuste).
# ═══════════════════════════════════════════
"""
    casilla_comnt.insert(tk.END, rep)
    casilla_comnt.see(tk.END)
    replot()

# ============================================================================================== Sistemas

def _al_cambiar_sistema(event=None):
    global sistema, tipo
    sistema = cmb_sistm.get()
    _limpiar_contenedor(frm_dinamico)
    if sistema == "Termómetro":
        _construir_ui_termometro(frm_dinamico)
    elif sistema == "Espectrómetro":
        _construir_ui_spec(frm_dinamico)
    elif sistema == "Horno":
        _construir_ui_horno(frm_dinamico)
    # "Sistema" → no hace nada (frm_dinamico queda vacío)
    cmb_sistm.bind("<<ComboboxSelected>>", _al_cambiar_sistema)

def _limpiar_contenedor(cont):
    for w in cont.winfo_children():
        w.destroy()

spec_tipo_var    = tk.StringVar(value="Monocromador")
termo_tipo_var   = tk.StringVar(value="NTC")
horno_tipo_var   = tk.StringVar(value="Plástico")

termo_A_str      = tk.StringVar(value="0.0")
termo_B_str      = tk.StringVar(value="0.0")
termo_C_str      = tk.StringVar(value="0.0")
termo_cal_T1_str = tk.StringVar(value="0.0")
termo_cal_R1_str = tk.StringVar(value="27250")
termo_cal_T2_str = tk.StringVar(value="36.6")
termo_cal_R2_str = tk.StringVar(value="6540")
termo_cal_T3_str = tk.StringVar(value="93.8")
termo_cal_R3_str = tk.StringVar(value="1140")

termo_T0_var     = tk.DoubleVar(value=25.0)
termo_B_var      = tk.DoubleVar(value=3950.0)
ntc_A            = tk.DoubleVar(value=0.0)
ntc_B            = tk.DoubleVar(value=0.0)
ntc_C            = tk.DoubleVar(value=0.0)
ntc_R1           = tk.DoubleVar(value=10000.0)

termo_cal_visible= False

R1pt100_str      = tk.StringVar(value="0.0")
Dpt100_str       = tk.StringVar(value="0.0")

hp_A_str         = tk.StringVar(value="25")
hp_B_str         = tk.StringVar(value="59")
hp_C_str         = tk.StringVar(value="700")
hp_D_str         = tk.StringVar(value="5000")
hp_E_str         = tk.StringVar(value="150")
hp_A             = tk.DoubleVar()
hp_B             = tk.DoubleVar()
hp_C             = tk.DoubleVar()
hp_D             = tk.DoubleVar()
hp_E             = tk.DoubleVar()

def _construir_ui_termometro(cont): 
    tipos = ["NTC", "PT100", "Tipo_K"]
    cmb_tipo = ttk.Combobox(cont, values=tipos, state="readonly", font=fnt, width=10, textvariable=termo_tipo_var)
    cmb_tipo.pack(side="left", padx=(1, 6))
    cmb_tipo.bind("<<ComboboxSelected>>", lambda e: _al_cambiar_tipo_termo(cont, cmb_tipo.get()))

    sub = ttk.Frame(cont)
    sub.pack(side="left", fill="x", expand=True)
    _construir_controles_termo(sub, cmb_tipo.get())

def _construir_ui_spec(cont):
    tipos = ["Monocromador", "SSD Lineal"]
    cmb_tipo = ttk.Combobox(cont, values=tipos, state="readonly", font=fnt, width=14, textvariable=spec_tipo_var)
    cmb_tipo.pack(side="left", padx=(1, 6))
    cmb_tipo.bind("<<ComboboxSelected>>", lambda e: _al_cambiar_tipo_spec(cont, cmb_tipo.get()))

    sub = ttk.Frame(cont)
    sub.pack(side="left", fill="x", expand=True)
    _construir_controles_spec(sub, cmb_tipo.get())

def _construir_ui_horno(cont):
    tipos = ["Pan", "Mufla", "Plástico"]
    cmb_tipo = ttk.Combobox(cont, values=tipos, state="readonly", font=fnt, width=14, textvariable=horno_tipo_var)
    cmb_tipo.pack(side="left", padx=(1, 6))
    cmb_tipo.bind("<<ComboboxSelected>>", lambda e: _al_cambiar_tipo_horno(cont, cmb_tipo.get()))

    sub = ttk.Frame(cont)
    sub.pack(side="left", fill="x", expand=True)
    _construir_controles_horno(sub, cmb_tipo.get())

def _al_cambiar_tipo_termo(cont, tipo):
    _limpiar_contenedor(cont)
    _construir_ui_termometro(cont)

def _al_cambiar_tipo_spec(cont, tipo):
    _limpiar_contenedor(cont)
    _construir_ui_spec(cont)

def _al_cambiar_tipo_horno(cont, tipo):
    _limpiar_contenedor(cont)
    _construir_ui_horno(cont)

def _construir_controles_termo(cont, tipo):
    if tipo == "NTC":
        ttk.Label(cont, text="A:", font=fnt).pack(side="left", padx=(4, 1))
        tk.Entry(cont, width=12, font=fnt, justify="right", textvariable=termo_A_str).pack(side="left", padx=(0, 4))

        ttk.Label(cont, text="B:", font=fnt).pack(side="left", padx=(0, 1))
        tk.Entry(cont, width=12, font=fnt, justify="right", textvariable=termo_B_str).pack(side="left", padx=(0, 4))

        ttk.Label(cont, text="C:", font=fnt).pack(side="left", padx=(0, 1))
        tk.Entry(cont, width=12, font=fnt, justify="right", textvariable=termo_C_str).pack(side="left", padx=(0, 6))        
        
        btn_aplicar = tk.Button(cont, text=" 🚀", width=12, font=fnt, command=_aplicar_coeficientes_sh)
        btn_aplicar.pack(side="left", padx=(4, 6))
        
        btn_SH = tk.Button(cont, text="Calculadora S-H", font=fnt, command=_prnt_aviso)
        btn_SH.pack(side="left", padx=(4, 6))
        # Contenedor persistente para las casillas de calibración (se muestra/oculta)
        global frm_cal_ntc
        frm_cal_ntc = ttk.Frame(cont)
        frm_cal_ntc.pack(side="left", padx=(6, 4))

    elif tipo == "PT100":
        ttk.Label(cont, text="R1 : ", font=fnt).pack(side="left", padx=(4, 1))
        tk.Entry(cont, width=12, font=fnt, justify="right", textvariable=R1pt100_str).pack(side="left", padx=(0, 4))

        ttk.Label(cont, text=" Delta : ", font=fnt).pack(side="left", padx=(4, 1))
        tk.Entry(cont, width=12, font=fnt, justify="right", textvariable=Dpt100_str).pack(side="left", padx=(0, 4))

        btn_aplicar = tk.Button(cont, text=" 🚀", width=12, font=fnt, command=_aplicar_pt100)
        btn_aplicar.pack(side="left", padx=(4, 6))
    
    elif tipo == "Tipo_K":
        ttk.Label(cont, text="MAX 6675", font=fnt).pack(side="left", padx=(4, 1))
        btn_aplicar = tk.Button(cont, text="🚀", width=12, font=fnt, command= _aplicar_max6675)
        btn_aplicar.pack(side="left", padx=(4, 6))

    else:
        ttk.Label(cont, text="Selecciona un tipo", font=fnt).pack(side="left", padx=(4, 6))

def _construir_controles_spec(cont, tipo):
    if tipo == "Monocromador":
        ttk.Label(cont, text="λ Inicial: ", font=fnt).pack(side="left", padx=(4, 1))
        tk.Entry(cont, width=12, font=fnt, justify="right", textvariable=termo_A_str).pack(side="left", padx=(0, 4))

        ttk.Label(cont, text="λ Final: ", font=fnt).pack(side="left", padx=(0, 1))
        tk.Entry(cont, width=12, font=fnt, justify="right", textvariable=termo_B_str).pack(side="left", padx=(0, 4))

        ttk.Label(cont, text="Paso: ", font=fnt).pack(side="left", padx=(0, 1))
        tk.Entry(cont, width=12, font=fnt, justify="right", textvariable=termo_C_str).pack(side="left", padx=(0, 6))        
        
        ttk.Label(cont, text="t. Integración: ", font=fnt).pack(side="left", padx=(0, 1))
        tk.Entry(cont, width=12, font=fnt, justify="right", textvariable=termo_C_str).pack(side="left", padx=(0, 6))

        btn_aplicar = tk.Button(cont, text=" Linea Base ", width=12, font=fnt, command=_aplicar_coeficientes_sh)
        btn_aplicar.pack(side="left", padx=(4, 6))
        
        btn_aplicar = tk.Button(cont, text=" 🚀", width=12, font=fnt, command=_aplicar_coeficientes_sh)
        btn_aplicar.pack(side="left", padx=(4, 6))

        frm_cal_ntc = ttk.Frame(cont)
        frm_cal_ntc.pack(side="left", padx=(6, 4))

    elif tipo in ("SSD lineal"):
        print("-")
    else:
        ttk.Label(cont, text="Selecciona un tipo", font=fnt).pack(side="left", padx=(4, 6))

def _construir_controles_horno(cont, tipo):
    if   tipo == "Pan":
        print("pan")

    elif tipo == "Mufla":
        print("Mufla")

    elif tipo == "Plástico":
        ttk.Label(cont, text="T. inicial (°C): ", font=fnt).pack(side="left", padx=(4, 1))
        tk.Entry(cont, width=5, font=fnt, justify="right", textvariable=hp_A_str).pack(side="left", padx=(0, 4))

        ttk.Label(cont, text="T. rampa (min): ", font=fnt).pack(side="left", padx=(4, 1))
        tk.Entry(cont, width=5, font=fnt, justify="right", textvariable=hp_C_str).pack(side="left", padx=(0, 4))
        
        ttk.Label(cont, text="T. Objetivo (°C): ", font=fnt).pack(side="left", padx=(4, 1))
        tk.Entry(cont, width=5, font=fnt, justify="right", textvariable=hp_B_str).pack(side="left", padx=(0, 4))        

        ttk.Label(cont, text="T. Ciclo (min): ", font=fnt).pack(side="left", padx=(4, 1))
        tk.Entry(cont, width=5, font=fnt, justify="right", textvariable=hp_D_str).pack(side="left", padx=(0, 4))

        ttk.Label(cont, text="Max Pow (PWM): ", font=fnt).pack(side="left", padx=(4, 1))
        tk.Entry(cont, width=5, font=fnt, justify="right", textvariable=hp_E_str).pack(side="left", padx=(0, 4))

        btn_aplicar = tk.Button(cont, text=" 🚀", width=12, font=fnt, command=_set_horno)
        btn_aplicar.pack(side="left", padx=(4, 6))

def _set_horno():
    try:
        hp_A = float(hp_A_str.get().strip())
        hp_B = float(hp_B_str.get().strip())
        hp_C = float(hp_C_str.get().strip())
        hp_D = float(hp_D_str.get().strip())
        hp_E = float(hp_E_str.get().strip())
    except ValueError:
        messagebox.showerror("Error", "Ingresa valores válidos")
        return
    casilla_comnt.insert(tk.END, f"Temperatura Inicial (°C):     {hp_A}\nTemperatura Objetivo (°C): {hp_B}\nTiempo Rampa (minutos):   {hp_C}\nTiempo Ciclo (minutos):      {hp_D}\nMáxima Potencia (PWM):   {hp_E}\n")
    casilla_comnt.see(tk.END)

def _aplicar_coeficientes_sh():
    try:
        A  = float(termo_A_str.get().strip())
        B  = float(termo_B_str.get().strip())
        C  = float(termo_C_str.get().strip())
    except ValueError:
        messagebox.showerror("Error", "A, B y C deben ser valores válidos.")
        return
    ntc_A.set(A)
    ntc_B.set(B)
    ntc_C.set(C)
    casilla_comnt.insert(tk.END,
        f"\n#  Coeficientes S-H :\n"
        f"#    A = {A:.12e}\n"
        f"#    B = {B:.12e}\n"
        f"#    C = {C:.12e}\n")
    casilla_comnt.see(tk.END)

def _aplicar_pt100():
    global R1pt100_str, Dpt100_str
    try:
        r1 = float(R1pt100_str.get().replace(",", "."))
        d1 = float(Dpt100_str.get().replace(",", "."))
    except ValueError:
        messagebox.showerror("Error", "R1 debe ser un número válido (ej: 1000)")
        return
    if r1 <= 0:
        messagebox.showerror("Error", "R1 debe ser mayor que 0")
        return
    casilla_comnt.insert(tk.END, f"# PT100 , R1:{r1} , Delta:{d1} \n")
    casilla_comnt.see(tk.END)

def _aplicar_max6675(): 
    tipo = termo_tipo_var.get()
    casilla_comnt.insert(tk.END, f"# Max 6675 \n# CS : D05 \n# CK : D18 \n# DO : D19 # MISO\n")
    casilla_comnt.insert(tk.END, f"# {sistema} {tipo}\n")
    casilla_comnt.see(tk.END)
    
def _construir_casillas_NTC(cont):
    ttk.Label(cont, text="T (°C)", font=("Arial", 9, "bold")).grid(row=1, column=0, padx=(4, 2), pady=(0, 1))

    tk.Entry(cont, width=6, font=fnt, justify="right",textvariable=termo_cal_T1_str).grid(row=0, column=1, padx=2, pady=1)
    tk.Entry(cont, width=9, font=fnt, justify="right",textvariable=termo_cal_R1_str).grid(row=0, column=2, padx=2, pady=1)

    tk.Entry(cont, width=6, font=fnt, justify="right", textvariable=termo_cal_T2_str).grid(row=1, column=1, padx=2, pady=1)
    tk.Entry(cont, width=9, font=fnt, justify="right", textvariable=termo_cal_R2_str).grid(row=1, column=2, padx=2, pady=1)

    tk.Entry(cont, width=6, font=fnt, justify="right", textvariable=termo_cal_T3_str).grid(row=2, column=1, padx=2, pady=1)
    tk.Entry(cont, width=9, font=fnt, justify="right", textvariable=termo_cal_R3_str).grid(row=2, column=2, padx=2, pady=1)

    ttk.Label(cont, text="R (Ω)", font=("Arial", 9, "bold")).grid( row=1, column=3, padx=(2, 4), pady=(0, 1))
    
    ttk.Label(cont, text="R1:", font=("Arial", 9, "bold")).grid( row=1, column=4, padx=(2, 4), pady=(0, 1))
    tk.Entry(cont, width=6, font=fnt, justify="right",textvariable=ntc_R1).grid(row=1, column=5, padx=2, pady=1)
    
    btn_cal = tk.Button(cont, text=" 🚀", width=12, font=fnt, command=_calcular_ABC)
    btn_cal.grid(row=1, column=6, columnspan=12, pady=(4, 2), padx=4, sticky="ew")

def _calcular_ABC():
    try:
        T1_C = float(termo_cal_T1_str.get().strip())
        R1   = float(termo_cal_R1_str.get().strip())
        T2_C = float(termo_cal_T2_str.get().strip())
        R2   = float(termo_cal_R2_str.get().strip())
        T3_C = float(termo_cal_T3_str.get().strip())
        R3   = float(termo_cal_R3_str.get().strip())
    except ValueError:
        messagebox.showerror("Error", "Revisa tus valores")
        return
    if min(R1, R2, R3) <= 0:
        messagebox.showerror("Error", "No hay resistencias negativas.")
        return
    if len({round(R1, 6), round(R2, 6), round(R3, 6)}) < 3:
        messagebox.showerror("Error", " R(0°C) > R(36.6°C) > (100°C) ")
        return
    if not (T1_C < T2_C < T3_C):
        messagebox.showwarning("Advertencia", " T₁ < T₂ < T₃.\n, Revisa si tienes un PTC")
    T1, T2, T3 = T1_C + 273.15, T2_C + 273.15, T3_C + 273.15
    lnR = np.log([R1, R2, R3])
    M = np.column_stack([np.ones(3), lnR, lnR**3])
    rhs = 1.0 / np.array([T1, T2, T3])
    try:
        A, B, C = np.linalg.solve(M, rhs)
    except np.linalg.LinAlgError:
        messagebox.showerror(
            "Error",
            "El sistema es singular.")
        return
    ntc_A.set(float(A))
    ntc_B.set(float(B))
    ntc_C.set(float(C))
    termo_A_str.set(f"{A:.6e}")
    termo_B_str.set(f"{B:.6e}")
    termo_C_str.set(f"{C:.6e}")

    T_calc = []
    for R in (R1, R2, R3):
        lnR_i = np.log(R)
        invT = A + B * lnR_i + C * lnR_i**3
        T_calc.append(1.0 / invT - 273.15 if invT > 0 else float("nan"))

    deltas = [T_calc[0] - T1_C, T_calc[1] - T2_C, T_calc[2] - T3_C]
    delta_max = max(abs(d) for d in deltas)
    if delta_max < 0.05:
        calidad = "excelente (Δ < 0.05 °C)"
    elif delta_max < 0.3:
        calidad = "buena (Δ < 0.3 °C)"
    elif delta_max < 1.0:
        calidad = "aceptable (Δ < 1 °C) — revisa método"
    else:
        calidad = "⚠️ POCO FIABLE (Δ > 1 °C) — repite la calibración"

    reporte = f"""
# ══════════════════════════════
# 🌡️ CALIBRACIÓN STEINHART-HART
#  T1 = {T1_C:8.3f} °C   R1 = {R1:12.3f} Ω
#  T2 = {T2_C:8.3f} °C   R2 = {R2:12.3f} Ω
#  T3 = {T3_C:8.3f} °C   R3 = {R3:12.3f} Ω
# ------------------------------
# 1/T = A + B·ln(R) + C·(ln R)³
#   A = {A:.12e}
#   B = {B:.12e}
#   C = {C:.12e}
# ══════════════════════════════
"""
    casilla_comnt.insert(tk.END, reporte)
    casilla_comnt.see(tk.END)
    messagebox.showinfo("Listo", "Coeficientes Steinhart-Hart aplicados."
                       )
def _prnt_aviso():
    global termo_cal_visible
    if termo_cal_visible:
        _limpiar_contenedor(frm_cal_ntc)
        termo_cal_visible = False
        return
    _construir_casillas_NTC(frm_cal_ntc)
    termo_cal_visible = True
    casilla_comnt.insert(tk.END, aviso)
    casilla_comnt.see(tk.END)

def cmd_genfncc():
    global generando, frm, frq, amp
    if ser is None or not ser.is_open:
        messagebox.showwarning("Aviso", "Conecta ESP32.")
        return
    if cmb_gen.get() == "Contínua":
        prt = spn_gen_puerto.get()
        amp = spn_gen_int.get()
        sndcmd(f"VOLDAC:{prt},{amp}")
    else:
        try:
            frq = float(spn_gen_freq.get())
            frm = str(cmb_gen.get())
            if frq < 0 or frq > 312:
                raise ValueError
        except ValueError:
            messagebox.showerror( "Aviso", " Frecuencia =[0,312] ")
            generando = False
            return
        print(f"GENFNC:{frm},{frq}")
        sndcmd(f"GENFNC:{frm},{frq}")
        if frq == 0:
            cmb_gen.set(" Señal")
    
# ======================================================================================================================= layout

frm_ports = ttk.LabelFrame(root, text=" Serial")
frm_ports.pack(fill="x", side="top", padx=(4,4), pady=(4, 2))

main = tk.Frame(root, bg="#333333")
main.pack(fill="both", side="top", expand=True, padx=(4,4), pady=(2,2))

frm_botns = ttk.LabelFrame(main, width=50, text=" Control")
frm_botns.pack(side="left", fill="y", expand=False, padx=(0,2), pady=(2,2))

frm_plots = ttk.LabelFrame(main, text=" Plots")
frm_plots.pack(side="left", fill="both", expand=True, padx=(2,2), pady=(2,2))

frm_montr = ttk.LabelFrame(main, width=275, text="Monitor")
frm_montr.pack(side="left", fill="y", padx=(2, 0), pady=(2,2))
frm_montr.pack_propagate(False)

frm_coment = ttk.LabelFrame(frm_montr, text="Comentarios")
frm_coment.pack(fill="both", pady=(0, 2) )

frm_datos = ttk.LabelFrame(frm_montr, text="Datos")
frm_datos.pack(fill="both", expand=True, padx=(0,0), pady=(2, 4))

frm_btndts = tk.Frame(frm_datos)
frm_btndts.pack(side="bottom", fill="x", padx=(4,4), pady=(2, 0))

frm_sistm = ttk.LabelFrame(root, text=" Sistema")
frm_sistm.pack(fill="x", side="top", padx=(4,4), pady=(4, 2))

# ======================================================================================================================= frm_botns

frm_parms = ttk.LabelFrame(frm_botns, text=" Parámetros")
frm_parms.pack(fill="x", side="top", padx=(4,4), pady=(2,2))

frm_interv = tk.Frame(frm_parms)
frm_interv.pack(side="top", fill="x", expand=False, padx=(4,4), pady=(2,2))

frm_promed = tk.Frame(frm_parms)
frm_promed.pack(side="top", fill="x", expand=False, padx=(4,4), pady=(2,2))

frm_prtadc = tk.Frame(frm_parms)
frm_prtadc.pack(side="top", fill="x", expand=False, padx=(4,4), pady=(2,2))

frm_btncmd = ttk.LabelFrame(frm_botns, text=" Observar")
frm_btncmd.pack(side="top", fill="x", padx=(4,4), pady=(0,4))

frm_playa = tk.Frame(frm_btncmd, width=10)
frm_playa.pack(side="top", fill="x")

frm_playb = tk.Frame(frm_btncmd, width=10)
frm_playb.pack(side="top", fill="x")

frm_playc = tk.Frame(frm_btncmd, width=10)
frm_playc.pack(side="top", fill="x")

frm_playd = tk.Frame(frm_btncmd, width=16)
 
frm_stats  = ttk.LabelFrame(frm_botns, text=" Estadísticos")
frm_stats.pack(side="top", fill="x", expand=False, padx=(4,4), pady=(4,2))

frm_calcl  = ttk.LabelFrame(frm_botns, text=" Cálculo")
frm_calcl.pack(side="top", fill="x", expand=False, padx=(4,4), pady=(4,2))

frm_outly  = ttk.LabelFrame(frm_botns, text=" Atípicos")
frm_outly.pack(side="top", fill="x", expand=False, padx=(4,4), pady=(4,2))

frm_tests  = ttk.LabelFrame(frm_botns, text="Tests")
frm_tests.pack(side="top", fill="x", expand=False, padx=(4,4), pady=(1,0))

frm_frmtst = ttk.Frame(frm_tests)
frm_frmtst.pack(side="top", padx=(1,0), pady=(1,1), fill="x")

frm_filtro = ttk.LabelFrame(frm_botns, text=" Filtros")
frm_filtro.pack(side="top", fill="x", padx=(4,4), pady=(2,2))

frm_file   = ttk.Frame(frm_filtro)
frm_file.pack(side="top", fill="x", padx=(1,0), pady=(1,1))

frm_fit    = ttk.LabelFrame(frm_botns, text=" Ajuste")
frm_fit.pack(side="top", fill="x", expand=False, padx=(4,4), pady=(2,2))

frm_adj    = tk.Frame(frm_fit, width=10)
frm_adj.pack(side="top", padx=(1,0), fill="x")

frm_clf    = ttk.LabelFrame(frm_botns, text=" Clasificación")
frm_clf.pack(side="top", fill="x", expand=False, padx=(4,4), pady=(4,2))

frm_gen    = ttk.LabelFrame(frm_botns, text=" Generar")
frm_gen.pack(side="top", fill="x", expand=False, padx=(4,4), pady=(4,2))

frm_clean  = ttk.LabelFrame(frm_botns, text="Limpiar")
frm_clean.pack(side="top", fill="x", expand=False, padx=(4,4), pady=(4,2))

# ======================================================================================== botones serial

cmb_puertos = ttk.Combobox(frm_ports, state="readonly", width=25)
cmb_puertos.pack(side="left", padx=(4,4), pady=(1,1))

ttk.Button(frm_ports, text="⟳", width=5, command=list_ports).pack(side="left", padx=(4,4), pady=(1,1))

btn_conct = ttk.Button(frm_ports, text="Conectar", command=conectar)
btn_conct.pack(side="left", padx=(4,4), pady=(1,1))

btn_dscon = ttk.Button(frm_ports, text="Desconectar", command=desconectar, state="disabled")
btn_dscon.pack(side="left", padx=(4,4), pady=(1,1))

btn_driver = ttk.Button(frm_ports, text="⇓", width=5, command=down_driver, state="normal")
btn_driver.pack(side="left", padx=(4,4), pady=(1,1))

lbl_estado = ttk.Label(frm_ports, text=" 🛸 Desconectado", font=("Arial", 10 , "bold"), foreground="red" )
lbl_estado.pack(side="right", padx=(4,4), pady=(1,1))

# ======================================================================================== botones parámetros

lbl_intervalo = tk.Label(frm_interv, text="Intervalo (ms) : ", font=fnt)
lbl_intervalo.pack(side="left", padx=(4, 0), pady=(1,1))
spn_intervalo = tk.Spinbox(frm_interv, from_=1, to=60_000, increment=1000, width=4, font=fnt, justify="right")
spn_intervalo.delete(0, tk.END)
spn_intervalo.insert(0, "1000")
spn_intervalo.pack(side="right", padx=(0,2))

lbl_prom = tk.Label(frm_promed, text="Observaciones : ", font=fnt)
lbl_prom.pack(side="left", padx=(4, 0))
spn_prom = tk.Spinbox(frm_promed, from_=1, to=1000, increment=100, width=4, font=fnt, justify="right")
spn_prom.delete(0, tk.END)
spn_prom.insert(0, "10")
spn_prom.pack(side="right", padx=(0,2))

lbl_portadca = tk.Label(frm_prtadc, text="Puerto ADC : ", font=fnt)
lbl_portadca.pack(side="left", padx=(4, 0))
spn_portadca = tk.Spinbox(frm_prtadc, values=[0] + list(range(34, 40)), increment=1, width=4, font=fnt, justify="right")
spn_portadca.delete(0, tk.END)
spn_portadca.insert(0, "34")
spn_portadca.pack(side="right", padx=(0,2))

# ================================================================================================================================================ botones medición

btn_play_ = tk.Button(frm_playa, text="▶ Play", width=13, bg="#2ecc71", activebackground="#27ae60", command=toggle_grabacion, state="disabled")
btn_play_.pack(padx=(1,1), pady=(4,2), side="left")

btn_plays = tk.Button(frm_playa, text=" ⏸️ ", width=4, bg="#2ecc71", activebackground="#27ae60", command=cmd_single_rec, state="disabled")
btn_plays.pack(padx=(1,1), pady=(4,2), side="right", fill="x")

btn_donar = tk.Button(frm_playb, text=" Ayudar ", width=16, anchor="w", font=("Arial", 10, "bold"),
                     command=lambda: mostrar_qr(contenido="DA3Q9SGF7QYk8LQtSTxBTeKYRy3Jp9mJgt", titulo=" DOGE Coin :"),)
btn_donar.pack(padx=(1,1), pady=(2,2), side="top", fill="x")

btn_guardar = tk.Menubutton(frm_playb, text=" Guardar", width=16, anchor="w", font=("Arial", 10, "bold"), bg="#ecf0f1", relief="raised")
btn_guardar.pack(side="top", padx=(1,1), pady=(2,2), fill="x")

mnu_guardar = tk.Menu(btn_guardar, tearoff=0)
btn_guardar.config(menu=mnu_guardar)

mnu_guardar.add_command(label="Guardar datos crudos",   command=cmd_guardar)
mnu_guardar.add_command(label="Guardar suavizados",     command=cmd_guardar_suavizados)
mnu_guardar.add_separator()
mnu_guardar.add_command(label="Exportar reportes de tests", command=cmd_exportar_tests)

btn_open = tk.Button(frm_playb, text=" Abrir ", width=16, anchor="w", font=("Arial", 10, "bold"), command=cmd_abrir_espectro)
btn_open.pack(padx=(1,1), pady=(2,2), fill="x")

lbl_archivo_actual = tk.Label(frm_playb, text=" 📁 ", width=16, bg="#333333", fg="#ecf0f1", font=fnt, wraplength=100, justify="left")
lbl_archivo_actual.pack(side="top", padx=(4,2), pady=(1, 1), fill="x")

def _al_cambiar_tiplot(event=None):
    seleccion = cmb_tiplot.get()
    mapa = dict(tipos_grafico)
    tip = mapa.get(seleccion, " Linea")
    if tip in ("hist", "h2d", "hexbin", "contour", "imshow", "colmesh"):
        frm_playd.pack(side="top", padx=(4, 4), pady=(0, 0))
    else:
        frm_playd.pack_forget() 

cmb_tiplot = ttk.Combobox(frm_playc, values= [nombre for nombre, _ in tipos_grafico], width=11, state="readonly", font=fnt)
cmb_tiplot.set(" Línea")
cmb_tiplot.pack(side="left",  padx=(1,1), pady=5)
cmb_tiplot.bind("<<ComboboxSelected>>", _al_cambiar_tiplot)

btn_applot = tk.Button(frm_playc, text=" 🚀", width=4, font=fnt, command=aplicarplot, state="normal")
btn_applot.pack(padx=(1,0), pady=(1,1), side="right", fill="x")

tk.Label(frm_playd, text="Bins:", font=fnt, width=6, anchor="w").pack(side="left", padx=(0, 2), fill="x")
tk.Spinbox(frm_playd, from_=2, to=25, increment=1, width=8, font=fnt, justify="right", textvariable=bins_hist_var).pack(side="right", padx=(1, 0))

# ================================================================================================================================================ botones stats

btn_calcul = tk.Button(frm_stats, text=" Estimar ", width=4, anchor="e", font=fnt, command=cmd_estadisticos)
btn_calcul.pack(padx=(1,0), pady=(2,2), side="top", fill="x")

# ================================================================================================================================================ botones cálculo


def aplicar_calculo():
    """Aplica el cálculo seleccionado (derivada o integral) a los datos originales."""
    global curva_calculo
    if not datos_x_orig or not datos_y_orig:
        messagebox.showwarning("Aviso", "Carga datos primero")
        return

    tipo = cmb_calcul.get().strip()
    if tipo in ("", "Calcular"):
        return

    x = np.asarray(datos_x_orig, float)
    y = np.asarray(datos_y_orig, float)
    n = len(x)
    if n < 3:
        messagebox.showwarning("Aviso", "Se necesitan al menos 3 puntos.")
        return

    # Verificar espaciado (opcional, pero informativo)
    dx_vals = np.diff(x)
    equiespaciado = np.allclose(dx_vals, dx_vals[0], rtol=1e-6, atol=1e-12) if len(dx_vals) > 0 else False

    try:
        if tipo == "1° Derivada":
            dx = dx_vals[0]  # asumimos equiespaciado
            dydx = np.diff(y) / dx
            x_res = x[1:]
            y_res = dydx
            etiqueta = "1° Derivada"
            color = "#e74c3c"
            formula = f"dy/dx ≈ (y[i+1] − y[i]) / Δx   con Δx = {dx:.6g}"
            extra = ""
        elif tipo == "2° Derivada":
            dx = dx_vals[0]
            d2ydx2 = np.diff(y, 2) / (dx ** 2)
            x_res = x[2:]
            y_res = d2ydx2
            etiqueta = "2° Derivada"
            color = "#e67e22"
            formula = f"d²y/dx² ≈ (y[i+2] − 2·y[i+1] + y[i]) / Δx²   con Δx = {dx:.6g}"
            extra = ""
        elif tipo == "Integral":
            from scipy.integrate import cumulative_trapezoid
            y_res = cumulative_trapezoid(y, x, initial=0)
            x_res = x
            etiqueta = "Integral acumulada"
            color = "#27ae60"
            formula = "∫ y dx ≈ Σ (y[i] + y[i+1])/2 · Δx   (regla del trapecio)"
            total = float(y_res[-1])
            extra = f"# Integral total (x₀ → xₙ) = {total:.6f}\n"
        else:
            return

        curva_calculo = {
            "x": list(map(float, x_res)),
            "y": list(map(float, y_res)),
            "tipo": etiqueta,
            "color": color,
        }

        # Reporte
        eq_txt = "sí" if equiespaciado else "NO (se usó Δx[0])"
        rep = f"""
# ═══════════════════════════════════════════
# 📐 CÁLCULO: {etiqueta}
# ═══════════════════════════════════════════
# Datos de entrada : n = {n} puntos
# Resultado        : {len(x_res)} puntos
# Equiespaciado    : {eq_txt}
# Fórmula          : {formula}
{extra}# ═══════════════════════════════════════════
"""
        casilla_comnt.insert(tk.END, rep)
        casilla_comnt.see(tk.END)
        replot()

    except Exception as e:
        messagebox.showerror("Error", f"Cálculo falló:\n{e}")

frm_calcl_fila1 = tk.Frame(frm_calcl)
frm_calcl_fila1.pack(side="top", fill="x")

cmb_calcul = ttk.Combobox(frm_calcl_fila1, values=tipos_calculo,
                          state="readonly", width=10, font=fnt)
cmb_calcul.set(" Calcular")
cmb_calcul.pack(side="left", padx=(1, 1))

btn_calcul = tk.Button(frm_calcl_fila1, text=" 🚀 ", width=3, font=fnt, command=aplicar_calculo)
btn_calcul.pack(side="right", padx=(1, 1), pady=(1, 1))


def aplicar_outliers():
    """Detecta outliers en datos_y_orig con Z-score o IQR."""
    global outliers_detectados
    if not datos_y_orig:
        messagebox.showwarning("Aviso", "Carga datos primero")
        return

    tipo = cmb_outlier.get().strip()
    if tipo in (" Detectar"):
        return

    y = np.asarray(datos_y_orig, float)
    x = np.asarray(datos_x_orig, float) if datos_x_orig else np.arange(len(y))
    n = len(y)
    if n < 4:
        messagebox.showwarning("Aviso", "Se necesitan al menos 4 puntos")
        return

    try:
        if tipo == "Z-score":
            # Z-score: |z| > 3 → outlier
            media = float(np.mean(y))
            sigma = float(np.std(y, ddof=1)) if n > 1 else 0.0
            if sigma == 0:
                messagebox.showwarning("Aviso", "σ = 0, no hay outliers")
                return
            z = (y - media) / sigma
            umbral = 3.0
            mask_out = np.abs(z) > umbral
            metodo_txt = "Z-score"
            umbral_txt = f"|z| > {umbral:g}"
            extra = f"# Media = {media:.6f}   σ = {sigma:.6f}\n"
        elif tipo == "IQR":
            # IQR: y < Q1 - 1.5·IQR o y > Q3 + 1.5·IQR
            q1 = float(np.percentile(y, 25))
            q3 = float(np.percentile(y, 75))
            iqr = q3 - q1
            if iqr == 0:
                messagebox.showwarning("Aviso", "IQR = 0, no hay outliers")
                return
            lo = q1 - 1.5 * iqr
            hi = q3 + 1.5 * iqr
            mask_out = (y < lo) | (y > hi)
            metodo_txt = "IQR"
            umbral_txt = f"y < {lo:.6f}  o  y > {hi:.6f}"
            extra = f"# Q1 = {q1:.6f}   Q3 = {q3:.6f}   IQR = {iqr:.6f}\n"
        else:
            return

        n_out = int(mask_out.sum())
        outliers_detectados = [(float(x[i]), float(y[i]))
                               for i in np.where(mask_out)[0]]

        # Lista de outliers
        if n_out > 0:
            idx_out = np.where(mask_out)[0]
            lista_out = ", ".join(
                f"({x[i]:.4g},{y[i]:.4g})" for i in idx_out[:15]
            )
            if n_out > 15:
                lista_out += f" … (+{n_out-15} más)"
            linea_out = f"# Outliers: {lista_out}"
        else:
            linea_out = "# Outliers: ninguno detectado"

        rep = f"""
# ═══════════════════════════════════════════
# 📊 DETECCIÓN DE OUTLIERS
# ═══════════════════════════════════════════
# Método   : {metodo_txt}
# Umbral   : {umbral_txt}
# n        = {n}
{extra}# Outliers detectados: {n_out} / {n}
{linea_out}
# ═══════════════════════════════════════════
"""
        casilla_comnt.insert(tk.END, rep)
        casilla_comnt.see(tk.END)
        replot()

    except Exception as e:
        messagebox.showerror("Error", f"Detección de outliers falló:\n{e}")

# ================================================================================================================================================ botones outly

frm_outliers_fila1 = tk.Frame(frm_outly)
frm_outliers_fila1.pack(side="top", fill="x")

cmb_outlier = ttk.Combobox(frm_outliers_fila1, values=tipos_outlier, state="readonly", width=10, font=fnt)
cmb_outlier.set(" Detectar")
cmb_outlier.pack(side="left", padx=(1, 1))

btn_outlier = tk.Button(frm_outliers_fila1, text=" 🚀 ", width=3, font=fnt, command=aplicar_outliers)
btn_outlier.pack(side="right", padx=(1, 1), pady=(1, 1))

# ================================================================================================================================================ botones tests

def _al_cambiar_test(event=None):
    seleccion = cmb_tests.get()
    if seleccion != " Test":
        frm_tsta.pack(side="top", padx=(4, 4), pady=(0, 0))
    else:
        frm_tsta.pack_forget()

cmb_tests = ttk.Combobox(frm_frmtst, values= tipo_tests, state="readonly", width=10, font=fnt, justify="left")
cmb_tests.set(" Test")
cmb_tests.pack(side="left", padx=(1, 0), fill="x")
cmb_tests.bind("<<ComboboxSelected>>", _al_cambiar_test)

frm_tsta = tk.Frame(frm_tests, width=14)

btn_test = tk.Button(frm_frmtst, text=" 🚀", width=4, anchor="c", font=fnt, command=cmd_tst)
btn_test.pack(side="right", padx=(1, 0), pady=(1,1), fill="x")

tk.Label(frm_tsta, text="α:", width=5, font=fnt, anchor="w").pack(side="left", padx=(1, 1))

cmb_alpha = ttk.Combobox(frm_tsta, state="readonly", width=5, values=["0.01", "0.05", "0.10"], font=fnt)
cmb_alpha.set("0.05")
cmb_alpha.pack(side="left", padx=(1, 4))

def _sync_alpha(event=None):
    try:
        alpha_var.set(float(cmb_alpha.get()))
    except ValueError:
        pass
cmb_alpha.bind("<<ComboboxSelected>>", _sync_alpha)



# ================================================================================================================================================ botones filtro

def _ajustar_gaussianas(x_arr, y_arr, semillas):
    """
    Ajusta N gaussianas a (x_arr, y_arr) partiendo de semillas.
    Devuelve (lista_componentes, y_total_ajustada, info).
    Cada componente = (A, mu, sigma).
    """
    from scipy.optimize import curve_fit

    x_arr = np.asarray(x_arr, dtype=float)
    y_arr = np.asarray(y_arr, dtype=float)

    def modelo(x, *p):
        # p = [A1, mu1, sig1, A2, mu2, sig2, ...]
        y = np.zeros_like(x, dtype=float)
        for i in range(0, len(p), 3):
            A, mu, sig = p[i], p[i+1], p[i+2]
            sig = max(abs(sig), 1e-12)
            y += A * np.exp(-((x - mu) ** 2) / (2.0 * sig ** 2))
        return y

    p0 = []
    for (A, mu, sig) in semillas:
        p0.extend([A, mu, sig])
    p0 = np.asarray(p0, dtype=float)

    # Límites: amplitud libre (puede ser negativa por si el usuario lo necesita),
    # sigma > 0, mu libre.
    lower, upper = [], []
    for (A, mu, sig) in semillas:
        lower.extend([-np.inf, -np.inf, 1e-12])
        upper.extend([ np.inf,  np.inf, np.inf])
    bounds = (np.array(lower), np.array(upper))

    # Estimar ruido para pesar (opcional pero recomendable)
    resid0 = y_arr - modelo(x_arr, *p0)
    sigma_y = np.std(resid0) if np.std(resid0) > 0 else 1.0

    try:
        popt, pcov = curve_fit(
            modelo, x_arr, y_arr, p0=p0,
            bounds=bounds,
            sigma=np.full_like(y_arr, sigma_y),
            absolute_sigma=False,
            maxfev=20000,
        )
    except Exception as e:
        return None, None, f"El ajuste falló: {e}"

    perr = np.sqrt(np.diag(pcov)) if pcov is not None else np.zeros_like(popt)
    componentes = []
    for i in range(0, len(popt), 3):
        componentes.append({
            "A": float(popt[i]),
            "mu": float(popt[i+1]),
            "sigma": float(abs(popt[i+2])),
            "A_err": float(perr[i]),
            "mu_err": float(perr[i+1]),
            "sigma_err": float(perr[i+2]),
        })

    y_total = modelo(x_arr, *popt)
    resid = y_arr - y_total
    ss_res = float(np.sum(resid ** 2))
    ss_tot = float(np.sum((y_arr - y_arr.mean()) ** 2)) or 1.0
    r2 = 1.0 - ss_res / ss_tot
    rmse = float(np.sqrt(ss_res / len(y_arr)))

    info = {"r2": r2, "rmse": rmse, "ss_res": ss_res}
    return componentes, y_total, info

def _al_cambiar_filtro(event=None):
    seleccion = cmb_filtros.get()

    # Convolución
    if seleccion == "Convolución":
        frm_kernel.pack(side="top", after=frm_winb)
    else:
        frm_kernel.pack_forget()

    # Deconvolución gaussiana
    if seleccion == "Deconvolución Gaussiana":
        # Si no hay filas aún (o los datos cambiaron), las creamos
        if not gauss_filas:
            _crear_filas_gauss()
        frm_gauss.pack(side="top", after=frm_winb)
    else:
        frm_gauss.pack_forget()

def _al_cambiar_filtro(event=None):
    seleccion = cmb_filtros.get()

    # Convolución
    if seleccion == "Convolución":
        frm_kernel.pack(side="top", after=frm_winb)
    else:
        frm_kernel.pack_forget()

    # Deconvolución gaussiana
    if seleccion == "Deconvolución Gaussiana":
        # Si no hay filas aún (o los datos cambiaron), las creamos
        if not gauss_filas:
            _crear_filas_gauss()
        frm_gauss.pack(side="top", after=frm_winb)
    else:
        frm_gauss.pack_forget()

def _leer_gaussianas_de_filas():
    """
    Lee las filas A/μ/σ del panel. Devuelve (n, semillas) o (None, None).
    """
    if not gauss_filas:
        messagebox.showwarning("Aviso", "No hay gaussianas configuradas.")
        return None, None

    semillas = []
    try:
        for i, (va, vmu, vsig) in enumerate(gauss_filas, start=1):
            A = float(va.get())
            mu = float(vmu.get())
            sig = float(vsig.get())
            if sig <= 0:
                raise ValueError(f"G{i}: σ debe ser > 0 (es {sig}).")
            semillas.append((A, mu, sig))
    except Exception as e:
        messagebox.showerror("Error", f"Parámetros inválidos:\n{e}")
        return None, None

    return len(semillas), semillas

frm_ftr = tk.Frame(frm_file, width=10)
frm_ftr.pack(side="top", padx=(0,0), fill="x")
 



def _al_cambiar_filtro(event=None):
    seleccion = cmb_filtros.get().strip()

    # 1. Panel de Convolución
    if seleccion == "Convolución":
        frm_kernel.pack(side="top", after=frm_winb)
    else:
        frm_kernel.pack_forget()

    # 2. Panel de Deconvolución Gaussiana
    if seleccion == "Deconvolución Gaussiana":
        if not gauss_filas:
            _crear_filas_gauss()
        frm_gauss.pack(side="top", after=frm_winb)
    else:
        frm_gauss.pack_forget()

    # 3. Panel de Ventana y Orden (solo para los demás filtros de suavizado)
    opciones_sin_ventana = ("Filtro", "Convolución", "Deconvolución Gaussiana")
    if seleccion not in opciones_sin_ventana:
        frm_fltop.pack(side="top", padx=(4, 4), pady=(0, 0))
    else:
        frm_fltop.pack_forget()


        

cmb_filtros = ttk.Combobox(frm_ftr, values=filtros, width=10, state="readonly", font=fnt)
cmb_filtros.set(" Filtro")
cmb_filtros.pack(side="left", padx=(0, 0), pady=(1, 1), fill="x")
cmb_filtros.bind("<<ComboboxSelected>>", _al_cambiar_filtro)

btn_apfiltro = tk.Button(frm_ftr, text=" 🚀", width=4, font=fnt, command=aplicar, state="normal")
btn_apfiltro.pack(padx=(1, 0), pady=(1, 1), side="right")

frm_wina = tk.Frame(frm_file, width=10)
frm_wina.pack(side="top", padx=(0, 0), fill="x")

frm_winb = tk.Frame(frm_file, width=10)
frm_winb.pack(side="top", fill="x")

# Este frame inicia oculto porque no tiene .pack() hasta que se elija un filtro válido
frm_fltop = tk.Frame(frm_filtro)
tk.Label(frm_fltop, text=" Ventana:", width=4, font=fnt, anchor="w").pack(side="left", padx=(0, 1), pady=(1, 1))
spn_ventana = tk.Spinbox(frm_fltop, from_=1, to=20, increment=1, width=2, font=fnt, justify="left", textvariable=ventana_var)
spn_ventana.pack(side="left", padx=(1, 1), pady=(1, 1))

tk.Label(frm_fltop, text=" Orden:", width=4, font=fnt, anchor="w").pack(side="left", padx=(1, 1), pady=(1, 1))
spn_orden = tk.Spinbox(frm_fltop, from_=1, to=5, increment=1, width=2, font=fnt, justify="right", textvariable=orden_var)
spn_orden.pack(side="right", padx=(1, 1), pady=(1, 1))

frm_kernel = tk.Frame(frm_file, width=10)
tk.Label(frm_kernel, text=" Kernel:", width=8, font=fnt, anchor="w").pack(side="left", padx=(1, 1), pady=(1, 1))

ent_kernel = tk.Entry(frm_kernel, textvariable=kernel_conv_var, width=8, font=fnt, justify="left")
ent_kernel.pack(side="top", padx=(5, 1), pady=(1, 1), fill="x")

modo_conv_var = tk.StringVar(value="same")

cmb_modo = ttk.Combobox(frm_kernel, values=["same", "valid", "full"], width=6, font=fnt, state="readonly", textvariable=modo_conv_var)
cmb_modo.pack(side="top", padx=(2, 1), pady=(1, 1))

# --- Contenedor principal de la deconvolución gaussiana ---
frm_gauss = tk.Frame(frm_file, width=10)
# ⚠️ NO se empaqueta aquí; se muestra/oculta dinámicamente.

# Fila superior: nº de gaussianas
frm_gauss_n = tk.Frame(frm_gauss)
frm_gauss_n.pack(side="top", fill="x")

tk.Label(frm_gauss_n, text=" Gaussianas:", width=11, font=fnt, anchor="w").pack(side="left", padx=(1, 1), pady=(1, 1))

spn_gauss_n = tk.Spinbox(frm_gauss_n, from_=1, to=8, increment=1, width=4,
                          font=fnt, justify="right", textvariable=gauss_n_var,
                          command=lambda: _crear_filas_gauss())
spn_gauss_n.pack(side="right", padx=(5, 1), pady=(1, 1))

# Contenedor dinámico de filas (A, μ, σ) — una por gaussiana
frm_gauss_filas = tk.Frame(frm_gauss)
frm_gauss_filas.pack(side="top", fill="x")


def _crear_filas_gauss():
    """Reconstruye las filas A/μ/σ según gauss_n_var."""
    for w in frm_gauss_filas.winfo_children():
        w.destroy()
    gauss_filas.clear()

    # Rango de datos para proponer valores por defecto razonables
    try:
        x_arr = np.asarray(datos_x_orig, dtype=float)
        y_arr = np.asarray(datos_y_orig, dtype=float)
        xmin, xmax = float(x_arr.min()), float(x_arr.max())
        ymax = float(y_arr.max()) if y_arr.size else 1.0
        xspan = max(xmax - xmin, 1e-9)
    except Exception:
        xmin, xmax, ymax, xspan = 0.0, 1.0, 1.0, 1.0

    n = max(1, int(gauss_n_var.get()))
    for i in range(n):
        frm = tk.Frame(frm_gauss_filas)
        frm.pack(side="top", fill="x", pady=1)

        tk.Label(frm, text=f"G{i+1}", font=fnt, width=3, anchor="w").pack(side="left")

        # A
        tk.Label(frm, text="A:", font=fnt).pack(side="left")
        va = tk.DoubleVar(value=ymax / n)
        tk.Entry(frm, textvariable=va, width=7, font=fnt,
                 justify="right").pack(side="left", padx=(0, 4))

        # μ
        tk.Label(frm, text="μ:", font=fnt).pack(side="left")
        vmu = tk.DoubleVar(value=xmin + xspan * (i + 0.5) / n)
        tk.Entry(frm, textvariable=vmu, width=7, font=fnt,
                 justify="right").pack(side="left", padx=(0, 4))

        # σ
        tk.Label(frm, text="σ:", font=fnt).pack(side="left")
        vsig = tk.DoubleVar(value=xspan / (4 * n))
        tk.Entry(frm, textvariable=vsig, width=7, font=fnt,
                 justify="right").pack(side="left")

        gauss_filas.append((va, vmu, vsig))

# ================================================================================================================================================ botones ajuste ⚙️

cmb_ajuste = ttk.Combobox(frm_adj, values=tipos_ajuste, state="readonly", width=10, font=fnt)
cmb_ajuste.set(" Ajuste ")
cmb_ajuste.pack(side="left", padx=(1,0), fill="x")

btn_ajustar = tk.Button(frm_adj, text=" 🚀", width=4, anchor="e", font=fnt, command=ajustar_curva)
btn_ajustar.pack(side="right", padx=(1,0), pady=(1,1))

# ── Combo de regresión (oculto por defecto; aparece al elegir "Lineal") ──
frm_reg_extra = tk.Frame(frm_fit, width=16)
# ⚠️ NO se empaca aquí; se muestra/oculta dinámicamente.

# ── Fila 1: combo + botón 🚀 ──
frm_reg_fila1 = tk.Frame(frm_reg_extra)
frm_reg_fila1.pack(side="top", padx=(0,0), fill="x")

cmb_reg = ttk.Combobox(frm_reg_fila1, values=tipos_regresion, state="readonly", width=10, font=fnt)
cmb_reg.set(" Método")
cmb_reg.pack(side="left", padx=(0,0), fill="x")

btn_reg = tk.Button(frm_reg_fila1, text=" 🚀 ", width=4, anchor="e", font=fnt, command=aplicar_regresion)
btn_reg.pack(side="right", padx=(1,0), pady=(1,1))



frm_reg_opts = tk.Frame(frm_reg_extra)
frm_reg_g = tk.Frame(frm_reg_opts)

tk.Label(frm_reg_g, text="G:", font=fnt).pack(side="left", padx=(4, 1))
spn_reg_grado = tk.Spinbox(frm_reg_g, from_=1, to=10, increment=1, width=3, font=fnt, justify="right", textvariable=grado_reg_var)
spn_reg_grado.pack(side="left", padx=(0, 6))

# — Alpha (Ridge/Lasso/Elastic Net) —
frm_reg_alpha = tk.Frame(frm_reg_opts)
# ⚠️ NO se empaca aquí; _al_cambiar_reg lo muestra/oculta.
tk.Label(frm_reg_alpha, text="α:", font=fnt).pack(side="left", padx=(0, 1))
ent_reg_alpha = tk.Entry(frm_reg_alpha, textvariable=alpha_reg_var, width=6, font=fnt, justify="right")
ent_reg_alpha.pack(side="left", padx=(0, 4))

# — ρ / l1_ratio (Elastic Net) —
frm_reg_l1 = tk.Frame(frm_reg_opts)
# ⚠️ NO se empaca aquí; _al_cambiar_reg lo muestra/oculta.
tk.Label(frm_reg_l1, text="ρ:", font=fnt).pack(side="left", padx=(0, 1))
ent_reg_l1ratio = tk.Entry(frm_reg_l1, textvariable=l1_ratio_var, width=5, font=fnt, justify="right")
ent_reg_l1ratio.pack(side="left", padx=(0, 4))

# — ε / epsilon (Huber) —
frm_reg_eps = tk.Frame(frm_reg_opts)
# ⚠️ NO se empaca aquí; _al_cambiar_reg lo muestra/oculta.
tk.Label(frm_reg_eps, text="ε:", font=fnt).pack(side="left", padx=(0, 1))
ent_reg_eps = tk.Entry(frm_reg_eps, textvariable=epsilon_reg_var, width=5, font=fnt, justify="right")
ent_reg_eps.pack(side="left", padx=(0, 4))

# — Umbral (Logística) —
frm_reg_umbral = tk.Frame(frm_reg_opts)
# ⚠️ NO se empaca aquí; _al_cambiar_reg lo muestra/oculta.
tk.Label(frm_reg_umbral, text="Umbral:", font=fnt).pack(side="left", padx=(0, 1))
ent_reg_umbral = tk.Entry(frm_reg_umbral, textvariable=umbral_reg_var, width=6, font=fnt, justify="right")
ent_reg_umbral.pack(side="left", padx=(0, 4))

# — Dirección (Stepwise) —
frm_reg_dir = tk.Frame(frm_reg_opts)
# ⚠️ NO se empaca aquí; _al_cambiar_reg lo muestra/oculta.
tk.Label(frm_reg_dir, text="Dir:", font=fnt).pack(side="left", padx=(0, 1))
cmb_reg_dir = ttk.Combobox(frm_reg_dir, values=["Forward", "Backward"],
                            state="readonly", width=8, font=fnt)
cmb_reg_dir.set("Forward")
cmb_reg_dir.pack(side="left", padx=(0, 4))

# — τ / cuantil (Quantile Regression) —
frm_reg_tau = tk.Frame(frm_reg_opts)
# ⚠️ NO se empaca aquí; _al_cambiar_reg lo muestra/oculta.
tk.Label(frm_reg_tau, text="τ:", font=fnt).pack(side="left", padx=(0, 1))
ent_reg_tau = tk.Entry(frm_reg_tau, textvariable=tau_reg_var, width=5, font=fnt, justify="right")
ent_reg_tau.pack(side="left", padx=(0, 4))

# — Nudos (Splines) —
frm_reg_nudos = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_nudos, text="Nudos:", font=fnt).pack(side="left", padx=(0, 1))
spn_reg_nudos = tk.Spinbox(frm_reg_nudos, from_=2, to=20, increment=1, width=3, font=fnt, justify="right", textvariable=nudos_spline_var)
spn_reg_nudos.pack(side="top", padx=(0, 4))

# — Grado del spline (Splines) —
frm_reg_gspline = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_gspline, text="G:", font=fnt).pack(side="left", padx=(0, 1))
spn_reg_gspline = tk.Spinbox(frm_reg_gspline, from_=1, to=5, increment=1, width=3, font=fnt, justify="right", textvariable=grado_spline_var)
spn_reg_gspline.pack(side="top", padx=(0, 4))

# — Kernel (SVR) —
frm_reg_kernel = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_kernel, text="Kernel:", font=fnt).pack(side="left", padx=(0, 1))
cmb_reg_kernel = ttk.Combobox(frm_reg_kernel, values=["rbf", "linear", "poly", "sigmoid"], state="readonly", width=7, font=fnt, textvariable=kernel_svr_var)
cmb_reg_kernel.pack(side="left", padx=(0, 4))

# — C (SVR) —
frm_reg_C = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_C, text="C:", font=fnt).pack(side="left", padx=(0, 1))
ent_reg_C = tk.Entry(frm_reg_C, textvariable=c_svr_var, width=5, font=fnt, justify="right")
ent_reg_C.pack(side="left", padx=(0, 4))

# — ε (SVR) —
frm_reg_eps_svr = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_eps_svr, text="ε:", font=fnt).pack(side="left", padx=(0, 1))
ent_reg_eps_svr = tk.Entry(frm_reg_eps_svr, textvariable=eps_svr_var, width=5, font=fnt, justify="right")
ent_reg_eps_svr.pack(side="left", padx=(0, 4))

# — Vecinos (KNN) —
frm_reg_k = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_k, text="Vecinos:", font=fnt).pack(side="left", padx=(0, 1))
spn_reg_k = tk.Spinbox(frm_reg_k, from_=1, to=50, increment=1, width=3, font=fnt, justify="right", textvariable=k_knn_var)
spn_reg_k.pack(side="left", padx=(0, 4))

# — Pesos (KNN) —
frm_reg_weights = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_weights, text="Pesos:", font=fnt).pack(side="left", padx=(0, 1))
cmb_reg_weights = ttk.Combobox(frm_reg_weights, values=["uniform", "distance"], state="readonly", width=8, font=fnt, textvariable=weights_knn_var)
cmb_reg_weights.pack(side="left", padx=(0, 4))

# — α (Poisson) —
frm_reg_alpha_pois = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_alpha_pois, text="α:", font=fnt).pack(side="left", padx=(0, 1))
ent_reg_alpha_pois = tk.Entry(frm_reg_alpha_pois, textvariable=alpha_poisson_var, width=7, font=fnt, justify="right")
ent_reg_alpha_pois.pack(side="left", padx=(0, 4))

# — Nudos (GAM) —
frm_reg_nudos_gam = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_nudos_gam, text="Nudos:", font=fnt).pack(side="left", padx=(0, 1))
spn_reg_nudos_gam = tk.Spinbox(frm_reg_nudos_gam, from_=2, to=20, increment=1, width=3, font=fnt, justify="right", textvariable=nudos_gam_var)
spn_reg_nudos_gam.pack(side="left", padx=(0, 4))

# — Componentes (PLS) —
frm_reg_ncomp = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_ncomp, text="Componentes:", font=fnt).pack(side="left", padx=(0, 1))
spn_reg_ncomp = tk.Spinbox(frm_reg_ncomp, from_=1, to=10, increment=1, width=3, font=fnt, justify="right", textvariable=n_components_pls_var)
spn_reg_ncomp.pack(side="left", padx=(0, 4))

# — Kernel (Kernel Ridge) —
frm_reg_kr_kernel = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_kr_kernel, text="Kernel:", font=fnt).pack(side="left", padx=(0, 1))
cmb_reg_kr_kernel = ttk.Combobox(frm_reg_kr_kernel, values=["rbf", "linear", "poly", "laplacian"], state="readonly", width=8, font=fnt, textvariable=kernel_kr_var)
cmb_reg_kr_kernel.pack(side="left", padx=(0, 4))

# — α (Kernel Ridge) —
frm_reg_kr_alpha = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_kr_alpha, text="α:", font=fnt).pack(side="left", padx=(0, 1))
ent_reg_kr_alpha = tk.Entry(frm_reg_kr_alpha, textvariable=alpha_kr_var, width=6, font=fnt, justify="right")
ent_reg_kr_alpha.pack(side="left", padx=(0, 4))

# — Componentes (PLS) —
frm_reg_ncomp = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_ncomp, text="Componentes:", font=fnt).pack(side="left", padx=(0, 1))
spn_reg_ncomp = tk.Spinbox(frm_reg_ncomp, from_=1, to=10, increment=1, width=3, font=fnt, justify="right", textvariable=n_components_pls_var)
spn_reg_ncomp.pack(side="left", padx=(0, 4))

# — CV auto (Ridge piloto) —
frm_reg_cv_auto = tk.Frame(frm_reg_opts)
chk_reg_cv_auto = tk.Checkbutton(frm_reg_cv_auto, text="CV auto", variable=cv_auto_reg_var, font=fnt)
chk_reg_cv_auto.pack(side="left", padx=(0, 4))

# — Kernel (GPR) —
frm_reg_gpr_kernel = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_gpr_kernel, text="Kernel:", font=fnt).pack(side="left", padx=(0, 1))
cmb_reg_gpr_kernel = ttk.Combobox(frm_reg_gpr_kernel, values=["RBF", "Matern", "RationalQuadratic"], state="readonly", width=14, font=fnt, textvariable=kernel_gpr_var)
cmb_reg_gpr_kernel.pack(side="left", padx=(0, 4))

# — alpha / ruido (GPR) —
frm_reg_gpr_alpha = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_gpr_alpha, text="Ruido α:", font=fnt).pack(side="left", padx=(0, 1))
ent_reg_gpr_alpha = tk.Entry(frm_reg_gpr_alpha, textvariable=alpha_gpr_var, width=8, font=fnt, justify="right")
ent_reg_gpr_alpha.pack(side="left", padx=(0, 4))

# — Capas ocultas (MLPRegressor) —
frm_reg_mlp_layers = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_mlp_layers, text="Capas:", font=fnt).pack(side="left", padx=(0, 1))
ent_reg_mlp_layers = tk.Entry(frm_reg_mlp_layers, textvariable=hidden_layers_mlpreg_var, width=8, font=fnt, justify="right")
ent_reg_mlp_layers.pack(side="left", padx=(0, 4))

# — Activación (MLPRegressor) —
frm_reg_mlp_act = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_mlp_act, text="Activ:", font=fnt).pack(side="left", padx=(0, 1))
cmb_reg_mlp_act = ttk.Combobox(frm_reg_mlp_act, values=["relu", "tanh", "logistic", "identity"], state="readonly", width=8, font=fnt, textvariable=activation_mlpreg_var)
cmb_reg_mlp_act.pack(side="left", padx=(0, 4))

# — α (MLPRegressor) —
frm_reg_mlp_alpha = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_mlp_alpha, text="α:", font=fnt).pack(side="left", padx=(0, 1))
ent_reg_mlp_alpha = tk.Entry(frm_reg_mlp_alpha, textvariable=alpha_mlpreg_var, width=7, font=fnt, justify="right")
ent_reg_mlp_alpha.pack(side="left", padx=(0, 4))

# — Iteraciones (XGBoost regresión) —
frm_reg_xgb_iter = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_xgb_iter, text="Iter:", font=fnt).pack(side="left", padx=(0, 1))
spn_reg_xgb_iter = tk.Spinbox(frm_reg_xgb_iter, from_=10, to=500, increment=10, width=4, font=fnt, justify="right", textvariable=n_estimators_xgb_var)
spn_reg_xgb_iter.pack(side="left", padx=(0, 4))

# — Learning rate (XGBoost regresión) —
frm_reg_xgb_lr = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_xgb_lr, text="LR:", font=fnt).pack(side="left", padx=(0, 1))
ent_reg_xgb_lr = tk.Entry(frm_reg_xgb_lr, textvariable=lr_xgb_var, width=5, font=fnt, justify="right")
ent_reg_xgb_lr.pack(side="left", padx=(0, 4))

# — Profundidad (XGBoost regresión) —
frm_reg_xgb_depth = tk.Frame(frm_reg_opts)
tk.Label(frm_reg_xgb_depth, text="Prof:", font=fnt).pack(side="left", padx=(0, 1))
spn_reg_xgb_depth = tk.Spinbox(frm_reg_xgb_depth, from_=1, to=15, increment=1, width=3, font=fnt, justify="right",
                                textvariable=depth_xgb_var)
spn_reg_xgb_depth.pack(side="left", padx=(0, 4))

# — CV 5-fold (para todos los métodos de regresión) —
frm_reg_cv = tk.Frame(frm_reg_opts)
chk_reg_cv = tk.Checkbutton(frm_reg_cv, text="CV 5-fold",
                            variable=cv_reg_var,
                            font=fnt)
chk_reg_cv.pack(side="left", padx=(0, 4))

def _al_cambiar_ajuste(event=None):
    """Muestra el combo de regresión sólo cuando se elige 'Lineal'."""
    if cmb_ajuste.get().strip() == "Regresión":
        frm_reg_extra.pack(side="top", after=frm_adj, pady=(2, 0))
    else:
        frm_reg_extra.pack_forget()
cmb_ajuste.bind("<<ComboboxSelected>>", _al_cambiar_ajuste)

def _al_cambiar_reg(event=None):
    """Muestra las opciones (G / α / ρ / ε / Umbral / Dir / τ / Nudos / Kernel / Capas...) según el método."""
    metodo = cmb_reg.get().strip()

    # ── 1. Contenedor general (UNA sola vez) ──
    if metodo in ("Ridge (L2)", "Lasso (L1)", "Elastic Net",
              "Polinomial", "Splines", "GAM", "PLS", "Kernel Ridge",
              "GPR", "MLP", "XGBoost", "Robusta (Huber)", "Robusta (RANSAC)",
              "Theil-Sen", "SVR", "KNN", "Poisson", "Logística", "Stepwise", "Cuantiles", "Bayesiana"):
        frm_reg_opts.pack(side="top", fill="x", pady=(2, 0), after=frm_reg_fila1)
    else:
        frm_reg_opts.pack_forget()

    # ── 2. Cada sub-frame según el método ──

    # Grado (Ridge/Lasso/EN/Polinomial/Stepwise)
    if metodo in ("Ridge (L2)", "Lasso (L1)", "Elastic Net",
                  "Polinomial", "Stepwise"):
        frm_reg_g.pack(side="left", padx=(0, 4))
    else:
        frm_reg_g.pack_forget()

    # α (Ridge/Lasso/EN)
    if metodo in ("Ridge (L2)", "Lasso (L1)", "Elastic Net"):
        frm_reg_alpha.pack(side="left", padx=(0, 4))
    else:
        frm_reg_alpha.pack_forget()

    # ρ (Elastic Net)
    if metodo == "Elastic Net":
        frm_reg_l1.pack(side="left", padx=(0, 4))
    else:
        frm_reg_l1.pack_forget()

    # ε (Huber)
    if metodo == "Robusta (Huber)":
        frm_reg_eps.pack(side="left", padx=(0, 4))
    else:
        frm_reg_eps.pack_forget()

    # Umbral (Logística)
    if metodo == "Logística":
        frm_reg_umbral.pack(side="left", padx=(0, 4))
    else:
        frm_reg_umbral.pack_forget()

    # Dir (Stepwise)
    if metodo == "Stepwise":
        frm_reg_dir.pack(side="left", padx=(0, 4))
    else:
        frm_reg_dir.pack_forget()

    # τ (Cuantiles)
    if metodo == "Cuantiles":
        frm_reg_tau.pack(side="left", padx=(0, 4))
    else:
        frm_reg_tau.pack_forget()

    # Nudos y Grado Spline (Splines)
    if metodo == "Splines":
        frm_reg_nudos.pack(side="left", padx=(0, 4), pady=(1,1))
        frm_reg_gspline.pack(side="left", padx=(0, 4), pady=(1,1))
    else:
        frm_reg_nudos.pack_forget()
        frm_reg_gspline.pack_forget()

    # Kernel, C, ε (SVR)
    if metodo == "SVR":
        frm_reg_kernel.pack(side="left", padx=(0, 4))
        frm_reg_C.pack(side="left", padx=(0, 4))
        frm_reg_eps_svr.pack(side="left", padx=(0, 4))
    else:
        frm_reg_kernel.pack_forget()
        frm_reg_C.pack_forget()
        frm_reg_eps_svr.pack_forget()

    # Vecinos y Pesos (KNN)
    if metodo == "KNN":
        frm_reg_k.pack(side="left", padx=(0, 4))
        frm_reg_weights.pack(side="left", padx=(0, 4))
    else:
        frm_reg_k.pack_forget()
        frm_reg_weights.pack_forget()

    # α (Poisson)
    if metodo == "Poisson":
        frm_reg_alpha_pois.pack(side="left", padx=(0, 4))
    else:
        frm_reg_alpha_pois.pack_forget()

    # Nudos (GAM)
    if metodo == "GAM":
        frm_reg_nudos_gam.pack(side="left", padx=(0, 4))
    else:
        frm_reg_nudos_gam.pack_forget()

    # Componentes (PLS)
    if metodo == "PLS":
        frm_reg_ncomp.pack(side="left", padx=(0, 4))
    else:
        frm_reg_ncomp.pack_forget()

    # Kernel y α (Kernel Ridge)
    if metodo == "Kernel Ridge":
        frm_reg_kr_kernel.pack(side="left", padx=(0, 4))
        frm_reg_kr_alpha.pack(side="left", padx=(0, 4))
    else:
        frm_reg_kr_kernel.pack_forget()
        frm_reg_kr_alpha.pack_forget()

    # CV auto (Ridge piloto)
    if metodo == "Ridge (L2)":
        frm_reg_cv_auto.pack(side="left", padx=(0, 4))
    else:
        frm_reg_cv_auto.pack_forget()

    # Kernel y alpha (GPR)
    if metodo == "GPR":
        frm_reg_gpr_kernel.pack(side="left", padx=(0, 4))
        frm_reg_gpr_alpha.pack(side="left", padx=(0, 4))
    else:
        frm_reg_gpr_kernel.pack_forget()
        frm_reg_gpr_alpha.pack_forget()

    # Capas, Activación y α (MLPRegressor)
    if metodo == "MLP":
        frm_reg_mlp_layers.pack(side="left", padx=(0, 4))
        frm_reg_mlp_act.pack(side="left", padx=(0, 4))
        frm_reg_mlp_alpha.pack(side="left", padx=(0, 4))
    else:
        frm_reg_mlp_layers.pack_forget()
        frm_reg_mlp_act.pack_forget()
        frm_reg_mlp_alpha.pack_forget()

    # Iter, LR, Prof (XGBoost regresión)
    if metodo == "XGBoost":
        frm_reg_xgb_iter.pack(side="left", padx=(0, 4))
        frm_reg_xgb_lr.pack(side="left", padx=(0, 4))
        frm_reg_xgb_depth.pack(side="left", padx=(0, 4))
    else:
        frm_reg_xgb_iter.pack_forget()
        frm_reg_xgb_lr.pack_forget()
        frm_reg_xgb_depth.pack_forget()
 
    if metodo in ("Ridge (L2)", "Lasso (L1)", "Elastic Net", "Polinomial",
              "Splines", "GAM", "PLS", "Kernel Ridge", "GPR", "MLP",
              "Robusta (Huber)", "Robusta (RANSAC)", "Theil-Sen",
              "Cuantiles", "SVR", "KNN", "Poisson", "Stepwise", "Bayesiana"):
        frm_reg_cv.pack(side="left", padx=(0, 4))
    else:
        frm_reg_cv.pack_forget()
    
    # ── 3. SIEMPRE AL FINAL: ocultar contenedor si quedó vacío ──
    tiene_hijos = any(w.winfo_manager() for w in frm_reg_opts.winfo_children())
    if not tiene_hijos:
        frm_reg_opts.pack_forget()

cmb_reg.bind("<<ComboboxSelected>>", _al_cambiar_reg)

# ================================================================================================================ Clasificación

frm_clf_fila1 = tk.Frame(frm_clf)
frm_clf_fila1.pack(side="top", fill="x")

cmb_clf = ttk.Combobox(frm_clf_fila1, values=tipos_clasificacion, state="readonly", width=10, font=fnt)
cmb_clf.set(" Método ")
cmb_clf.pack(side="left", padx=(1,1))

btn_clf = tk.Button(frm_clf_fila1, text=" 🚀 ", width=4, anchor="e", font=fnt, command=aplicar_clasificacion)
btn_clf.pack(side="right", padx=(1,0), pady=(1,1))

frm_clf_opts = tk.Frame(frm_clf)

# — Vecinos (KNN clasificador) —
frm_clf_k = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_k, text="Vecinos:", font=fnt).pack(side="left", padx=(0, 1))
spn_clf_k = tk.Spinbox(frm_clf_k, from_=1, to=50, increment=1, width=3, font=fnt, justify="right", textvariable=k_clf_var)
spn_clf_k.pack(side="left", padx=(0, 4))

# — Pesos (KNN clasificador) —
frm_clf_weights = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_weights, text="Pesos:", font=fnt).pack(side="left", padx=(0, 1))
cmb_clf_weights = ttk.Combobox(frm_clf_weights, values=["uniform", "distance"], state="readonly", width=8, font=fnt, textvariable=weights_clf_var)
cmb_clf_weights.pack(side="left", padx=(0, 4))

# — CV 5-fold (opcional, común a todos los clasificadores) —
frm_clf_cv = tk.Frame(frm_clf_opts)
chk_clf_cv = tk.Checkbutton(frm_clf_cv, text="CV 5-fold", variable=cv_clf_var, font=fnt)
chk_clf_cv.pack(side="left", padx=(0, 4))

# — Profundidad (Decision Tree) —
frm_clf_depth = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_depth, text="Profundidad:", font=fnt).pack(side="left", padx=(0, 1))
spn_clf_depth = tk.Spinbox(frm_clf_depth, from_=1, to=20, increment=1, width=3, font=fnt, justify="right", textvariable=depth_clf_var)
spn_clf_depth.pack(side="left", padx=(0, 4))

# — Criterio (Decision Tree) —
frm_clf_criterion = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_criterion, text="Criterio:", font=fnt).pack(side="left", padx=(0, 1))
cmb_clf_criterion = ttk.Combobox(frm_clf_criterion, values=["gini", "entropy"], state="readonly", width=8, font=fnt, textvariable=criterion_clf_var)
cmb_clf_criterion.pack(side="left", padx=(0, 4))

# — Árboles (Random Forest) —
frm_clf_trees = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_trees, text="Árboles:", font=fnt).pack(side="left", padx=(0, 1))
spn_clf_trees = tk.Spinbox(frm_clf_trees, from_=10, to=500, increment=10, width=4, font=fnt, justify="right", textvariable=n_estimators_clf_var)
spn_clf_trees.pack(side="left", padx=(0, 4))

# — Kernel (SVM clasificador) —
frm_clf_kernel = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_kernel, text="Kernel:", font=fnt).pack(side="left", padx=(0, 1))
cmb_clf_kernel = ttk.Combobox(frm_clf_kernel, values=["rbf", "linear", "poly", "sigmoid"], state="readonly", width=7, font=fnt, textvariable=kernel_svm_clf_var)
cmb_clf_kernel.pack(side="left", padx=(0, 4))

# — C (SVM clasificador) —
frm_clf_C = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_C, text="C:", font=fnt).pack(side="left", padx=(0, 1))
ent_clf_C = tk.Entry(frm_clf_C, textvariable=c_svm_clf_var, width=5, font=fnt, justify="right")
ent_clf_C.pack(side="left", padx=(0, 4))

# — Árboles (Gradient Boosting) —
frm_clf_gb_trees = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_gb_trees, text="Árboles:", font=fnt).pack(side="left", padx=(0, 1))
spn_clf_gb_trees = tk.Spinbox(frm_clf_gb_trees, from_=10, to=500, increment=10, width=4, font=fnt, justify="right", textvariable=n_estimators_gb_var)
spn_clf_gb_trees.pack(side="left", padx=(0, 4))

# — Learning rate (Gradient Boosting) —
frm_clf_gb_lr = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_gb_lr, text="LR:", font=fnt).pack(side="left", padx=(0, 1))
ent_clf_gb_lr = tk.Entry(frm_clf_gb_lr, textvariable=learning_rate_gb_var, width=5, font=fnt, justify="right")
ent_clf_gb_lr.pack(side="left", padx=(0, 4))

# — Profundidad (Gradient Boosting) —
frm_clf_gb_depth = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_gb_depth, text="Prof:", font=fnt).pack(side="left", padx=(0, 1))
spn_clf_gb_depth = tk.Spinbox(frm_clf_gb_depth, from_=1, to=10, increment=1, width=3, font=fnt, justify="right", textvariable=depth_gb_var)
spn_clf_gb_depth.pack(side="left", padx=(0, 4))

# — Capas ocultas (MLP) —
frm_clf_mlp_layers = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_mlp_layers, text="Capas:", font=fnt).pack(side="left", padx=(0, 1))
ent_clf_mlp_layers = tk.Entry(frm_clf_mlp_layers, textvariable=hidden_layers_mlp_var, width=8, font=fnt, justify="right")
ent_clf_mlp_layers.pack(side="left", padx=(0, 4))

# — Activación (MLP) —
frm_clf_mlp_act = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_mlp_act, text="Activ:", font=fnt).pack(side="left", padx=(0, 1))
cmb_clf_mlp_act = ttk.Combobox(frm_clf_mlp_act, values=["relu", "tanh", "logistic", "identity"], state="readonly", width=8, font=fnt, textvariable=activation_mlp_var)
cmb_clf_mlp_act.pack(side="left", padx=(0, 4))

# — α (MLP) —
frm_clf_mlp_alpha = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_mlp_alpha, text="α:", font=fnt).pack(side="left", padx=(0, 1))
ent_clf_mlp_alpha = tk.Entry(frm_clf_mlp_alpha, textvariable=alpha_mlp_var, width=7, font=fnt, justify="right")
ent_clf_mlp_alpha.pack(side="left", padx=(0, 4))

# — Iteraciones (HistGradientBoosting) —
frm_clf_hgb_iter = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_hgb_iter, text="Iter:", font=fnt).pack(side="left", padx=(0, 1))
spn_clf_hgb_iter = tk.Spinbox(frm_clf_hgb_iter, from_=10, to=500, increment=10, width=4, font=fnt, justify="right", textvariable=max_iter_hgb_var)
spn_clf_hgb_iter.pack(side="left", padx=(0, 4))

# — Learning rate (HistGradientBoosting) —
frm_clf_hgb_lr = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_hgb_lr, text="LR:", font=fnt).pack(side="left", padx=(0, 1))
ent_clf_hgb_lr = tk.Entry(frm_clf_hgb_lr, textvariable=lr_hgb_var, width=5, font=fnt, justify="right")
ent_clf_hgb_lr.pack(side="left", padx=(0, 4))

# — Profundidad (HistGradientBoosting) —
frm_clf_hgb_depth = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_hgb_depth, text="Prof:", font=fnt).pack(side="left", padx=(0, 1))
spn_clf_hgb_depth = tk.Spinbox(frm_clf_hgb_depth, from_=1, to=10, increment=1, width=3, font=fnt, justify="right", textvariable=depth_hgb_var)
spn_clf_hgb_depth.pack(side="left", padx=(0, 4))

# — Iteraciones (XGBoost clasificación) —
frm_clf_xgb_iter = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_xgb_iter, text="Iter:", font=fnt).pack(side="left", padx=(0, 1))
spn_clf_xgb_iter = tk.Spinbox(frm_clf_xgb_iter, from_=10, to=500, increment=10, width=4, font=fnt, justify="right", textvariable=n_estimators_xgb_var)
spn_clf_xgb_iter.pack(side="left", padx=(0, 4))

# — Learning rate (XGBoost clasificación) —
frm_clf_xgb_lr = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_xgb_lr, text="LR:", font=fnt).pack(side="left", padx=(0, 1))
ent_clf_xgb_lr = tk.Entry(frm_clf_xgb_lr, textvariable=lr_xgb_var, width=5, font=fnt, justify="right")
ent_clf_xgb_lr.pack(side="left", padx=(0, 4))

# — Profundidad (XGBoost clasificación) —
frm_clf_xgb_depth = tk.Frame(frm_clf_opts)
tk.Label(frm_clf_xgb_depth, text="Prof:", font=fnt).pack(side="left", padx=(0, 1))
spn_clf_xgb_depth = tk.Spinbox(frm_clf_xgb_depth, from_=1, to=15, increment=1, width=3, font=fnt, justify="right", textvariable=depth_xgb_var)
spn_clf_xgb_depth.pack(side="left", padx=(0, 4))

def _al_cambiar_clf(event=None):
    """Muestra las opciones según el clasificador elegido."""
    metodo = cmb_clf.get().strip()

    # Contenedor general
    if metodo in ("KNN", "Naive Bayes", "Decision Tree", "Random Forest",
                  "SVM", "LDA", "QDA",  "Gradient Boosting", "HistGradientBoosting", "MLP", "XGBoost"):
        frm_clf_opts.pack(side="top", fill="x", pady=(2, 0), after=frm_clf_fila1)
    else:
        frm_clf_opts.pack_forget()

    # Vecinos y Pesos (KNN)
    if metodo == "KNN":
        frm_clf_k.pack(side="left", padx=(0, 4))
        frm_clf_weights.pack(side="left", padx=(0, 4))
    else:
        frm_clf_k.pack_forget()
        frm_clf_weights.pack_forget()

    # Profundidad y Criterio (Decision Tree y Random Forest)
    if metodo in ("Decision Tree", "Random Forest"):
        frm_clf_depth.pack(side="left", padx=(0, 4))
        frm_clf_criterion.pack(side="left", padx=(0, 4))
    else:
        frm_clf_depth.pack_forget()
        frm_clf_criterion.pack_forget()

    # Árboles (Random Forest)
    if metodo == "Random Forest":
        frm_clf_trees.pack(side="left", padx=(0, 4))
    else:
        frm_clf_trees.pack_forget()

    # Kernel y C (SVM)
    if metodo == "SVM":
        frm_clf_kernel.pack(side="left", padx=(0, 4))
        frm_clf_C.pack(side="left", padx=(0, 4))
    else:
        frm_clf_kernel.pack_forget()
        frm_clf_C.pack_forget()

    # Árboles, LR y Profundidad (Gradient Boosting)
    if metodo == "Gradient Boosting":
        frm_clf_gb_trees.pack(side="left", padx=(0, 4))
        frm_clf_gb_lr.pack(side="left", padx=(0, 4))
        frm_clf_gb_depth.pack(side="left", padx=(0, 4))
    else:
        frm_clf_gb_trees.pack_forget()
        frm_clf_gb_lr.pack_forget()
        frm_clf_gb_depth.pack_forget()

        # Iteraciones, LR y Profundidad (HistGradientBoosting)
    if metodo == "HistGradientBoosting":
        frm_clf_hgb_iter.pack(side="left", padx=(0, 4))
        frm_clf_hgb_lr.pack(side="left", padx=(0, 4))
        frm_clf_hgb_depth.pack(side="left", padx=(0, 4))
    else:
        frm_clf_hgb_iter.pack_forget()
        frm_clf_hgb_lr.pack_forget()
        frm_clf_hgb_depth.pack_forget()

     # Iter, LR, Prof (XGBoost clasificación)
    if metodo == "XGBoost":
        frm_clf_xgb_iter.pack(side="left", padx=(0, 4))
        frm_clf_xgb_lr.pack(side="left", padx=(0, 4))
        frm_clf_xgb_depth.pack(side="left", padx=(0, 4))
    else:
        frm_clf_xgb_iter.pack_forget()
        frm_clf_xgb_lr.pack_forget()
        frm_clf_xgb_depth.pack_forget()
        
    # CV 5-fold (común a todos los clasificadores)
    if metodo in ("KNN", "Naive Bayes", "Decision Tree", "Random Forest", "SVM", "LDA", "QDA", "Gradient Boosting", "HistGradientBoosting", "MLP", "XGBoost"):
        frm_clf_cv.pack(side="left", padx=(0, 4))
    else:
        frm_clf_cv.pack_forget()

    tiene_hijos = any(w.winfo_manager() for w in frm_clf_opts.winfo_children())
    if not tiene_hijos:
        frm_clf_opts.pack_forget()

# ================================================================================================================================================ botones generar

freq_gen_var = tk.IntVar(value=1)
int_gen_var = tk.IntVar(value=0)
puerto_gen_var = tk.IntVar(value=25)

frm_gen_fila1 = tk.Frame(frm_gen)
frm_gen_fila1.pack(side="top", fill="x")

tipos_senal = [" Señal", "Seno", "Cuadrada", "Sierra", "Contínua"]
cmb_gen = ttk.Combobox(frm_gen_fila1, values=tipos_senal, state="readonly", width=10, font=fnt)
cmb_gen.set(" Señal")
cmb_gen.pack(side="left", padx=(1, 1))

btn_gen_aplicar = tk.Button(frm_gen_fila1, text=" 🚀", width=4, font=fnt, command=cmd_genfncc)
btn_gen_aplicar.pack(side="right", padx=(1, 1), pady=(1, 1))

frm_gen_opts = tk.Frame(frm_gen)
frm_gen_freq = tk.Frame(frm_gen_opts)
tk.Label(frm_gen_freq, text="F:", font=fnt).pack(side="left", padx=(0, 1))
spn_gen_freq = tk.Spinbox(frm_gen_freq, from_=0, to=312, increment=1, width=4, font=fnt, justify="right", textvariable=freq_gen_var)
spn_gen_freq.pack(side="left", padx=(0, 4))

# — Intensidad (todas las señales) —
frm_gen_int = tk.Frame(frm_gen_opts)
tk.Label(frm_gen_int, text="I:", font=fnt).pack(side="left", padx=(0, 1))
spn_gen_int = tk.Spinbox(frm_gen_int, from_=0, to=255, increment=1, width=4, font=fnt, justify="right", textvariable=int_gen_var)
spn_gen_int.pack(side="left", padx=(0, 4))

# — Puerto DAC (sólo para Continua) —
frm_gen_puerto = tk.Frame(frm_gen_opts)
tk.Label(frm_gen_puerto, text="DAC:", font=fnt).pack(side="left", padx=(0, 1))
spn_gen_puerto = tk.Spinbox(frm_gen_puerto, values=[25, 26], increment=1, width=4, font=fnt, justify="right", textvariable=puerto_gen_var)
spn_gen_puerto.pack(side="left", padx=(0, 4))

def _al_cambiar_gen(event=None):
    senal = cmb_gen.get().strip()
    if senal in ("Seno", "Cuadrada", "Sierra", "Triangular", "Contínua"):
        frm_gen_opts.pack(side="top", fill="x", pady=(2, 0), after=frm_gen_fila1)
    else:
        frm_gen_opts.pack_forget()

    if senal in ("Seno", "Cuadrada", "Sierra", "Triangular"):
        frm_gen_freq.pack(side="left", padx=(0, 4))
    else:
        frm_gen_freq.pack_forget()

    if senal in ("Contínua"):
        frm_gen_int.pack(side="left", padx=(0, 4))
    else:
        frm_gen_int.pack_forget()

    # Puerto DAC (todas las señales, no sólo Continua)
    if senal in ("Seno", "Cuadrada", "Sierra", "Triangular", "Contínua"):
        frm_gen_puerto.pack(side="left", padx=(0, 4))
    else:
        frm_gen_puerto.pack_forget()

cmb_gen.bind("<<ComboboxSelected>>", _al_cambiar_gen)

# ================================================================================================================================================ botones limpiar 🧹

frm_cln = tk.Frame(frm_clean, width=16)
frm_cln.pack(side="top", fill="x")

btn_eliminar = tk.Menubutton(frm_cln, text=" Limpiar", width=16, anchor="e", font=fnt, relief="raised")
btn_eliminar.pack(fill="x", padx=(0,0), pady=(4, 4))

mnu_eliminar = tk.Menu(btn_eliminar, tearoff=0)
btn_eliminar.config(menu=mnu_eliminar)

mnu_eliminar.add_command(label="Borrar cálculo", command=cmd_quitar_calculo)
mnu_eliminar.add_command(label="Borrar test", command=cmd_quitar_test)
mnu_eliminar.add_command(label="Borrar filtro", command=cmd_quitar_ultimo_suavizado)
mnu_eliminar.add_command(label="Borrar ajuste", command=cmd_quitar_ajuste)
mnu_eliminar.add_command(label="Borrar regresión", command=cmd_quitar_regresion)
mnu_eliminar.add_command(label="Borrar clasificación", command=cmd_quitar_clasificacion)
mnu_eliminar.add_command(label="Limpiar comentarios", command=cmd_quitar_coment)
mnu_eliminar.add_command(label="Borrar editado", command=cmd_quitar_editado)
mnu_eliminar.add_command(label="Limpiar datos", command=cmd_quitar_datos)
mnu_eliminar.add_command(label="Limpiar Plot", command=cmd_limpiar_plot)
mnu_eliminar.add_command(label="Limpiar todo", command=cmd_limpiar_todo)

# ======================================================================================== plot

fig = Figure(figsize=(5, 4), facecolor="#dddddd")
ax = fig.add_subplot(111)
ax.set_xlabel("Tiempo (s)", c="#333333")
ax.set_ylabel("F(t)", c="#333333")

ax.grid(True, linestyle="--", alpha=0.9, linewidth=1.5)

canvas = FigureCanvasTkAgg(fig, master=frm_plots)
canvas.get_tk_widget().pack(fill="both", expand=True, padx=(0,0), pady=(0,0))

# ── Barra de límites de ejes ────────────────────────────────
frame_limites = tk.Frame(frm_plots, bg="#333333")
frame_limites.pack(side="bottom", fill="x", padx=5, pady=(2, 4))

def _lbl(parent, texto):
    return tk.Label(parent, text=texto, bg="#333333", fg="white", font=("Arial", 9))

# X
_lbl(frame_limites, "X:").pack(side="left", padx=(6, 2))
ent_xmin = tk.Entry(frame_limites, width=8, font=("Arial", 9))
ent_xmin.pack(side="left", padx=1)
_lbl(frame_limites, "→").pack(side="left", padx=1)
ent_xmax = tk.Entry(frame_limites, width=8, font=("Arial", 9))
ent_xmax.pack(side="left", padx=1)

# Y
_lbl(frame_limites, "  Y:").pack(side="left", padx=(12, 2))
ent_ymin = tk.Entry(frame_limites, width=8, font=("Arial", 9))
ent_ymin.pack(side="left", padx=1)
_lbl(frame_limites, "→").pack(side="left", padx=1)
ent_ymax = tk.Entry(frame_limites, width=8, font=("Arial", 9))
ent_ymax.pack(side="left", padx=1)

tk.Button(frame_limites, text=" 🚀 ", command=_aplicar_limites, font=("Arial", 10), padx=8).pack(side="left", padx=(2, 0), pady=(1,1))

tk.Button(frame_limites, text=" 🚗 ", command=_autoscale_ejes,  font=("Arial", 10), padx=8).pack(side="left", padx=(2,0), pady=(1,1))

# ======================================================================================== monitor

scroll_comnt = tk.Scrollbar(frm_coment)
scroll_comnt.pack(side="right", fill="y")

casilla_comnt = tk.Text(frm_coment, font=("Arial", tamano_fuente_comnt), wrap=tk.WORD, yscrollcommand=scroll_comnt.set, bg="#dddddd", height=10)
casilla_comnt.pack(side="top", fill="both", expand=True, padx=(2,4), pady=(2,0))

scroll_comnt.config(command=casilla_comnt.yview)

scroll_datos = tk.Scrollbar(frm_datos)
scroll_datos.pack(side="right", fill="y")

casilla_datos = tk.Text(frm_datos, font=("Courier New", tamano_fuente_comnt), wrap="none", yscrollcommand=scroll_datos.set, bg="#dddddd", height=15)
casilla_datos.pack(side="top", fill="both", expand=True, padx=4, pady=4)

scroll_datos.config(command=casilla_datos.yview)

btn_pltths = tk.Button(frm_btndts, text="Carga", width=4, anchor="c", font=fnt, command=cmd_graficar_desde_casilla)
btn_pltths.pack(side="left", padx=(1,1), pady=(1,1))

btn_TeX = tk.Button(frm_btndts, text=" TeX ", width=4, anchor="c", font=fnt, command=cmd_xpotTeX)
btn_TeX.pack(side="left", padx=(1,1), pady=(1,1))

btn_fx = tk.Button(frm_btndts, text=" Plt f(x) ", width=5, anchor="c", font=("Arial", 10), command=cmd_graficar_expresion)
btn_fx.pack(side="left", padx=(1, 1), pady=(1, 1))

btn_b = tk.Button(frm_btndts, text="A+", width=4, anchor="c", font=fnt, command=aumentar_fuente)
btn_b.pack(side="left", padx=(1,1), pady=(1,1))

btn_c = tk.Button(frm_btndts, text="A-", width=4, anchor="c", font=fnt, command=disminuir_fuente)
btn_c.pack(side="left", padx=(1,1), pady=(1,1))

# ======================================================================================== sistemas

cmb_sistm = ttk.Combobox(frm_sistm, values=Sistemas, state="readonly", font=fnt, width=16, justify="right")
cmb_sistm.set(" Sistema")
cmb_sistm.pack(side="left", padx=(5, 1), pady=(1, 1))

frm_dinamico = ttk.Frame(frm_sistm)
frm_dinamico.pack(side="left", fill="x", expand=True, padx=(2, 2), pady=(2, 2))

cmb_sistm.bind("<<ComboboxSelected>>", _al_cambiar_sistema)

# ======================================================================================== root bind

root.bind("<Control-plus>", lambda e: aumentar_fuente())
root.bind("<Control-minus>", lambda e: disminuir_fuente())
root.bind("<Control-o>", lambda e: cmd_abrir_espectro())
root.bind("<Control-s>", lambda e: cmd_guardar())
root.protocol("WM_DELETE_WINDOW", _al_cerrar_ventana)
casilla_comnt.bind("<<Modified>>", lambda e: _al_modificar_casilla(e, casilla_comnt))
casilla_datos.bind("<<Modified>>", lambda e: _al_modificar_casilla(e, casilla_datos))
canvas.mpl_connect("scroll_event", _on_scroll)
canvas.mpl_connect("button_press_event", _on_press)
canvas.mpl_connect("motion_notify_event", _on_drag)
canvas.mpl_connect("button_release_event", _on_release)

# ======================================================================================== ejecución

list_ports()
root.mainloop()
