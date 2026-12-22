# Actividad 04 · Alertas en tiempo real con Kafka (Lab 4)

| | |
|---|---|
| **Estado** | 📝 Ejecutada; informe en borrador, pendiente de revisar y entregar |
| **Entrega** | Sábado 26/12/2026 antes de las 22:00, junto con el hito H4 |
| **Modalidad** | Por parejas o individual; ticket de salida individual |
| **Herramientas** | Docker, Apache Kafka 3.8, Python (`kafka-python`, DuckDB) |
| **Entregable** | Un PDF: tabla de resultados, 2 capturas y 4 reflexiones |

Los 500 sensores de la Planta Norte envían lecturas a Kafka. Un detector avisa en
torno a un minuto de los problemas de L2 y S042, y otro consumidor guarda las
lecturas en el lago del Lab 3 sin perder ni duplicar datos aunque se caiga.

## Documentación

| Documento | Contenido |
|---|---|
| [Guía oficial (PDF)](docs/guia-lab4.pdf) | Instrucciones, valores de referencia, retos y evaluación |
| [Informe](reports/informe.md) | Resultados y borrador de las respuestas |
| [README del kit](lab4-local/README.md) | El original de `../../zip/lab4-local.zip` |

## Entrega automática

Requiere Docker en marcha y el lago de la actividad 03 ya generado.

```bash
uv sync
uv run python entregar.py              # Kafka, scripts, comprobación, capturas y PDF (unos 4 min)
uv run python entregar.py --solo-pdf   # rehace el PDF tras escribir en el informe
```

Compara los recuentos con el Anexo A de la guía y se detiene si alguno no coincide.
`--conservar` deja Kafka encendido; para apagarlo, `docker compose down` en `lab4-local/`.

## Estructura

```text
actividad-04-alertas-kafka/
├── lab4-local/     ← kit original (dos cambios, ver abajo)
├── recurso-lab3/   ← recurso: copia de la actividad 03, se rehace en cada ejecución (NO se versiona)
├── entregar.py     ← ejecuta todo y crea el PDF
├── docs/           ← guía
└── reports/        ← informe, salidas y capturas
```

El Lab 4 añade el 3 de diciembre al lago. Lo hace en la copia: la actividad 03 no cambia.

`recurso-lab3/` es la carpeta que la guía y el README del kit llaman `lab3-local`.
Los scripts del kit ya usan el nombre nuevo; no la renombres ni edites nada dentro.

## Problemas del kit y cómo se resuelven

| Problema | Efecto | Solución |
|---|---|---|
| Los mensajes llevan fecha del 3/12/2026 y Kafka borra los de más de 7 días | Se pierden lecturas, y el reproceso puede decir «Mismo resultado» igualmente | `entregar.py` pone `retention.ms=-1` en los topics |
| Tras la caída, Kafka tarda en ceder las particiones y `05_al_lago.py` se rinde a los 5 s | Lee 0 mensajes | Relanzarlo con `--inactivo 60` |
| `08_estimar_volumen.py` espera 3 s y Kafka tarda más en atender a un grupo nuevo | «El topic está vacío» | Espera de 10 s |

Cambios en el kit: esa espera y el nombre `recurso-lab3` en `comun.py`,
`00_comprobar_entorno.py` y `07_orquestar.py`.

Si sigues la guía a mano, ejecuta esto justo después de `01_crear_topics.py`:

```bash
docker exec kafka-planta /opt/kafka/bin/kafka-configs.sh --bootstrap-server localhost:9092 \
  --alter --entity-type topics --entity-name telemetria --add-config retention.ms=-1
```
