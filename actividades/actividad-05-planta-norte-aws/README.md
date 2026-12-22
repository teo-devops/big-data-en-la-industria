# Actividad 05 · La Planta Norte en AWS (Lab 5)

| | |
|---|---|
| **Estado** | ⏳ Preparada; falta ejecutarla en el Learner Lab |
| **Entrega** | Martes 29/12/2026, junto con el informe final del caso |
| **Modalidad** | Por parejas o individual · 70 minutos |
| **Herramientas** | AWS Academy Learner Lab (S3, Glue, Athena, Kinesis, Firehose), Python (`boto3`) |
| **Entregable** | Un PDF: capturas, medidas, comprobación de limpieza y 4 reflexiones |

El lago del Lab 3 y el streaming del Lab 4 pasan a una cuenta real de AWS. Se
lanzan las mismas preguntas, se mide lo que se paga y se deja la cuenta limpia.

> **La ruta base no basta.** El criterio C5 (1 punto) solo se consigue con la ruta
> reto o la de caso propio, y para ser apto ningún criterio puede quedar a 0.

## Documentación

| Documento | Contenido |
|---|---|
| [Guía oficial (PDF)](docs/guia-lab5.pdf) | Instrucciones paso a paso y solución de problemas |
| [Enunciado](docs/enunciado.md) | Resumen de tareas, preguntas, rutas y evaluación |
| [Análisis](docs/analisis.md) | Resultados esperados, coste y problemas del kit |
| [Automatización](docs/automatizacion.md) | El laboratorio completo con Terraform y Python |
| [Ruta reto](docs/ruta-reto.md) | Los tres retos paso a paso, con lo que debe salir |
| [Informe](reports/informe.md) | Plantilla de la entrega |
| [README del kit](docs/readme-kit.md) | El original de `../../zip/lab5-aws.zip` |

## Estructura

```text
actividad-05-planta-norte-aws/
├── scripts/         ← kit: comprobar, subir el lago, productor y limpieza
├── athena/          ← consultas para el editor de Athena: 01 a 04 del kit, 05 propia (reto)
├── terraform/       ← infraestructura: bucket, catálogo, crawlers, Kinesis y Firehose
├── consola_aws.py   ← lanza crawlers y consultas desde la terminal, y mide
├── entregar.py      ← comprueba las capturas y crea el PDF (no toca AWS)
├── docs/            ← guía, enunciado, análisis y README del kit
├── reports/         ← informe y capturas
├── pyproject.toml   ← entorno con uv
└── requirements.txt ← original del kit
```

Único cambio en el kit: `scripts/comun.py` busca el lago en la actividad 03 y los
scripts del Lab 4 en la actividad 04, en vez de en `lab3-local` y `lab4-local`.
No uses el lago de `recurso-lab3`: incluye el 3 de diciembre y los recuentos no coincidirían.

## Antes de empezar

1. Learner Lab aceptado y arrancado al menos una vez.
2. Lago de la actividad 03 generado (`lake/bronze`, `silver` y `gold`).
3. Entorno: `uv sync`.
4. *AWS Details > AWS CLI: Show*: copia las líneas en `~/.aws/credentials`, bajo
   `[default]`. Caducan a las 4 horas. **Nunca las guardes en este repositorio.**

## Recorrido

Este es el recorrido a mano, como en la guía. Para hacerlo con Terraform, sigue
[automatización](docs/automatizacion.md); no mezcles los dos.

Los comandos se lanzan desde esta carpeta. Región: `us-east-1`.

| Parte | Dónde | Qué | Hecho |
|---|---|---|---|
| 0 · Entrar | Terminal | `uv run python scripts/00_comprobar_aws.py`; anotar el crédito | ☐ |
| 1 · S3 | Terminal | `uv run python scripts/01_subir_lago.py --bucket planta-norte-<iniciales>-<numero> --propietario <nombre>` | ☐ |
| 2 · Glue | Consola | Crawler `planta-norte` sobre `silver/` y `gold/`, con `LabRole`, base `planta_norte` | ☐ |
| 3 · Athena | Consola | `athena/01`, `02` y `03`; anotar tiempo y datos escaneados | ☐ |
| 4 · Streaming | Consola y terminal | Stream `planta-telemetria`, Firehose `planta-a-bronze`, `uv run python scripts/02_productor_kinesis.py --minutos 10`, crawler `planta-stream`, `athena/04` | ☐ |
| Reto | Consola y terminal | Obligatorio para C5: [ruta reto](docs/ruta-reto.md) y `athena/05_reto.sql` | ☐ |
| 5 · Limpieza | Terminal y consola | `uv run python scripts/03_limpieza.py` y comprobar en la consola | ☐ |

**No cierres la sesión sin la parte 5**: el stream cobra por hora aunque no reciba datos.

## Entrega

```bash
uv run python entregar.py   # avisa de lo que falta y crea reports/entrega-lab5.pdf
```
