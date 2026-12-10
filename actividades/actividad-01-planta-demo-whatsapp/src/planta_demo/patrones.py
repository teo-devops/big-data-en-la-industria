"""Expresiones regulares y marcas de texto del export de WhatsApp."""

import re

# Cabecera de cada mensaje exportado. Cubre los formatos habituales:
#   Android: 10/12/26, 15:02 - Nombre: texto
#   iOS:     [10/12/26, 15:02:30] Nombre: texto
#   Avisos:  [12/10/26, 7:03:04 PM] - Nombre se unió...
# También acepta horas con AM/PM y "p. m.".
PATRON_CABECERA = re.compile(
    r"^\[?(?P<fecha>\d{1,2}/\d{1,2}/\d{2,4}),?\s+"
    r"(?P<hora>\d{1,2}:\d{2}(?::\d{2})?(?:\s?[aApP]\.?\s?[mM]\.?)?)\]?"
    r"\s*(?:[-–]\s+)?(?P<resto>.*)$"
)

# Mensaje estructurado de máquina. Formato exacto, con separadores "|":
#   MAQ-01 | 15:02 | TEMP: 82.5 | VIB: 4.2 | ESTADO: OK
# Tolera espacios o saltos de línea de más, mayúsculas/minúsculas y coma
# decimal (82,5). El estado se captura como palabra libre para poder explicar
# por qué no vale.
PATRON_MAQUINA = re.compile(
    r"^\s*(?P<maquina>MAQ-\d{2,})\s*\|"
    r"\s*(?P<hora>\d{1,2}:\d{2})\s*\|"
    r"\s*TEMP:\s*(?P<temp>-?\d+(?:[.,]\d+)?)\s*\|"
    r"\s*VIB:\s*(?P<vib>-?\d+(?:[.,]\d+)?)\s*\|"
    r"\s*ESTADO:\s*(?P<estado>\w+)\s*$",
    re.IGNORECASE,
)

# Línea que empieza como una lectura (MAQ-01, MAQ01, MAQ 1...).
PATRON_INICIO_MAQUINA = re.compile(r"^\s*MAQ[\s\-_]?\d+", re.IGNORECASE)

# Intento de lectura mal escrito: empieza por algo parecido a MAQ-01 y
# menciona TEMP, VIB, ESTADO o "|". Así "MAQ-03 está muy caliente" (mensaje
# del operario) sigue siendo libre.
PATRON_INTENTO_MAQUINA = re.compile(
    r"^\s*MAQ[\s\-_]?(?P<num>\d+).*?(?:TEMP|VIB|ESTADO|\|)",
    re.IGNORECASE | re.DOTALL,
)

# Hora de envío o de lectura: 19:14, 7:14:19 PM, 3:01 p. m.
PATRON_HORA = re.compile(r"(?P<h>\d{1,2}):(?P<m>\d{2})(?::\d{2})?\s*(?P<ampm>[aApP])?")

# Caracteres invisibles de control que WhatsApp inserta en algunas exportaciones.
CARACTERES_INVISIBLES = re.compile(r"[\u200e\u200f\u202a-\u202e\u2066-\u2069\ufeff]")

MARCAS_MULTIMEDIA = (
    "<multimedia omitido>", "<media omitted>", "imagen omitida", "video omitido",
    "audio omitido", "sticker omitido", "gif omitido", "documento omitido",
    "(archivo adjunto)", "<adjunto:",
)
# Mensajes que existieron pero cuyo contenido no llegó al export.
MARCAS_NO_DISPONIBLE = (
    "se eliminó este mensaje", "eliminaste este mensaje",
    "this message was deleted", "esperando el mensaje", "waiting for this message",
)
# Avisos del sistema que sí llevan "autor" (el nombre del grupo) en iOS.
# Los avisos sin "Autor: " (creó el grupo, se unió...) se detectan solos.
MARCAS_SISTEMA = ("cifrados de extremo a extremo", "end-to-end encrypted")
