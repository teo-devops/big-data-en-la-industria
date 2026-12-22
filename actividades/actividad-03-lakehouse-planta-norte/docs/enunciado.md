# Enunciado · Lab 3, Lakehouse de la Planta Norte

Resumen de la [guía oficial](guia-lab3.pdf), que manda en caso de duda.

## Zonas

| Zona | Contenido | Formato y partición | Script |
|---|---|---|---|
| Bronze | Lecturas tal como llegan, con defectos | JSON Lines, por fecha y hora de llegada | 02, 03 |
| Silver | Lecturas limpias, tipadas y sin duplicados; lo inválido, en cuarentena | Parquet ZSTD, por fecha y línea | 04 |
| Gold | Estrella (hechos por sensor y hora + dimensiones) y KPI | Parquet | 05 |
| Catálogo | Nombre, esquema y ubicación de cada tabla | `lake/catalogo.duckdb` | 06 |

Usad los valores por defecto del generador: los recuentos deben coincidir con el Anexo A.

## Preguntas de reflexión

1. **Bronze.** ¿Qué habría pasado si hubierais cargado bronze directamente en la tabla PostgreSQL del Lab 2?
2. **Silver.** El generador dice que hubo 1.183 errores, pero en cuarentena hay 1.189 filas. ¿De dónde salen las 6 de más? ¿Por qué apartar los errores en lugar de borrarlos?
3. **Gold.** Con P1, P2 y P3, escribid en 4-5 líneas la recomendación al jefe de planta. ¿Qué haríais con la línea L2 y con el sensor S042? Justificad con datos.
4. **Medir.** (a) ¿Por qué bronze (A) y gold (C) no coinciden exactamente con silver (B)? (b) Si bronze ocupara 2,5 TB al año, ¿qué consultaríais en Athena y por qué?

Además, en la Parte 3 se compara la estrella dibujada en clase con la de
`consultas/20_silver_a_gold.sql`: grano, dimensiones y medidas.

## Rutas (elegir una tras la Parte 4)

| Ruta | Qué se hace además |
|---|---|
| Base | Responder con calma las cuatro reflexiones |
| Reto | Retos R1 a R4 (apartado 10 de la guía) |
| Caso propio | Borrador del hito H3 (apartado 11 de la guía) |

Retos: **R1** lecturas con firmware v1 y efecto de quitar el `COALESCE`;
**R2** si la vibración de L2 es de un turno concreto; **R3** nueva tabla
`kpi_turno`; **R4** silver particionado por (fecha, tipo).

## Evaluación

| Criterio | Puntos |
|---|---|
| C1 · Bronze explorado (reflexión 1) | 2 |
| C2 · Silver correcto y explicado (reflexión 2) | 3 |
| C3 · Estrella y negocio (reflexión 3) | 2 |
| C4 · Medidas (reflexión 4) | 2 |
| C5 · Transferencia: equivalencias con AWS, retos o caso propio | 1 |

Apto: 5 puntos o más y ningún criterio con 0.

## Entregable

Un PDF por pareja, para la semana siguiente a la sesión: tabla de resultados,
capturas de los scripts 04 y 07, las cuatro reflexiones y, si procede, la ruta
reto o caso propio. Cada estudiante responde además el ticket de salida.
