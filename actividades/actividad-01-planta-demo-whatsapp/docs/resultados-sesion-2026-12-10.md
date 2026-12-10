# Resultados · sesión del 10/12/2026

Análisis del chat real de la sesión (`data/raw/chat.txt`, no versionado).
Aquí solo hay cifras agregadas por máquina; ningún dato de participantes.

Reproducir:

```bash
uv run planta-demo --graficos --exportar
```

Tablas y gráficos en [`../reports/chat/`](../reports/chat/).

## Datos de la sesión

- 7 máquinas: MAQ-01 a MAQ-05, MAQ-07 y MAQ-08 (no hubo MAQ-06).
- Simulación de 19:13 a 19:24: unos 11 minutos, por eso algunas máquinas
  superan las 20 lecturas esperadas.
- 155 registros: 138 mensajes, más 17 mensajes con dos lecturas que se han
  separado. De ellos, 4 son avisos del sistema.

## 1. ¿Cuántos mensajes se pudieron usar y cuántos se perdieron?

**112 usables de 151 (74 %); 39 perdidos.**

| Tipo | Registros |
|---|---:|
| `valido` | 112 |
| `formato_incorrecto` | 1 |
| `valor_invalido` | 3 |
| `duplicado` | 4 |
| `no_disponible` | 4 |
| `libre` | 26 |
| `multimedia` | 1 |

De los 39 perdidos, solo 8 eran intentos de lectura fallidos (formato, valor o
duplicado). El resto son mensajes libres, eliminados o multimedia.

Sin separar los mensajes con dos lecturas, solo se usaban 83: MAQ-07 perdía
todas sus lecturas y MAQ-03 casi todas.

## 2. ¿Qué máquina tuvo más alertas?

**MAQ-01, con 8 alertas.** Pero en proporción la peor es MAQ-05: 7 alertas en
12 lecturas (58 %), frente a 8 de 19 de MAQ-01 (42 %).

## 3. ¿Qué máquina tiene la temperatura media más alta?

**MAQ-05, con 95,3 °C** de media, seguida de MAQ-08 (94,1 °C). La media de la
planta es 87,6 °C.

## 4. ¿Parar o seguir produciendo?

**Parar MAQ-05 para mantenimiento:** 7 de 12 lecturas en ALERTA (58 %, umbral
30 %) y 95,3 °C de media (máx. 105 °C) frente a 87,6 °C de la planta. Es la
única máquina que supera los dos umbrales a la vez.

Vigilar MAQ-01 (42 % de alertas). Además, 13 de sus 19 lecturas llevan una
hora que no coincide con la de envío (13:00, 14:00… en lugar de 19:xx), así que
su serie temporal es poco fiable.

## Resumen por máquina

| Máquina | Lecturas | Perdidos | Cobertura | Horas incoherentes | Alertas | % alertas | TEMP media | TEMP máx | VIB media |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MAQ-01 | 19 | 3 | 0,95 | 13 | 8 | 42 % | 83,3 | 105,0 | 6,0 |
| MAQ-02 | 22 | 0 | 1,10 | 1 | 6 | 27 % | 87,7 | 105,0 | 4,0 |
| MAQ-03 | 15 | 2 | 0,75 | 0 | 4 | 27 % | 88,0 | 105,0 | 6,8 |
| MAQ-04 | 10 | 1 | 0,50 | 0 | 2 | 20 % | 83,1 | 104,0 | 3,7 |
| **MAQ-05** | 12 | 0 | 0,60 | 0 | 7 | **58 %** | **95,3** | 105,0 | 7,1 |
| MAQ-07 | 20 | 2 | 1,00 | 0 | 4 | 20 % | 84,7 | 89,0 | 4,2 |
| MAQ-08 | 14 | 0 | 0,70 | 0 | 4 | 29 % | 94,1 | 104,5 | 6,7 |

## Para la puesta en común

- **Ruido en el canal.** Los mensajes libres mezclan avisos útiles del operario
  (olor a humo, roces, vibración anormal, agua, posible cortocircuito) con
  distracciones sin relación con la planta. Ninguno nombra la máquina, así que
  no se pueden cruzar con las lecturas: un argumento para estructurar también
  los avisos humanos.
- **Totales frente a proporciones.** La pregunta 2 (más alertas) y la decisión
  final señalan máquinas distintas. Comparar alertas absolutas entre máquinas
  con distinto número de lecturas engaña.
- **Calidad por fuente.** MAQ-04 y MAQ-05 se quedan en el 50–60 % de
  cobertura; MAQ-01 tiene la hora mal. La calidad del dato depende de quién lo
  genera, no solo del formato.
