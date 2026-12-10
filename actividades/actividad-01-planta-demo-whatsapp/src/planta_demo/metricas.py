"""Análisis: métricas por tipo y por máquina, y recomendación basada en datos."""

import pandas as pd

from .config import LECTURAS_ESPERADAS, ORDEN_TIPOS, TOLERANCIA_HORA_MIN
from .config import UMBRAL_TASA_ALERTAS, UMBRAL_TEMP_MEDIA


def balance_mensajes(df: pd.DataFrame) -> pd.Series:
    """Cuenta registros de participantes por tipo (sin avisos del sistema)."""
    participantes = df[df["tipo"] != "sistema"]
    return participantes["tipo"].value_counts().reindex(ORDEN_TIPOS, fill_value=0)


def resumen_por_maquina(df_est: pd.DataFrame, df_no_est: pd.DataFrame) -> pd.DataFrame:
    """Una fila por máquina con lecturas, alertas, temperatura y vibración."""
    columnas = ["lecturas", "perdidos", "cobertura", "horas_incoherentes", "alertas",
                "tasa_alertas", "temp_media", "temp_max", "vib_media", "vib_max"]
    if df_est.empty:
        return pd.DataFrame(columns=columnas)

    df_est = df_est.assign(hora_incoherente=df_est["desfase_min"] > TOLERANCIA_HORA_MIN)
    resumen = df_est.groupby("maquina").agg(
        lecturas=("temp", "size"),
        horas_incoherentes=("hora_incoherente", "sum"),
        alertas=("estado", lambda s: int((s == "ALERTA").sum())),
        temp_media=("temp", "mean"),
        temp_max=("temp", "max"),
        vib_media=("vib", "mean"),
        vib_max=("vib", "max"),
    )
    perdidos = df_no_est.dropna(subset=["maquina"]).groupby("maquina").size()
    resumen = resumen.join(perdidos.rename("perdidos"), how="outer")
    enteros = ["lecturas", "alertas", "perdidos", "horas_incoherentes"]
    resumen[enteros] = resumen[enteros].fillna(0).astype(int)
    resumen["tasa_alertas"] = resumen["alertas"] / resumen["lecturas"].where(resumen["lecturas"] > 0)
    resumen["cobertura"] = resumen["lecturas"] / LECTURAS_ESPERADAS
    return resumen[columnas].sort_index().round(2)


def maximos(serie: pd.Series) -> list[str]:
    """Etiquetas con el valor máximo de la serie (devuelve todas si hay empate)."""
    serie = serie.dropna()
    if serie.empty:
        return []
    return serie[serie == serie.max()].index.tolist()


def recomendar(resumen: pd.DataFrame) -> str:
    """Recomienda parar o mantener, citando las cifras que lo justifican."""
    con_datos = resumen[resumen["lecturas"] > 0]
    if con_datos.empty:
        return "Sin lecturas válidas: no se puede recomendar nada con datos."

    media_planta = (con_datos["temp_media"] * con_datos["lecturas"]).sum() / con_datos["lecturas"].sum()
    criticas = con_datos[(con_datos["tasa_alertas"] >= UMBRAL_TASA_ALERTAS)
                         | (con_datos["temp_media"] >= UMBRAL_TEMP_MEDIA)]
    orden = ["tasa_alertas", "temp_media"]

    if criticas.empty:
        peor = con_datos.sort_values(orden, ascending=False).iloc[0]
        return (
            f"MANTENER en producción. La máquina más comprometida es {peor.name}: "
            f"{int(peor.alertas)} de {int(peor.lecturas)} lecturas en ALERTA "
            f"({peor.tasa_alertas:.0%}) y temperatura media {peor.temp_media:.1f} °C, "
            f"por debajo de los umbrales ({UMBRAL_TASA_ALERTAS:.0%} de alertas o "
            f"{UMBRAL_TEMP_MEDIA:.0f} °C de media)."
        )

    peor = criticas.sort_values(orden, ascending=False).iloc[0]
    texto = (
        f"PARAR {peor.name} para mantenimiento: {int(peor.alertas)} de {int(peor.lecturas)} "
        f"lecturas en ALERTA ({peor.tasa_alertas:.0%}, umbral {UMBRAL_TASA_ALERTAS:.0%}) "
        f"y temperatura media {peor.temp_media:.1f} °C (máx. {peor.temp_max:.1f} °C) "
        f"frente a {media_planta:.1f} °C de media en la planta."
    )
    otras = [m for m in criticas.index if m != peor.name]
    if otras:
        texto += f" También superan algún umbral: {', '.join(otras)}; vigilarlas."
    else:
        texto += " El resto puede seguir produciendo."
    if peor.cobertura < 0.5:
        texto += (f" Aviso: solo hay {int(peor.lecturas)} de {LECTURAS_ESPERADAS} lecturas "
                  "esperadas de esa máquina; la conclusión tiene poca base.")
    return texto
