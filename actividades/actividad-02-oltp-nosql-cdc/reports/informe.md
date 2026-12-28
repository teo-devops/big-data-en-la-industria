# Informe · Lab 2, Planta 4.0 en tu laptop

Autor: Mateo Gil Martinez
Repositorio: [github.com/teo-devops/big-data-en-la-industria](https://github.com/teo-devops/big-data-en-la-industria) · [código de este laboratorio](https://github.com/teo-devops/big-data-en-la-industria/tree/main/actividades/actividad-02-oltp-nosql-cdc)
Fecha: 28/12/2026

## 1. Tabla de tiempos (Parte 2)

<!-- auto:tiempos -->
| Consulta | Tipo | Sin índice (ms) | Con índice (ms) | Filas leídas |
|---|---|---|---|---|
| Cambio de estado de una orden | OLTP | 0,054 | no se repite ¹ | 1 |
| Última lectura de S042 | OLTP | 69,222 | 0,022 | ≈5.000.000 sin índice · 1 con índice |
| Agregado por línea, tipo y hora | OLAP | 1753,368 | 1286,639 | ≈5.000.000 sin índice · 5.000.000 con índice |

¹ El guion la ejecuta una sola vez; busca por la clave primaria, que ya tiene su propio índice.

- Tamaño de la tabla: 249 MB
- Tamaño del índice: 150 MB
<!-- /auto:tiempos -->

## 2. Hoja de diseño (Parte 3.1)
<!-- BORRADOR (coincide con el diseño de referencia del kit; cambiadlo si en clase propusisteis otro): revisadlo y pasadlo a vuestras palabras antes de entregar -->

| Elemento | Propuesta | Patrón que resuelve |
|---|---|---|
| PK | `SENSOR#<sensor_id>` | P1 y P2. Reparte la carga entre 500 claves |
| SK | `TS#<fecha ISO 8601>` | P1: orden descendente con `Limit N`. P2: `BETWEEN` entre dos instantes |
| GSI · PK | `LINEA#<linea>#ALARMA`, solo en ítems en alarma (índice disperso) | P3 |
| GSI · SK | `<fecha ISO 8601>` | P3: de la más reciente a la más antigua (`ScanIndexForward=False`) |

Atributos de un ítem de vibración:

`PK`, `SK`, `sensor_id`, `linea`, `tipo`, `ts`, `valor`, `ejes_mm_s` (mapa con `x`, `y`, `z`), `rpm` y `alarma`. Si está en alarma, además `GSI1PK` y `GSI1SK`.

Atributos de un ítem de presión:

`PK`, `SK`, `sensor_id`, `linea`, `tipo`, `ts`, `valor`, `unidad` (bar) y `alarma`. Si está en alarma, además `GSI1PK` y `GSI1SK`. No necesita ejes ni rpm: en DynamoDB cada ítem puede tener atributos distintos.

Resultado al validar a 10 Hz y a 50 Hz:

| Clave de partición | 10 Hz (WCU/s en la clave más cargada) | 50 Hz | Conclusión |
|---|---|---|---|
| `linea` | 1.000 | 5.000 | En el límite a 10 Hz; caliente a 50 Hz |
| `tipo` | 1.670 | 8.350 | Caliente en ambos casos |
| **`SENSOR#<id>` (la mía)** | **10** | **50** | **Aguanta: lejos del límite de unas 1.000 WCU/s** |
| `LINEA#<l>#SHARD#<n>` | 50 | 250 | Aguanta, pero para leer un sensor hay que conocer su shard |

Por encima de 1 Hz, la fecha de la SK debe llevar milisegundos. Con precisión de segundos, las lecturas del mismo segundo tendrían la misma clave y se sobrescribirían.

En la prueba, P1, P2 y P3 examinaron solo lo que devolvieron (5, 11 y 24 ítems). P3 con `Scan` examinó 20.000 ítems para devolver los mismos 24.

## 3. Equivalencias con AWS (Parte 5)
<!-- BORRADOR: revisadlo y pasadlo a vuestras palabras antes de entregar -->

| En la laptop | En AWS | ¿Qué cambia en producción? |
|---|---|---|
| Contenedor `postgres:16` | Amazon RDS for PostgreSQL | AWS gestiona copias, parches y réplica Multi-AZ con conmutación automática. Hay cifrado con KMS, red privada y se paga por instancia y almacenamiento aunque no se use |
| `amazon/dynamodb-local` | Amazon DynamoDB | Los datos persisten y se replican en tres zonas. Se paga por lecturas y escrituras (bajo demanda o WCU/RCU) y los límites por partición son reales: una clave caliente provoca *throttling* |
| Slot `test_decoding` + `pg_logical_slot_get_changes` | AWS DMS o Debezium sobre RDS | La captura es continua y no manual. Hay que activar la replicación lógica y vigilar el slot: si nadie lo consume, retiene WAL y puede llenar el disco |
| DynamoDB Streams + `06_consumidor_streams.py` | Kinesis Data Streams o AWS Lambda | Lambda lee los shards, escala y reintenta sola. Streams retiene 24 h; Kinesis permite más. Puede haber entregas repetidas, así que el consumidor debe ser idempotente |
| Credenciales `local/local` | IAM: roles y políticas | Sin claves en el código: credenciales temporales por rol, permisos mínimos por tabla y auditoría en CloudTrail |

## 4. Notas para el debate
<!-- opcional -->

Parte 1:

Parte 2:

Parte 4:

## 5. Ticket de salida (individual, se responde en el campus)
<!-- no-pdf -->

1. En la planta Bosch, ¿qué datos guardarías en RDS y cuáles en DynamoDB? Un patrón de acceso de cada uno.
2. Tu PK y tu SK para la telemetría, y por qué no generan una partición caliente.
3. Un caso de uso de CDC en la planta, en dos frases.
