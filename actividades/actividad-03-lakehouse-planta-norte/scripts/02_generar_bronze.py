"""Parte 1 · Genera la zona BRONZE: lecturas JSON de los 500 sensores de la Planta Norte.

Simula lo que dejaría Amazon Data Firehose en S3: un fichero JSON Lines por hora de
llegada, tal cual lo envían los sensores, con sus defectos reales:
  - sensores con firmware antiguo (v1): la clave es "id_sensor", el ts es epoch y el valor es texto
  - lecturas duplicadas (la pasarela reenvía si no recibe confirmación)
  - códigos de error (-999) y valores nulos
  - lecturas que llegan tarde (en la carpeta de la hora siguiente)

Uso:  python scripts/02_generar_bronze.py [--dias 2] [--intervalo 60]
      --intervalo: segundos entre lecturas de cada sensor (en la planta real es 1 s)
"""
import argparse
import csv
import json
import random
from datetime import datetime, timedelta, timezone

from comun import BRONZE, DATOS, Cronometro, ficheros, mb, num, tamano, titulo

TZ = timezone(timedelta(hours=1))
INICIO = datetime(2026, 12, 1, 0, 0, 0, tzinfo=TZ)
TIPOS = {  # tipo: (media, desviación, unidad, umbral de alarma)
    "temperatura": (70.0, 4.0, "C", 85.0),
    "vibracion": (3.2, 0.6, "mm/s", 7.0),
    "presion": (8.4, 0.3, "bar", 10.0),
}


def maestro(rnd):
    """Maestro de sensores: lo que vendría del MES / RDS (tabla relacional de la S3)."""
    sensores = []
    for i in range(1, 501):
        tipo = ["temperatura", "temperatura", "vibracion", "presion", "vibracion"][i % 5]
        if i == 42:
            tipo = "temperatura"   # S042: el sensor de temperatura de los ejemplos de la S3
        sensores.append({
            "sensor_id": f"S{i:03d}",
            "linea": f"L{(i - 1) // 100 + 1}",
            "tipo": tipo,
            "unidad": TIPOS[tipo][2],
            "umbral_alarma": TIPOS[tipo][3],
            "fabricante": "Siemens" if i % 2 else "Bosch",
            "firmware": "v1" if i % 10 == 7 else "v2.3.1",
            "fecha_alta": (datetime(2024, 1, 1) + timedelta(days=rnd.randint(0, 600))).date().isoformat(),
        })
    return sensores


def valor_de(s, t, dia, rnd):
    media, desv, _, umbral = TIPOS[s["tipo"]]
    v = rnd.gauss(media, desv)
    # S042 se degrada durante el segundo día (el mismo sensor de los ejemplos de la S3)
    if s["sensor_id"] == "S042" and dia >= 1:
        v += 2.0 + 20.0 * (t.hour / 23)
    # La línea L2 tiene un problema de vibración en el turno de tarde
    if s["linea"] == "L2" and s["tipo"] == "vibracion" and 14 <= t.hour < 22:
        v += rnd.uniform(1.5, 4.5)
    return round(v, 3), v > umbral


def lectura(s, t, v, alarma, rnd):
    if s["firmware"] == "v1":  # firmware antiguo: otro nombre, epoch y valor como texto
        return {"id_sensor": s["sensor_id"], "linea": s["linea"], "tipo": s["tipo"],
                "ts": int(t.timestamp()), "valor": str(v), "alarma": alarma}
    r = {"sensor_id": s["sensor_id"], "linea": s["linea"], "tipo": s["tipo"],
         "ts": t.isoformat(), "valor": v, "unidad": s["unidad"], "alarma": alarma}
    if s["tipo"] == "vibracion":
        ok = v is not None and v != -999
        r["ejes_mm_s"] = {"x": round(v * rnd.uniform(0.9, 1.0), 3) if ok else None,
                          "y": round(v * rnd.uniform(0.9, 1.0), 3) if ok else None, "z": v}
        r["rpm"] = 1500
    if s["tipo"] == "presion":
        r["firmware"] = s["firmware"]
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dias", type=int, default=2)
    ap.add_argument("--intervalo", type=int, default=60)
    args = ap.parse_args()
    rnd = random.Random(2026)

    titulo(f"Generando BRONZE · {args.dias} días, una lectura cada {args.intervalo} s por sensor")
    sensores = maestro(rnd)
    DATOS.mkdir(exist_ok=True)
    with open(DATOS / "maestro_sensores.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(sensores[0].keys()))
        w.writeheader()
        w.writerows(sensores)
    print("   Maestro de sensores ........ datos/maestro_sensores.csv (500 sensores)")

    total = duplicados = errores = tardias = 0
    pendientes = []  # lecturas que llegan tarde a la hora siguiente
    with Cronometro("Generación"):
        for h in range(24 * args.dias):
            hora = INICIO + timedelta(hours=h)
            carpeta = BRONZE / "telemetria" / f"ingest_date={hora.date()}" / f"hora={hora.hour:02d}"
            carpeta.mkdir(parents=True, exist_ok=True)
            lineas, nuevas_pendientes = pendientes, []
            for seg in range(0, 3600, args.intervalo):
                t = hora + timedelta(seconds=seg)
                for s in sensores:
                    v, alarma = valor_de(s, t, h // 24, rnd)
                    x = rnd.random()
                    if x < 0.0004:
                        v, alarma = -999, False          # código de error del sensor
                        errores += 1
                    elif x < 0.0008:
                        v, alarma = None, False          # lectura vacía
                        errores += 1
                    linea = json.dumps(lectura(s, t, v, alarma, rnd), ensure_ascii=False)
                    if seg >= 3600 - 120 and rnd.random() < 0.02:
                        nuevas_pendientes.append(linea)  # llegará en la carpeta siguiente
                        tardias += 1
                        continue
                    lineas.append(linea)
                    if rnd.random() < 0.005:
                        lineas.append(linea)             # reenvío duplicado
                        duplicados += 1
            pendientes = nuevas_pendientes
            with open(carpeta / "lecturas.jsonl", "w", encoding="utf-8") as f:
                f.write("\n".join(lineas) + "\n")
            total += len(lineas)
            print(f"\r   hora {h + 1:>3}/{24 * args.dias}  ·  {num(total)} líneas", end="", flush=True)
    print()

    print(f"\n   Líneas escritas ............ {num(total)}")
    print(f"   Duplicadas (reenvíos) ...... {num(duplicados)}")
    print(f"   Errores (-999 o nulo) ...... {num(errores)}")
    print(f"   Llegadas tarde ............. {num(tardias)}")
    print(f"   Ficheros ................... {ficheros(BRONZE, '*.jsonl')}")
    print(f"   Tamaño de bronze ........... {mb(tamano(BRONZE))}")
    print("\nSiguiente paso: python scripts/03_explorar_bronze.py")


if __name__ == "__main__":
    main()
