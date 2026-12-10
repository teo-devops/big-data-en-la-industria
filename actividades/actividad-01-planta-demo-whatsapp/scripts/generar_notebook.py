#!/usr/bin/env python3
"""Regenera notebooks/planta_demo_whatsapp.ipynb a partir de src/planta_demo/.

El código vive en un solo sitio: el paquete src/planta_demo. Colab no tiene
el paquete instalado, así que este script copia cada módulo a una celda del
notebook (quitando los imports internos "from .x import ...") y añade las
celdas de carga y de preguntas. Así el notebook funciona solo en Colab.

Uso (solo librería estándar), desde la carpeta de la actividad:
    python scripts/generar_notebook.py
"""

import ast
import json
from pathlib import Path

CARPETA_ACTIVIDAD = Path(__file__).resolve().parents[1]
PAQUETE = CARPETA_ACTIVIDAD / "src" / "planta_demo"
DESTINO = CARPETA_ACTIVIDAD / "notebooks" / "planta_demo_whatsapp.ipynb"

# Orden en que se copian los módulos: cada uno solo usa lo de los anteriores.
MODULOS = ["config", "patrones", "lectura", "clasificacion", "metricas", "graficos"]


def md(texto: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": texto.strip("\n").splitlines(True)}


def code(texto: str) -> dict:
    return {"cell_type": "code", "metadata": {}, "execution_count": None,
            "outputs": [], "source": texto.strip("\n").splitlines(True)}


def secciones_compartidas() -> list[tuple[str, str]]:
    """Devuelve [(título, código)] de cada módulo, sin docstring ni imports internos."""
    secciones = []
    for nombre in MODULOS:
        fuente = (PAQUETE / f"{nombre}.py").read_text(encoding="utf-8")
        arbol = ast.parse(fuente)
        titulo = ast.get_docstring(arbol).splitlines()[0]
        lineas = fuente.splitlines()[arbol.body[0].end_lineno:]  # sin el docstring
        lineas = [linea for linea in lineas if not linea.startswith("from .")]
        cuerpo = "\n".join(lineas).strip("\n")
        while "\n\n\n\n" in cuerpo:
            cuerpo = cuerpo.replace("\n\n\n\n", "\n\n\n")
        secciones.append((f"`{nombre}.py` · {titulo}", cuerpo))
    return secciones


CELDAS_INICIO = [
    md("""
# Actividad 01 · Planta Demo con WhatsApp

**Big Data en la Industria** · Máster Universitario en Ingeniería de Datos Masivos · 2026-2027

Durante 10 minutos el grupo de WhatsApp ha simulado una planta: cada máquina
enviaba una lectura cada 30 segundos con este formato exacto:

```
MAQ-01 | 15:02 | TEMP: 82.5 | VIB: 4.2 | ESTADO: OK
```

Este notebook ingesta el chat exportado (`chat.txt`), lo limpia con expresiones
regulares, separa lecturas válidas (`df_est`) de mensajes no estructurados
(`df_no_est`) y responde a las cuatro preguntas de la actividad.

**Cómo usarlo en Google Colab**

1. Exporta el chat **sin archivos multimedia** y renómbralo a `chat.txt`.
2. Súbelo con el panel *Archivos* (icono de carpeta) o pon `SUBIR_DESDE_COLAB = True` en la celda de carga.
3. *Entorno de ejecución > Ejecutar todo*.

> Si algo se queda colgado o cambiaste el archivo a mitad: *Entorno de ejecución > Reiniciar y ejecutar todo*.
"""),
    code("""
import re
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

pd.set_option("display.max_colwidth", 80)
"""),
    md("""
## 1. Cargar `chat.txt`

- `SUBIR_DESDE_COLAB = True` abre el selector de archivos de Colab. Si Colab
  guarda el archivo con otro nombre (por ejemplo `chat (1).txt`), la celda lo
  renombra a `chat.txt` y lo avisa.
- `USAR_EJEMPLO = True` usa el chat sintético `data/sample/sample_chat.txt`
  del repositorio (súbelo también a Colab si quieres probar sin datos propios).
"""),
    code("""
SUBIR_DESDE_COLAB = False
USAR_EJEMPLO = False

RUTA_CHAT = Path("chat.txt")

if SUBIR_DESDE_COLAB:
    from google.colab import files  # solo existe dentro de Colab

    subidos = files.upload()
    if len(subidos) != 1:
        raise ValueError("Sube un único archivo: el chat exportado.")
    nombre = next(iter(subidos))
    if nombre != RUTA_CHAT.name:
        Path(nombre).replace(RUTA_CHAT)
        print(f"Aviso: '{nombre}' renombrado a '{RUTA_CHAT}'.")

if USAR_EJEMPLO:
    candidatas = [Path("sample_chat.txt"), Path("../data/sample/sample_chat.txt")]
else:
    # En Colab el archivo está junto al notebook; en local, en data/raw/.
    candidatas = [RUTA_CHAT, Path("../data/raw") / RUTA_CHAT.name]
RUTA_CHAT = next((ruta for ruta in candidatas if ruta.is_file()), candidatas[0])
print("Archivo a procesar:", RUTA_CHAT.resolve())
"""),
    md("""
## 2. Código del parser

Una celda por módulo del paquete `src/planta_demo/`, copiados por
`scripts/generar_notebook.py`. Si cambias algo aquí, llévalo al módulo y
regenera el notebook.
"""),
]

CELDAS_FINAL = [
    md("""
## 3. Ingesta y limpieza

- `df`: todos los registros con su clasificación. Un mensaje con varias
  lecturas (una por línea) se separa en varios registros (`parte` 1, 2…).
- `df_est`: lecturas de máquina válidas (formato y rangos correctos).
- `df_no_est`: lo que no es una lectura válida: mensajes libres de operario y
  mantenimiento, lecturas mal escritas, valores fuera de rango, duplicados,
  mensajes eliminados y multimedia.
"""),
    code("""
df, df_est, df_no_est = procesar_chat(RUTA_CHAT)

if df.empty:
    raise ValueError(
        "No se ha reconocido ningún mensaje. ¿Has subido el .zip o un chat "
        "exportado con archivos multimedia? Exporta sin multimedia y sube chat.txt."
    )
print(f"Registros: {len(df)}  |  lecturas válidas: {len(df_est)}  |  df_no_est: {len(df_no_est)}")
df_est.head()
"""),
    md("## 4. Pregunta 1 · ¿Cuántos mensajes se pudieron usar y cuántos se perdieron?"),
    code("""
balance = balance_mensajes(df)
usados, total = int(balance["valido"]), int(balance.sum())
print(f"Usables: {usados} de {total} ({usados / total:.0%})  |  Perdidos: {total - usados}")
print(balance.to_string())

balance.plot(kind="bar", title="Registros por tipo", rot=30)
plt.ylabel("registros")
plt.show()
"""),
    md("""
Resumen por máquina. `perdidos` cuenta los mensajes de esa máquina que no se
pudieron usar; `cobertura` compara las lecturas válidas con las
20 esperadas (10 min × 2 mensajes/min); `horas_incoherentes` cuenta lecturas
cuya hora escrita se aleja más de `TOLERANCIA_HORA_MIN` de la hora de envío.
"""),
    code("""
resumen = resumen_por_maquina(df_est, df_no_est)
resumen
"""),
    md("## 5. Pregunta 2 · ¿Qué máquina tuvo más alertas?"),
    code("""
print("Más alertas:", ", ".join(maximos(resumen["alertas"])), f"({resumen['alertas'].max()} alertas)")

resumen["alertas"].plot(kind="bar", title="Alertas por máquina", rot=0)
plt.ylabel("alertas")
plt.show()
"""),
    md("## 6. Pregunta 3 · ¿Qué máquina tiene la temperatura media más alta?"),
    code("""
print("Temperatura media más alta:", ", ".join(maximos(resumen["temp_media"])),
      f"({resumen['temp_media'].max():.1f} °C)")

ax = resumen["temp_media"].plot(kind="bar", title="Temperatura media por máquina", rot=0)
ax.axhline(UMBRAL_TEMP_MEDIA, color="red", linestyle="--", label=f"umbral {UMBRAL_TEMP_MEDIA:.0f} °C")
ax.set_ylim(TEMP_MIN - 5, TEMP_MAX)
ax.set_ylabel("°C")
ax.legend()
plt.show()
"""),
    md("""
## 7. Pregunta final · ¿Parar una máquina o dejarla producir?

La respuesta se apoya en dos datos: el porcentaje de lecturas en `ALERTA` y la
temperatura media, comparados con los umbrales de la celda de configuración.
Si cambias los umbrales, escribe por qué.
"""),
    code("""
print(recomendar(resumen))
"""),
    md("## 8. Revisión de `df_no_est`: qué se perdió y por qué"),
    code("""
print(df_no_est["tipo"].value_counts().to_string(), "\\n")
df_no_est[["hora_envio", "autor", "tipo", "maquina", "motivo", "texto"]]
"""),
    md("""
## Errores comunes en Colab

| Síntoma | Causa probable | Solución |
|---|---|---|
| `FileNotFoundError` | El archivo no se llama `chat.txt` (por ejemplo `chat.txt.txt`, `_chat.txt`, `chat (1).txt`) o no está subido | Renómbralo a `chat.txt` y súbelo de nuevo; comprueba el panel *Archivos* |
| Tabla vacía / "No se ha reconocido ningún mensaje" | Se exportó **con** multimedia (llega un `.zip`) o se subió el `.zip` | Exporta otra vez eligiendo *Sin archivos* y sube el `.txt` |
| La ejecución se queda colgada o los resultados no cambian | Estado viejo del entorno o celda de subida esperando | *Entorno de ejecución > Reiniciar y ejecutar todo* |

Antes de subir este notebook a Git: *Editar > Borrar todas las salidas*, para no
publicar mensajes del chat.
"""),
]


def main() -> None:
    celdas = list(CELDAS_INICIO)
    for titulo, cuerpo in secciones_compartidas():
        celdas.append(md(f"### {titulo}"))
        celdas.append(code(cuerpo))
    celdas.extend(CELDAS_FINAL)

    notebook = {
        "cells": celdas,
        "metadata": {
            "colab": {"provenance": []},
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    for i, celda in enumerate(notebook["cells"]):
        celda["id"] = f"celda-{i:02d}"
    DESTINO.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Notebook generado: {DESTINO.name} ({len(celdas)} celdas)")


if __name__ == "__main__":
    main()
