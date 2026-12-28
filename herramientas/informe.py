"""Piezas comunes de los `entregar.py`: ejecutar pasos, rellenar el informe y crear el PDF.

El informe es Markdown y lo escriben las personas. El código solo toca lo que hay
entre `<!-- auto:NOMBRE -->` y `<!-- /auto:NOMBRE -->`. Otras marcas, justo debajo
de un título `##`:
    <!-- opcional -->  la sección se omite del PDF si está vacía
    <!-- no-pdf -->    la sección nunca va al PDF
"""

import html
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

NAVEGADORES = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]

ESTILO_PDF = """
@page { size: A4; margin: 18mm 16mm; }
body { font: 10pt/1.45 sans-serif; color: #1a1a1a; }
h1 { font-size: 18pt; } h2 { font-size: 13.5pt; margin-top: 1.6em; } h3 { font-size: 11.5pt; }
h1, h2, h3 { break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: .8em 0; }
th, td { border: 1px solid #bbb; padding: 4px 7px; text-align: left; vertical-align: top; }
th { background: #eee; } tr { break-inside: avoid; }
img { max-width: 100%; max-height: 225mm; }
p:has(+ p > img), p:has(+ table) { break-after: avoid; }
code { font-size: 9.5pt; } pre { white-space: pre-wrap; }
"""


class ErrorEntrega(Exception):
    """Fallo con un mensaje pensado para quien ejecuta el script."""


