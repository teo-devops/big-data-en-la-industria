"""Parte 1 · Crea los topics del laboratorio.

  telemetria  5 particiones  (las lecturas de los sensores; clave = sensor_id)
  alertas     1 partición    (lo que publica el detector; clave = línea)

Uso:  python scripts/01_crear_topics.py [--reiniciar]
      --reiniciar borra los topics y sus offsets para empezar de cero.
"""
import argparse

from comun import PARTICIONES, bus, modo, titulo

ap = argparse.ArgumentParser()
ap.add_argument("--reiniciar", action="store_true")
args = ap.parse_args()

titulo(f"Creando topics (modo {modo()})")
for topic, estado in bus().crear_topics(PARTICIONES, reiniciar=args.reiniciar).items():
    print(f"   {topic:<12} {PARTICIONES[topic]} particiones   {estado}")
print("\nSiguiente paso: python scripts/03_inspeccionar.py  (verás los topics vacíos)")
