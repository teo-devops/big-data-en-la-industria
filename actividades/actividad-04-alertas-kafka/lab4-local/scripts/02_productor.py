"""Parte 2 · Productor: los 500 sensores de la Planta Norte enviando lecturas en tiempo real.

Simula la tarde del jueves 3 de diciembre de 2026, de 13:50 a 14:30, acelerada:
con --velocidad 30, un minuto de planta pasa en 2 segundos reales.

Como en una planta real, la red no es perfecta:
  - ~2 % de las lecturas llegan tarde (entre 5 y 60 s después de medirse)
  - ~0,5 % llegan duplicadas (la pasarela reenvía si no recibe confirmación)
  - unas pocas traen el código de error -999
Y la planta tiene dos problemas que el detector debe encontrar:
  - la vibración de la línea L2 se dispara a partir de las 14:00
  - el sensor de temperatura S042 se va calentando poco a poco

Uso:  python scripts/02_productor.py [--minutos 40] [--intervalo 10] [--velocidad 30]
"""
import argparse
import heapq
import random
import time
from datetime import datetime, timedelta, timezone

from comun import TELEMETRIA, bus, color, guardar_json, modo, num, titulo

TZ = timezone(timedelta(hours=1))
INICIO = datetime(2026, 12, 3, 13, 50, 0, tzinfo=TZ)
TIPOS = {"temperatura": (70.0, 4.0, "C", 85.0), "vibracion": (3.2, 0.6, "mm/s", 7.0), "presion": (8.4, 0.3, "bar", 10.0)}


def sensores():
    """Los mismos 500 sensores del Lab 3 (misma línea, tipo y umbral)."""
    lista = []
    for i in range(1, 501):
        tipo = ["temperatura", "temperatura", "vibracion", "presion", "vibracion"][i % 5]
        if i == 42:
            tipo = "temperatura"
        lista.append({"sensor_id": f"S{i:03d}", "linea": f"L{(i - 1) // 100 + 1}", "tipo": tipo})
    return lista


def medir(s, t, rnd):
    media, desv, unidad, umbral = TIPOS[s["tipo"]]
    v = rnd.gauss(media, desv)
    minutos = (t - INICIO).total_seconds() / 60
    if s["sensor_id"] == "S042":
        v += 4.0 + 25.0 * minutos / 40            # se calienta durante toda la simulación
    if s["linea"] == "L2" and s["tipo"] == "vibracion" and t.hour >= 14:
        v += rnd.uniform(1.5, 4.5)                 # problema de vibración desde las 14:00
    v = round(v, 3)
    if rnd.random() < 0.0005:
        v = -999                                   # código de error del sensor
    return {"sensor_id": s["sensor_id"], "linea": s["linea"], "tipo": s["tipo"], "ts": t.isoformat(),
            "valor": v, "unidad": unidad, "alarma": v > umbral}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutos", type=int, default=40, help="minutos de planta a simular")
    ap.add_argument("--intervalo", type=int, default=10, help="segundos entre lecturas de cada sensor")
    ap.add_argument("--velocidad", type=float, default=30, help="minutos de planta por minuto real")
    args = ap.parse_args()
    rnd = random.Random(2026)
    lista = sensores()
    prod = bus().productor()

    titulo(f"Productor · 500 sensores · {args.minutos} min de planta a ×{args.velocidad:g} (modo {modo()})")
    print("   Deja este terminal abierto. Las alertas aparecerán en el terminal del detector.\n")
    enviados = duplicados = tardios = errores = 0
    pendientes, seq = [], 0          # lecturas retenidas por la red: (hora_de_llegada, n, lectura)
    t0_real = time.perf_counter()
    pasos = args.minutos * 60 // args.intervalo
    for paso in range(pasos + 1):
        ahora = INICIO + timedelta(seconds=paso * args.intervalo)
        if paso < pasos:
            for s in lista:
                t = ahora + timedelta(seconds=rnd.randint(0, args.intervalo - 1))
                lectura = medir(s, t, rnd)
                errores += lectura["valor"] == -999
                retraso = rnd.uniform(5, 60) if rnd.random() < 0.02 else 0
                tardios += retraso > 0
                heapq.heappush(pendientes, (t + timedelta(seconds=args.intervalo + retraso), seq, lectura))
                seq += 1
        # entregar todo lo que «llega» antes del final de este paso
        limite = ahora + timedelta(seconds=args.intervalo)
        while pendientes and (pendientes[0][0] <= limite or paso == pasos):
            llegada, _, lectura = heapq.heappop(pendientes)
            ts_ms = int(llegada.timestamp() * 1000)          # hora de llegada (ingesta)
            prod.enviar(TELEMETRIA, lectura["sensor_id"], lectura, ts_ms)
            enviados += 1
            if rnd.random() < 0.005:                          # reenvío duplicado
                prod.enviar(TELEMETRIA, lectura["sensor_id"], lectura, ts_ms)
                enviados += 1
                duplicados += 1
        prod.flush()
        # ritmo: un paso de planta dura intervalo/velocidad segundos reales
        objetivo = (paso + 1) * args.intervalo / args.velocidad
        espera = objetivo - (time.perf_counter() - t0_real)
        if espera > 0:
            time.sleep(espera)
        if ahora.second == 0 and paso % (60 // args.intervalo) == 0:
            real = time.perf_counter() - t0_real
            print(color(f"   planta {ahora:%H:%M}", "azul"),
                  f"· {num(enviados):>9} lecturas enviadas · {enviados / max(real, 0.001):,.0f} msg/s".replace(",", "."))
    prod.cerrar()
    real = time.perf_counter() - t0_real
    resumen = {"enviados": enviados, "duplicados": duplicados, "tardios": tardios, "errores": errores,
               "segundos_reales": round(real, 1)}
    guardar_json("productor.json", resumen)
    print(f"\n   Lecturas enviadas .......... {num(enviados)}")
    print(f"   Duplicadas (reenvíos) ...... {num(duplicados)}")
    print(f"   Llegaron tarde ............. {num(tardios)}")
    print(f"   Con código de error ........ {num(errores)}")
    print(f"   Tiempo real ................ {real:.0f} s ({enviados / real:,.0f} msg/s)".replace(",", "."))


if __name__ == "__main__":
    main()
