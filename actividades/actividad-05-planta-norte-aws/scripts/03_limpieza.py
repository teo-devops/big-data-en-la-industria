"""Parte 5 · Borra lo que cobra por hora (stream y entrega de Firehose) y revisa qué queda.

Uso:  python scripts/03_limpieza.py            (pide confirmación)
      python scripts/03_limpieza.py --si
El bucket NO se borra: lo necesitas para el informe final.
"""
import argparse

from comun import FIREHOSE, STREAM, cliente, titulo

ap = argparse.ArgumentParser()
ap.add_argument("--si", action="store_true")
args = ap.parse_args()
titulo("Limpieza de recursos que cobran por hora")
if not args.si and input(f"¿Borrar el stream «{STREAM}» y la entrega «{FIREHOSE}»? (s/n) ").lower() != "s":
    raise SystemExit("Cancelado.")
for nombre, borrar in [(FIREHOSE, lambda: cliente("firehose").delete_delivery_stream(DeliveryStreamName=FIREHOSE)),
                       (STREAM, lambda: cliente("kinesis").delete_stream(StreamName=STREAM, EnforceConsumerDeletion=True))]:
    try:
        borrar()
        print(f"   {nombre:<22} borrado ✓")
    except Exception as e:  # noqa: BLE001
        print(f"   {nombre:<22} no existe o ya estaba borrado ({type(e).__name__})")
quedan = cliente("kinesis").list_streams().get("StreamNames", [])
print(f"\n   Streams de Kinesis que quedan: {quedan or 'ninguno ✓'}")
print("   Revisa también en la consola: Kinesis, Firehose, Glue (crawlers parados) y el gasto del Learner Lab.")