def ejecutar(orden: list[str], cwd: Path, salida: Path | None = None) -> str:
    """Ejecuta una orden, guarda su salida en un fichero y la devuelve."""
    entorno = {**os.environ, "PYTHONUTF8": "1", "PYTHONUNBUFFERED": "1"}
    r = subprocess.run(orden, cwd=cwd, env=entorno, text=True, encoding="utf-8",
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if salida:
        salida.parent.mkdir(parents=True, exist_ok=True)
        salida.write_text(r.stdout, encoding="utf-8")
    if r.returncode != 0:
        final = "\n".join(r.stdout.splitlines()[-15:])
        raise ErrorEntrega(f"Ha fallado: {' '.join(orden)}\n{final}")
    return r.stdout


def extraer(patron: str, texto: str) -> str:
    """Primer grupo del patrón. Si no aparece, falla: mejor que un dato inventado."""
    m = re.search(patron, texto, re.MULTILINE)
    if not m:
        raise ErrorEntrega(f"No encuentro «{patron}» en la salida. ¿Ha cambiado el kit?")
    return m.group(1).strip()


# --- Informe --------------------------------------------------------------

def rellenar(informe: Path, bloques: dict[str, str]) -> None:
    """Sustituye el contenido de los bloques automáticos; el resto no se toca."""
    texto = informe.read_text(encoding="utf-8")
    for nombre, contenido in bloques.items():
        patron = rf"(<!-- auto:{nombre} -->\n).*?(<!-- /auto:{nombre} -->)"
        texto, n = re.subn(patron, lambda m: f"{m[1]}{contenido.strip()}\n{m[2]}", texto, flags=re.S)
        if n != 1:
            raise ErrorEntrega(f"El informe debe tener un bloque «auto:{nombre}» y hay {n}: {informe}")
    temporal = informe.with_suffix(".tmp")
    temporal.write_text(texto, encoding="utf-8")
    temporal.replace(informe)


def _es_separador(linea: str) -> bool:
    return bool(re.fullmatch(r"\|[\s:|-]+\|", linea))


def analizar(seccion: str) -> tuple[list[str], bool]:
    """Devuelve los huecos sin rellenar de una sección y si hay algo escrito en ella."""
    seccion = re.sub(r"<!-- auto:(\S+) -->.*?<!-- /auto:\1 -->", "(automático)", seccion, flags=re.S)
    seccion = re.sub(r"<!--.*?-->", "", seccion, flags=re.S)
    lineas = [x.strip() for x in seccion.splitlines() if x.strip()]
    huecos, escrito = [], False
    for i, linea in enumerate(lineas):
        siguiente = lineas[i + 1] if i + 1 < len(lineas) else "#"
        if linea.startswith("|"):
            if _es_separador(linea) or _es_separador(siguiente):
                continue
            celdas = [c.strip() for c in linea.strip("|").split("|")]
            if all(celdas[1:]):
                escrito = True
            else:
                huecos.append(f"{celdas[0]} (tabla)")
        elif linea.startswith("#"):
            # Un ### sin texto antes del siguiente título. El ## puede ir seguido de ###.
            if linea.startswith("### ") and siguiente.startswith("#"):
                huecos.append(linea.lstrip("# "))
        elif linea.endswith(":") and (siguiente.startswith("#") or siguiente.endswith(":")):
            huecos.append(linea.rstrip(":"))
        else:
            escrito = True
    return huecos, escrito


def preparar(texto: str) -> tuple[str, list[str]]:
    """Quita del Markdown las secciones que no van al PDF y lista los huecos del resto."""
    incluidas, pendientes = [], []
    for seccion in re.split(r"(?m)^(?=## )", texto):
        huecos, escrito = analizar(seccion)
        if "<!-- no-pdf -->" in seccion or ("<!-- opcional -->" in seccion and not escrito):
            continue
        incluidas.append(seccion)
        titulo = seccion.splitlines()[0].lstrip("# ") if seccion.strip() else ""
        pendientes += [f"{titulo} → {h}" for h in huecos]
        if not huecos and not escrito and seccion.startswith("## "):
            pendientes.append(titulo)
    return "".join(incluidas), pendientes


# --- Chrome: PDF e imágenes -----------------------------------------------

def _chrome(pagina: str, *opciones: str) -> None:
    navegador = next((n for n in NAVEGADORES if shutil.which(n)), None)
    if not navegador:
        raise ErrorEntrega("Hace falta Chrome o Chromium para crear el PDF y las capturas.")
    with tempfile.TemporaryDirectory() as tmp:
        origen = Path(tmp) / "pagina.html"
        origen.write_text(pagina, encoding="utf-8")
        orden = [navegador, "--headless", "--disable-gpu", f"--user-data-dir={tmp}/perfil",
                 *opciones, origen.as_uri()]
        r = subprocess.run(orden, capture_output=True, text=True, timeout=90)
    if r.returncode != 0:
        raise ErrorEntrega(f"Chrome ha fallado:\n{r.stderr[-800:]}")


def captura(texto: str, orden: str, destino: Path) -> None:
    """Dibuja en PNG la salida real de una orden, como se vería en la terminal."""
    lineas = [f"$ {orden}", *texto.strip("\n").splitlines()]
    ancho = max(len(x) for x in lineas) * 9 + 60
    alto = len(lineas) * 20 + 40
    pagina = ("<!doctype html><meta charset=utf-8><style>html{background:#1e1e1e}"
              "body{margin:20px;color:#e6e6e6}pre{margin:0;font:15px/20px 'DejaVu Sans Mono',monospace}"
              f"</style><pre>{html.escape(chr(10).join(lineas))}</pre>")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.unlink(missing_ok=True)
    _chrome(pagina, f"--screenshot={destino}", f"--window-size={ancho},{alto}", "--hide-scrollbars")
    if not destino.exists():
        raise ErrorEntrega(f"Chrome no ha creado {destino}")


def crear_pdf(informe: Path, destino: Path) -> list[str]:
    """Convierte el informe en PDF y devuelve los apartados que siguen vacíos."""
    import markdown

    texto, pendientes = preparar(informe.read_text(encoding="utf-8"))
    cuerpo = markdown.markdown(texto, extensions=["tables", "fenced_code", "sane_lists", "nl2br"])
    pagina = (f"<!doctype html><html lang=es><meta charset=utf-8><base href='{informe.parent.as_uri()}/'>"
              f"<title>{destino.stem}</title><style>{ESTILO_PDF}</style>{cuerpo}</html>")
    destino.unlink(missing_ok=True)
    _chrome(pagina, f"--print-to-pdf={destino}", "--no-pdf-header-footer")
    if not destino.exists():
        raise ErrorEntrega(f"Chrome no ha creado {destino}")
    return pendientes


def resumen(destino: Path, pendientes: list[str]) -> None:
    print(f"\n✓ PDF creado: {destino}")
    if pendientes:
        print(f"\n⚠ BORRADOR: faltan {len(pendientes)} apartados por escribir en reports/informe.md:")
        for p in pendientes:
            print(f"   ☐ {p}")
        print("\nCuando los completes: uv run python entregar.py --solo-pdf")
    else:
        print("  Sin huecos: revísalo y súbelo al campus.")
    print("  El ticket de salida es individual y se responde en el campus.")
