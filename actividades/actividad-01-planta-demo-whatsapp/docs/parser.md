# Cómo funciona el parser

Código en [`../src/planta_demo/`](../src/planta_demo/). Cada módulo es una
etapa del flujo:

```text
chat.txt ──► lectura ──► clasificacion ──► metricas ──► graficos
             (ingesta)   (limpieza)        (análisis)   (visualización)
```

| Módulo | Responsabilidad | Funciones principales |
|---|---|---|
| `config.py` | Rangos, frecuencia, umbrales, tipos | constantes en MAYÚSCULAS |
| `patrones.py` | Expresiones regulares y marcas de texto | `PATRON_CABECERA`, `PATRON_MAQUINA` |
| `lectura.py` | Leer el export y partirlo en registros | `leer_chat`, `separar_lecturas_multiples` |
| `clasificacion.py` | Clasificar cada registro y separar `df_est` / `df_no_est` | `clasificar_mensaje`, `marcar_duplicados`, `procesar_chat` |
| `metricas.py` | Métricas y recomendación | `balance_mensajes`, `resumen_por_maquina`, `maximos`, `recomendar` |
| `graficos.py` | Gráficos de barras | `graficar` |
| `__main__.py` | Línea de comandos | `informe`, `main` |

## 1. Lectura

Cada línea que empieza por fecha abre un mensaje. Formatos reconocidos:

```text
10/12/26, 15:02 - Nombre: texto                  ← Android
[10/12/26, 15:02:30] Nombre: texto               ← iOS
[12/10/26, 7:14:19 PM] Nombre: texto             ← iOS en inglés (12 h)
[12/10/26, 7:03:04 PM] - Nombre se unió...       ← aviso del sistema
```

Las líneas sin fecha se pegan al mensaje anterior. Se eliminan los caracteres
invisibles que mete WhatsApp (`‎`, ` `…).

**Varias lecturas en un mensaje.** Si todas las líneas de un mensaje empiezan
por `MAQ`, se separa en un registro por línea (columna `parte`: 1, 2…). En la
sesión real, dos máquinas mandaban sus dos lecturas del minuto en un solo
mensaje; sin esta regla se perdían unas 30 lecturas. Se desactiva con
`SEPARAR_LECTURAS_MULTIPLES = False`.

## 2. Clasificación

| Tipo | Significado | ¿Se usa? |
|---|---|---|
| `valido` | Cumple el patrón y los rangos | ✅ `df_est` |
| `formato_incorrecto` | Empieza por `MAQ…` y habla de TEMP/VIB/ESTADO, pero no cumple el patrón | ❌ `df_no_est` |
| `valor_invalido` | Cumple el patrón pero TEMP, VIB o ESTADO no valen | ❌ `df_no_est` |
| `duplicado` | Lectura idéntica (máquina, hora, TEMP, VIB, ESTADO) a otra anterior | ❌ `df_no_est` |
| `no_disponible` | "Se eliminó este mensaje", "Esperando el mensaje" | ❌ `df_no_est` |
| `libre` | Texto libre de operario, mantenimiento u otros | ❌ `df_no_est` |
| `multimedia` | `<Multimedia omitido>`, `<documento omitido>`… | ❌ `df_no_est` |
| `sistema` | Avisos de WhatsApp (cifrado, alguien se unió) | No se cuenta |

Patrón de lectura (`PATRON_MAQUINA`), tolerante con espacios, saltos de línea
entre campos, mayúsculas/minúsculas y coma decimal:

```python
r"^\s*(?P<maquina>MAQ-\d{2,})\s*\|"
r"\s*(?P<hora>\d{1,2}:\d{2})\s*\|"
r"\s*TEMP:\s*(?P<temp>-?\d+(?:[.,]\d+)?)\s*\|"
r"\s*VIB:\s*(?P<vib>-?\d+(?:[.,]\d+)?)\s*\|"
r"\s*ESTADO:\s*(?P<estado>\w+)\s*$"
```

Ejemplos (casi todos sacados de la sesión real):

| Mensaje | Resultado |
|---|---|
| `MAQ-01 \| 15:02 \| TEMP: 82.5 \| VIB: 4.2 \| ESTADO: OK` | ✅ `valido` |
| `MAQ-05 \| 19:15 \| TEMP: 90.5\| VIB: 6.2 \| ESTADO:OK` | ✅ `valido` (espacios no obligatorios) |
| `maq-04 \| 15:05 \| temp: 81,4 \| vib: 3.3 \| estado: ok` | ✅ `valido` |
| `MAQ-04 \| 19:16 \| TEMP: 90..5 \| VIB: 7 \| ESTADO: ALERTA` | ❌ `formato_incorrecto` (número mal escrito) |
| `MAQ-02 15:03 TEMP: 73.1 VIB: 3.2 ESTADO: OK` | ❌ `formato_incorrecto` (faltan `\|`) |
| `MAQ-01 \| 19:20 \| TEMP: 60 \| VIB: 4.2 \| ESTADO: OK` | ❌ `valor_invalido` (TEMP < 65) |
| `MAQ-03 \| 19:18 \| TEMP: 100 \| VIB: 8 \| ESTADO: ALERTO` | ❌ `valor_invalido` (estado no permitido) |
| `MAQ-03 \| 19:23 \| TEMP: 77.0 \| VIB: 6.2 \| ESTADO: OC` | ❌ `valor_invalido` |
| `MAQ-03 está muy caliente, ¿la paramos?` | `libre` |

## 3. Indicador de calidad: hora coherente

`df_est["desfase_min"]` es la diferencia, en minutos, entre la hora escrita en
la lectura y la hora de envío de WhatsApp. Si supera `TOLERANCIA_HORA_MIN`
(2 min) la lectura **se usa igualmente**, pero cuenta en
`horas_incoherentes` del resumen por máquina. Sirve para discutir la fiabilidad
de cada fuente.

## 4. Métricas y decisión

- `balance_mensajes`: registros por tipo (respuesta a la pregunta 1).
- `resumen_por_maquina`: lecturas, perdidos, cobertura (sobre 20 esperadas),
  horas incoherentes, alertas, % de alertas, temperatura y vibración media y
  máxima.
- `maximos`: máquina(s) con el valor máximo; devuelve todas si hay empate.
- `recomendar`: marca para parada la máquina que supere **30 % de lecturas en
  ALERTA** o **95 °C de media**, ordenando por % de alertas, y cita las cifras.

## Mantener el notebook sincronizado

El notebook de Colab no puede importar el paquete, así que lleva una copia de
cada módulo. Tras cambiar `src/planta_demo/`:

```bash
uv run python scripts/generar_notebook.py
```
