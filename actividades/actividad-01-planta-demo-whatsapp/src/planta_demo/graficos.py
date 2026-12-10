"""Visualización: gráficos de barras de mensajes, alertas y temperatura."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from .config import TEMP_MAX, TEMP_MIN, UMBRAL_TEMP_MEDIA


def graficar(balance: pd.Series, resumen: pd.DataFrame, carpeta: Path | None = None) -> None:
    """Dibuja los tres gráficos de barras. Si se da carpeta, los guarda en PNG."""
    graficos = [
        ("mensajes_por_tipo", balance, "Registros por tipo", "registros"),
        ("alertas_por_maquina", resumen["alertas"], "Alertas por máquina", "alertas"),
        ("temp_media_por_maquina", resumen["temp_media"], "Temperatura media por máquina", "°C"),
    ]
    for nombre, serie, titulo, eje_y in graficos:
        ax = serie.plot(kind="bar", title=titulo, rot=0, figsize=(8, 4))
        ax.set_ylabel(eje_y)
        ax.set_xlabel("")
        if nombre == "mensajes_por_tipo":
            ax.tick_params(axis="x", labelrotation=30)
        if nombre == "temp_media_por_maquina":
            ax.axhline(UMBRAL_TEMP_MEDIA, color="red", linestyle="--", label="umbral")
            ax.set_ylim(TEMP_MIN - 5, TEMP_MAX)
            ax.legend()
        plt.tight_layout()
        if carpeta is not None:
            carpeta.mkdir(parents=True, exist_ok=True)
            plt.savefig(carpeta / f"{nombre}.png", dpi=120)
            plt.close()
        else:
            plt.show()
