# Informe · Lab 5, La Planta Norte en AWS

Autor: Mateo Gil Martinez
Fecha:
Ruta elegida (reto / caso propio): reto

## 1. El lago en S3

| Zona | Ficheros | Tamaño en S3 | Tamaño en local |
|---|---|---|---|
| Bronze | | | 236,4 MB |
| Silver | | | 7,3 MB |
| Gold | | | 0,25 MB |

| Propiedad del bucket | Valor |
|---|---|
| Cifrado predeterminado | |
| Etiquetas | |

![Prefijos del bucket](capturas/01_bucket.png)

![Cifrado y etiquetas](capturas/02_cifrado_etiquetas.png)

## 2. Catálogo con AWS Glue

![Tablas de planta_norte](capturas/03_catalogo.png)

![Esquema y particiones de telemetria](capturas/04_telemetria_particiones.png)

### Reflexión 1 · Qué guarda el catálogo

## 3. Consultas en Athena

| Comprobación | En local | En Athena |
|---|---|---|
| Líneas en bronze | 1.447.055 | |
| P1 · Línea y turno con más alarmas | L2 tarde, 9.276 | |
| P2 · Sensor con más alarmas | S042, 535 | |
| P3 · Media de S042 a las 23 h del 2/12 | 92,646 °C | |

| Consulta | Tiempo | Datos escaneados | Coste aprox. (5 USD/TB) |
|---|---|---|---|
| A · Bronze (JSON) | | | |
| B · Silver (Parquet + poda) | | | |
| C · Gold (KPI) | | | |

![Consulta A sobre bronze](capturas/05_athena_bronze.png)

![Consulta B sobre silver](capturas/06_athena_silver.png)

![Consulta C sobre gold](capturas/07_athena_gold.png)

### Reflexión 2 · Coste mensual por capa

## 4. Streaming gestionado

| Medida | Valor |
|---|---|
| Lecturas enviadas | |
| Rechazos reintentados | |
| Lecturas contadas en Athena | |

![Ficheros de Firehose en S3](capturas/08_stream_s3.png)

![Recuento del streaming en Athena](capturas/09_stream_athena.png)

### Reflexión 3 · Reenvíos y duplicados

## 5. Coste y limpieza

| Medida | Valor |
|---|---|
| Crédito al empezar | |
| Crédito al terminar | |
| Estimación del Lab 4 | ≈ 230 USD al mes, para 500 lecturas/s de forma continua |

![Kinesis y Firehose sin recursos](capturas/10_limpieza.png)

### Reflexión 4 · Un shard olvidado

## 6. Ruta reto

### R1 · Vista de alarmas por línea y turno

![Vista v_alarmas_linea_turno](capturas/11_reto_vista.png)

Qué he observado:

### R2 · Particiones por hora

| Consulta sobre `stream_hora` | Lecturas | Datos escaneados |
|---|---|---|
| Hora con datos | | |
| Hora sin datos | | |

![Consulta con partición por hora](capturas/12_reto_particiones.png)

Qué he observado:

### R3 · Rechazos a ×30

| Medida | ×10 | ×30 |
|---|---|---|
| Lecturas enviadas | | |
| Rechazos reintentados | | |
| Lecturas contadas en Athena | | |

![Salida del productor a ×30](capturas/13_reto_rechazos.png)

Qué he observado:
