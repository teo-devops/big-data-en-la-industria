# Actividad <NN> · <Título de la actividad>

<!--
PLANTILLA. Sigue docs/nueva-actividad.md en la raíz del repositorio.
Sustituye todos los <…> y borra este comentario.
-->

| | |
|---|---|
| **Estado** | ⏳ Pendiente / ✅ Activa / 🔒 Cerrada |
| **Duración de la sesión** | <XX min> |
| **Herramientas** | <Python, pandas, Colab, …> |
| **Entregable** | <Notebook ejecutado con las respuestas a las N preguntas> |

<Dos o tres frases: qué se simula y qué decisión hay que tomar con los datos.>

## Documentación

| Documento | Contenido |
|---|---|
| [Enunciado](docs/enunciado.md) | Contexto, roles, reglas del dato y preguntas |
| [Datos](data/README.md) | Dónde poner los datos y privacidad |

## Estructura

```text
actividad-<NN>-<nombre-corto>/
├── README.md
├── pyproject.toml
├── docs/
├── src/<paquete>/
├── notebooks/
├── scripts/
├── data/{raw,sample,processed}/
├── reports/
└── tests/
```

## Arranque rápido

```bash
uv sync
uv run <comando-del-paquete> data/sample/<archivo>
uv run python -m unittest discover -s tests -v
```

## Resultados

| Pregunta | Ejemplo sintético | Sesión <AAAA-MM-DD> |
|---|---|---|
| 1. <…> | <…> | <…> |
