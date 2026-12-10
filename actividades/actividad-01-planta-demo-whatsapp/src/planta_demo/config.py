"""Configuración de la actividad: rangos válidos, frecuencia y umbrales."""

TEMP_MIN, TEMP_MAX = 65.0, 105.0   # °C, ambos extremos incluidos
VIB_MIN, VIB_MAX = 1.0, 8.0        # mm/s (el enunciado no da la unidad)
ESTADOS_VALIDOS = ("OK", "ALERTA")

DURACION_SIMULACION_MIN = 10
MENSAJES_POR_MINUTO = 2            # uno cada 30 s
LECTURAS_ESPERADAS = DURACION_SIMULACION_MIN * MENSAJES_POR_MINUTO  # 20 por máquina

# Un mensaje con varias líneas que empiezan todas por "MAQ" se separa en una
# lectura por línea (en la sesión real hubo máquinas que enviaban dos a la vez).
SEPARAR_LECTURAS_MULTIPLES = True

# Diferencia máxima, en minutos, entre la hora escrita en la lectura y la hora
# de envío de WhatsApp. Si se supera, la lectura se usa igualmente pero se
# marca como hora incoherente (indicador de calidad, no de validez).
TOLERANCIA_HORA_MIN = 2

# Criterio para la recomendación final. Es un supuesto docente: ajústalo y
# justifica el valor que elijas.
UMBRAL_TASA_ALERTAS = 0.30         # parar si >= 30 % de lecturas en ALERTA...
UMBRAL_TEMP_MEDIA = 95.0           # ...o si la temperatura media es >= 95 °C

# Tipos de registro, en el orden en que se muestran en los informes.
TIPOS_PERDIDOS = ("formato_incorrecto", "valor_invalido", "duplicado",
                  "no_disponible", "libre", "multimedia")
ORDEN_TIPOS = ("valido",) + TIPOS_PERDIDOS
