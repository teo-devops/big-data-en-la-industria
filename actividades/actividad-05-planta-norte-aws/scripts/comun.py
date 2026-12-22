"""Configuración compartida del Lab 5 · La Planta Norte en AWS (AWS Academy Learner Lab)."""
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LAB3_LAKE = (RAIZ.parent / "actividad-03-lakehouse-planta-norte" / "lake").resolve()
LAB4_SCRIPTS = (RAIZ.parent / "actividad-04-alertas-kafka" / "lab4-local" / "scripts").resolve()

REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")
STREAM = os.environ.get("LAB5_STREAM", "planta-telemetria")
FIREHOSE = os.environ.get("LAB5_FIREHOSE", "planta-a-bronze")
FICHERO_BUCKET = RAIZ / ".bucket"
ENDPOINT = os.environ.get("AWS_ENDPOINT_URL")  # solo para pruebas con un emulador; en el Learner Lab, vacío


def cliente(servicio):
    import boto3
    return boto3.client(servicio, region_name=REGION, endpoint_url=ENDPOINT)


def bucket():
    if not FICHERO_BUCKET.exists():
        raise SystemExit("Primero ejecuta: python scripts/01_subir_lago.py --bucket <nombre-unico>")
    return FICHERO_BUCKET.read_text(encoding="utf-8").strip()


def titulo(texto):
    print("\n" + "=" * 70 + f"\n{texto}\n" + "=" * 70)


def mb(n):
    return f"{n / 1e6:,.1f} MB".replace(",", "X").replace(".", ",").replace("X", ".")


if os.name == "nt":
    os.system("")
sys.stdout.reconfigure(encoding="utf-8") if hasattr(sys.stdout, "reconfigure") else None
