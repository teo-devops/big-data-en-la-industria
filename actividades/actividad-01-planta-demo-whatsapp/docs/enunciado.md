# Enunciado · Planta Demo con WhatsApp

## Contexto

Simulamos una fábrica inteligente con un grupo de WhatsApp. Durante 10 minutos
las "máquinas" envían lecturas de sensores y las personas que operan la planta
comentan lo que ven. Después exportamos el chat y hacemos el ciclo completo de
un dato industrial: **ingesta → limpieza → análisis → decisión**, en Python
sobre Google Colab.

El objetivo no es la mensajería: es ver cuántos datos se pierden cuando el
formato no se respeta y obligarse a decidir con números.

## Roles

| Rol | Quién | Qué hace |
|---|---|---|
| **Máquina** (`MAQ-01` … `MAQ-05`, o más si hay más grupos) | Una persona o pareja por máquina | Envía 2 lecturas por minuto, una cada 30 s, con el formato exacto |
| **Operario** | 1 persona | Vigila el chat, avisa de anomalías y pide revisiones |
| **Mantenimiento** | 1 persona | Responde a las alertas y propone paradas |

Operario y Mantenimiento escriben en texto libre: sus mensajes acaban en
`df_no_est` y sirven para contrastar el análisis, no como lecturas.

## Reglas para las máquinas

Formato exacto que valida el parser:

```text
MAQ-01 | 15:02 | TEMP: 82.5 | VIB: 4.2 | ESTADO: OK
```

| Campo | Regla |
|---|---|
| Máquina | `MAQ-` + dos dígitos o más (`MAQ-01`, `MAQ-12`) |
| Hora | `HH:MM` de la lectura (la hora real del reloj) |
| `TEMP` | Número entre **65** y **105** (°C), extremos incluidos |
| `VIB` | Número entre **1.0** y **8.0**, extremos incluidos |
| `ESTADO` | `OK` o `ALERTA` |
| Frecuencia | **2 mensajes por minuto**, uno cada 30 s → 20 lecturas por máquina en 10 min |
| Separadores | ` \| ` entre campos y `:` tras `TEMP`, `VIB` y `ESTADO` |
| Un mensaje | Una lectura por mensaje |

Qué acepta y qué rechaza el parser, con ejemplos: [`parser.md`](parser.md).

## Desarrollo de la sesión (75 min)

| Tiempo | Bloque |
|---|---|
| 0–10 min | Explicación, reparto de roles, creación del grupo |
| 10–20 min | **Simulación** (10 min) |
| 20–25 min | Exportación del chat y subida a Colab |
| 25–60 min | Ingesta, limpieza y análisis en el notebook |
| 60–75 min | Puesta en común: respuestas y recomendación |

## Exportar el chat

1. En el grupo: **⋮ > Más > Exportar chat** (Android) o **nombre del grupo > Exportar chat** (iOS).
2. Elige **Sin archivos** (sin multimedia).
3. Renombra el archivo a **`chat.txt`**.
   - Android suele generar `Chat de WhatsApp con <grupo>.txt`.
   - iOS genera un `.zip` con `_chat.txt` dentro: descomprímelo y renombra.
4. Súbelo a Colab, o colócalo en `data/raw/chat.txt` si trabajas en local.

Privacidad y ubicación de los datos: [`../data/README.md`](../data/README.md).

## Preguntas de análisis

1. **¿Cuántos mensajes se pudieron usar y cuántos se perdieron?**
2. **¿Qué máquina tuvo más alertas?**
3. **¿Qué máquina tiene la temperatura media más alta?**
4. **Pregunta final: ¿recomendarías parar una máquina para mantenimiento o
   dejarla seguir produciendo?** Justifica con un dato, no con intuición.

Ejemplo de respuesta válida a la 4: *"Parar MAQ-05: 7 de 12 lecturas en ALERTA
(58 %) y 95,3 °C de media frente a 87,6 °C de la planta."*
