# Actividad 02 · OLTP, NoSQL y CDC en tu laptop (Lab 2)

| | |
|---|---|
| **Estado** | 📝 Ejecutada; informe en borrador, pendiente de revisar y entregar |
| **Modalidad** | Por parejas; ticket de salida individual |
| **Herramientas** | Docker, PostgreSQL 16, DynamoDB Local, Python (`boto3`) |
| **Entregable** | Un PDF por pareja: hoja de diseño (3.1), tabla de tiempos (Parte 2) y tabla de equivalencias (Parte 5) |

La Planta Norte tiene 500 sensores a 1 Hz. Se mide la diferencia entre OLTP y
OLAP en PostgreSQL (hace de Amazon RDS), se diseña una tabla de DynamoDB a
partir de sus patrones de acceso y se capturan cambios (CDC) en ambos motores.

## Documentación

| Documento | Contenido |
|---|---|
| [Guía oficial (PDF)](docs/guia-lab2.pdf) | Instrucciones completas, valores de referencia y solución de problemas |
| [Enunciado](docs/enunciado.md) | Resumen de tareas, preguntas y entregable |
| [Informe](reports/informe.md) | Resultados y borrador de las respuestas |
| [README del kit](docs/readme-kit.md) | El original de `../../zip/lab2-local.zip` |

## Estructura

```text
actividad-02-oltp-nosql-cdc/
├── docker-compose.yml   ← lab2-postgres (5432) y lab2-dynamodb (8000)
├── sql/                 ← esquema, OLTP/OLAP y CDC
├── scripts/             ← 00 a 07, en orden de ejecución
├── datos/               ← telemetria.jsonl generado (NO se versiona)
├── entregar.py          ← ejecuta todo y crea el PDF
├── docs/                ← guía, enunciado y README del kit
├── reports/             ← informe y capturas
├── pyproject.toml       ← entorno con uv
└── requirements.txt     ← original del kit (lo usa .devcontainer)
```

`sql/`, `scripts/`, `docker-compose.yml`, `requirements.txt` y `.devcontainer/`
son los originales del kit, sin cambios.

## Arranque rápido

```bash
uv sync
docker compose up -d
cd scripts
uv run python 00_comprobar_entorno.py
docker exec -it lab2-postgres psql -U planta -d planta -c "SELECT count(*) FROM sensor;"   # 500
```

Donde la guía dice `python X.py`, usa `uv run python X.py` (o activa `.venv`).

## Recorrido

| Parte | Comando (desde `scripts/`) | Hecho |
|---|---|---|
| 1 · Volumen de datos | `uv run python 01_generar_telemetria.py` | ☑ |
| 2 · OLTP vs. OLAP | en `psql`: `\i /sql/01_oltp_olap.sql` | ☑ |
| 3.1 · Diseño en papel | — | ☐ |
| 3.2 · Validar claves | `uv run python 02_analizar_claves.py` (y con `50`) | ☑ |
| 3.3 · Crear y cargar | `uv run python 03_crear_tabla.py` y `04_cargar_datos.py` | ☑ |
| 3.4 · Consultar | `uv run python 05_consultas.py` | ☑ |
| 4A · CDC PostgreSQL | en `psql`, bloque a bloque: `/sql/02_cdc_postgres.sql` | ☑ |
| 4B · CDC DynamoDB | terminal 1: `06_consumidor_streams.py` · terminal 2: `07_simular_cambios.py` | ☑ |
| 5 · Cierre | Equivalencias con AWS y ticket de salida | ☐ |

Para entrar en `psql`: `docker exec -it lab2-postgres psql -U planta -d planta`.

DynamoDB Local guarda los datos en memoria: si paras el contenedor, repite 03 y 04.

## Entrega automática

```bash
uv run python entregar.py              # contenedores, scripts, tabla de tiempos, PDF y limpieza
uv run python entregar.py --solo-pdf   # rehace el PDF tras escribir en el informe
```

Guarda las salidas en `reports/salidas/`, rellena la tabla de tiempos de
`reports/informe.md` y crea `reports/entrega-lab2.pdf` (no se versiona). La hoja
de diseño y las equivalencias las escribe la pareja: el script avisa de lo que
falta y no toca vuestro texto. Si ya hay contenedores del Lab 2, se detiene sin
borrarlos. `--conservar` los deja encendidos al terminar.

## Limpieza

```bash
docker compose down -v   # borra contenedores y datos
```
