"""Ingesta: lectura del chat exportado y separación en registros."""

from pathlib import Path

import pandas as pd

from .config import SEPARAR_LECTURAS_MULTIPLES
from .patrones import CARACTERES_INVISIBLES, PATRON_CABECERA, PATRON_INICIO_MAQUINA


def limpiar_linea(linea: str) -> str:
    """Quita caracteres invisibles y normaliza espacios raros del export."""
    linea = CARACTERES_INVISIBLES.sub("", linea)
    linea = linea.replace("\u202f", " ").replace("\u00a0", " ")
    return linea.rstrip("\r\n")


def separar_autor(resto: str) -> tuple[str | None, str]:
    """Separa 'Autor: texto'. Sin ': ' es un aviso del sistema (autor None)."""
    autor, separador, texto = resto.partition(": ")
    if not separador:
        return None, resto.strip()
    return autor.strip(), texto


def leer_chat(ruta: str | Path) -> pd.DataFrame:
    """Lee el export de WhatsApp y devuelve un mensaje por fila.

    Las líneas que no empiezan por fecha son continuación del mensaje
    anterior (mensajes de varias líneas).
    """
    ruta = Path(ruta)
    if not ruta.is_file():
        raise FileNotFoundError(
            f"No se encuentra '{ruta}'. Comprueba que el archivo exportado se "
            "llama exactamente chat.txt (no chat.txt.txt, _chat.txt ni "
            "'Chat de WhatsApp con ...txt') y que está en la ruta indicada."
        )

    mensajes: list[dict] = []
    with ruta.open(encoding="utf-8-sig", errors="replace") as archivo:
        for num_linea, bruta in enumerate(archivo, start=1):
            linea = limpiar_linea(bruta)
            cabecera = PATRON_CABECERA.match(linea)
            if cabecera:
                autor, texto = separar_autor(cabecera["resto"])
                mensajes.append({
                    "linea": num_linea,
                    "fecha": cabecera["fecha"],
                    "hora_envio": cabecera["hora"],
                    "autor": autor,
                    "texto": texto,
                })
            elif mensajes and linea.strip():
                mensajes[-1]["texto"] += "\n" + linea
            # Líneas vacías o anteriores al primer mensaje: se ignoran.

    columnas = ["linea", "fecha", "hora_envio", "autor", "texto"]
    return pd.DataFrame(mensajes, columns=columnas)


def separar_lecturas_multiples(df: pd.DataFrame) -> pd.DataFrame:
    """Divide en una fila por línea los mensajes que traen varias lecturas.

    Solo se separa si todas las líneas del mensaje empiezan por "MAQ". La
    columna 'parte' indica la posición de la lectura dentro del mensaje
    (1 si el mensaje no se ha dividido).
    """
    filas = []
    for fila in df.to_dict("records"):
        lineas = [linea for linea in str(fila["texto"]).split("\n") if linea.strip()]
        es_multiple = (
            SEPARAR_LECTURAS_MULTIPLES
            and len(lineas) > 1
            and all(PATRON_INICIO_MAQUINA.match(linea) for linea in lineas)
        )
        if es_multiple:
            filas.extend({**fila, "texto": linea, "parte": i}
                         for i, linea in enumerate(lineas, start=1))
        else:
            filas.append({**fila, "parte": 1})
    return pd.DataFrame(filas, columns=[*df.columns, "parte"])
