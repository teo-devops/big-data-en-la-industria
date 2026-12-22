"""Lab 4 de principio a fin: Kafka, scripts, tabla de resultados, capturas y PDF.

Uso (desde la carpeta de la actividad):
  uv run python entregar.py              ejecuta todo y crea el PDF
  uv run python entregar.py --solo-pdf   no ejecuta nada: rehace el PDF con el informe actual
  uv run python entregar.py --conservar  deja Kafka encendido al terminar

El kit escribe en el lago de «recurso-lab3», junto a «lab4-local». Para no tocar la
actividad 03, este script crea ahí una copia nueva en cada ejecución.
Las reflexiones las escribís vosotros en reports/informe.md; este script no las toca.
"""

import argparse
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ.parents[1] / "herramientas"))

from informe import ErrorEntrega, captura, crear_pdf, ejecutar, extraer, rellenar, resumen  # noqa: E402

KIT = RAIZ / "lab4-local"
LAB3 = RAIZ.parent / "actividad-03-lakehouse-planta-norte"
COPIA_LAB3 = RAIZ / "recurso-lab3"
REPORTS = RAIZ / "reports"
SALIDAS = REPORTS / "salidas"
INFORME = REPORTS / "informe.md"
PDF = REPORTS / "entrega-lab4.pdf"


def script(nombre: str, *args: str, salida: str | None = None) -> str:
    print(f"▶ {' '.join([nombre, *args])}", flush=True)
    return ejecutar([sys.executable, f"scripts/{nombre}.py", *args], KIT, SALIDAS / f"{salida or nombre}.txt")


def comprobar() -> None:
    """Parte siempre de un Kafka nuevo, sin borrar nunca uno que ya exista."""
    if ejecutar(["docker", "ps", "-aq", "-f", "name=^/kafka-planta$"], RAIZ).strip():
        raise ErrorEntrega("Ya hay un contenedor kafka-planta, quizá con trabajo vuestro.\n"
                           "Si no lo necesitas: docker compose down (en lab4-local) y repite.")
    if not (LAB3 / "lake" / "gold").exists():
        raise ErrorEntrega(f"Falta el lago del Lab 3. Ejecuta antes entregar.py en {LAB3.name}.")


def copiar_lab3() -> None:
    print("▶ copia de la actividad 03 en recurso-lab3", flush=True)
    shutil.rmtree(COPIA_LAB3, ignore_errors=True)
    for carpeta in ("scripts", "consultas", "datos", "lake"):
        shutil.copytree(LAB3 / carpeta, COPIA_LAB3 / carpeta, ignore=shutil.ignore_patterns("__pycache__"))


def esperar_kafka(segundos: int = 90) -> None:
    limite = time.monotonic() + segundos
    while "responde ✓" not in script("00_comprobar_entorno"):
        if time.monotonic() > limite:
            raise ErrorEntrega("Kafka no responde en localhost:9092.")
        time.sleep(3)


def conservar_mensajes() -> None:
    """Las lecturas llevan fecha del 3/12/2026: con la retención por defecto (7 días) Kafka las borraría."""
    for topic in ("telemetria", "alertas"):
        ejecutar(["docker", "exec", "kafka-planta", "/opt/kafka/bin/kafka-configs.sh", "--bootstrap-server",
                  "localhost:9092", "--alter", "--entity-type", "topics", "--entity-name", topic,
                  "--add-config", "retention.ms=-1"], RAIZ)


def streaming() -> str:
    """Parte 2: detector en segundo plano y productor a la vez."""
    print("▶ 04_alertas + 02_productor (unos 2 minutos)", flush=True)
    registro = SALIDAS / "04_alertas.txt"
    entorno = {**os.environ, "PYTHONUTF8": "1", "PYTHONUNBUFFERED": "1"}
    with open(registro, "w", encoding="utf-8") as f:
        detector = subprocess.Popen([sys.executable, "scripts/04_alertas.py"], cwd=KIT, env=entorno,
                                    stdout=f, stderr=subprocess.STDOUT)
        try:
            time.sleep(5)
            script("02_productor")
            if detector.wait(120) != 0:
                raise ErrorEntrega(f"El detector ha fallado. Mira {registro}")
        except subprocess.TimeoutExpired:
            raise ErrorEntrega(f"El detector no termina. Mira {registro}") from None
        finally:
            if detector.poll() is None:
                detector.kill()
    return registro.read_text(encoding="utf-8")


