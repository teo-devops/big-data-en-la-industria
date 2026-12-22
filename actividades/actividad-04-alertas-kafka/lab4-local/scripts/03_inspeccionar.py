"""Inspecciona los topics: cuántos mensajes tiene cada partición (offset final) y,
para cada grupo de consumidores, hasta dónde ha leído y cuánto le falta (lag).

Uso:  python scripts/03_inspeccionar.py
"""
from comun import ALERTAS, GRUPO_DETECTOR, GRUPO_LAGO, TELEMETRIA, bus, color, modo, num, titulo

b = bus()
titulo(f"Estado del bus (modo {modo()})")
for topic in (TELEMETRIA, ALERTAS):
    fin = b.fin_offsets(topic)
    print(f"\nTopic «{topic}»: {num(sum(fin.values()))} mensajes")
    print(f"   {'partición':>9}  {'offset final':>12}")
    for p, o in sorted(fin.items()):
        print(f"   {p:>9}  {num(o):>12}")

grupos = [g for g in b.grupos() if g in (GRUPO_DETECTOR, GRUPO_LAGO) or g.startswith("reproceso")]
for g in grupos or [GRUPO_DETECTOR, GRUPO_LAGO]:
    conf = b.offsets_grupo(g, TELEMETRIA)
    fin = b.fin_offsets(TELEMETRIA)
    print(f"\nGrupo «{g}» sobre «{TELEMETRIA}»")
    if not conf:
        print(color("   todavía no ha confirmado ningún offset", "gris"))
        continue
    print(f"   {'partición':>9}  {'confirmado':>10}  {'final':>8}  {'lag':>8}")
    for p in sorted(fin):
        c = conf.get(p, 0)
        lag = fin[p] - c
        print(f"   {p:>9}  {num(c):>10}  {num(fin[p]):>8}  " + color(f"{num(lag):>8}", "verde" if lag == 0 else "amarillo"))
