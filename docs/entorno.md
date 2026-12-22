# Entorno de trabajo

**Regla: un entorno virtual por actividad**, en `actividades/<actividad>/.venv`,
creado con [`uv`](https://docs.astral.sh/uv/) a partir de su `pyproject.toml`.
No hay entorno global del repositorio ni `requirements.txt`: cada actividad
declara sus dependencias y `uv.lock` fija las versiones exactas.

| Herramienta | Versión | Uso |
|---|---|---|
| Google Colab | Cuenta de Google | Entorno de clase: no requiere instalar nada |
| Python | 3.10 o superior | Ejecutar en local |
| uv | 0.5 o superior | Crear y sincronizar el `.venv` de cada actividad |
| IntelliJ IDEA / PyCharm | Con plugins Python y Jupyter | Editar, ejecutar notebooks y tests |
| Git | 2.30 o superior | Versionar |

## Google Colab

Cada actividad tiene en `notebooks/` un notebook **autocontenido** (lleva
copiado el código de `src/`), así que funciona sin instalar nada.

1. *Archivo > Subir notebook* y elige `actividades/<actividad>/notebooks/<nombre>.ipynb`.
2. Sube los datos con el panel *Archivos*.
3. *Entorno de ejecución > Ejecutar todo*.

## Local: crear el entorno de una actividad

```bash
cd actividades/actividad-01-planta-demo-whatsapp
uv sync          # crea .venv con pandas, matplotlib, ipykernel y el propio paquete
```

`uv sync` instala también el paquete de la actividad en modo editable, así que
no hace falta `PYTHONPATH`:

```bash
uv run planta-demo data/sample/sample_chat.txt
uv run planta-demo --graficos --exportar
uv run python -m unittest discover -s tests -v
```

Sin `uv`: `python3 -m venv .venv && .venv/bin/pip install -e . ipykernel`.

## IntelliJ IDEA / PyCharm

1. **Abre el repositorio como proyecto propio** (*File > Open >
   `big-data-en-la-industria`*), no la carpeta `MasterData` entera: cada
   asignatura tiene su propio entorno y mezclarlas hace que el IDE use el
   Python del sistema.
2. Cada actividad es un módulo del proyecto (el IDE lo detecta por su
   `pyproject.toml`) y usa su `.venv` como intérprete. Comprobar en
   *File > Project Structure > Modules > <actividad> > Dependencies*.
3. Abre el notebook: el IDE arranca solo el servidor Jupyter con el `.venv` de
   la actividad. Ejecuta con *Run All*.

Si el IDE dice *"System Python packages are read-only"* o el Jupyter no
arranca, el módulo está usando el Python del sistema: asigna el `.venv` de la
actividad en *Project Structure > Modules > Dependencies > Module SDK*
(*Add SDK > Python SDK > Existing environment* si no aparece).

## Jupyter fuera del IDE

El `.venv` de la actividad 01 está registrado como kernel
**"Python (Big Data Industria · act-01)"**. Para abrir JupyterLab en el
navegador sin instalarlo en el entorno:

```bash
cd actividades/actividad-01-planta-demo-whatsapp
uv run --with jupyterlab jupyter lab notebooks/
```

Registrar el kernel de una actividad nueva:

```bash
.venv/bin/python -m ipykernel install --user --name big-data-act-NN \
  --display-name "Python (Big Data Industria · act-NN)"
```

## Ejecutar todas las pruebas

```bash
for actividad in actividades/*/; do
  [ -d "$actividad/tests" ] && (cd "$actividad" && uv run python -m unittest discover -s tests)
done
```
