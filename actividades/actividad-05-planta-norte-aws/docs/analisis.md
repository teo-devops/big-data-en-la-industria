# Análisis del Lab 5

Qué debe salir en cada parte, cuánto cuesta y dónde es fácil equivocarse. Está
calculado en local con los datos de la actividad 03 y el código del kit; **no son
medidas de AWS**. En el informe van las que muestre la consola.

## Resultados esperados

| Parte | Comprobación | Valor |
|---|---|---|
| 1 | Bronze · silver · gold | 48 ficheros, 236,4 MB · 11 ficheros, 7,3 MB (10 particiones y la cuarentena) · 4 ficheros, 0,25 MB |
| 2 | Tablas del crawler | `telemetria`, `cuarentena`, `dim_sensor`, `dim_tiempo`, `fact_lecturas_hora`, `kpi_linea_hora` |
| 3 | Líneas en bronze | 1.447.055 |
| 3 | P1: línea y turno con más alarmas | L2 tarde, 9.276; después L1 tarde, 342 |
| 3 | P2: sensor con más alarmas | S042, 535 |
| 3 | P3: S042 el 2 de diciembre | De 71,997 °C a las 0 h a 92,646 °C a las 23 h |
| 4 | Lecturas en `stream` tras un envío de 10 minutos | 30.000, de 13:50:00 a 13:59:59 |
| 4 | Alarmas en `stream` | Solo 4, todas de temperatura: L1 (2, de S042), L3 (1) y L4 (1) |

**Que L2 no tenga alarmas en la parte 4 es correcto.** Su vibración empieza a las
14:00 y con `--minutos 10` el envío acaba justo antes. Con `--minutos 20` serían
60.000 lecturas y 576 alarmas de vibración en L2.

## Coste estimado

Precio de Athena: 5 USD/TB, con un mínimo de 10 MB por consulta. Un mes son 6.000
ejecuciones (200 al día).

| Consulta | Lectura prevista | Se cobra | Al mes |
|---|---|---|---|
| A · Bronze | 236,4 MB (JSON: se lee todo) | 236,4 MB | ≈ 7,1 USD |
| B · Silver | Menos de 0,8 MB (una partición y tres columnas) | 10 MB | ≈ 0,3 USD |
| C · Gold | Menos de 0,01 MB | 10 MB | ≈ 0,3 USD |

- Con tan pocos datos, silver y gold **cuestan lo mismo** por el mínimo. La
  diferencia aparece al crecer el histórico; conviene decirlo en la reflexión 2.
- Un shard parado: unos 0,015 USD/hora en `us-east-1`, ≈ 11 USD al mes.
  Comprueba el precio en la página de Kinesis antes de citarlo.
- La estimación del Lab 4 (≈ 230 USD/mes) no es comparable directamente: era para
  500 lecturas/s todo el mes, en Irlanda. Hoy se envían 30.000 lecturas.

## Problemas del kit y de la guía

| Problema | Efecto | Qué hacer |
|---|---|---|
| La ruta base no da puntos en C5 | No apto aunque el resto esté perfecto | Hacer el reto o el caso propio. Lo más rápido es la vista `v_alarmas_linea_turno` |
| `03_limpieza.py` trata cualquier error como «no existe o ya estaba borrado» | Con las credenciales caducadas parece limpio y no lo está | Lee el nombre del error entre paréntesis: solo vale `ResourceNotFoundException`. Confírmalo en la consola |
| El borrado del stream tarda unos segundos | El script puede decir que aún queda | Volver a mirar un minuto después |
| `02_productor_kinesis.py` abandona un lote tras 5 intentos, pero lo cuenta como enviado | Con `--velocidad 30` se pueden perder lecturas sin aviso | Comparar «Lecturas enviadas» con el `count(*)` de Athena |
| El productor usa siempre la misma semilla | Lanzarlo dos veces duplica las 30.000 lecturas | Lanzarlo una vez para las capturas. Repetirlo sirve para demostrar la reflexión 3 |
| Firehose pone en la ruta la hora de entrega, en UTC | La carpeta no coincide con las 13:50 de `ts` | Filtrar por `ts`, no por la carpeta |
| El reto de particiones por hora escribe en el mismo `bronze/stream/` | Mezcla dos estructuras de carpetas y el crawler puede crear tablas de más | Usar otro prefijo (p. ej. `bronze/stream-hora/`) y otro crawler |
| Se envían valores `-999` (18 en 10 minutos) | Falsean cualquier media sobre `stream` | Filtrar con `valor <> -999` |

## Qué se ha comprobado

- Las rutas de `comun.py` encuentran el lago de la actividad 03 y los scripts del Lab 4.
- Los valores esperados del streaming salen de ejecutar en local el generador del kit, con su semilla.
- Los problemas de la tabla salen de leer el código y la guía.

**Los scripts que hablan con AWS, las consultas de `athena/` y los pasos de consola
no se han ejecutado.**
