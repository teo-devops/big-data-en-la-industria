"""Bloque 1 · MapReduce a escala de laptop (la situación 8 de la sesión 1).

Problema: 100 ficheros de ventas (país, producto, importe) y 10 «máquinas» que no
comparten memoria. Objetivo: el importe total por país.

Cada proceso del sistema hace de máquina del clúster:
  1. MAP      cada máquina lee sus ficheros y emite pares (país, importe)
  2. COMBINER cada máquina suma localmente antes de enviar (menos tráfico de red)
  3. SHUFFLE  los pares se reparten por país: todos los de un país van al mismo reducer
  4. REDUCE   cada reducer suma los parciales de sus países
"""
import csv
import random
import zlib
from collections import defaultdict
from multiprocessing import Pool

from comun import DATOS, Cronometro, num, titulo

PAISES = ["España", "Portugal", "Francia", "Italia", "Alemania", "México", "Perú", "Chile"]
PRODUCTOS = ["sensor", "válvula", "motor", "cable", "PLC", "rodamiento"]
N_FICHEROS, LINEAS_POR_FICHERO, MAQUINAS, REDUCERS = 100, 10_000, 10, 3
CARPETA = DATOS / "ventas"


def generar():
    CARPETA.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(42)
    for i in range(N_FICHEROS):
        with open(CARPETA / f"ventas_{i:03d}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["pais", "producto", "importe"])
            for _ in range(LINEAS_POR_FICHERO):
                w.writerow([rnd.choice(PAISES), rnd.choice(PRODUCTOS), round(rnd.uniform(5, 500), 2)])


def map_fichero(ruta, usar_combiner):
    """MAP (+ COMBINER opcional) sobre un fichero. Devuelve la lista de pares emitidos."""
    pares = []
    with open(ruta, encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            pares.append((fila["pais"], float(fila["importe"])))
    if not usar_combiner:
        return pares
    parcial = defaultdict(float)
    for pais, importe in pares:
        parcial[pais] += importe
    return list(parcial.items())


def reducer_de(pais):
    """SHUFFLE: función de partición determinista (como el HashPartitioner de Hadoop)."""
    return zlib.crc32(pais.encode()) % REDUCERS


def ejecutar(usar_combiner):
    rutas = sorted(CARPETA.glob("*.csv"))
    with Pool(MAQUINAS) as pool:
        salidas = pool.starmap(map_fichero, [(r, usar_combiner) for r in rutas])
    enviados = sum(len(s) for s in salidas)
    particiones = defaultdict(list)                 # SHUFFLE
    for salida in salidas:
        for pais, importe in salida:
            particiones[reducer_de(pais)].append((pais, importe))
    resultado = {}
    for r in sorted(particiones):                   # REDUCE
        for pais, importe in particiones[r]:
            resultado[pais] = resultado.get(pais, 0.0) + importe
    return resultado, enviados, {r: sorted({p for p, _ in v}) for r, v in particiones.items()}


if __name__ == "__main__":
    titulo("MapReduce · importe total por país con 10 «máquinas»")
    if not CARPETA.exists():
        with Cronometro("Generar 100 ficheros (1 millón de ventas)"):
            generar()

    with Cronometro("MapReduce SIN combiner"):
        res1, enviados1, _ = ejecutar(False)
    with Cronometro("MapReduce CON combiner"):
        res2, enviados2, reparto = ejecutar(True)

    print("\nPares enviados por la red en el shuffle:")
    print(f"   sin combiner: {num(enviados1):>10}")
    print(f"   con combiner: {num(enviados2):>10}   ({enviados1 // enviados2:,}× menos)".replace(",", "."))
    print("\nReparto de países entre reducers (shuffle):")
    for r, paises in sorted(reparto.items()):
        print(f"   reducer {r}: {', '.join(paises)}")
    print("\nResultado (importe total por país):")
    for pais, total in sorted(res2.items(), key=lambda x: -x[1]):
        print(f"   {pais:<10} {total:>15,.2f} €".replace(",", "X").replace(".", ",").replace("X", "."))
    iguales = all(abs(res1[p] - res2[p]) < 0.01 for p in res1)
    print("\n¿Mismo resultado con y sin combiner?", "Sí ✓" if iguales else "No ✗")
