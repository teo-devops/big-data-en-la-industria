"""Parte 2 · Detector de alertas en tiempo real (procesamiento de flujos).

Ábrelo ANTES que el productor, en otro terminal. Se queda esperando lecturas,
las agrupa en ventanas de 1 minuto por tiempo de evento y publica las alertas en el
topic «alertas». Termina solo cuando lleva 20 s sin recibir nada (o con Ctrl+C).

Uso:  python scripts/04_alertas.py [--ventana 60] [--retraso 20] [--grupo detector-alertas]
"""
import argparse

from comun import GRUPO_DETECTOR, bus, color, guardar_json, modo, num, titulo
from detector import ejecutar, resumen

ap = argparse.ArgumentParser()
ap.add_argument("--ventana", type=int, default=60, help="tamaño de la ventana en segundos")
ap.add_argument("--retraso", type=int, default=20, help="retraso permitido de la marca de agua, en segundos")
ap.add_argument("--grupo", default=GRUPO_DETECTOR)
ap.add_argument("--inactivo", type=int, default=20, help="segundos sin mensajes antes de terminar")
args = ap.parse_args()

titulo(f"Detector de alertas · ventanas de {args.ventana} s · retraso permitido {args.retraso} s (modo {modo()})")
print("   Esperando lecturas… Lanza ahora el productor en el otro terminal.\n")
try:
    alertas, cnt = ejecutar(bus(), args.grupo, args.ventana, args.retraso, args.inactivo)
except KeyboardInterrupt:
    raise SystemExit("\nDetenido con Ctrl+C. Lo ya confirmado no se volverá a leer en este grupo.")

titulo("Resumen del detector")
print(f"   Lecturas leídas ............ {num(cnt['leidas'])}")
print(f"   Procesadas ................. {num(cnt['procesadas'])}")
print(f"   Duplicadas descartadas ..... {num(cnt['duplicadas'])}")
print(f"   Tardías descartadas ........ {num(cnt['tardias'])}")
print(f"   Con error (-999) ........... {num(cnt['errores'])}")
print(f"   Alertas publicadas ......... {num(cnt['alertas'])}")
print("\n   Alertas por regla, línea y tipo:")
for (regla, linea, tipo), n in resumen(alertas).items():
    print(f"     {regla:<7} {linea}  {tipo:<12} {n:>4}")
primeras, sensores = {}, {}
for a in alertas:
    k = (a["regla"], a["linea"], a["tipo"])
    primeras.setdefault(k, a["ventana"])
    if a["regla"] == "sensor":
        sensores.setdefault(k, set()).add(a["sensor_id"])
print("\n   Primera alerta de cada problema:")
for k, hora in sorted(primeras.items(), key=lambda x: x[1]):
    quien = ", ".join(sorted(sensores[k])) if k in sensores and len(sensores[k]) <= 3 else (
        f"{len(sensores[k])} sensores" if k in sensores else "toda la línea")
    print(color(f"     {hora}  {k[0]:<7} {k[1]}  {k[2]:<12} {quien}", "amarillo"))
guardar_json(f"alertas_{args.grupo}.json", {"parametros": vars(args), "contadores": cnt, "alertas": alertas})
print(f"\n   Guardado en resultados/alertas_{args.grupo}.json")
