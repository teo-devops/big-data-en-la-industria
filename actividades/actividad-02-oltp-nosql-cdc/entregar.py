"""Lab 2 de principio a fin: contenedores, scripts, tabla de tiempos y PDF.

Uso (desde la carpeta de la actividad):
  uv run python entregar.py              ejecuta todo y crea el PDF
  uv run python entregar.py --solo-pdf   no ejecuta nada: rehace el PDF con el informe actual
  uv run python entregar.py --conservar  deja los contenedores encendidos al terminar

La hoja de diseño y las equivalencias las escribís vosotros en reports/informe.md.
"""

import argparse
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ.parents[1] / "herramientas"))

from informe import ErrorEntrega, crear_pdf, ejecutar, extraer, rellenar, resumen  # noqa: E402

REPORTS = RAIZ / "reports"
SALIDAS = REPORTS / "salidas"
SCRIPTS = RAIZ / "scripts"
INFORME = REPORTS / "informe.md"
PDF = REPORTS / "entrega-lab2.pdf"
PASOS = [
    ("01_generar_telemetria", []),
    ("02_analizar_claves", []),
    ("02_analizar_claves", ["50"]),
    ("03_crear_tabla", []),
    ("04_cargar_datos", []),
    ("05_consultas", []),
]


def script(nombre: str, *args: str) -> str:
    print(f"▶ {' '.join([nombre, *args])}", flush=True)
    salida = SALIDAS / f"{'_'.join([nombre, *args])}.txt"
    return ejecutar([sys.executable, f"{nombre}.py", *args], SCRIPTS, salida)


def esperar(orden: list[str], cwd: Path, segundos: int = 90) -> None:
    limite = time.monotonic() + segundos
    while True:
        try:
            ejecutar(orden, cwd)
            return
        except ErrorEntrega:
            if time.monotonic() > limite:
                raise
            time.sleep(1)


def comprobar_contenedores() -> None:
    """Parte siempre de contenedores nuevos, sin borrar nunca los que ya existan."""
    existentes = ejecutar(["docker", "ps", "-aq", "-f", "name=^/lab2-(postgres|dynamodb)$"], RAIZ).split()
    if existentes:
        raise ErrorEntrega("Ya hay contenedores del Lab 2, quizá con trabajo vuestro.\n"
                           "Si no los necesitas: docker compose down -v (borra sus datos) y repite.")


def psql(fichero: str) -> str:
    print(f"▶ {fichero}", flush=True)
    return ejecutar(["docker", "exec", "lab2-postgres", "psql", "-U", "planta", "-d", "planta", "-v",
                     "ON_ERROR_STOP=1", "-f", f"/sql/{fichero}.sql"], RAIZ, SALIDAS / f"{fichero}.txt")


def cdc_dynamodb() -> None:
    """Parte 4B: consumidor en segundo plano, cambios y comprobación de los tres eventos."""
    print("▶ 06_consumidor_streams + 07_simular_cambios", flush=True)
    registro = SALIDAS / "06_consumidor_streams.txt"
    with open(registro, "w", encoding="utf-8") as f:
        consumidor = subprocess.Popen([sys.executable, "-u", "06_consumidor_streams.py"], cwd=SCRIPTS,
                                      stdout=f, stderr=subprocess.STDOUT)
        try:
            _esperar_texto(registro, "Escuchando", consumidor)
            ejecutar([sys.executable, "07_simular_cambios.py"], SCRIPTS, SALIDAS / "07_simular_cambios.txt")
            for evento in ("INSERT", "MODIFY", "REMOVE"):
                _esperar_texto(registro, f'"{evento}"', consumidor)
        finally:
            consumidor.send_signal(signal.SIGINT)
            try:
                consumidor.wait(10)
            except subprocess.TimeoutExpired:
                consumidor.kill()


def _esperar_texto(registro: Path, texto: str, proceso: subprocess.Popen, segundos: int = 20) -> None:
    limite = time.monotonic() + segundos
    while texto not in registro.read_text(encoding="utf-8"):
        if proceso.poll() is not None or time.monotonic() > limite:
            raise ErrorEntrega(f"El consumidor de Streams no ha mostrado {texto}. Mira {registro}")
        time.sleep(0.3)


