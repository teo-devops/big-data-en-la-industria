"""Actividad 01 · Planta Demo con WhatsApp.

Ingesta, limpieza y análisis del chat exportado de la simulación.

Uso rápido:
    from planta_demo import procesar_chat, balance_mensajes, resumen_por_maquina, recomendar
    df, df_est, df_no_est = procesar_chat("data/raw/chat.txt")
"""

from .clasificacion import clasificar_mensaje, procesar_chat
from .lectura import leer_chat
from .metricas import balance_mensajes, maximos, recomendar, resumen_por_maquina

__all__ = [
    "balance_mensajes", "clasificar_mensaje", "leer_chat", "maximos",
    "procesar_chat", "recomendar", "resumen_por_maquina",
]
__version__ = "1.0.0"
