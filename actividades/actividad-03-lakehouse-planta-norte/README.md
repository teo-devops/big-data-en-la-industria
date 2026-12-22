# Actividad 03 · Lakehouse de la Planta Norte (Lab 3)

| | |
|---|---|
| **Estado** | 📝 Ejecutada; informe en borrador, pendiente de revisar y entregar |
| **Modalidad** | Por parejas; ticket de salida individual |
| **Herramientas** | Python, DuckDB, Parquet |
| **Entregable** | Un PDF por pareja: tabla de resultados, capturas de los scripts 04 y 07, y las 4 reflexiones |

Se construye un lakehouse por zonas (bronze → silver → gold) con la telemetría
de la Planta Norte para responder qué línea acumula más alarmas, en qué turno y
si algún sensor se degrada. DuckDB hace de Amazon Athena y `lake/`, de Amazon S3.

## Documentación

| Documento | Contenido |
|---|---|
| [Guía oficial (PDF)](docs/guia-lab3.pdf) | Instrucciones completas, valores de referencia y solución de problemas |
| [Enunciado](docs/enunciado.md) | Resumen de tareas, preguntas, rutas y evaluación |
| [Informe](reports/informe.md) | Resultados y borrador de las respuestas |
| [README del kit](docs/readme-kit.md) | El original de `../../zip/lab3-local.zip` |

## Estructura

```text
actividad-03-lakehouse-planta-norte/
├── scripts/             ← 00 a 07, en orden, y consulta.py para SQL libre
├── consultas/           ← SQL de silver, gold, negocio y retos
├── datos/               ← maestro de sensores y ventas generados (NO se versionan)
├── lake/                ← bronze, silver, gold y catálogo generados (NO se versiona)
├── entregar.py          ← ejecuta todo y crea el PDF
├── docs/                ← guía, enunciado y README del kit
├── reports/             ← informe y capturas
├── pyproject.toml       ← entorno con uv
├── requirements.txt     ← original del kit (lo usan Docker y .devcontainer)
└── Dockerfile, docker-compose.yml  ← alternativa sin Python local
```

`scripts/`, `consultas/`, `Dockerfile`, `docker-compose.yml`, `requirements.txt`,
`.gitignore` y `.devcontainer/` son los originales del kit, sin cambios.

## Arranque rápido

```bash
uv sync
uv run python scripts/00_comprobar_entorno.py
```

Donde la guía dice `python scripts/X.py`, usa `uv run python scripts/X.py` (o activa `.venv`).

## Recorrido

| Parte | Comando (desde la carpeta de la actividad) | Hecho |
|---|---|---|
| Bloque 1 · MapReduce (solo en el README del kit) | `uv run python scripts/01_mapreduce.py` | ☑ |
| 1 · Generar bronze | `uv run python scripts/02_generar_bronze.py` | ☑ |
| 1 · Explorar bronze | `uv run python scripts/03_explorar_bronze.py` | ☑ |
| 2 · Silver 📸 | `uv run python scripts/04_bronze_a_silver.py` | ☑ |
| 3 · Gold | `uv run python scripts/05_silver_a_gold.py` | ☑ |
| 3 · Catálogo | `uv run python scripts/06_catalogo.py` | ☑ |
| 3 · Negocio | `uv run python scripts/consulta.py consultas/30_preguntas_negocio.sql` | ☑ |
| 4 · Medir 📸 | `uv run python scripts/07_medir.py` | ☑ |
| Ruta elegida | Base, reto (`consultas/40_retos.sql`) o caso propio | ☑ |
| 5 · Cierre | Informe y ticket de salida | ☐ |

📸 = captura obligatoria en el entregable; guárdala en `reports/capturas/`.

## Entrega automática

```bash
uv run python entregar.py              # scripts, tabla de resultados, capturas y PDF
uv run python entregar.py --solo-pdf   # rehace el PDF tras escribir en el informe
```

Guarda las salidas en `reports/salidas/`, rellena la tabla y las capturas de
`reports/informe.md` y crea `reports/entrega-lab3.pdf` (no se versiona). Las
reflexiones las escribe la pareja: el script avisa de las que faltan y no toca
vuestro texto. Como regenera `lake/gold`, se detiene si encuentra tablas
vuestras (reto R3); cópialas y usa `--forzar`.

## Limpieza

Borra `lake/` y `datos/ventas/`: todo se regenera con los scripts.
