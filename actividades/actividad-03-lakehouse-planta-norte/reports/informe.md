# Informe · Lab 3, Lakehouse de la Planta Norte

Autor: Mateo Gil Martinez
Repositorio: [github.com/teo-devops/big-data-en-la-industria](https://github.com/teo-devops/big-data-en-la-industria) · [código de este laboratorio](https://github.com/teo-devops/big-data-en-la-industria/tree/main/actividades/actividad-03-lakehouse-planta-norte)
Fecha: 28/12/2026
Ruta elegida (base / reto / caso propio): base

## 1. Tabla de resultados

<!-- auto:resultados -->
| Medida | Mi valor |
|---|---|
| Líneas escritas en bronze | 1.447.055 |
| Tamaño de bronze (MB) y n.º de ficheros | 236,4 MB en 48 ficheros |
| Lecturas en cuarentena / duplicados eliminados | 1.189 / 7.061 |
| Lecturas válidas en silver | 1.438.805 |
| Tamaño de silver (MB) y n.º de ficheros | 7,3 MB en 10 ficheros |
| Reducción bronze → silver (×) | 32,5× |
| Tiempo de la consulta en bronze (s) | 0,217 s |
| Tiempo de la consulta en silver (s) y ficheros leídos | 0,005 s · ficheros: 1 |
| Tiempo de la consulta en gold (s) | 0,002 s |
<!-- /auto:resultados -->

## 2. Capturas

<!-- auto:capturas -->
**Script 04**

![Salida de 04_bronze_a_silver.py](capturas/04_bronze_a_silver.png)

**Script 07**

![Salida de 07_medir.py](capturas/07_medir.png)
<!-- /auto:capturas -->

## 3. Reflexiones

### Reflexión 1 · Bronze
<!-- BORRADOR: revisadlo y pasadlo a vuestras palabras antes de entregar -->

La carga habría fallado o, peor, habría entrado mal. La tabla `lectura` del Lab 2 tiene un esquema fijo (`sensor_id`, `ts`, `valor`, los tres obligatorios) y bronze no lo cumple:

- **Deriva de esquema.** 144.709 lecturas, el 10 % de 1.447.055, son de firmware v1: traen `id_sensor` en lugar de `sensor_id` y la fecha como número epoch. Sin adaptarlas, PostgreSQL las rechaza. Con un `COPY`, una sola fila inválida cancela la carga completa.
- **Valores vacíos.** Las 597 lecturas sin valor incumplen el `NOT NULL`.
- **Errores que sí entrarían.** Las 592 lecturas con -999 son números válidos para la base de datos y falsearían las medias. Los 7.067 reenvíos también entrarían, porque la tabla no tiene clave primaria.
- **Datos perdidos.** `ejes_mm_s`, `rpm` y `firmware` no tienen columna.

En el lago se guarda primero el JSON tal como llega y el esquema se aplica al leer (*schema-on-read*). Si mañana cambia una regla, se reprocesa desde bronze.

### Reflexión 2 · Silver y cuarentena
<!-- BORRADOR: revisadlo y pasadlo a vuestras palabras antes de entregar -->

Las 6 filas de más son **reenvíos de lecturas erróneas**. El generador cuenta 1.183 errores originales, pero la cuarentena se separa antes de eliminar duplicados y conserva también las copias. Lo he comprobado: hay 1.189 filas y solo 1.183 combinaciones distintas de sensor y fecha. Por eso silver elimina 7.061 duplicados y no 7.067: los otros 6 están en cuarentena. La suma cuadra: 1.447.055 = 1.189 + 7.061 + 1.438.805.

Los errores se apartan en lugar de borrarse por tres motivos: se puede auditar cuántos hay y por qué (597 vacíos y 592 con -999), un sensor que falla a menudo es una pista de avería, y si la regla estaba mal se pueden recuperar.

### Reflexión 3 · Recomendación al jefe de planta
<!-- BORRADOR: revisadlo y pasadlo a vuestras palabras antes de entregar -->

> **Asunto: revisar la línea L2 por la tarde y el sensor S042**
>
> He analizado los datos del 1 y el 2 de diciembre y hay dos problemas distintos.
>
> **Línea L2:** sus 9.272 alarmas de vibración ocurrieron todas en el turno de tarde, los dos días. La vibración media sube de 3,2 a 6,2 mm/s y afecta a los 40 sensores de vibración de la línea, así que no parece un sensor averiado. Recomiendo inspeccionarla hoy a las 14:00 y comparar qué cambia en ese turno: producto, velocidad o carga.
>
> **Sensor S042 (línea L1):** el día 1 no dio ninguna alarma. El día 2 su media horaria subió casi sin pausa de 72,0 °C a 92,6 °C, quedó por encima del umbral de 85 °C desde las 15:00 y acabó con 60 alarmas en 60 lecturas. Recomiendo contrastar la medida con otra sonda y revisar el equipo de inmediato; si la temperatura es real, habría que pararlo.
>
> Son solo dos días de datos: muestran dónde y cuándo, pero no la causa.

### Reflexión 4 · Medidas y coste
<!-- BORRADOR: revisadlo y pasadlo a vuestras palabras antes de entregar -->

**(a)** Las diferencias son de 0,01 °C y tienen causas distintas:

- **Bronze (A)** conserva los reenvíos, así que algunas lecturas cuentan dos veces en la media.
- **Gold (C)** calcula una media de medias: primero la de cada sensor en la hora, redondeada a 3 decimales, y después la de la línea. Todos los sensores pesan igual aunque uno tenga 58 lecturas y otro 60. Para que fuera exacta habría que guardar la suma y el número de lecturas.

**(b)** Consultaría **gold** para el cuadro de mando y **silver** para análisis nuevos; bronze, solo para reprocesar. Athena cobra por datos escaneados, y con JSON hay que leerlo todo:

- **Bronze:** 2,5 TB en cada consulta, si no se filtra por fecha de llegada.
- **Silver:** con la reducción medida (32,5×), unos 77 GB en total. Al filtrar por un día y una línea se leería una partición de unos 42 MB.
- **Gold:** todavía menos, porque ya está agregado.

En mi prueba, la misma pregunta leyó 48 ficheros y tardó 0,217 s en bronze, frente a 1 fichero y 0,005 s en silver y 0,002 s en gold.

## 4. Equivalencias con AWS
<!-- BORRADOR: revisadlo y pasadlo a vuestras palabras antes de entregar -->

| En la laptop | En AWS | ¿Qué cambia en producción? |
|---|---|---|
| Carpetas `lake/bronze`, `lake/silver` y `lake/gold` | Prefijos de un bucket de Amazon S3 | El almacenamiento se replica en varias zonas y se paga por GB y por petición. Los permisos se dan por prefijo con IAM: los analistas leen gold y silver, y solo el proceso de carga escribe en bronze |
| `02_generar_bronze.py` | Amazon Data Firehose entregando JSON en S3 | Los datos llegan de forma continua. Firehose cierra cada fichero por tamaño o por tiempo (15 minutos como máximo), así que habría varios por hora y no uno. Puede entregar repetidos: la deduplicación de silver sigue siendo necesaria |
| `10_bronze_a_silver.sql` | Job de AWS Glue o `CREATE TABLE AS SELECT` en Amazon Athena | Se programa y procesa solo lo nuevo, no todo bronze cada vez. Glue cobra por tiempo de cálculo; Athena, por datos leídos |
| `lake/catalogo.duckdb` | AWS Glue Data Catalog | Lo comparten Athena, Glue y otros motores. Hay que registrar las particiones nuevas (o usar *partition projection*); si no, Athena no las ve |
| DuckDB | Amazon Athena (motor Trino) | No hay servidor que mantener y se paga por datos escaneados, no por segundos. Parquet y la partición por fecha y línea, que aquí ahorran tiempo, allí también ahorran dinero |

## 5. Ruta reto
<!-- opcional -->

### R1 · Firmware v1

### R2 · El turno de L2

### R3 · Tabla `kpi_turno`

### R4 · Otra partición

## 6. Ruta caso propio
<!-- opcional -->

| Pregunta | Planta Norte (referencia) | Nuestro caso |
|---|---|---|
| ¿Qué llega a bronze, de dónde y en qué formato? | JSON de 500 sensores vía Firehose, un fichero por hora | |
| ¿Qué problemas de calidad esperáis? | Deriva de esquema, duplicados, -999, nulos | |
| ¿Cómo particionáis silver y por qué? | Por fecha y línea: son los filtros habituales | |
| ¿Qué pregunta de negocio responde gold? | Alarmas por línea y turno; degradación de sensores | |
| ¿Cuál es el grano de la tabla de hechos? | Un sensor durante una hora | |
| ¿Qué dimensiones necesitáis? | Sensor (del MES) y tiempo (con turno) | |

## 7. Ticket de salida (individual, se responde en el campus)
<!-- no-pdf -->

1. Qué guardarías en cada zona en tu caso.
2. Por qué columna particionarías tu tabla principal.
3. Cuál es el grano de tu tabla de hechos.
