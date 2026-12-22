# Lab 5 · La Planta Norte en AWS (AWS Academy Learner Lab)

Big Data en la Industria · Sesión 6 · Máster en Ingeniería de Datos Masivos (Big Data)

Despliegas en tu Learner Lab lo que construiste en local en los Labs 3 y 4 y compruebas que
los resultados coinciden. Coloca este kit junto a los anteriores:

```
labs/
├─ lab3-local/   (con su carpeta lake generada)
├─ lab4-local/
└─ lab5-aws/
```

| Parte | Dónde | Qué haces |
|---|---|---|
| 0 | Learner Lab + terminal | Arrancar el lab, copiar credenciales, `python scripts/00_comprobar_aws.py` |
| 1 | Terminal | `python scripts/01_subir_lago.py --bucket <nombre-unico>` |
| 2 | Consola · AWS Glue | Crawler con LabRole sobre `silver/` y `gold/` → base `planta_norte` |
| 3 | Consola · Athena | `athena/01_bronze_tabla.sql`, `02_preguntas_negocio.sql`, `03_medir.sql` |
| 4 | Consola + terminal | Stream de Kinesis (1 shard) + Firehose → `bronze/stream/`; `python scripts/02_productor_kinesis.py`; `athena/04_streaming.sql` |
| 5 | Terminal + consola | `python scripts/03_limpieza.py` y revisar el gasto |

La guía completa está en el campus virtual.
