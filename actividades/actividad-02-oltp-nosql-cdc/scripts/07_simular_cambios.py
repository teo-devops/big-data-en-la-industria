"""Genera cambios en la tabla para que el consumidor CDC los capture."""
import time
from decimal import Decimal

from comun import TABLA, recurso

tabla = recurso().Table(TABLA)
pk, sk = "SENSOR#S042", "TS#2026-12-01T09:00:00+01:00"

print("1) INSERT: llega una lectura nueva")
tabla.put_item(Item={"PK": pk, "SK": sk, "sensor_id": "S042", "linea": "L1",
                     "tipo": "temperatura", "valor": Decimal("71.4"), "alarma": False})
time.sleep(1.5)

print("2) MODIFY: la lectura se corrige y pasa a alarma")
tabla.update_item(
    Key={"PK": pk, "SK": sk},
    UpdateExpression="SET valor = :v, alarma = :a, GSI1PK = :g, GSI1SK = :t",
    ExpressionAttributeValues={":v": Decimal("91.8"), ":a": True,
                               ":g": "LINEA#L1#ALARMA", ":t": sk[3:]},
)
time.sleep(1.5)

print("3) REMOVE: se purga la lectura")
tabla.delete_item(Key={"PK": pk, "SK": sk})
print("✓ Hecho. Mira la terminal del consumidor.")
