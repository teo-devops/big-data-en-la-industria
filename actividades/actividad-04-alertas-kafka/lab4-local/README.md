# Lab 4 · Alertas en tiempo real con Kafka

Big Data en la Industria · Sesión 5 · Máster en Ingeniería de Datos Masivos (Big Data)

Los 500 sensores de la Planta Norte envían lecturas a Apache Kafka. Un detector las procesa
en ventanas de un minuto, por tiempo de evento y con marca de agua, y publica alertas. Otro
consumidor las escribe en la zona bronze del lago del Lab 3. Sin cuenta de AWS.

La guía completa, con los resultados esperados y la solución de problemas, es
`Lab4_Guia_del_estudiante.docx` (campus virtual).

## Antes de empezar

Descomprime `lab4-local` **en la misma carpeta que `lab3-local`**, así:

```
labs/
├─ lab3-local/
└─ lab4-local/
```

## Puesta en marcha

```bash
cd lab4-local
docker compose up -d                  # arranca Kafka (imagen apache/kafka:3.8.0)
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
python scripts/00_comprobar_entorno.py
```

¿Sin Docker? `python scripts/00_comprobar_entorno.py --local` usa un mini-broker en ficheros
que reproduce el modelo de Kafka (topics, particiones, offsets y grupos). Da los mismos resultados.

## Recorrido

| Parte | Comando | Qué hace |
|---|---|---|
| 1 | `python scripts/01_crear_topics.py` | Topics `telemetria` (5 particiones) y `alertas` |
| 1 | `python scripts/03_inspeccionar.py` | Offsets por partición y lag de cada grupo |
| 2 | `python scripts/04_alertas.py` (terminal A) | Detector: ventanas, marca de agua, alertas |
| 2 | `python scripts/02_productor.py` (terminal B) | 500 sensores, de 13:50 a 14:30, ×30 |
| 3 | `python scripts/05_al_lago.py [--fallar-tras 3]` | Del stream a bronze, idempotente |
| 4 | `python scripts/06_reprocesar.py [--ventana 300]` | Reproceso Kappa desde el log |
| Bloque 2 | `python scripts/07_orquestar.py [--fallar silver_a_gold]` | DAG batch del Lab 3 con reintentos |
| Bloque 2 | `python scripts/08_estimar_volumen.py` | Parámetros para AWS Pricing Calculator |

Para empezar de cero: `python scripts/01_crear_topics.py --reiniciar` y borra la carpeta `resultados`.

## Equivalencias con AWS

| En tu laptop | En AWS |
|---|---|
| Kafka en Docker | Amazon MSK (o Kinesis Data Streams) |
| `02_productor.py` | Sensores enviando por AWS IoT Core |
| `04_alertas.py` | Amazon Managed Service for Apache Flink |
| `05_al_lago.py` | Amazon Data Firehose → S3 |
| `07_orquestar.py` | AWS Step Functions o Amazon MWAA (Airflow) |

## Parar

`docker compose down` (borra los mensajes de Kafka). En modo local, borra la carpeta `bus`.
