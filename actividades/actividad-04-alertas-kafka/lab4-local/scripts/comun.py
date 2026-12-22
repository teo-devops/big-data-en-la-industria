"""Configuración y utilidades compartidas por los scripts del Lab 4."""
import json
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
os.chdir(RAIZ)

BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP", "localhost:9092")
FICHERO_MODO = RAIZ / ".modo"
RESULTADOS = RAIZ / "resultados"

# Topics del laboratorio
TELEMETRIA = "telemetria"      # lecturas de los 500 sensores (clave = sensor_id)
ALERTAS = "alertas"            # alertas que publica el detector (clave = línea)
PARTICIONES = {TELEMETRIA: 5, ALERTAS: 1}

# Grupos de consumidores
GRUPO_DETECTOR = "detector-alertas"
GRUPO_LAGO = "escritor-lago"

# Lago del Lab 3 (si existe, el Lab 4 escribe en su zona bronze)
LAKE_LAB3 = (RAIZ.parent / "recurso-lab3" / "lake").resolve()
LAKE_LOCAL = RAIZ / "lake"

# Colores en la terminal (se desactivan si la terminal no los admite)
_COLOR = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None
if os.name == "nt":
    os.system("")  # activa los códigos de color en la consola de Windows 10/11


def color(texto, c):
    if not _COLOR:
        return texto
    codigos = {"rojo": "31", "verde": "32", "amarillo": "33", "azul": "34", "gris": "90", "negrita": "1"}
    return f"\033[{codigos[c]}m{texto}\033[0m"


def titulo(texto):
    print("\n" + "=" * 70 + f"\n{texto}\n" + "=" * 70)


def num(n):
    return f"{n:,}".replace(",", ".")


def modo():
    """Devuelve 'kafka' o 'local' según lo que decidió 00_comprobar_entorno.py."""
    if not FICHERO_MODO.exists():
        raise SystemExit("Primero ejecuta: python scripts/00_comprobar_entorno.py")
    return FICHERO_MODO.read_text(encoding="utf-8").strip()


def bus():
    """Crea el bus de mensajes del modo elegido (Kafka real o el mini-broker local)."""
    from buslib import KafkaBus, LocalBus
    return KafkaBus(BOOTSTRAP) if modo() == "kafka" else LocalBus(RAIZ / "bus")


def lake():
    """Carpeta del lago donde se escribe: la del Lab 3 si existe; si no, una local."""
    return LAKE_LAB3 if LAKE_LAB3.exists() else LAKE_LOCAL


def guardar_json(nombre, datos):
    RESULTADOS.mkdir(exist_ok=True)
    (RESULTADOS / nombre).write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
