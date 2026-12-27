import machine
import time
import sys
import select
import math
from machine import Pin, ADC, DAC, Timer, I2C, SPI

# ---------------- Configuración general ----------------
PIN_ADC       = 34
PIN_DAC       = 25
INTERVALO_MS  = 200
VREF          = 3.3
RESOLUCION    = 4095
PROMED        = 10          # entero
NUM_SAMPLES   = 60

# ---------------- Termopar MAX6675 ----------------
PIN_CS_TC = 5
spi_tc = SPI(1, baudrate=1000000, polarity=0, phase=1,
             sck=Pin(18), miso=Pin(19))
cs_tc  = Pin(PIN_CS_TC, Pin.OUT, value=1)

# ---------------- ADS1115 ----------------
i2c = I2C(0, sda=Pin(21), scl=Pin(22), freq=100000)
ADS1115_ADDR = 0x48
# Single-shot, AIN0 vs GND, PGA ±4.096V, 128 SPS
# bits: OS=1(15), MUX=100(14:12), PGA=001(11:9), MODE=1(8)
#        DR=100(7:5), resto 0 → 0xC3E3 aprox (ajusta DR si quieres)
ADS_CONFIG = 0xC3E3

def leer_ads1115():
    """Devuelve voltaje en AIN0 (single-ended vs GND)."""
    i2c.writeto_mem(ADS1115_ADDR, 0x01, ADS_CONFIG.to_bytes(2, 'big'))
    # esperar a que OS vuelva a 1 (conversión lista)
    for _ in range(10):
        estado = i2c.readfrom_mem(ADS1115_ADDR, 0x01, 2)
        if estado[0] & 0x80:
            break
        time.sleep_ms(2)
    raw_bytes = i2c.readfrom_mem(ADS1115_ADDR, 0x00, 2)
    raw = (raw_bytes[0] << 8) | raw_bytes[1]
    if raw > 32767:
        raw -= 65536
    # PGA ±4.096 V → 1 LSB = 4.096/32768
    return raw * (4.096 / 32768.0)

# ---------------- Periféricos ----------------
adc = ADC(Pin(PIN_ADC))
adc.atten(ADC.ATTN_11DB)
adc.width(ADC.WIDTH_12BIT)

dac = DAC(Pin(PIN_DAC))
dac.write(150)

timer_dac = Timer(0)

# ---------------- Entrada no bloqueante ----------------
poll = select.poll()
poll.register(sys.stdin, select.POLLIN)

# ---------------- Estados ----------------
grabando       = False
leyendo_tpk    = False
leyendo_iic    = False
generando      = False

t0             = 0
ultimo_envio   = 0
ultimo_envio_tc = 0
idx_dac        = 0

# ---------------- Generador ----------------
tipo_onda         = "Ninguna"
frecuencia_actual = 60.0
amplitud_v        = 3.2
offset_v          = 1.6
table = bytearray(NUM_SAMPLES)

def construir_tabla():
    global table
    for i in range(NUM_SAMPLES):
        fase = i / NUM_SAMPLES
        if tipo_onda == "SENO":
            val_norm = math.sin(2 * math.pi * fase)
        elif tipo_onda == "CUADRADA":
            val_norm = 1.0 if fase < 0.5 else -1.0
        elif tipo_onda == "TRIANGULAR":
            if fase < 0.25:
                val_norm = 4 * fase
            elif fase < 0.75:
                val_norm = 2 - 4 * fase
            else:
                val_norm = 4 * fase - 4
        elif tipo_onda == "SIERRA":
            val_norm = 2 * fase - 1.0
        else:
            val_norm = 0.0
        voltaje = offset_v + (amplitud_v / 2.0) * val_norm
        voltaje = max(0.0, min(VREF, voltaje))
        table[i] = int((voltaje / VREF) * 255)

construir_tabla()

def actualizar_dac(t):
    global idx_dac
    dac.write(table[idx_dac])
    idx_dac = (idx_dac + 1) % NUM_SAMPLES

def apagar_dac():
    global generando, idx_dac
    generando = False
    try:
        timer_dac.deinit()
    except Exception:
        pass
    try:
        dac.write(0)
    except Exception:
        pass
    idx_dac = 0

# ---------------- Utilidades ----------------
def enviar(txt):
    try:
        sys.stdout.write(txt + "\n")
    except OSError:
        pass

