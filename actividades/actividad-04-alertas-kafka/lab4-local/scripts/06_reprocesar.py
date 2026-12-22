"""Parte 4 · Reproceso (arquitectura Kappa): volver a calcular desde el log.

Kafka conserva los mensajes (7 días por defecto). Un grupo de consumidores NUEVO empieza
a leer desde el principio del log, así que podemos recalcular todas las alertas:
  - con la misma regla, para comprobar que el resultado es el mismo (determinismo), o
  - con una regla nueva (p. ej., ventanas de 5 minutos), sin volver a pedir datos a los sensores.

Uso:  python scripts/06_reprocesar.py [--ventana 60] [--retraso 20]
"""
import argparse
import json
import time

from comun import GRUPO_DETECTOR, RESULTADOS, bus, color, guardar_json, modo, num, titulo
from detector import ejecutar, resumen

ap = argparse.ArgumentParser()
ap.add_argument("--ventana", type=int, default=60)
ap.add_argument("--retraso", type=int, default=20)
args = ap.parse_args()

original = RESULTADOS / f"alertas_{GRUPO_DETECTOR}.json"
if not original.exists():
    raise SystemExit("Primero ejecuta el detector en directo (Parte 2): python scripts/04_alertas.py")
antes = json.loads(original.read_text(encoding="utf-8"))

grupo = f"reproceso-{int(time.time())}"
titulo(f"Reproceso desde el principio del log · grupo nuevo «{grupo}» (modo {modo()})")
print(f"   ventana {args.ventana} s · retraso permitido {args.retraso} s · leyendo…")
alertas, cnt = ejecutar(bus(), grupo, args.ventana, args.retraso, inactivo=5, publicar=False, silencioso=True)
guardar_json(f"alertas_{grupo}.json", {"parametros": vars(args), "contadores": cnt, "alertas": alertas})

r_antes, r_ahora = resumen(antes["alertas"]), resumen(alertas)
print(f"\n   {'regla':<7} {'línea':<5} {'tipo':<12} {'en directo':>10} {'reproceso':>10}")
for k in sorted(set(r_antes) | set(r_ahora)):
    a, b = r_antes.get(k, 0), r_ahora.get(k, 0)
    print(f"   {k[0]:<7} {k[1]:<5} {k[2]:<12} {a:>10} {color(f'{b:>10}', 'verde' if a == b else 'amarillo')}")
print(f"\n   Lecturas: {num(antes['contadores']['leidas'])} en directo · {num(cnt['leidas'])} en el reproceso")
print(f"   Tardías:  {num(antes['contadores']['tardias'])} en directo · {num(cnt['tardias'])} en el reproceso")
mismos = r_antes == r_ahora
print("\n   ¿Mismo resultado?", color("Sí ✓", "verde") if mismos else color("No: hay diferencias", "amarillo"))
if args.ventana != antes["parametros"]["ventana"] or args.retraso != antes["parametros"]["retraso"]:
    print("   Has cambiado la regla. Compara las alertas y las tardías: es el efecto de la nueva")
    print("   ventana o marca de agua, calculado sin pedir ni un dato nuevo a los sensores.")
