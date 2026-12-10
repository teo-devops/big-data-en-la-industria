"""Limpieza: clasificación de cada registro y separación en df_est / df_no_est."""

from pathlib import Path

import pandas as pd

from .config import ESTADOS_VALIDOS, TEMP_MAX, TEMP_MIN, TIPOS_PERDIDOS, VIB_MAX, VIB_MIN
from .lectura import leer_chat, separar_lecturas_multiples
from .patrones import MARCAS_MULTIMEDIA, MARCAS_NO_DISPONIBLE, MARCAS_SISTEMA
from .patrones import PATRON_HORA, PATRON_INTENTO_MAQUINA, PATRON_MAQUINA


def _numero(valor: str) -> float:
    """Convierte '82.5' o '82,5' a float."""
    return float(valor.replace(",", "."))


def minutos_del_dia(hora: str | None) -> float:
    """'19:14', '7:14:19 PM' o '3:01 p. m.' -> minutos desde las 00:00."""
    m = PATRON_HORA.search(str(hora)) if hora is not None else None
    if not m:
        return float("nan")
    h, minutos, ampm = int(m["h"]), int(m["m"]), (m["ampm"] or "").lower()
    if ampm == "p" and h < 12:
        h += 12
    elif ampm == "a" and h == 12:
        h = 0
    return float(h * 60 + minutos)


def clasificar_mensaje(autor: str | float | None, texto: str) -> dict:
    """Clasifica un registro y, si es de máquina, extrae sus campos.

    Tipos posibles:
      sistema            aviso de WhatsApp (no cuenta como mensaje enviado)
      multimedia         foto, audio, documento... omitido en el export
      no_disponible      mensaje eliminado o que no llegó a descargarse
      valido             cumple el patrón y todos los rangos -> se usa
      valor_invalido     cumple el patrón, pero TEMP, VIB o ESTADO fuera de regla
      formato_incorrecto parece de máquina, pero no cumple el patrón
      libre              mensaje libre (operario, mantenimiento, comentarios)
    El tipo 'duplicado' se asigna después, en marcar_duplicados().
    """
    t = texto.strip()
    resultado = {"tipo": None, "motivo": "", "maquina": None,
                 "hora_reportada": None, "temp": None, "vib": None, "estado": None}
    t_min = t.lower()

    # En el DataFrame el autor ausente llega como NaN, no como None.
    if pd.isna(autor) or any(marca in t_min for marca in MARCAS_SISTEMA):
        return {**resultado, "tipo": "sistema", "motivo": "aviso del sistema"}
    if any(marca in t_min for marca in MARCAS_MULTIMEDIA):
        return {**resultado, "tipo": "multimedia", "motivo": "multimedia omitido"}
    if any(marca in t_min for marca in MARCAS_NO_DISPONIBLE):
        return {**resultado, "tipo": "no_disponible", "motivo": "mensaje eliminado o no recibido"}

    m = PATRON_MAQUINA.match(t)
    if m:
        temp, vib = _numero(m["temp"]), _numero(m["vib"])
        estado = m["estado"].upper()
        errores = []
        if not TEMP_MIN <= temp <= TEMP_MAX:
            errores.append(f"TEMP {temp} fuera de [{TEMP_MIN}, {TEMP_MAX}]")
        if not VIB_MIN <= vib <= VIB_MAX:
            errores.append(f"VIB {vib} fuera de [{VIB_MIN}, {VIB_MAX}]")
        if estado not in ESTADOS_VALIDOS:
            errores.append(f"ESTADO '{estado}' no es OK ni ALERTA")
        return {
            "tipo": "valor_invalido" if errores else "valido",
            "motivo": "; ".join(errores),
            "maquina": m["maquina"].upper(),
            "hora_reportada": m["hora"],
            "temp": temp,
            "vib": vib,
            "estado": estado,
        }

    intento = PATRON_INTENTO_MAQUINA.match(t)
    if intento:
        return {**resultado, "tipo": "formato_incorrecto",
                "motivo": "parece de máquina pero no cumple el patrón con '|'",
                "maquina": f"MAQ-{int(intento['num']):02d}"}

    return {**resultado, "tipo": "libre", "motivo": "mensaje libre"}


def marcar_duplicados(df: pd.DataFrame) -> pd.DataFrame:
    """Marca como 'duplicado' las lecturas válidas idénticas a otra anterior.

    Dos lecturas son idénticas si coinciden máquina, hora, TEMP, VIB y ESTADO.
    Se conserva la primera.
    """
    clave = ["maquina", "hora_reportada", "temp", "vib", "estado"]
    validos = df["tipo"] == "valido"
    repetidos = df[validos].duplicated(subset=clave, keep="first")
    repetidos = repetidos.reindex(df.index, fill_value=False).astype(bool)
    df.loc[repetidos, "tipo"] = "duplicado"
    df.loc[repetidos, "motivo"] = "lectura idéntica a otra anterior"
    return df


def procesar_chat(ruta: str | Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Devuelve (df, df_est, df_no_est).

    df         todos los registros, con su clasificación
    df_est     lecturas de máquina válidas (las que se pueden usar)
    df_no_est  registros de participantes que no son lecturas válidas
               (libres, mal formateados, fuera de rango, duplicados,
               eliminados, multimedia)
    """
    df = separar_lecturas_multiples(leer_chat(ruta))
    columnas = ["tipo", "motivo", "maquina", "hora_reportada", "temp", "vib", "estado"]
    if df.empty:
        clasificacion = pd.DataFrame(columns=columnas)
    else:
        clasificacion = pd.DataFrame(
            [clasificar_mensaje(a, t) for a, t in zip(df["autor"], df["texto"])],
            index=df.index, columns=columnas,
        )
    df = marcar_duplicados(pd.concat([df, clasificacion], axis=1))

    df_est = df.loc[df["tipo"] == "valido",
                    ["fecha", "hora_envio", "autor", "maquina", "hora_reportada",
                     "temp", "vib", "estado"]].reset_index(drop=True)
    df_est[["temp", "vib"]] = df_est[["temp", "vib"]].astype(float)

    # Desfase entre la hora escrita en la lectura y la hora de envío.
    desfase = (df_est["hora_envio"].map(minutos_del_dia)
               - df_est["hora_reportada"].map(minutos_del_dia)).abs()
    df_est["desfase_min"] = desfase.where(desfase <= 720, 1440 - desfase)

    df_no_est = df.loc[df["tipo"].isin(TIPOS_PERDIDOS),
                       ["fecha", "hora_envio", "autor", "tipo", "maquina",
                        "motivo", "texto"]].reset_index(drop=True)
    return df, df_est, df_no_est