def caida() -> None:
    """Parte 3.1: el escritor debe terminar con la caída simulada, no con otro error."""
    try:
        script("05_al_lago", "--fallar-tras", "3", salida="05_al_lago_caida")
    except ErrorEntrega:
        pass
    if "Caída simulada" not in (SALIDAS / "05_al_lago_caida.txt").read_text(encoding="utf-8"):
        raise ErrorEntrega("El escritor no ha hecho la caída simulada. Mira reports/salidas/05_al_lago_caida.txt")


def pasos_independientes() -> dict[str, str]:
    """Parte 4 y bloque 2 a la vez: cada paso lee el log con su propio grupo o solo usa el lago."""
    pasos = {
        "reproceso": ("06_reprocesar", [], None),
        "retraso0": ("06_reprocesar", ["--retraso", "0"], "06_reprocesar_retraso_0"),
        "retraso60": ("06_reprocesar", ["--retraso", "60"], "06_reprocesar_retraso_60"),
        "ventana300": ("06_reprocesar", ["--ventana", "300"], "06_reprocesar_ventana_300"),
        "orquestar": ("07_orquestar", ["--fallar", "silver_a_gold"], None),
        "volumen": ("08_estimar_volumen", [], None),
    }
    with ThreadPoolExecutor() as hilos:
        futuros = {}
        for clave, (nombre, args, salida) in pasos.items():
            futuros[clave] = hilos.submit(script, nombre, *args, salida=salida)
            time.sleep(2)  # el kit nombra el grupo con el segundo de arranque: no deben coincidir
        return {clave: f.result() for clave, f in futuros.items()}


def valor(etiqueta: str, texto: str) -> str:
    return extraer(rf"^\s+{etiqueta} \.+ (\S+)", texto)


def ficheros_bronze() -> int:
    return len(list((COPIA_LAB3 / "lake/bronze/telemetria/ingest_date=2026-12-03").glob("hora=*/*.jsonl")))


def verificar(s: dict[str, str]) -> None:
    """La semilla es fija: los recuentos deben coincidir con el Anexo A de la guía."""
    reproceso = {c: (extraer(r"· (\S+) en el reproceso", s[c]), extraer(r"Tardías: .*· (\S+) en el", s[c]))
                 for c in ("reproceso", "retraso0", "retraso60", "ventana300")}
    pares = {
        "lecturas enviadas": (valor("Lecturas enviadas", s["productor"]), "120.613"),
        "procesadas": (valor("Procesadas", s["detector"]), "119.388"),
        "duplicadas": (valor("Duplicadas descartadas", s["detector"]), "610"),
        "tardías": (valor("Tardías descartadas", s["detector"]), "554"),
        "alertas": (valor("Alertas publicadas", s["detector"]), "83"),
        "mensajes leídos al relanzar el escritor": (valor("Mensajes leídos", s["lago"]), "110.613"),
        "ficheros escritos al relanzar": (valor("Ficheros escritos", s["lago"]), "23"),
        "ficheros sobrescritos": (extraer(r"sobrescritos: (\d+)", s["lago"]), "1"),
        "ficheros en bronze": (str(ficheros_bronze()), "25"),
        "reproceso igual": (reproceso["reproceso"], ("120.613", "554")),
        "reproceso con retraso 0": (reproceso["retraso0"], ("120.613", "1.230")),
        "reproceso con retraso 60": (reproceso["retraso60"], ("120.613", "0")),
        "reproceso con ventana 300": (reproceso["ventana300"], ("120.613", "87")),
        "alarmas de L2 en gold": (extraer(r"L2\s+tarde\s+(\S+) alarmas", s["orquestar"]), "1.698"),
    }
    malos = [f"{k}: {real}, se esperaba {ref}" for k, (real, ref) in pares.items() if real != ref]
    if malos:
        raise ErrorEntrega("Los resultados no coinciden con el Anexo A:\n  " + "\n  ".join(malos))
    print("✓ Los recuentos coinciden con el Anexo A", flush=True)


