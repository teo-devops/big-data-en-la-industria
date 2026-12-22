# Lab 3 · Lakehouse de la Planta Norte en tu laptop

Big Data en la Industria · Sesión 4 · Máster en Ingeniería de Datos Masivos (Big Data)

Construyes un lakehouse por zonas (bronze → silver → gold) con la telemetría de la
Planta Norte, sin cuenta de AWS. DuckDB hace el papel de Amazon Athena, y cada carpeta
de `lake/` equivale a un prefijo de un bucket de Amazon S3.

La guía completa, con resultados esperados y solución de problemas, está en
`Lab3_Guia_del_estudiante.docx` (campus virtual).

## Puesta en marcha (5 minutos)

```bash
cd lab3-local
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
python scripts/00_comprobar_entorno.py
```

Alternativas: GitHub Codespaces (incluye `.devcontainer`) o Docker:
`docker compose build` y después `docker compose run --rm lab3 python scripts/00_comprobar_entorno.py`.

## Recorrido

| Paso | Comando | Qué hace |
|---|---|---|
| Bloque 1 | `python scripts/01_mapreduce.py` | MapReduce con 10 «máquinas» (situación 8 de la S1) |
| Parte 1 | `python scripts/02_generar_bronze.py` | Genera la zona bronze: 1,4 M de lecturas JSON |
| Parte 1 | `python scripts/03_explorar_bronze.py` | Esquema inferido y problemas de calidad |
| Parte 2 | `python scripts/04_bronze_a_silver.py` | Ejecuta `consultas/10_bronze_a_silver.sql` |
| Parte 3 | `python scripts/05_silver_a_gold.py` | Ejecuta `consultas/20_silver_a_gold.sql` (estrella) |
| Parte 3 | `python scripts/06_catalogo.py` | Registra las tablas en `lake/catalogo.duckdb` |
| Parte 3 | `python scripts/consulta.py consultas/30_preguntas_negocio.sql` | Preguntas de negocio |
| Parte 4 | `python scripts/07_medir.py` | Misma consulta sobre bronze, silver y gold |
| Reto | `python scripts/consulta.py "<tu SQL>"` | Retos de `consultas/40_retos.sql` |

## Equivalencias con AWS

| En tu laptop | En AWS |
|---|---|
| Carpeta `lake/bronze`, `lake/silver`, `lake/gold` | Prefijos de un bucket de Amazon S3 |
| `02_generar_bronze.py` | Amazon Data Firehose entregando JSON en S3 |
| `consultas/10_bronze_a_silver.sql` | Job de AWS Glue o CTAS de Amazon Athena |
| `lake/catalogo.duckdb` (vistas) | AWS Glue Data Catalog |
| DuckDB | Amazon Athena (Trino) |

## Limpiar

Borra la carpeta `lake/` (y `datos/ventas/`). Todo se regenera con los scripts.
