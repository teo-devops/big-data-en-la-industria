"""Parte 1 · Sube el lago del Lab 3 a tu bucket de S3, respetando las zonas y los prefijos.

Uso:  python scripts/01_subir_lago.py --bucket planta-norte-<tus-iniciales>-<numero>

  bronze/telemetria/ingest_date=…/hora=…/lecturas.jsonl   (tal cual)
  silver/telemetria/fecha=…/linea=…/*.parquet  y silver/cuarentena/ (tal cual)
  gold/<tabla>/<tabla>.parquet                             (una carpeta por tabla, para el crawler)

Además: comprueba el cifrado predeterminado y añade las etiquetas proyecto y propietario.
"""
import argparse
from pathlib import Path

from comun import FICHERO_BUCKET, LAB3_LAKE, REGION, cliente, mb, titulo

ap = argparse.ArgumentParser()
ap.add_argument("--bucket", required=True, help="nombre único en minúsculas, p. ej. planta-norte-jbs-2612")
ap.add_argument("--propietario", default="estudiante")
ap.add_argument("--zonas", default="bronze,silver,gold")
args = ap.parse_args()
s3 = cliente("s3")

titulo(f"Subiendo el lago del Lab 3 a s3://{args.bucket}")
if not LAB3_LAKE.exists():
    raise SystemExit(f"No encuentro {LAB3_LAKE}. Ejecuta antes los scripts 02, 04 y 05 del Lab 3.")
try:
    if REGION == "us-east-1":
        s3.create_bucket(Bucket=args.bucket)
    else:
        s3.create_bucket(Bucket=args.bucket, CreateBucketConfiguration={"LocationConstraint": REGION})
    print("   Bucket creado ✓")
except s3.exceptions.BucketAlreadyOwnedByYou:
    print("   El bucket ya era tuyo: se reutiliza ✓")
FICHERO_BUCKET.write_text(args.bucket, encoding="utf-8")

totales = {}
for zona in args.zonas.split(","):
    base = LAB3_LAKE / zona
    if not base.exists():
        print(f"   ✗ falta la zona {zona} en el lago local")
        continue
    n = tam = 0
    for f in sorted(p for p in base.rglob("*") if p.is_file()):
        rel = f.relative_to(LAB3_LAKE).as_posix()
        if zona == "gold" and f.parent == base:            # gold/x.parquet → gold/x/x.parquet
            rel = f"gold/{f.stem}/{f.name}"
        s3.upload_file(str(f), args.bucket, rel)
        n += 1
        tam += f.stat().st_size
    totales[zona] = (n, tam)
    print(f"   {zona:<7} {n:>4} ficheros · {mb(tam)}")

try:
    enc = s3.get_bucket_encryption(Bucket=args.bucket)["ServerSideEncryptionConfiguration"]["Rules"][0]
    print(f"\n   Cifrado predeterminado ... {enc['ApplyServerSideEncryptionByDefault']['SSEAlgorithm']} ✓")
except s3.exceptions.ClientError:
    print("\n   Cifrado predeterminado ... no configurado ✗ (revísalo en la consola: Propiedades → Cifrado)")
s3.put_bucket_tagging(Bucket=args.bucket, Tagging={"TagSet": [
    {"Key": "proyecto", "Value": "planta-norte"}, {"Key": "propietario", "Value": args.propietario},
    {"Key": "asignatura", "Value": "big-data-industria"}]})
print("   Etiquetas ................ proyecto, propietario, asignatura ✓")
print("\nCompara los tamaños con los del Lab 3 (bronze ≈ 236 MB · silver ≈ 7,3 MB) y sigue con la Parte 2.")