def tabla_resultados(s: dict[str, str]) -> str:
    prod, det, lago = s["productor"], s["detector"], s["lago"]
    offsets = [extraer(rf"^\s+{p}\s+([\d.]+)$", s["bus"].split("Topic «alertas»")[0]) for p in range(5)]
    filas = [
        ("Modo de trabajo", extraer(r"Modo de trabajo: (\w+)", s["entorno"]).capitalize()),
        ("Lecturas enviadas / duplicadas / retrasadas",
         f"{valor('Lecturas enviadas', prod)} / {valor(r'Duplicadas \(reenvíos\)', prod)} / "
         f"{valor('Llegaron tarde', prod)}"),
        ("Detector: procesadas / duplicadas / tardías descartadas",
         f"{valor('Procesadas', det)} / {valor('Duplicadas descartadas', det)} / "
         f"{valor('Tardías descartadas', det)} (y {valor(r'Con error \(-999\)', det)} con error)"),
        ("Alertas publicadas y hora de la primera de L2 y de S042",
         f"{valor('Alertas publicadas', det)} · L2 a las {extraer(r'^\s+(\S+)\s+linea\s+L2', det)} · "
         f"S042 a las {extraer(r'^\s+(\S+)\s+sensor\s+L1.*S042', det)}"),
        ("Offsets finales de las 5 particiones", " · ".join(offsets)),
        ("Ficheros en bronze y sobrescritos tras la caída",
         f"{ficheros_bronze()} en total; {valor('Ficheros escritos', lago)} al relanzar, "
         f"{extraer(r'sobrescritos: (\d+)', lago)} sobrescrito"),
        ("Reproceso: ¿mismo resultado? Tardías con --retraso 0",
         f"{extraer(r'¿Mismo resultado\? (\w+)', s['reproceso'])} · "
         f"{extraer(r'Tardías: .*· (\S+) en el reproceso', s['retraso0'])}"),
    ]
    return "\n".join(["| Medida | Nuestro valor |", "|---|---|", *(f"| {m} | {v} |" for m, v in filas)])


def ejecutar_lab(conservar: bool) -> None:
    SALIDAS.mkdir(parents=True, exist_ok=True)
    comprobar()
    copiar_lab3()
    shutil.rmtree(KIT / "resultados", ignore_errors=True)
    s = {}
    try:
        print("▶ docker compose up", flush=True)
        ejecutar(["docker", "compose", "up", "-d"], KIT)
        esperar_kafka()
        s["entorno"] = (SALIDAS / "00_comprobar_entorno.txt").read_text(encoding="utf-8")
        script("01_crear_topics")
        conservar_mensajes()
        script("03_inspeccionar", salida="03_inspeccionar_1_vacio")
        s["detector"] = streaming()
        s["productor"] = (SALIDAS / "02_productor.txt").read_text(encoding="utf-8")
        s["bus"] = script("03_inspeccionar", salida="03_inspeccionar_2_tras_detector")
        caida()
        script("03_inspeccionar", salida="03_inspeccionar_3_tras_caida")
        # Kafka tarda hasta 45 s en dar por muerto al escritor caído y ceder sus particiones.
        s["lago"] = script("05_al_lago", "--inactivo", "60")
        script("03_inspeccionar", salida="03_inspeccionar_4_final")
        s |= pasos_independientes()
        verificar(s)
    finally:
        if not conservar:
            print("▶ docker compose down", flush=True)
            subprocess.run(["docker", "compose", "down"], cwd=KIT, capture_output=True)

    resumen_detector = s["detector"][s["detector"].index("Resumen del detector"):]
    imagenes = []
    for nombre, texto, titulo in (("04_alertas", resumen_detector, "Resumen del detector (2.3)"),
                                  ("06_reprocesar", s["reproceso"], "Reproceso con la misma regla (4.1)")):
        captura(texto, f"python scripts/{nombre}.py", REPORTS / "capturas" / f"{nombre}.png")
        imagenes.append(f"**{titulo}**\n\n![Salida de {nombre}.py](capturas/{nombre}.png)")
    rellenar(INFORME, {"resultados": tabla_resultados(s), "capturas": "\n\n".join(imagenes)})


def main() -> int:
    parser = argparse.ArgumentParser(description="Ejecuta el Lab 4 y crea el PDF de la entrega.")
    parser.add_argument("--solo-pdf", action="store_true", help="no ejecuta el laboratorio")
    parser.add_argument("--conservar", action="store_true", help="no apaga Kafka al terminar")
    args = parser.parse_args()
    try:
        if not args.solo_pdf:
            ejecutar_lab(args.conservar)
        resumen(PDF, crear_pdf(INFORME, PDF))
    except ErrorEntrega as e:
        print(f"\n✗ {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
