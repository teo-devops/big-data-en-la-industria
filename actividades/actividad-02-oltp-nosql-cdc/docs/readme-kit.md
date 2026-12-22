# Lab 2 local · Planta 4.0 en tu laptop

Big Data en la Industria · Sesión 2 · Almacenamiento Estructurado, NoSQL y Captura CDC.
Sin cuenta de AWS: PostgreSQL hace de Amazon RDS y DynamoDB Local hace de Amazon DynamoDB.

## Requisitos (instalar ANTES de clase)

- Docker Desktop (Windows/macOS) o Docker Engine + Compose (Linux)
- Python 3.10 o superior
- Unos 2 GB libres de disco y 4 GB de RAM

## Puesta en marcha

```bash
cd lab2-local
docker compose up -d                 # descarga imágenes la primera vez (~500 MB)
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cd scripts
python 00_comprobar_entorno.py
```

## Recorrido del laboratorio

| Parte | Comando |
| --- | --- |
| 2 · OLTP vs. OLAP | `docker exec -it lab2-postgres psql -U planta -d planta` y dentro `\i /sql/01_oltp_olap.sql` |
| 3 · Datos IoT | `python 01_generar_telemetria.py` |
| 3 · Validar claves | `python 02_analizar_claves.py` |
| 3 · Crear tabla | `python 03_crear_tabla.py` |
| 3 · Cargar | `python 04_cargar_datos.py` |
| 3 · Consultar | `python 05_consultas.py` |
| 4A · CDC PostgreSQL | en psql, bloque a bloque: `/sql/02_cdc_postgres.sql` |
| 4B · CDC DynamoDB | terminal 1: `python 06_consumidor_streams.py` · terminal 2: `python 07_simular_cambios.py` |

## Equivalencias con AWS

| En tu laptop | En AWS |
| --- | --- |
| Contenedor `postgres:16` | Amazon RDS for PostgreSQL |
| `amazon/dynamodb-local` | Amazon DynamoDB |
| Slot `test_decoding` + consulta | AWS DMS / Debezium sobre RDS |
| `06_consumidor_streams.py` | Kinesis Data Streams / AWS Lambda |

Para pasar a AWS basta con quitar `endpoint_url` y las credenciales ficticias de `scripts/comun.py`.

## Si Docker no funciona

1. **GitHub Codespaces:** abre este repositorio en un Codespace (incluye `.devcontainer`) y ejecuta los mismos comandos.
2. **Solo DynamoDB:** NoSQL Workbench (gratuito, de AWS) incluye DynamoDB Local; ejecuta las partes 3 y 4B.

## Limpieza

```bash
docker compose down -v
```
