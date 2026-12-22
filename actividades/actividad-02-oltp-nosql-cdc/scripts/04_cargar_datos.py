"""Carga las lecturas JSON en la tabla Telemetria con batch_writer.

Uso:  python 04_cargar_datos.py [max_lecturas]   (por defecto 20 000)
"""
import json
import sys
import time
from decimal import Decimal

from comun import FICHERO_DATOS, TABLA, recurso

MAXIMO = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000


def a_item(r: dict) -> dict:
    item = {
        "PK": f"SENSOR#{r['sensor_id']}",
        "SK": f"TS#{r['ts']}",
        **r,
    }
    if r["alarma"]:
        # Índice disperso: solo los ítems en alarma llevan estos atributos
        item["GSI1PK"] = f"LINEA#{r['linea']}#ALARMA"
        item["GSI1SK"] = r["ts"]
    # DynamoDB no admite float: se convierte a Decimal
    return json.loads(json.dumps(item), parse_float=Decimal)


def main():
    tabla = recurso().Table(TABLA)
    t0 = time.time()
    n = alarmas = 0
    with open(FICHERO_DATOS, encoding="utf-8") as f, tabla.batch_writer() as lote:
        for linea in f:
            if n >= MAXIMO:
                break
            item = a_item(json.loads(linea))
            lote.put_item(Item=item)
            n += 1
            alarmas += "GSI1PK" in item
    seg = time.time() - t0
    print(f"✓ {n:,} ítems cargados ({alarmas} en alarma) en {seg:.1f} s ({n / seg:,.0f} ítems/s)")
    print("  Ítem de ejemplo:")
    print("   ", tabla.get_item(Key={"PK": "SENSOR#S002", "SK": "TS#2026-12-01T06:00:00+01:00"}).get("Item"))


if __name__ == "__main__":
    main()