def leer_max6675():
    """Devuelve temperatura en °C o None si hay error."""
    cs_tc.value(0)
    time.sleep_us(100)          # mínimo ~100 ns, 100 µs sobra
    data = spi_tc.read(2)
    cs_tc.value(1)
    raw = (data[0] << 8) | data[1]
    if raw & 0x4:               # D2 = termopar abierto
        return None
    return (raw >> 3) * 0.25    # LSB = 0.25 °C

# ---------------- Comandos ----------------
def procesar_comando(cmd):
    global grabando, generando, t0, INTERVALO_MS, PROMED, PIN_DAC
    global tipo_onda, frecuencia_actual, amplitud_v, offset_v
    global ultimo_envio, ultimo_envio_tc, idx_dac
    global leyendo_tpk, leyendo_iic

    cmd = cmd.strip().upper()
    if not cmd:
        return

    if ":" in cmd:
        verbo, param = cmd.split(":", 1)
    else:
        verbo, param = cmd, None

    ahora = time.ticks_ms()

    if verbo == "START":
        grabando = True
        t0 = ahora
        ultimo_envio = ahora
        enviar(f"# Play ADC {PIN_ADC}")

    elif verbo == "STOP":
        grabando = False
        enviar(f"# Stop ADC {PIN_ADC}")

    elif verbo == "TKSTART":
        leyendo_tpk = True
        t0 = ahora
        ultimo_envio_tc = ahora
        enviar("# Play Termopar K")

    elif verbo == "TKSTOP":
        leyendo_tpk = False
        enviar("# Stop Termopar K")

    elif verbo == "IICSTART":
        leyendo_iic = True
        t0 = ahora
        ultimo_envio_tc = ahora
        enviar("# Play IIC")

    elif verbo == "IICSTOP":
        leyendo_iic = False
        enviar("# Stop IIC")

    elif verbo == "SINGLE":
        if time.ticks_diff(ahora, ultimo_envio) >= INTERVALO_MS:
            ultimo_envio = ahora
            raw = 0
            for _ in range(PROMED):
                raw += adc.read()
            raw /= PROMED
            voltaje = raw * (VREF / RESOLUCION)
            tiempo = time.ticks_diff(ahora, t0) / 1000.0
            enviar("{:.4f},{:.4f}".format(tiempo, voltaje))

    elif verbo == "SINGLETK":
        if time.ticks_diff(ahora, ultimo_envio_tc) >= INTERVALO_MS:
            ultimo_envio_tc = ahora
            val = 0.0
            n = 0
            for _ in range(PROMED):
                v = leer_max6675()
                if v is not None:
                    val += v
                    n += 1
            if n == 0:
                enviar("# ERROR: Termopar desconectado")
            else:
                val /= n
                tiempo = time.ticks_diff(ahora, t0) / 1000.0
                enviar("{:.4f},{:.2f}".format(tiempo, val))

    elif verbo == "SINGLEIIC":
        if time.ticks_diff(ahora, ultimo_envio_tc) >= INTERVALO_MS:
            ultimo_envio_tc = ahora
            val = 0.0
            for _ in range(PROMED):
                val += leer_ads1115()
            val /= PROMED
            tiempo = time.ticks_diff(ahora, t0) / 1000.0
            enviar("{:.4f},{:.5f}".format(tiempo, val))

    elif verbo == "INTERVAL":
        try:
            tem = int(param)
            if 0 <= tem <= 60000:
                INTERVALO_MS = tem
                enviar("# tem = {}\tms".format(tem))
            else:
                enviar("# ERROR: Tiempo fuera de rango")
        except (TypeError, ValueError):
            enviar("# ERROR: Valor inválido '{}'".format(param))

    elif verbo == "PROMEDIO":
        try:
            pem = int(param)
            if 1 <= pem <= 1000:
                PROMED = pem
                enviar("# pem = {}\tobs.".format(pem))
            else:
                enviar("# ERROR: Observaciones fuera de rango")
        except (TypeError, ValueError):
            enviar("# ERROR: Valor inválido '{}'".format(param))

    elif verbo == "VOLDAC":
        apagar_dac()
        try:
            pin_str, pw_str = param.split(",", 1)
            pda = int(pin_str.strip())
            pw  = int(pw_str.strip())
            if pda not in (25, 26):
                enviar("# ERROR: Puerto DAC fuera de rango (solo 25 o 26)")
                return
            if not (0 <= pw <= 255):
                enviar("# ERROR: Valor DAC fuera de rango [0,255]")
                return
            if pda != PIN_DAC:
                # reconfigurar DAC (solo si cambió de pin)
                apagar_dac()
                PIN_DAC = pda
                globals()['dac'] = DAC(Pin(pda))   # recrear
            dac.write(pw)
            enviar(f"# dac = {PIN_DAC}, {pw}")
        except (TypeError, ValueError):
            enviar("# ERROR: Valor inválido '{}'".format(param))

    elif verbo == "GENFNC":
        try:
            if param and "," in param:
                forma, freq_str = param.split(",", 1)
                forma = forma.strip()
                freq  = float(freq_str)
            else:
                forma = tipo_onda
                freq  = float(param)

            if forma not in ("SENO", "CUADRADA", "TRIANGULAR", "SIERRA", "Contínua"):
                enviar("# ERROR: Onda inválida (Seno, Cuadrada, Triangular, Sierra, Contínua)")
                return

            if freq == 0:
                apagar_dac()
                enviar("# DAC OFF")
                return

            if 0.1 <= freq <= 1000:
                apagar_dac()
                tipo_onda = forma
                frecuencia_actual = freq
                construir_tabla()
                idx_dac = 0
                fs = int(frecuencia_actual * NUM_SAMPLES)
                timer_dac.init(freq=fs, mode=Timer.PERIODIC,
                               callback=actualizar_dac)
                generando = True
                enviar("# DAC ON: {} a {} Hz (Vpp: {}V, Off: {}V)".format(
                    tipo_onda, frecuencia_actual, amplitud_v, offset_v))
            else:
                enviar("# ERROR: Frecuencia fuera de rango (0.1 - 1000 Hz)")
        except (TypeError, ValueError, AttributeError):
            enviar("# ERROR: Formato inválido. Usa GENFNC:TIPO,FREQ")

    elif verbo == "AMPL":
        try:
            amp = float(param)
            if 0.0 <= amp <= 3.3:
                amplitud_v = amp
                construir_tabla()
            else:
                enviar("# ERROR: Amplitud fuera de rango (0.0 - 3.3 V)")
        except (TypeError, ValueError):
            enviar("# ERROR: Valor inválido '{}'".format(param))

    elif verbo == "OFFSET":
        try:
            off = float(param)
            if 0.0 <= off <= 3.3:
                offset_v = off
                construir_tabla()
            else:
                enviar("# ERROR: Offset fuera de rango (0.0 - 3.3 V)")
        except (TypeError, ValueError):
            enviar("# ERROR: Valor inválido '{}'".format(param))

