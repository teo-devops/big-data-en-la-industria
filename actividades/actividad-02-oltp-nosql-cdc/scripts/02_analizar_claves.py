"""Compara diseños de clave de partición ANTES de crear la tabla.

Para cada diseño calcula cuánta escritura recibe la clave más cargada
y la compara con el límite de DynamoDB por clave de partición
(~1.000 WCU/s; un ítem < 1 KB consume 1 WCU).

Uso:  python 02_analizar_claves.py [frecuencia_hz]   (por defecto 10 Hz)
"""
import json
import sys
from collections import Counter

from comun import FICHERO_DATOS

FRECUENCIA_HZ = float(sys.argv[1]) if len(sys.argv) > 1 else 10.0
LIMITE_WCU_CLAVE = 1000
N_SHARDS = 20

DISENOS = {
    "A · PK = linea": lambda r: r["linea"],
    "B · PK = tipo": lambda r: r["tipo"],
    "C · PK = SENSOR#<id>": lambda r: f"SENSOR#{r['sensor_id']}",
    "D · PK = LINEA#<l>#SHARD#<n>": lambda r: (
        f"LINEA#{r['linea']}#SHARD#{int(r['sensor_id'][1:]) % N_SHARDS}"
    ),
}


def main():
    with open(FICHERO_DATOS, encoding="utf-8") as f:
        registros = [json.loads(linea) for linea in f]
    n_sensores = len({r["sensor_id"] for r in registros})
    escrituras_s = n_sensores * FRECUENCIA_HZ
    print(f"{n_sensores} sensores a {FRECUENCIA_HZ:g} Hz = {escrituras_s:,.0f} escrituras/s en la planta")
    print(f"Límite por clave de partición: ~{LIMITE_WCU_CLAVE:,} WCU/s\n")
    print(f"{'Diseño':30} {'claves':>7} {'% en clave + cargada':>21} {'WCU/s en esa clave':>19}  Veredicto")
    for nombre, fn in DISENOS.items():
        claves = Counter(fn(r) for r in registros)
        cuota = max(claves.values()) / len(registros)
        wcu = cuota * escrituras_s
        if wcu > LIMITE_WCU_CLAVE:
            veredicto = "CALIENTE: throttling"
        elif wcu > 0.5 * LIMITE_WCU_CLAVE:
            veredicto = "en riesgo si la planta crece"
        else:
            veredicto = "ok"
        print(f"{nombre:30} {len(claves):>7} {cuota * 100:>20.1f}% {wcu:>19,.0f}  {veredicto}")
    print("\nPrueba otras frecuencias: python 02_analizar_claves.py 1   |   python 02_analizar_claves.py 50")


if __name__ == "__main__":
    main()
