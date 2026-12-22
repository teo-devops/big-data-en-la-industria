"""Bloque 2 · FinOps: calcula, a partir de TUS datos, los parámetros para AWS Pricing Calculator.

Mide el tamaño medio real de un mensaje del topic y lo escala a la Planta Norte de verdad
(500 sensores, una lectura por segundo). No da precios: los precios cambian y se consultan
en https://calculator.aws con estos parámetros.

Uso:  python scripts/08_estimar_volumen.py [--consultas-dia 200]
"""
import argparse
import json
import math
import time

from comun import TELEMETRIA, bus, guardar_json, num, titulo

ap = argparse.ArgumentParser()
ap.add_argument("--consultas-dia", type=int, default=200, help="consultas analíticas al día en Athena")
args = ap.parse_args()

b = bus()
cons = b.consumidor([TELEMETRIA], f"estimador-{int(time.time())}")
muestras = []
while len(muestras) < 5000:
    lote = cons.leer(timeout_ms=10000)  # el kit trae 3000: Kafka tarda más en asignar particiones a un grupo nuevo
    if not lote:
        break
    muestras += lote
cons.cerrar()
if not muestras:
    raise SystemExit("El topic está vacío: ejecuta antes el productor (Parte 2).")
bytes_msg = sum(len(json.dumps(m.valor, ensure_ascii=False).encode()) for m in muestras) / len(muestras)

MSG_S = 500                                   # 500 sensores × 1 lectura por segundo
kb_s = MSG_S * bytes_msg / 1024
gb_dia = MSG_S * bytes_msg * 86400 / 1e9
gb_mes = gb_dia * 30
shards = max(math.ceil(kb_s / 1024), math.ceil(MSG_S / 1000))   # 1 MB/s o 1.000 registros/s por shard
parquet_gb_mes = gb_mes / 32                  # reducción medida en el Lab 3
scan_bronze_tb = args.consultas_dia * 30 * gb_dia / 1000           # cada consulta lee un día de JSON
scan_gold_tb = args.consultas_dia * 30 * 0.0002 / 1000             # gold del día: ~0,2 MB

p = {
    "tamano_medio_mensaje_bytes": round(bytes_msg),
    "mensajes_por_segundo": MSG_S,
    "kb_por_segundo": round(kb_s, 1),
    "gb_ingeridos_dia": round(gb_dia, 2),
    "gb_ingeridos_mes": round(gb_mes, 1),
    "kinesis_shards_minimos": shards,
    "registros_mes": MSG_S * 86400 * 30,
    "s3_bronze_gb_mes_nuevos": round(gb_mes, 1),
    "s3_silver_parquet_gb_mes_nuevos": round(parquet_gb_mes, 1),
    "athena_tb_escaneados_mes_si_se_consulta_bronze": round(scan_bronze_tb, 2),
    "athena_tb_escaneados_mes_si_se_consulta_gold": round(scan_gold_tb, 4),
    "dynamodb_escrituras_mes_si_se_guarda_cada_lectura": MSG_S * 86400 * 30,
}
guardar_json("parametros_finops.json", p)

def d(x, n=1):
    """Número con coma decimal y punto de miles, al estilo español."""
    return f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


titulo("Parámetros para AWS Pricing Calculator · Planta Norte real (500 lecturas/s)")
print(f"   Tamaño medio medido de un mensaje ........ {round(bytes_msg)} bytes (muestra de {num(len(muestras))})")
print(f"   Caudal .................................... {MSG_S} registros/s · {d(kb_s)} KB/s")
print(f"   Volumen ingerido .......................... {d(gb_dia)} GB/día · {d(gb_mes, 0)} GB/mes")
print(f"   Registros al mes .......................... {num(p['registros_mes'])}")
print("\n   Kinesis Data Streams")
print(f"     shards mínimos (1 MB/s o 1.000 reg/s) .. {shards}")
print("   Amazon Data Firehose → S3")
print(f"     GB ingeridos al mes ..................... {d(gb_mes, 0)}")
print("   Amazon S3 (crece cada mes)")
print(f"     bronze JSON ............................. +{d(gb_mes, 0)} GB/mes")
print(f"     silver Parquet (÷32, Lab 3) ............. +{d(parquet_gb_mes)} GB/mes")
print(f"   Amazon Athena ({args.consultas_dia} consultas/día sobre un día de datos)")
print(f"     si se consulta bronze ................... {d(scan_bronze_tb, 2)} TB escaneados/mes")
print(f"     si se consulta gold ..................... {d(scan_gold_tb, 4)} TB escaneados/mes")
print("   Amazon DynamoDB (si se guardara CADA lectura)")
print(f"     escrituras al mes ....................... {num(p['dynamodb_escrituras_mes_si_se_guarda_cada_lectura'])}")
print("\n   Introduce estos valores en https://calculator.aws (no necesita cuenta).")
print("   Guardado en resultados/parametros_finops.json")