# ---------------- Bucle principal ----------------
while True:
    if poll.poll(0):
        cmd = sys.stdin.readline().strip()
        if cmd:
            procesar_comando(cmd)

    ahora = time.ticks_ms()

    if grabando and time.ticks_diff(ahora, ultimo_envio) >= INTERVALO_MS:
        ultimo_envio = ahora
        raw = 0
        for _ in range(PROMED):
            raw += adc.read()
        raw /= PROMED
        voltaje = raw * (VREF / RESOLUCION)
        tiempo = time.ticks_diff(ahora, t0) / 1000.0
        enviar("{:.4f},{:.4f}".format(tiempo, voltaje))

    if leyendo_tpk and time.ticks_diff(ahora, ultimo_envio_tc) >= INTERVALO_MS:
        ultimo_envio_tc = ahora
        val = 0.0
        n = 0
        for _ in range(PROMED):
            v = leer_max6675()
            if v is not None:
                val += v
                n += 1
        if n > 0:
            val /= n
            tiempo = time.ticks_diff(ahora, t0) / 1000.0
            enviar("{:.4f},{:.2f}".format(tiempo, val))

    if leyendo_iic and time.ticks_diff(ahora, ultimo_envio_tc) >= INTERVALO_MS:
        ultimo_envio_tc = ahora
        val = 0.0
        for _ in range(PROMED):
            val += leer_ads1115()
        val /= PROMED
        tiempo = time.ticks_diff(ahora, t0) / 1000.0
        enviar("{:.4f},{:.5f}".format(tiempo, val))

    time.sleep_ms(1)
