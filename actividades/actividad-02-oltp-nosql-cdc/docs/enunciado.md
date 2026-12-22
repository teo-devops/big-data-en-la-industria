# Enunciado · Lab 2 local, Planta 4.0 en tu laptop

Resumen de la [guía oficial](guia-lab2.pdf), que manda en caso de duda.

## Parte 1 · ¿Cuántos datos genera una planta?

5 líneas × 100 sensores, una lectura por segundo de unos 160 bytes en JSON.
A mano, antes de ejecutar nada:

1. ¿Cuántas lecturas por segundo, por día y por año recibe la planta?
2. ¿Cuántos GB por día y por año ocupan en bruto?
3. ¿Qué pasa si los sensores de vibración suben a 10 Hz?
4. ¿Aguantaría una única tabla de PostgreSQL ese ritmo de escritura y, a la vez, consultas de los ingenieros de calidad?

Pregunta puente: ¿son iguales las preguntas del operario de línea y las del director de calidad?

## Parte 2 · OLTP vs. OLAP en PostgreSQL

Cargar 5 millones de lecturas y anotar tiempos con y sin índice. Debate:

1. ¿Por qué el índice no ayuda a la agregación? ¿Cuántas filas necesita leer igualmente?
2. El índice se actualiza en cada inserción. ¿Qué le pasa al ritmo de escritura con 500 lecturas/s y cinco índices más?
3. Si la agregación solo necesita `valor` y `ts`, ¿qué ganaría un formato por columnas?

## Parte 3 · Diseño de DynamoDB por patrones de acceso

| Id | Patrón de acceso | Quién lo usa |
|---|---|---|
| P1 | Últimas N lecturas del sensor X | Panel del operario de línea |
| P2 | Lecturas del sensor X entre dos instantes | Ingeniero de mantenimiento |
| P3 | Alarmas de la línea L, de la más reciente a la más antigua | Jefe de turno |

Proponer en papel PK y SK, un GSI si P3 lo necesita, y los atributos de un ítem
de vibración y otro de presión. Prohibido `Scan`: cada patrón, una sola `Query`.

- Validar: ¿dónde cae vuestro diseño? ¿Qué diseño aguanta a 50 Hz?
- Reto opcional: «estado actual de todos los sensores de la línea L» sin `Scan`.

## Parte 4 · CDC

4A desde el WAL de PostgreSQL y 4B desde DynamoDB Streams. Debate:

1. ¿Qué ventaja tiene CDC frente a consultar la tabla cada minuto con `WHERE actualizada_en > ...`?
2. Un consumidor se cae 30 minutos. ¿Qué pasa con los cambios en PostgreSQL (slot) y en DynamoDB Streams (retención de 24 h)?
3. ¿Qué haríais con el evento `MODIFY` que pasa a alarma?

## Parte 5 · Cierre

Completar la tabla de equivalencias y responder el ticket de salida (individual, en el campus).

## Entregable

Un único PDF por pareja con la hoja de diseño (3.1), la tabla de tiempos
(Parte 2) y la tabla de equivalencias (Parte 5).
