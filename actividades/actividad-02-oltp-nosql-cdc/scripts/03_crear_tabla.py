"""Crea la tabla Telemetria en DynamoDB Local (diseño de referencia).

  PK  = SENSOR#<sensor_id>        -> reparte la carga entre 500 claves
  SK  = TS#<timestamp ISO-8601>   -> orden cronológico dentro del sensor
  GSI_Alarmas (índice disperso, solo ítems en alarma):
        GSI1PK = LINEA#<linea>#ALARMA
        GSI1SK = <timestamp>
  Stream: NEW_AND_OLD_IMAGES      -> base del CDC (Parte 4B)
"""
from comun import GSI_ALARMAS, TABLA, cliente

ddb = cliente()

if TABLA in ddb.list_tables()["TableNames"]:
    print(f"La tabla {TABLA} ya existe; se borra para empezar de cero.")
    ddb.delete_table(TableName=TABLA)
    ddb.get_waiter("table_not_exists").wait(TableName=TABLA)

ddb.create_table(
    TableName=TABLA,
    AttributeDefinitions=[
        {"AttributeName": "PK", "AttributeType": "S"},
        {"AttributeName": "SK", "AttributeType": "S"},
        {"AttributeName": "GSI1PK", "AttributeType": "S"},
        {"AttributeName": "GSI1SK", "AttributeType": "S"},
    ],
    KeySchema=[
        {"AttributeName": "PK", "KeyType": "HASH"},
        {"AttributeName": "SK", "KeyType": "RANGE"},
    ],
    GlobalSecondaryIndexes=[
        {
            "IndexName": GSI_ALARMAS,
            "KeySchema": [
                {"AttributeName": "GSI1PK", "KeyType": "HASH"},
                {"AttributeName": "GSI1SK", "KeyType": "RANGE"},
            ],
            "Projection": {"ProjectionType": "ALL"},
        }
    ],
    BillingMode="PAY_PER_REQUEST",
    StreamSpecification={"StreamEnabled": True, "StreamViewType": "NEW_AND_OLD_IMAGES"},
)
ddb.get_waiter("table_exists").wait(TableName=TABLA)

info = ddb.describe_table(TableName=TABLA)["Table"]
print(f"✓ Tabla {TABLA} creada · estado {info['TableStatus']}")
print(f"  Claves: {[k['AttributeName'] + '(' + k['KeyType'] + ')' for k in info['KeySchema']]}")
print(f"  GSI: {[g['IndexName'] for g in info.get('GlobalSecondaryIndexes', [])]}")
print(f"  Stream: {info.get('LatestStreamArn')}")
