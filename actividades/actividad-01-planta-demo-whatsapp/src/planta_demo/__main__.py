"""Línea de comandos: responde a las preguntas de la actividad.

Desde la carpeta de la actividad:

    PYTHONPATH=src python -m planta_demo                         # data/raw/chat.txt
    PYTHONPATH=src python -m planta_demo data/sample/sample_chat.txt
    PYTHONPATH=src python -m planta_demo --graficos --exportar

Con el paquete instalado (pip install -e .) también vale: planta-demo [opciones]
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

from .clasificacion import procesar_chat
from .metricas import balance_mensajes, maximos, recomendar, resumen_por_maquina

CARPETA_ACTIVIDAD = Path(__file__).resolve().parents[2]
CHAT_POR_DEFECTO = CARPETA_ACTIVIDAD / "data" / "raw" / "chat.txt"


def informe(ruta: Path):
    """Procesa el chat e imprime las respuestas a las preguntas de la actividad."""
    df, df_est, df_no_est = procesar_chat(ruta)
    balance = balance_mensajes(df)
    resumen = resumen_por_maquina(df_est, df_no_est)

    print(f"Archivo: {ruta}  |  registros: {len(df)}  "
          f"|  mensajes con varias lecturas: {int((df['parte'] == 2).sum())}  "
          f"|  avisos del sistema: {int((df['tipo'] == 'sistema').sum())}\n")
    if df.empty:
        print("El chat no contiene mensajes con el formato de WhatsApp. "
              "¿Has subido el .zip o un archivo exportado con multimedia?")
        return df, df_est, df_no_est, balance, resumen

    usados, total = int(balance["valido"]), int(balance.sum())
    print("1) Registros usables y perdidos")
    print(f"   Usables: {usados} de {total}  |  Perdidos: {total - usados}")
    print(balance.to_string(), "\n")

    with pd.option_context("display.width", 200):
        print("Resumen por máquina")
        print(resumen.to_string(), "\n")

    print(f"2) Máquina con más alertas: {', '.join(maximos(resumen['alertas']))} "
          f"({resumen['alertas'].max()} alertas)")
    print(f"3) Temperatura media más alta: {', '.join(maximos(resumen['temp_media']))} "
          f"({resumen['temp_media'].max():.1f} °C)")
    print(f"4) Recomendación: {recomendar(resumen)}")
    return df, df_est, df_no_est, balance, resumen


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="planta-demo",
                                     description="Procesa el chat de la Planta Demo.")
    parser.add_argument("ruta", nargs="?", type=Path, default=CHAT_POR_DEFECTO,
                        help="chat exportado (por defecto data/raw/chat.txt)")
    parser.add_argument("--graficos", action="store_true",
                        help="guarda los gráficos en reports/<nombre-del-chat>/")
    parser.add_argument("--exportar", action="store_true",
                        help="guarda df_est y df_no_est en data/processed/ y el "
                             "resumen por máquina en reports/<nombre-del-chat>/")
    args = parser.parse_args(argv)

    try:
        _, df_est, df_no_est, balance, resumen = informe(args.ruta)
    except FileNotFoundError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    # reports/ solo recibe datos agregados (sin autores); lo que lleva autores
    # va a data/processed/, que Git ignora.
    informes = CARPETA_ACTIVIDAD / "reports" / args.ruta.stem
    procesados = CARPETA_ACTIVIDAD / "data" / "processed"
    if args.graficos and not resumen.empty:
        from .graficos import graficar
        graficar(balance, resumen, carpeta=informes)
        print(f"\nGráficos guardados en {informes}")
    if args.exportar:
        informes.mkdir(parents=True, exist_ok=True)
        procesados.mkdir(parents=True, exist_ok=True)
        resumen.to_csv(informes / "resumen_maquinas.csv")
        balance.rename("registros").to_csv(informes / "balance_tipos.csv")
        df_est.to_csv(procesados / f"{args.ruta.stem}_df_est.csv", index=False)
        df_no_est.to_csv(procesados / f"{args.ruta.stem}_df_no_est.csv", index=False)
        print(f"Resumen en {informes}; tablas con autores en {procesados} (ignorada por Git)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
