# Actividad 01 · Planta Demo con WhatsApp

| | |
|---|---|
| **Estado** | ✅ Activa · sesión realizada el 10/12/2026 |
| **Duración de la sesión** | 75 min (simulación de 10 min) |
| **Herramientas** | WhatsApp, Python (`re`, `pandas`, `matplotlib`), Google Colab |
| **Entregable** | Notebook ejecutado con las respuestas a las 4 preguntas |

Simulación de una fábrica inteligente por WhatsApp: las máquinas envían
lecturas con el formato `MAQ-01 | 15:02 | TEMP: 82.5 | VIB: 4.2 | ESTADO: OK`
y después se ingiere, limpia y analiza el chat exportado para decidir, con
datos, si hay que parar alguna máquina.

## Documentación

| Documento | Contenido |
|---|---|
| [Enunciado](docs/enunciado.md) | Contexto, roles, reglas de formato, desarrollo de la sesión, exportación y preguntas |
| [Parser](docs/parser.md) | Arquitectura del código, tipos de registro, regex y ejemplos |
| [Errores comunes en Colab](docs/errores-colab.md) | Checklist de problemas y soluciones |
| [Observaciones técnicas](docs/observaciones.md) | Ambigüedades del enunciado y cómo se resuelven |
| [Resultados de la sesión](docs/resultados-sesion-2026-12-10.md) | Respuestas con el chat real del 10/12/2026 |
| [Datos](data/README.md) | Dónde poner `chat.txt` y cuidados de privacidad |

## Estructura

```text
actividad-01-planta-demo-whatsapp/
├── README.md                 ← esta portada
├── pyproject.toml            ← dependencias y paquete instalable planta-demo
├── uv.lock                   ← versiones exactas (las fija uv)
├── .venv/                    ← entorno de la actividad (no se versiona)
├── docs/                     ← enunciado, parser, errores, observaciones, resultados
├── src/planta_demo/          ← código fuente (una etapa por módulo)
│   ├── config.py             ← rangos, umbrales, tipos
│   ├── patrones.py           ← expresiones regulares
│   ├── lectura.py            ← ingesta del export de WhatsApp
│   ├── clasificacion.py      ← limpieza: df_est / df_no_est
│   ├── metricas.py           ← métricas y recomendación
│   ├── graficos.py           ← gráficos de barras
│   └── __main__.py           ← línea de comandos
├── notebooks/
│   └── planta_demo_whatsapp.ipynb  ← versión autocontenida para Colab
├── scripts/
│   └── generar_notebook.py   ← regenera el notebook desde src/
├── data/
│   ├── raw/                  ← chat.txt real (NO se versiona)
│   ├── sample/               ← sample_chat.txt sintético (sí se versiona)
│   └── processed/            ← tablas con autores (NO se versiona)
├── reports/                  ← resúmenes agregados y gráficos (sí se versiona)
│   ├── chat/                 ← sesión real
│   └── sample_chat/          ← ejemplo sintético
└── tests/
    └── test_planta_demo.py
```

## Arranque rápido

### Google Colab

1. Sube `notebooks/planta_demo_whatsapp.ipynb` a Colab (*Archivo > Subir notebook*).
2. Sube `chat.txt` en el panel *Archivos*, o pon `SUBIR_DESDE_COLAB = True`.
3. *Entorno de ejecución > Ejecutar todo*.

Sin chat propio: sube `data/sample/sample_chat.txt` y pon `USAR_EJEMPLO = True`.

### Local

Desde esta carpeta (ver [`docs/entorno.md`](../../docs/entorno.md)):

```bash
uv sync                                          # crea/actualiza .venv
uv run planta-demo data/sample/sample_chat.txt   # ejemplo
uv run planta-demo --graficos --exportar         # data/raw/chat.txt
uv run python -m unittest discover -s tests -v   # pruebas
```

En IntelliJ/PyCharm el módulo `planta-demo` ya usa `.venv`: abre el notebook
y ejecuta *Run All*. Kernel de Jupyter registrado:
**"Python (Big Data Industria · act-01)"**.

Tras cambiar algo en `src/planta_demo/`: `uv run python scripts/generar_notebook.py`.

## Resultados

| Pregunta | Ejemplo sintético | Sesión 10/12/2026 |
|---|---|---|
| 1. Usables / perdidos | 92 / 12 | 112 / 39 |
| 2. Más alertas | MAQ-03 (7) | MAQ-01 (8) |
| 3. Mayor temperatura media | MAQ-03 (94,3 °C) | MAQ-05 (95,3 °C) |
| 4. Recomendación | Parar MAQ-03 | Parar MAQ-05 (58 % de alertas, 95,3 °C) |

Detalle y lectura de los resultados: [resultados de la sesión](docs/resultados-sesion-2026-12-10.md).
