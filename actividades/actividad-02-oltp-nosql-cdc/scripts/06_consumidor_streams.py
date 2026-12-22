"""Consumidor CDC de DynamoDB Streams (hace el papel de Amazon Kinesis).

Déjalo corriendo en una terminal y, en otra, ejecuta 07_simular_cambios.py.
Ctrl+C para salir.
"""
import json
import time

from comun import TABLA, cliente, cliente_streams

streams = cliente_streams()
arn = cliente().describe_table(TableName=TABLA)["Table"]["LatestStreamArn"]
shards = streams.describe_stream(StreamArn=arn)["StreamDescription"]["Shards"]

# Un iterador por shard, empezando en el último registro (solo cambios nuevos)
iteradores = {
    s["ShardId"]: streams.get_shard_iterator(
        StreamArn=arn, ShardId=s["ShardId"], ShardIteratorType="LATEST"
    )["ShardIterator"]
    for s in shards
}
print(f"Escuchando {len(iteradores)} shard(s) de {arn}\n(Ctrl+C para salir)\n")


def resumen(imagen):
    if not imagen:
        return None
    claves = ("PK", "SK", "valor", "alarma", "estado")
    return {k: list(v.values())[0] for k, v in imagen.items() if k in claves}


try:
    while True:
        for shard_id, it in list(iteradores.items()):
            if it is None:
                continue
            resp = streams.get_records(ShardIterator=it, Limit=100)
            iteradores[shard_id] = resp.get("NextShardIterator")
            for rec in resp["Records"]:
                d = rec["dynamodb"]
                evento = {
                    "evento": rec["eventName"],  # INSERT | MODIFY | REMOVE
                    "secuencia": d["SequenceNumber"],
                    "antes": resumen(d.get("OldImage")),
                    "despues": resumen(d.get("NewImage")),
                }
                print(json.dumps(evento, ensure_ascii=False, default=str))
        time.sleep(1)
except KeyboardInterrupt:
    print("\nConsumidor detenido.")
