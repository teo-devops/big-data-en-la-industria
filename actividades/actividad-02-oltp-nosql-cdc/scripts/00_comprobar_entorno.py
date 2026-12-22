"""Comprueba que DynamoDB Local responde. Ejecutar antes de clase."""
import sys

from comun import ENDPOINT, cliente

try:
    tablas = cliente().list_tables()["TableNames"]
except Exception as e:  # noqa: BLE001
    print(f"✗ No se puede conectar con DynamoDB Local en {ENDPOINT}")
    print(f"  Detalle: {e}")
    print("  ¿Has ejecutado 'docker compose up -d'?")
    sys.exit(1)

print(f"✓ DynamoDB Local responde en {ENDPOINT}")
print(f"  Tablas existentes: {tablas or 'ninguna'}")
print("✓ Entorno listo. Comprueba PostgreSQL con:")
print("  docker exec -it lab2-postgres psql -U planta -d planta -c 'SELECT count(*) FROM sensor;'")