# --- Tabla de tiempos -----------------------------------------------------

def miles(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def filas_leidas(plan: str, tabla: str) -> str:
    """Filas que lee el nodo Scan de la tabla: devueltas + descartadas, por cada proceso."""
    lineas = plan.splitlines()
    for i, linea in enumerate(lineas):
        if re.search(rf"Scan (using \S+ )?on {tabla}\b", linea):
            filas, loops = map(int, re.search(r"actual .*rows=(\d+)(?:\.\d+)? loops=(\d+)", linea).groups())
            for detalle in lineas[i + 1:]:
                if "->" in detalle or "Planning Time" in detalle:
                    break
                if m := re.search(r"Rows Removed by Filter: (\d+)", detalle):
                    filas += int(m[1])
            # En planes paralelos PostgreSQL da la media por proceso, ya redondeada.
            return miles(filas) if loops == 1 else f"≈{miles(round(filas * loops, -3))}"
    raise ErrorEntrega(f"No encuentro la lectura de «{tabla}» en el plan de PostgreSQL.")


def bloques_informe(salida: str) -> dict[str, str]:
    planes = re.findall(r"QUERY PLAN.*?Execution Time: [\d.]+ ms", salida, flags=re.S)
    if len(planes) != 5:
        raise ErrorEntrega(f"Esperaba 5 planes en 01_oltp_olap.sql y hay {len(planes)}.")
    ms = [extraer(r"Execution Time: ([\d.]+) ms", p).replace(".", ",") for p in planes]
    orden, ultima, agregado, ultima_idx, agregado_idx = planes
    tabla = "\n".join([
        "| Consulta | Tipo | Sin índice (ms) | Con índice (ms) | Filas leídas |",
        "|---|---|---|---|---|",
        f"| Cambio de estado de una orden | OLTP | {ms[0]} | no se repite ¹ | "
        f"{filas_leidas(orden, 'orden_mantenimiento')} |",
        f"| Última lectura de S042 | OLTP | {ms[1]} | {ms[3]} | "
        f"{filas_leidas(ultima, 'lectura')} sin índice · {filas_leidas(ultima_idx, 'lectura')} con índice |",
        f"| Agregado por línea, tipo y hora | OLAP | {ms[2]} | {ms[4]} | "
        f"{filas_leidas(agregado, 'lectura')} sin índice · {filas_leidas(agregado_idx, 'lectura')} con índice |",
        "",
        "¹ El guion la ejecuta una sola vez; busca por la clave primaria, que ya tiene su propio índice.",
        "",
        f"- Tamaño de la tabla: {extraer(r'tamano_tabla[ ]*\n-+\n\s*(.+)$', salida)}",
        f"- Tamaño del índice: {extraer(r'tamano_indice[ ]*\n-+\n\s*(.+)$', salida)}",
    ])
    return {"tiempos": tabla}


def ejecutar_lab(conservar: bool) -> None:
    SALIDAS.mkdir(parents=True, exist_ok=True)
    comprobar_contenedores()
    try:
        print("▶ docker compose up", flush=True)
        ejecutar(["docker", "compose", "up", "-d"], RAIZ)
        # Por TCP: durante la inicialización PostgreSQL solo atiende por socket local.
        esperar(["docker", "exec", "lab2-postgres", "psql", "-h", "127.0.0.1", "-U", "planta",
                               "-d", "planta", "-c", "SELECT count(*) FROM sensor"], RAIZ)
        esperar([sys.executable, "00_comprobar_entorno.py"], SCRIPTS)
        oltp = psql("01_oltp_olap")
        for nombre, args in PASOS:
            script(nombre, *args)
        psql("02_cdc_postgres")
        cdc_dynamodb()
    finally:
        if not conservar:
            print("▶ docker compose down -v", flush=True)
            subprocess.run(["docker", "compose", "down", "-v"], cwd=RAIZ, capture_output=True)
    rellenar(INFORME, bloques_informe(oltp))


def main() -> int:
    parser = argparse.ArgumentParser(description="Ejecuta el Lab 2 y crea el PDF de la entrega.")
    parser.add_argument("--solo-pdf", action="store_true", help="no ejecuta el laboratorio")
    parser.add_argument("--conservar", action="store_true", help="no apaga los contenedores al terminar")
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
