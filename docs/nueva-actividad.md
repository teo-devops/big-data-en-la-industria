# Añadir una nueva actividad

1. **Copia la plantilla** con el nombre correcto:

   ```bash
   cp -r plantillas/actividad actividades/actividad-02-nombre-corto
   cd actividades/actividad-02-nombre-corto
   ```

2. **Renombra el paquete** `src/paquete_actividad/` (por ejemplo, a
   `src/sensores_mqtt/`) y actualiza `name` y `[project.scripts]` en
   `pyproject.toml` y el import de `tests/test_actividad.py`.
3. **Rellena los documentos** sustituyendo todos los `<…>`:
   `README.md`, `docs/enunciado.md` y `data/README.md`
   (`grep -rn "<" README.md docs data/README.md` para no dejarte ninguno).
4. **Escribe el código en `src/`**, un módulo por etapa (`config`, `lectura`,
   `limpieza`, `metricas`, `graficos`), con sus pruebas en `tests/`.
5. **Crea el notebook** en `notebooks/` a partir de `notebooks/notebook.ipynb`.
   Si debe funcionar en Colab sin el paquete, copia y adapta
   `actividades/actividad-01-planta-demo-whatsapp/scripts/generar_notebook.py`.
6. **Añade un dataset sintético** en `data/sample/`.
7. **Actualiza el índice** del [README raíz](../README.md): enlace, temas y
   estado ✅. Si la actividad anterior se cierra, márcala 🔒.
8. **Comprueba** antes del commit:

   ```bash
   uv sync                                   # crea el .venv de la actividad
   uv run python -m unittest discover -s tests -v
   git status --ignored
   ```

9. **Registra el kernel** de Jupyter y, en el IDE, comprueba que el nuevo
   módulo usa su `.venv` ([entorno](entorno.md)).
