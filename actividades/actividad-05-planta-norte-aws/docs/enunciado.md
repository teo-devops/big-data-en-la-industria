# Enunciado · Lab 5, La Planta Norte en AWS

Resumen de la [guía oficial](guia-lab5.pdf), que manda en caso de duda.

## De la laptop a AWS

| En la laptop | En AWS |
|---|---|
| `lake/bronze`, `silver`, `gold` | Prefijos de un bucket de Amazon S3 |
| `lake/catalogo.duckdb` | AWS Glue Data Catalog (crawler) |
| DuckDB | Amazon Athena |
| Kafka en Docker | Amazon Kinesis Data Streams |
| `05_al_lago.py` | Amazon Data Firehose → S3 |

## Reglas del Learner Lab

- Regiones: `us-east-1` (la que se usa) y `us-west-2`.
- No se pueden crear usuarios ni roles de IAM: se usa `LabRole`.
- La sesión se apaga a las 4 horas, pero lo que cobra por hora sigue cobrando si no se borra.

## Preguntas de reflexión

1. **Catálogo.** El catálogo no copia datos: ¿qué guarda exactamente? ¿Qué pasaría con las consultas si alguien subiera a silver un Parquet con otro esquema y nadie relanzara el crawler?
2. **Coste.** Con los MB escaneados de A, B y C, calcula el coste de lanzar cada consulta 200 veces al día durante un mes. ¿Qué capa consultarías desde el cuadro de mando del director de calidad?
3. **Streaming.** El escritor del Lab 4 era idempotente porque el nombre del fichero incluía la partición y los offsets. Firehose usa la hora de entrega. ¿Qué pasaría si el productor reenviara lecturas? ¿Dónde las eliminarías?
4. **Limpieza.** Si te hubieras ido sin borrar el stream, ¿cuánto habría costado al mes un shard que no recibe datos? ¿Qué control de AWS (Budgets, etiquetas, alarmas) te habría avisado?

## Rutas

| Ruta | Qué se hace además de las partes 0 a 5 |
|---|---|
| Base | Responder las cuatro reflexiones |
| Reto | Vista de alarmas por línea y turno (final de `04_streaming.sql`); particiones por hora en Firehose (`bronze/stream/hora=!{timestamp:HH}/`) y ver cómo cambia la consulta; productor con `--velocidad 30` y explicar los rechazos |
| Caso propio | Desplegar en AWS una pieza del caso (por ejemplo, su silver o su gold) y consultarla en Athena |

## Capturas

Bucket, catálogo, consultas con sus datos escaneados, streaming llegando a S3 y
comprobación de limpieza.

## Evaluación

| Criterio | Puntos |
|---|---|
| C1 · El lago en S3: zonas y prefijos, cifrado y etiquetas revisados | 2 |
| C2 · Catálogo y consultas: tablas, respuestas iguales que en local, datos escaneados (reflexiones 1 y 2) | 3 |
| C3 · Streaming gestionado: stream y Firehose funcionando, datos en Athena (reflexión 3) | 2 |
| C4 · Coste y limpieza: gasto frente a la estimación y cuenta limpia (reflexión 4) | 2 |
| C5 · Transferencia: ruta reto o caso propio | 1 |

Apto: 5 puntos o más y **ningún criterio con 0 puntos**.
