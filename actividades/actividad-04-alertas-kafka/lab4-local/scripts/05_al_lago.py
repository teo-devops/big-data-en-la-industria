"""Parte 3 · Del stream al lago: escribe la telemetría en la zona BRONZE del Lab 3.

Hace lo que haría Amazon Data Firehose: lee del topic, agrupa en bloques y escribe
ficheros JSON Lines en el lago, en carpetas por fecha y hora de llegada.

Garantía «al menos una vez» con escritura idempotente:
  1. Los mensajes se agrupan en bloques fijos de offsets (0-4999, 5000-9999, …) por partición.
  2. Cada bloque se escribe en un fichero cuyo nombre depende SOLO de la partición y los offsets.
  3. El offset se confirma DESPUÉS de escribir el fichero.
Si el proceso cae entre 2 y 3, al reiniciar se vuelve a leer el bloque y se reescribe el
MISMO fichero: no aparecen duplicados en el lago.

Uso:  python scripts/05_al_lago.py [--fallar-tras N]
      --fallar-tras N simula una caída justo después de escribir el fichero N (antes de confirmar).
"""
import argparse
import json
import os
import time
from datetime import datetime, timedelta, timezone

from comun import GRUPO_LAGO, TELEMETRIA, bus, color, lake, modo, num, titulo

TZ = timezone(timedelta(hours=1))
BLOQUE = 5000

ap = argparse.ArgumentParser()
ap.add_argument("--fallar-tras", type=int, default=0)
ap.add_argument("--inactivo", type=int, default=5)
args = ap.parse_args()

destino = lake() / "bronze" / "telemetria"
titulo(f"Escritor al lago (modo {modo()}) → {destino}")
cons = bus().consumidor([TELEMETRIA], GRUPO_LAGO)
buffers = {}                     # partición -> lista de mensajes del bloque en curso
escritos = sobrescritos = mensajes = 0
ultimo = time.time()


def escribir(p, msgs):
    """Escribe un bloque completo y devuelve la ruta. Nombre determinista = idempotente."""
    global escritos, sobrescritos
    llegada = datetime.fromtimestamp(msgs[0].ts / 1000, TZ)
    carpeta = destino / f"ingest_date={llegada:%Y-%m-%d}" / f"hora={llegada:%H}"
    carpeta.mkdir(parents=True, exist_ok=True)
    f = carpeta / f"kafka_p{p}_{msgs[0].offset:07d}-{msgs[-1].offset:07d}.jsonl"
    existia = f.exists()
    tmp = f.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as h:
        h.writelines(json.dumps(m.valor, ensure_ascii=False) + "\n" for m in msgs)
    os.replace(tmp, f)           # aparece de golpe: nadie lee un fichero a medio escribir
    escritos += 1
    sobrescritos += existia
    estado = color("sobrescrito (ya existía: idempotente)", "amarillo") if existia else color("nuevo", "verde")
    print(f"   ✎ {f.relative_to(destino.parent.parent).as_posix()}  ({num(len(msgs))} lecturas) {estado}")
    return f


def vaciar(p, final=False):
    msgs = buffers.get(p) or []
    if not msgs:
        return
    escribir(p, msgs)
    if args.fallar_tras and escritos >= args.fallar_tras:
        raise SystemExit(color(f"\n💥 Caída simulada después de escribir el fichero {escritos} y ANTES de confirmar "
                               "el offset.\n   Vuelve a lanzar el script sin --fallar-tras y observa qué pasa.", "rojo"))
    cons.confirmar({(TELEMETRIA, p): msgs[-1].offset + 1})
    buffers[p] = []


while True:
    lote = cons.leer(timeout_ms=1000)
    if not lote:
        if time.time() - ultimo > args.inactivo:
            break
        continue
    ultimo = time.time()
    for m in lote:
        mensajes += 1
        buffers.setdefault(m.particion, []).append(m)
        if (m.offset + 1) % BLOQUE == 0:          # fin de un bloque fijo de offsets
            vaciar(m.particion)
for p in list(buffers):                            # fin del flujo: se escriben los bloques incompletos
    vaciar(p, final=True)
cons.cerrar()

print(f"\n   Mensajes leídos ............ {num(mensajes)}")
print(f"   Ficheros escritos .......... {escritos}  (sobrescritos: {sobrescritos})")
print(f"   Destino .................... {destino}")
print("\nSiguiente paso: python scripts/06_reprocesar.py")
