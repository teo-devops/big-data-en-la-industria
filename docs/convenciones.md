# Convenciones del repositorio

## Estructura de una actividad

Todas las actividades siguen la misma arquitectura de carpetas (copiada de
[`plantillas/actividad/`](../plantillas/actividad/)):

```text
actividades/actividad-NN-nombre-corto/
├── README.md          ← portada: estado, resumen, enlaces, arranque rápido, resultados
├── pyproject.toml     ← dependencias y paquete instalable
├── uv.lock            ← versiones exactas; se versiona
├── .venv/             ← entorno de la actividad; NO se versiona
├── docs/              ← enunciado, explicación técnica, errores, observaciones, resultados
├── src/<paquete>/     ← código fuente, un módulo por etapa del flujo de datos
├── notebooks/         ← notebooks para Colab (autocontenidos)
├── scripts/           ← utilidades (generar notebook, preparar datos…)
├── data/
│   ├── raw/           ← datos originales; NO se versionan
│   ├── sample/        ← datos sintéticos de ejemplo; sí se versionan
│   └── processed/     ← datos intermedios generados; NO se versionan
├── reports/           ← resultados agregados (CSV, PNG) sin datos personales
└── tests/             ← pruebas con unittest
```

| Carpeta | Qué va | Qué no va |
|---|---|---|
| `src/` | Lógica reutilizable y probada | Rutas absolutas, `print` de depuración |
| `notebooks/` | Narrativa, preguntas, gráficos | Lógica que no esté también en `src/` |
| `data/raw/` | Datos tal y como llegan; nunca se modifican | Nada generado por el código |
| `data/processed/` | Salidas intermedias regenerables | Nada que no se pueda regenerar |
| `reports/` | Tablas y figuras agregadas para el informe | Filas con nombres, teléfonos o textos de personas |
| `docs/` | Markdown para personas | Código |

### Actividades con kit del profesorado

Las actividades 02 y 03 parten de un kit (`labN-local.zip`) cuyos scripts y guía
dependen de sus propias rutas. Se conserva la estructura del kit sin modificar
(`scripts/`, `sql/` o `consultas/`, `datos/`, `requirements.txt`…) en la raíz de
la actividad, y se añaden `README.md`, `pyproject.toml`, `docs/` y `reports/`.
No llevan `src/`, `notebooks/` ni `tests/`.

La actividad 04 es la excepción: su kit busca el del Lab 3 en una carpeta vecina
llamada `lab3-local`. Por eso va dentro de `lab4-local/`, y `entregar.py` crea al
lado una copia de la actividad 03 que no se versiona. Aquí esa carpeta se llama
`recurso-lab3`, y los scripts del kit están adaptados a ese nombre.

La actividad 05 también depende de los labs anteriores, pero solo los lee: su kit
va en la raíz y `scripts/comun.py` apunta directamente a las actividades 03 y 04.

## Nombres

- Carpeta de actividad: `actividad-NN-nombre-corto` (dos dígitos, minúsculas,
  guiones). Ejemplo: `actividad-02-sensores-mqtt`.
- Paquete Python: `snake_case` y corto (`planta_demo`). El nombre en
  `pyproject.toml` usa guiones (`planta-demo`).
- Módulos con nombre de etapa: `config`, `patrones`, `lectura`, `limpieza` o
  `clasificacion`, `metricas`, `graficos`.
- Documentos en `docs/`: minúsculas con guiones (`errores-colab.md`).
  Resultados de una sesión: `resultados-sesion-AAAA-MM-DD.md`.

## Código

- Comentarios, docstrings y mensajes en español; identificadores en español
  sin tildes.
- Constantes de configuración (rangos, umbrales) en `config.py`, en MAYÚSCULAS.
- Funciones pequeñas con docstring y anotaciones de tipo.
- Imports internos en una sola línea (`from .config import A, B`): el
  generador de notebooks los elimina línea a línea.
- Sin caracteres invisibles ni comillas tipográficas en el código: escribe
  `" "`, no el carácter literal.

## Git

- Rama principal: `main`. Trabajo de cada actividad en una rama `actividad-NN`.
- Mensajes de commit en imperativo, con prefijo de actividad:
  `act01: separa lecturas múltiples en un mensaje`.
- Antes de cada commit: `git status --ignored` y borrar las salidas de los notebooks.
