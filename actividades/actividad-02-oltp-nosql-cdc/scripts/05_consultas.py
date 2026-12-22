"""Responde los tres patrones de acceso con Query (nunca con Scan).

  P1. Últimas N lecturas de un sensor
  P2. Lecturas de un sensor entre dos instantes
  P3. Alarmas de una línea (vía GSI_Alarmas)
Al final se compara con un Scan para ver cuánto lee de más.
"""
from boto3.dynamodb.conditions import Attr, Key

from comun import GSI_ALARMAS, TABLA, recurso

tabla = recurso().Table(TABLA)


def mostrar(titulo, resp, campos=("sensor_id", "ts", "valor")):
    items = resp["Items"]
    print(f"\n{titulo}")
    print(f"  Devueltos: {resp['Count']} · Examinados: {resp['ScannedCount']}")
    for it in items[:5]:
        print("   ", {c: it.get(c) for c in campos})
    if len(items) > 5:
        print(f"    … y {len(items) - 5} más")


# P1 · Últimas 5 lecturas del sensor S042 (orden descendente por SK)
mostrar(
    "P1 · Últimas 5 lecturas de S042",
    tabla.query(
        KeyConditionExpression=Key("PK").eq("SENSOR#S042"),
        ScanIndexForward=False,
        Limit=5,
    ),
)

# P2 · Lecturas de S042 entre 06:00:10 y 06:00:20
mostrar(
    "P2 · S042 entre 06:00:10 y 06:00:20",
    tabla.query(
        KeyConditionExpression=Key("PK").eq("SENSOR#S042")
        & Key("SK").between("TS#2026-12-01T06:00:10+01:00", "TS#2026-12-01T06:00:20+01:00"),
    ),
)

# P3 · Alarmas de la línea L2 (índice secundario global disperso)
mostrar(
    "P3 · Alarmas de la línea L2",
    tabla.query(
        IndexName=GSI_ALARMAS,
        KeyConditionExpression=Key("GSI1PK").eq("LINEA#L2#ALARMA"),
        ScanIndexForward=False,
    ),
    campos=("sensor_id", "tipo", "ts", "valor"),
)

# Anti-patrón · la misma pregunta P3 resuelta con Scan + filtro
resp = tabla.scan(FilterExpression=Attr("linea").eq("L2") & Attr("alarma").eq(True))
examinados, devueltos = resp["ScannedCount"], resp["Count"]
while "LastEvaluatedKey" in resp:
    resp = tabla.scan(
        FilterExpression=Attr("linea").eq("L2") & Attr("alarma").eq(True),
        ExclusiveStartKey=resp["LastEvaluatedKey"],
    )
    examinados += resp["ScannedCount"]
    devueltos += resp["Count"]
print("\nAnti-patrón · P3 con Scan + FilterExpression")
print(f"  Devueltos: {devueltos} · Examinados: {examinados}  <- se paga por todo lo examinado")
