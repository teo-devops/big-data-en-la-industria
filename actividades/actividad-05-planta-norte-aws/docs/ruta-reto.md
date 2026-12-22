# Ruta reto, paso a paso

Son tres retos y bastan **un solo envío extra** y unos 20 minutos. Hazlos al acabar
la parte 4 y **antes de la limpieza**, que borra el stream y Firehose.

Los valores marcados como previstos están calculados en local, no medidos en AWS.

## R1 · Vista de alarmas por línea y turno

Solo necesita las partes 2 y 3, así que asegura el criterio C5 aunque falte tiempo.

1. En Athena, ejecuta el `CREATE OR REPLACE VIEW` del final de `athena/04_streaming.sql`.
2. Ejecuta la consulta R1 de `athena/05_reto.sql`.
3. Captura: `11_reto_vista.png`.

Previsto: 15 filas y 9.853 alarmas en total. Primero L2 tarde (9.276), L1 tarde
(342), L1 noche (122) y L1 mañana (82).

**Para explicar:** la vista guarda la consulta, no los datos. Cada lectura vuelve a
escanear `kpi_linea_hora`, y siempre está al día con gold.

## R2 · Particiones por hora en Firehose

1. Comprueba que `SELECT count(*) FROM planta_norte.stream` ya da 30.000. Si no,
   espera: lo que quede en el búfer podría acabar en la carpeta nueva.
2. Firehose → `planta-a-bronze` → *Configuration* → edita el destino. Cambia
   **solo** el prefijo a `bronze/stream-hora/hora=!{timestamp:HH}/`, deja el de
   errores en `bronze/stream-errores/` y guarda. Espera a que vuelva a estar activo.
3. Lanza el envío a ×30, que sirve también para R3:

   ```bash
   uv run python scripts/02_productor_kinesis.py --minutos 10 --velocidad 30
   ```

4. Espera de 1 a 5 minutos a que haya ficheros en `bronze/stream-hora/hora=…/`.
5. Crawler `planta-stream-hora` sobre `s3://<bucket>/bronze/stream-hora/`, con
   `LabRole` y la base `planta_norte`. Debe crear la tabla `stream_hora`.
6. Ejecuta las consultas R2 y anota los datos escaneados. Captura: `12_reto_particiones.png`.

La guía propone `bronze/stream/hora=…/`. Uso otra carpeta para no mezclar dos
estructuras en la misma tabla; dilo en el informe.

**Para explicar:**

- Antes, la ruta `AAAA/MM/DD/HH` daba columnas sin significado (`partition_0` a
  `partition_3`). Ahora se filtra por `hora`, y Athena solo lee esa carpeta.
- La hora es la de llegada y está en UTC: no es la de `ts` (13:50).
- `hora` sola mezcla todos los días: las 19 h de hoy y de mañana van a la misma
  carpeta. En producción usaría `fecha=!{timestamp:yyyy-MM-dd}/hora=!{timestamp:HH}/`.
- Con un solo envío casi todo cae en una hora, así que el ahorro apenas se ve. La
  consulta con una hora sin datos sí lo muestra.

## R3 · Rechazos a ×30

Es el envío del paso 3 de R2. Captura de la terminal: `13_reto_rechazos.png`.

| | ×10 | ×30 |
|---|---|---|
| Ritmo pedido | 500 lecturas/s | 1.500 lecturas/s |
| Límite de 1 shard | 1.000 registros/s | 1.000 registros/s |
| Rechazos previstos | 0 | Miles (el número varía) |
| Duración prevista | 60 s | Unos 30 s, no los 20 s pedidos |

**Para explicar:**

- El límite que salta es el de registros, no el de tamaño: son unos 0,2 MB/s y el
  shard admite 1 MB/s.
- Un rechazo no es una pérdida: el script reintenta solo los registros rechazados,
  esperando cada vez más. Por eso tarda más. El contador suma cada rechazo, así que
  una misma lectura puede contar varias veces.
- El script abandona un lote tras 5 intentos y no avisa. La consulta R3 lo
  comprueba: 30.000 lecturas si no se perdió ninguna.
- Soluciones: un segundo shard (2.000 registros/s, y el doble de coste por hora),
  el modo bajo demanda o agrupar varias lecturas en cada registro.

## Extra · Prueba para la reflexión 3

El productor usa siempre la misma semilla: el segundo envío repite las mismas 30.000
lecturas. La última consulta de `05_reto.sql` debe dar 60.000 lecturas y 30.000
distintas. Es la demostración de que Kinesis y Firehose no eliminan los reenvíos y
de que hay que hacerlo en silver, por `sensor_id` y `ts`.

## Al terminar

`uv run python scripts/03_limpieza.py`, y comprobar en la consola que no queda ni
el stream ni Firehose. Es el mismo Firehose con otro prefijo, así que el script lo borra.
