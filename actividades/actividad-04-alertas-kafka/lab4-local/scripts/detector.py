"""Lógica del detector de alertas (la usan 04_alertas.py y 06_reprocesar.py).

Procesamiento de flujos con TIEMPO DE EVENTO:
  - Ventanas fijas (tumbling) de N segundos según la hora a la que se MIDIÓ la lectura (campo ts),
    no la hora a la que llegó.
  - Marca de agua (watermark) = hora de evento más reciente vista − retraso permitido.
    Cada partición lleva la suya (como en Apache Flink):
      · una lectura es TARDÍA si su ventana ya terminó según la marca de SU partición: se descarta y se cuenta;
      · una ventana se CIERRA cuando la marca MÍNIMA entre todas las particiones supera su final.
    Así, una partición que va adelantada no hace parecer tardías las lecturas de las demás,
    y el resultado es el mismo se lea el log en directo o de golpe (reproceso).
  - Duplicados: se descarta la segunda lectura con el mismo (sensor_id, ts).
Reglas de alerta al cerrar cada ventana:
  - LÍNEA: una línea acumula UMBRAL_LINEA o más lecturas en alarma de un mismo tipo.
  - SENSOR: la media de un sensor en la ventana supera su umbral de alarma.
"""
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone

from comun import ALERTAS, TELEMETRIA, color, num

TZ = timezone(timedelta(hours=1))
UMBRALES = {"temperatura": 85.0, "vibracion": 7.0, "presion": 10.0}
UMBRAL_LINEA = 10


def hhmm(segundos):
    return datetime.fromtimestamp(segundos, TZ).strftime("%H:%M")


def ejecutar(bus, grupo, ventana=60, retraso=20, inactivo=20, publicar=True, silencioso=False):
    particiones = sorted(bus.fin_offsets(TELEMETRIA))      # todas deben avanzar para mover la marca
    cons = bus.consumidor([TELEMETRIA], grupo)
    prod = bus.productor() if publicar else None
    lineas = defaultdict(lambda: [0, 0.0, 0.0, 0])      # (linea, tipo, inicio) -> n, suma, max, alarmas
    sens = defaultdict(lambda: [0, 0.0])                 # (sensor, tipo, linea, inicio) -> n, suma
    vistos = defaultdict(set)                            # inicio -> {(sensor, ts)}
    cnt = dict(leidas=0, procesadas=0, duplicadas=0, tardias=0, errores=0)
    alertas, ult_aviso = [], None
    max_por_part = {}                                    # partición -> hora de evento más reciente
    ultimo_msg = time.time()
    t_inicio = time.time()

    def cerrar_hasta(marca):
        for clave in sorted([k for k in lineas if k[2] + ventana <= marca], key=lambda k: k[2]):
            n, suma, mx, alarm = lineas.pop(clave)
            linea, tipo, ini = clave
            if alarm >= UMBRAL_LINEA:
                emitir({"regla": "linea", "linea": linea, "tipo": tipo, "ventana": hhmm(ini),
                        "alarmas": alarm, "lecturas": n, "media": round(suma / n, 2), "maximo": round(mx, 2)},
                       f"LÍNEA {linea} · {tipo}: {alarm} lecturas en alarma en {hhmm(ini)}–{hhmm(ini + ventana)} "
                       f"(media {suma / n:.1f}, máx. {mx:.1f})")
        for clave in sorted([k for k in sens if k[3] + ventana <= marca], key=lambda k: k[3]):
            n, suma = sens.pop(clave)
            sensor, tipo, linea, ini = clave
            media = suma / n
            if media > UMBRALES[tipo]:
                emitir({"regla": "sensor", "sensor_id": sensor, "linea": linea, "tipo": tipo, "ventana": hhmm(ini),
                        "media": round(media, 2), "umbral": UMBRALES[tipo]},
                       f"SENSOR {sensor} ({linea}, {tipo}): media {media:.1f} > umbral {UMBRALES[tipo]:g} "
                       f"en {hhmm(ini)}–{hhmm(ini + ventana)}")
        for ini in [i for i in vistos if i + ventana <= marca]:
            del vistos[ini]

    def emitir(alerta, texto):
        alertas.append(alerta)
        if prod:
            prod.enviar(ALERTAS, alerta["linea"], alerta)
        if not silencioso:
            print(color("   🔔 " + texto, "rojo"))

    while True:
        lote = cons.leer(timeout_ms=1000)
        if not lote:
            esperado = inactivo if cnt["leidas"] else max(inactivo, 60)
            if time.time() - ultimo_msg > esperado:
                break
            continue
        ultimo_msg = time.time()
        for m in lote:
            cnt["leidas"] += 1
            v = m.valor
            t = datetime.fromisoformat(v["ts"]).timestamp()
            ini = int(t // ventana * ventana)
            if v["valor"] is None or v["valor"] == -999:
                cnt["errores"] += 1
                continue
            marca_part = max_por_part.get(m.particion, float("-inf")) - retraso
            if ini + ventana <= marca_part:
                cnt["tardias"] += 1                       # su ventana ya se cerró
                continue
            if (v["sensor_id"], v["ts"]) in vistos[ini]:
                cnt["duplicadas"] += 1
                continue
            vistos[ini].add((v["sensor_id"], v["ts"]))
            cnt["procesadas"] += 1
            w = lineas[(v["linea"], v["tipo"], ini)]
            w[0] += 1
            w[1] += v["valor"]
            w[2] = max(w[2], v["valor"]) if w[0] > 1 else v["valor"]
            w[3] += bool(v["alarma"])
            s = sens[(v["sensor_id"], v["tipo"], v["linea"], ini)]
            s[0] += 1
            s[1] += v["valor"]
            max_por_part[m.particion] = max(max_por_part.get(m.particion, t), t)
        marca = marca_de_agua(max_por_part, particiones, retraso)
        cerrar_hasta(marca)
        if prod:
            prod.flush()
        cons.confirmar()                                  # al menos una vez: confirmar DESPUÉS de procesar
        if not silencioso and marca > 0 and hhmm(marca) != ult_aviso:
            ult_aviso = hhmm(marca)
            print(color(f"   ⏱  marca de agua {datetime.fromtimestamp(marca, TZ):%H:%M:%S} · "
                        f"{num(cnt['procesadas'])} procesadas · {num(cnt['tardias'])} tardías · "
                        f"{num(cnt['duplicadas'])} duplicadas", "gris"))

    cerrar_hasta(float("inf"))                            # fin del flujo: se cierran todas las ventanas
    if prod:
        prod.cerrar()
    cons.cerrar()
    cnt["alertas"] = len(alertas)
    cnt["segundos"] = round(time.time() - t_inicio - inactivo, 1)
    return alertas, cnt


def marca_de_agua(max_por_part, particiones, retraso):
    """Mínimo, entre todas las particiones, de la hora de evento más reciente − retraso.
    Mientras alguna partición no haya enviado nada, la marca no avanza (devuelve 0)."""
    if any(p not in max_por_part for p in particiones):
        return 0
    return min(max_por_part[p] for p in particiones) - retraso


def resumen(alertas):
    """Cuenta alertas por regla, línea y tipo."""
    r = defaultdict(int)
    for a in alertas:
        r[(a["regla"], a["linea"], a["tipo"])] += 1
    return dict(sorted(r.items()))
