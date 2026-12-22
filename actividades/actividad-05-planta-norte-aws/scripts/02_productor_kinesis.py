"""Parte 4 · El productor del Lab 4, ahora contra Amazon Kinesis Data Streams.

Reutiliza los mismos 500 sensores y la misma tarde del 3 de diciembre del Lab 4, pero
en lugar de escribir en Kafka llama a PutRecords. La clave de partición es sensor_id.

Uso:  python scripts/02_productor_kinesis.py [--minutos 10] [--velocidad 10]

Un shard admite 1.000 registros/s: a ×10 se envían 500/s. Prueba --velocidad 30 en la ruta reto
y observa los rechazos (ProvisionedThroughputExceeded), que el script reintenta.
"""
import argparse
import json
import random
import time
from datetime import datetime, timedelta, timezone

from comun import STREAM, cliente, titulo

# Mismos sensores y misma física que scripts/02_productor.py del Lab 4
TZ = timezone(timedelta(hours=1))
INICIO = datetime(2026, 12, 3, 13, 50, 0, tzinfo=TZ)
TIPOS = {"temperatura": (70.0, 4.0, "C", 85.0), "vibracion": (3.2, 0.6, "mm/s", 7.0), "presion": (8.4, 0.3, "bar", 10.0)}


def sensores():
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
        v += 4.0 + 25.0 * minutos / 40
    if s["linea"] == "L2" and s["tipo"] == "vibracion" and t.hour >= 14:
        v += rnd.uniform(1.5, 4.5)
    v = round(v, 3)
    if rnd.random() < 0.0005:
        v = -999
    return {"sensor_id": s["sensor_id"], "linea": s["linea"], "tipo": s["tipo"], "ts": t.isoformat(),
            "valor": v, "unidad": unidad, "alarma": v > umbral}


ap = argparse.ArgumentParser()
ap.add_argument("--minutos", type=int, default=10, help="minutos de planta (10 bastan para ver ficheros en S3)")
ap.add_argument("--intervalo", type=int, default=10)
ap.add_argument("--velocidad", type=float, default=10, help="×10 = 500 registros/s, dentro del límite de 1 shard (1.000/s)")
args = ap.parse_args()

kinesis = cliente("kinesis")
estado = kinesis.describe_stream_summary(StreamName=STREAM)["StreamDescriptionSummary"]
titulo(f"Productor → Kinesis «{STREAM}» · {estado['OpenShardCount']} shard(s) · estado {estado['StreamStatus']}")
rnd = random.Random(2026)
sensores = sensores()
enviados = errores_put = 0
t0 = time.perf_counter()
pasos = args.minutos * 60 // args.intervalo
for paso in range(pasos):
    ahora = INICIO + timedelta(seconds=paso * args.intervalo)
    registros = []
    for s in sensores:
        lectura = medir(s, ahora + timedelta(seconds=rnd.randint(0, args.intervalo - 1)), rnd)
        # el salto de línea final hace que Firehose entregue JSON Lines (una lectura por línea)
        registros.append({"Data": (json.dumps(lectura) + "\n").encode("utf-8"), "PartitionKey": lectura["sensor_id"]})
    for i in range(0, len(registros), 500):                 # PutRecords admite hasta 500 registros
        lote = registros[i:i + 500]
        for intento in range(5):                            # reintenta solo los rechazados
            r = kinesis.put_records(StreamName=STREAM, Records=lote)
            fallidos = r.get("FailedRecordCount", 0)
            if not fallidos:
                break
            errores_put += fallidos
            lote = [rec for rec, res in zip(lote, r["Records"]) if "ErrorCode" in res]
            time.sleep(0.2 * (intento + 1))
    enviados += len(registros)
    espera = (paso + 1) * args.intervalo / args.velocidad - (time.perf_counter() - t0)
    if espera > 0:
        time.sleep(espera)
    if ahora.second == 0:
        print(f"   planta {ahora:%H:%M} · {enviados:>7,} lecturas enviadas".replace(",", "."))
print(f"\n   Lecturas enviadas ..... {enviados:,}".replace(",", "."))
print(f"   Rechazos reintentados . {errores_put}  ← con 1 shard y ×10 debería ser 0")
print("   Firehose las entregará en s3://<bucket>/bronze/stream/ en 1-5 minutos (según el búfer).")
