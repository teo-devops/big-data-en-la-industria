"""Genera lecturas IoT semiestructuradas (JSON Lines) de la planta.

Cada tipo de sensor envía campos distintos: así se ve por qué un esquema
flexible (documento/clave-valor) encaja con la telemetría industrial.

Uso:  python 01_generar_telemetria.py [segundos]   (por defecto 120)
"""
import json
import os
import random
import sys
from datetime import datetime, timedelta, timezone

from comun import FICHERO_DATOS

SEGUNDOS = int(sys.argv[1]) if len(sys.argv) > 1 else 120
N_LINEAS, SENSORES_POR_LINEA = 5, 100
INICIO = datetime(2026, 12, 1, 6, 0, 0, tzinfo=timezone(timedelta(hours=1)))
UMBRALES = {"temperatura": 85.0, "vibracion": 7.1, "presion": 9.5}

random.seed(42)


def sensores():
    n = 0
    for l in range(1, N_LINEAS + 1):
        for _ in range(SENSORES_POR_LINEA):
            n += 1
            tipo = ["temperatura", "vibracion", "presion"][n % 3]
            yield f"S{n:03d}", f"L{l}", tipo


def lectura(sensor_id, linea, tipo, ts):
    base = {"sensor_id": sensor_id, "linea": linea, "tipo": tipo, "ts": ts.isoformat()}
    if tipo == "temperatura":
        valor = round(random.gauss(70, 6), 2)
        base["valor"] = valor
        base["unidad"] = "°C"
    elif tipo == "vibracion":
        ejes = {e: round(abs(random.gauss(3.5, 1.4)), 3) for e in "xyz"}
        valor = round(max(ejes.values()), 3)
        base["valor"] = valor
        base["ejes_mm_s"] = ejes            # campo anidado solo en vibración
        base["rpm"] = random.choice([1450, 1480, 1500])
    else:
        valor = round(random.gauss(8, 0.6), 2)
        base["valor"] = valor
        base["unidad"] = "bar"
    if random.random() < 0.1:               # campo opcional: no siempre llega
        base["firmware"] = random.choice(["v2.3.1", "v2.4.0"])
    base["alarma"] = valor > UMBRALES[tipo]
    return base


def main():
    os.makedirs(os.path.dirname(FICHERO_DATOS), exist_ok=True)
    total = alarmas = 0
    lista = list(sensores())
    with open(FICHERO_DATOS, "w", encoding="utf-8") as f:
        for s in range(SEGUNDOS):
            ts = INICIO + timedelta(seconds=s)
            for sensor_id, linea, tipo in lista:
                r = lectura(sensor_id, linea, tipo, ts)
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
                total += 1
                alarmas += r["alarma"]
    tam = os.path.getsize(FICHERO_DATOS) / 1e6
    print(f"✓ {total:,} lecturas ({alarmas:,} en alarma) en {FICHERO_DATOS}")
    print(f"  Tamaño: {tam:.1f} MB para {SEGUNDOS} s de planta")
    print(f"  Extrapolado a 1 día: {tam * 86400 / SEGUNDOS / 1000:.1f} GB")
    print("  Ejemplos:")
    with open(FICHERO_DATOS, encoding="utf-8") as f:
        for _ in range(3):
            print("   ", f.readline().strip())


if __name__ == "__main__":
    main()
