# Big Data en la Industria

**Máster Universitario en Ingeniería de Datos Masivos · Curso 2026-2027**

Repositorio de actividades prácticas de la asignatura. Cada actividad es un
módulo independiente, con la misma arquitectura de carpetas: documentación,
código fuente probado, notebook para Google Colab, datos de ejemplo
sintéticos e informes de resultados.

## Índice de actividades

| N.º | Actividad | Temas | Estado |
|---|---|---|---|
| 01 | [Planta Demo con WhatsApp](actividades/actividad-01-planta-demo-whatsapp/) | Ingesta de datos no estructurados, regex, limpieza con pandas, calidad del dato, decisión basada en datos | ✅ Activa |
| 02 | _Por publicar_ | — | ⏳ Pendiente |
| 03 | _Por publicar_ | — | ⏳ Pendiente |
| 04 | _Por publicar_ | — | ⏳ Pendiente |

Leyenda: ✅ activa · ⏳ pendiente · 🔒 cerrada (solo consulta)

## Arquitectura del repositorio

```text
big-data-en-la-industria/
├── README.md                  ← este índice
├── .gitignore                 ← excluye datos reales, entornos y temporales
├── docs/                      ← documentación común a todas las actividades
│   ├── entorno.md             ← Colab, entorno local y pruebas
│   ├── convenciones.md        ← estructura, nombres, código y Git
│   ├── datos-y-privacidad.md  ← qué datos se suben y cuáles no
│   └── nueva-actividad.md     ← pasos para añadir una actividad
├── actividades/
│   └── actividad-01-planta-demo-whatsapp/
│       ├── README.md          ← portada de la actividad
│       ├── pyproject.toml     ← dependencias de la actividad (uv.lock fija versiones)
│       ├── docs/              ← enunciado, parser, errores, observaciones, resultados
│       ├── src/planta_demo/   ← código fuente
│       ├── notebooks/         ← notebook para Colab
│       ├── scripts/           ← generador del notebook
│       ├── data/              ← raw/ (no se sube) · sample/ · processed/ (no se sube)
│       ├── reports/           ← resultados agregados
│       └── tests/
└── plantillas/
    └── actividad/             ← esqueleto para crear actividad-NN-…
```

Detalle de cada carpeta y sus reglas: [convenciones](docs/convenciones.md).

## Empezar

- **Colab** (recomendado en clase): abre el notebook de `notebooks/` de la
  actividad y sigue su README.
- **Local**:

  ```bash
  cd actividades/actividad-01-planta-demo-whatsapp
  uv sync                                        # crea .venv de la actividad
  uv run planta-demo data/sample/sample_chat.txt
  ```

Cada actividad tiene su propio `.venv`. En IntelliJ/PyCharm abre este
repositorio como proyecto propio, no la carpeta `MasterData`. Más detalles
en [entorno](docs/entorno.md).

## Reglas básicas

- Los datos reales (chats, teléfonos, nombres) van a `data/raw/` y **nunca**
  se suben: [datos y privacidad](docs/datos-y-privacidad.md).
- El código vive en `src/`; los notebooks lo usan, no lo sustituyen.
- Cada actividad trae datos sintéticos en `data/sample/` y pruebas en `tests/`.
- Nueva actividad: [guía](docs/nueva-actividad.md) a partir de `plantillas/actividad/`.
