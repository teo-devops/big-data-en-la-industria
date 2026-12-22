"""Parte 0 · Comprueba que la laptop habla con tu cuenta del Learner Lab.

Antes: en el Learner Lab pulsa «AWS Details» → «AWS CLI: Show» y copia las tres líneas
(aws_access_key_id, aws_secret_access_key, aws_session_token) en ~/.aws/credentials,
bajo [default]. Caducan cuando se apaga el laboratorio (unas 4 horas).
"""
from comun import LAB3_LAKE, LAB4_SCRIPTS, REGION, cliente, titulo

titulo("Comprobación del entorno del Lab 5")
try:
    ident = cliente("sts").get_caller_identity()
    print(f"   Cuenta AWS ........ {ident['Account']} ✓")
    print(f"   Identidad ......... {ident['Arn'].split('/')[-2] if '/' in ident['Arn'] else ident['Arn']}")
except Exception as e:  # noqa: BLE001
    raise SystemExit(f"   ✗ No hay credenciales válidas ({type(e).__name__}). Copia de nuevo las de «AWS Details».")
print(f"   Región ............ {REGION} {'✓' if REGION in ('us-east-1', 'us-west-2') else '✗ usa us-east-1'}")
print(f"   Lago del Lab 3 .... {LAB3_LAKE} {'✓' if LAB3_LAKE.exists() else '✗ no encontrado (coloca lab3-local al lado)'}")
print(f"   Kit del Lab 4 ..... {LAB4_SCRIPTS} {'✓' if LAB4_SCRIPTS.exists() else '✗ no encontrado (coloca lab4-local al lado)'}")
print("\nSi todo está en verde, continúa con la Parte 1.")
