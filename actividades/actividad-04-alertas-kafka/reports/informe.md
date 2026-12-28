# Informe · Lab 4, Alertas en tiempo real con Kafka

Autor: Mateo Gil Martinez
Repositorio: [github.com/teo-devops/big-data-en-la-industria](https://github.com/teo-devops/big-data-en-la-industria) · [código de este laboratorio](https://github.com/teo-devops/big-data-en-la-industria/tree/main/actividades/actividad-04-alertas-kafka)
Fecha: 28/12/2026
Ruta elegida (base / reto / caso propio): base y caso propio (Planta Norte)

## 1. Tabla de resultados

<!-- auto:resultados -->
| Medida | Mi valor |
|---|---|
| Modo de trabajo | Kafka |
| Lecturas enviadas / duplicadas / retrasadas | 120.613 / 613 / 2.343 |
| Detector: procesadas / duplicadas / tardías descartadas | 119.388 / 610 / 554 (y 61 con error) |
| Alertas publicadas y hora de la primera de L2 y de S042 | 83 · L2 a las 14:00 · S042 a las 14:06 |
| Offsets finales de las 5 particiones | 23.648 · 24.837 · 19.776 · 22.927 · 29.425 |
| Ficheros en bronze y sobrescritos tras la caída | 25 en total; 23 al relanzar, 1 sobrescrito |
| Reproceso: ¿mismo resultado? Tardías con --retraso 0 | Sí · 1.230 |
<!-- /auto:resultados -->

## 2. Capturas

<!-- auto:capturas -->
**Resumen del detector (2.3)**

![Salida de 04_alertas.py](capturas/04_alertas.png)

**Reproceso con la misma regla (4.1)**

![Salida de 06_reprocesar.py](capturas/06_reprocesar.png)
<!-- /auto:capturas -->

## 3. Reflexiones

### Topics, particiones y lag
<!-- BORRADOR: revisadlo y pasadlo a vuestras palabras antes de entregar -->

El topic `telemetria` guarda 120.613 lecturas en 5 particiones, con offsets finales 23.648, 24.837, 19.776, 22.927 y 29.425. No son iguales porque la partición se elige con el hash del `sensor_id`: cada sensor va siempre a la misma, lo que conserva su orden, pero a unas les tocan más sensores que a otras.

El lag es lo que le falta por leer a un grupo. Tras el directo, `detector-alertas` tenía lag 0. En cambio, después de la caída, `escritor-lago` seguía en el offset 0 de la partición 2, con lag 19.776, aunque ya había escrito su primer fichero. Cada grupo avanza por su cuenta sobre el mismo log.

### Reflexión 1 · Tardías y duplicadas
<!-- BORRADOR: revisadlo y pasadlo a vuestras palabras antes de entregar -->

**Tardías.** Llegar con retraso no es lo mismo que llegar tarde a la ventana. Los retrasos van de 5 a 60 s, y cada ventana de un minuto se mantiene abierta hasta que la marca de agua, que va 20 s por detrás, supera su final. La mayoría de las 2.343 lecturas retrasadas llegó con su parte aún abierto y se contó con normalidad. Solo 554 llegaron con el parte ya cerrado.

**Duplicadas.** Faltan 3 de los 613 reenvíos porque el detector comprueba primero si hay error, después si es tardía y por último si está repetida. Uno era la copia de una lectura con -999 (por eso hay 61 errores y no 60) y los otros 2 se contaron como tardías.

La suma cuadra: 119.388 + 610 + 554 + 61 = 120.613.

### Reflexión 2 · Caída e idempotencia
<!-- BORRADOR: revisadlo y pasadlo a vuestras palabras antes de entregar -->

El escritor se cayó tras escribir el tercer fichero (partición 2, offsets 0 a 4.999) y antes de confirmar el offset. Al relanzarlo, volvió a leer ese bloque y sobrescribió el mismo fichero. Resultado: 25 ficheros, 1 sobrescrito y ningún duplicado.

**(a) Con la hora de escritura en el nombre,** el segundo intento habría creado otro fichero y habría 5.000 lecturas repetidas en bronze. La entrega seguiría siendo *al menos una vez*, pero la escritura ya no sería idempotente.

**(b) Confirmando antes de escribir,** Kafka daría el bloque por leído y, tras la caída, nadie lo volvería a pedir: se perderían 5.000 lecturas. Es la semántica *como máximo una vez*.

Confirmar después y escribir de forma idempotente da, en la práctica, el efecto de *exactamente una vez* en el lago.

### Reflexión 3 · Qué regla elegir
<!-- BORRADOR: revisadlo y pasadlo a vuestras palabras antes de entregar -->

| Regla | Tardías | Alertas (línea L2 · sensor L1 · sensor L2 · línea L1) | Primer aviso de L2 (hora de planta) |
|---|---|---|---|
| **60 s, retraso 20 s** | **554** | **30 · 22 · 31 · 0** | **≈ 14:01:20** |
| 60 s, retraso 0 | 1.230 | 30 · 22 · 31 · 0 | ≈ 14:01:00 |
| 60 s, retraso 60 s | 0 | 30 · 22 · 29 · 0 | ≈ 14:02:00 |
| 300 s, retraso 20 s | 87 | 6 · 5 · 0 · 5 | ≈ 14:05:20 |

Me quedaría con **ventanas de 60 s y 20 s de retraso**. No esperar nada solo adelanta el aviso 20 s y descarta más del doble de lecturas. Esperar 60 s evita las tardías, pero retrasa todos los avisos sin detectar ningún problema nuevo. Las ventanas de 5 minutos avisan de L2 cuatro minutos más tarde y, al promediar más lecturas, dejan de señalar sensores concretos de esa línea.

**La alerta de línea en L1 es engañosa.** La regla salta con 10 o más alarmas del mismo tipo en la ventana. S042 envía una lectura cada 10 s: como mucho 6 por minuto, pero hasta 30 en 5 minutos. Él solo supera el límite y parece que falla toda la línea. Si se alarga la ventana, hay que subir también ese umbral o exigir varios sensores distintos.

### Reflexión 4 · Reintentos del orquestador
<!-- BORRADOR: revisadlo y pasadlo a vuestras palabras antes de entregar -->

En mi ejecución `silver_a_gold` falló una vez, se reintentó a los 2 s y el DAG terminó bien. No pasó nada porque cada tarea **reescribe** su salida completa.

Si `bronze_a_silver` **añadiera** filas, un reintento después de haber escrito duplicaría datos. L2 pasaría de 1.698 a 3.396 alarmas en la tarde del 3 de diciembre, y el DAG seguiría marcando «completado». Es un error silencioso, peor que un fallo visible.

Por eso las tareas de un DAG deben ser idempotentes: el orquestador no sabe si la tarea falló antes o después de escribir, así que repetirla tiene que dejar el mismo resultado que ejecutarla una vez.

## 4. Coste mensual estimado (bloque 2)
<!-- BORRADOR: revisadlo y pasadlo a vuestras palabras antes de entregar -->

Región de Irlanda (`eu-west-1`), en dólares y sin impuestos. Precios de las listas públicas de AWS de diciembre de 2026, con 730 horas al mes.

| Servicio | Configuración | Coste mensual |
|---|---|---|
| Kinesis Data Streams | 1 shard aprovisionado (12,41) + 1.296 millones de escrituras (21,38) | 33,79 |
| Amazon Data Firehose | 1.296 millones de registros, cobrados a 5 KB cada uno (≈ 6.180 GB) | 191,57 |
| Amazon S3 Standard | 184 GB de bronze + 6 GB de silver, primer mes | 4,37 |
| Amazon Athena (gold) | 6.000 consultas, con el mínimo de 10 MB cada una | 0,29 |
| **Total con Athena sobre gold** | — | **≈ 230** |
| Amazon Athena (bronze, comparación) | 36,87 TB escaneados | 184,35 |
| **Total con Athena sobre bronze** | — | **≈ 414** |

- **El servicio que más pesa es Firehose**, por el tamaño de los mensajes. Son 184 GB reales, que costarían unos 5,70, pero AWS redondea cada registro de 142 bytes a 5 KB. Agrupar varias lecturas en cada registro antes de enviarlas reduciría mucho ese coste.
- **Consultar bronze en lugar de gold** añade unos 184 dólares al mes: el total sube un 80 %.
- S3 crece cada mes, porque los datos se acumulan. No se incluyen las peticiones a S3.

## 5. Equivalencias con AWS

| En la laptop | En AWS | Qué cambia |
|---|---|---|
| Kafka en Docker | Amazon MSK o Kinesis Data Streams | Réplicas en varias zonas; aquí un solo nodo sin réplica |
| `04_alertas.py` | Managed Service for Apache Flink | Guarda el estado de las ventanas; mi detector lo pierde si se cae |
| `05_al_lago.py` | Amazon Data Firehose | Agrupa por tamaño o tiempo y entrega en S3 sin código propio |
| `07_orquestar.py` | Step Functions o MWAA (Airflow) | Programación, historial y avisos de fallo |

## 6. Ruta caso propio: borrador del H4
<!-- opcional -->
<!-- BORRADOR: revisadlo y pasadlo a vuestras palabras antes de entregar -->

Mi caso es la Planta Norte: 5 líneas y 500 sensores de temperatura, vibración y presión, con una lectura por segundo cada uno. El laboratorio simuló una lectura cada 10 s; aquí diseño para el ritmo real, 500 lecturas/s.

| Decisión | Planta Norte (referencia) | Mi caso |
|---|---|---|
| ¿Qué necesita reacción en segundos? | Sobrecalentamiento y vibración anómala | Un equipo que se sobrecalienta (S042, L1) y una línea que vibra de forma anómala (L2 por la tarde). Avisan a mantenimiento y al jefe de turno. Los KPI de gold pueden esperar al proceso por lotes |
| Topics, clave y n.º de particiones | telemetria · sensor_id · 5 | `telemetria`, clave `sensor_id`, 5 particiones en Kafka: conserva el orden de cada sensor y admite hasta 5 consumidores por grupo. En Kinesis basta 1 shard, con la misma clave. `alertas`, clave `linea`, 1 partición: hay muy pocos mensajes |
| Ventana y retraso permitido | 1 minuto · 20 s | 1 minuto y 20 s. Primer aviso de L2 hacia las 14:01:20, con 554 tardías de 120.613 lecturas (0,5 %). Sin retraso serían 1.230 |
| Garantía de entrega | Al menos una vez + escritura idempotente | Al menos una vez. En el laboratorio, el nombre del fichero (partición y offsets) evita duplicados en el lago. Firehose no ofrece eso y puede repetir registros: los elimina silver por sensor y fecha. En las alertas, un identificador (regla, línea o sensor, tipo y ventana) evita avisar dos veces |
| ¿Qué va al lago y cada cuánto? | Todo, en bloques de 5.000 lecturas | Todo, también tardías, repetidas y errores: silver los trata después. Con Firehose, un fichero cada 5 minutos: unas 150.000 lecturas y 21 MB, en lugar de muchos ficheros pequeños |
| ¿Qué servicio de AWS usaríais en cada pieza? | MSK o Kinesis · Managed Flink · Firehose · S3 | Kinesis Data Streams (bus), Managed Flink (detector), Amazon SNS (avisos), Firehose y S3 (lago), Step Functions (lotes) y Athena (consultas) |

**Qué cambiaría respecto al laboratorio**

- **Regla de línea.** Pide 10 lecturas en alarma por minuto. A una lectura por segundo, un solo sensor averiado genera hasta 60 y parecería que falla toda la línea. Exigiría varios sensores distintos en alarma; el número se ajustaría con datos históricos.
- **Avisos repetidos.** El detector publicó 83 alertas en 30 minutos para dos problemas. Enviaría un aviso al abrirse la incidencia y otro al cerrarse, no uno por minuto.
- **Particiones sin datos.** La marca de agua es la mínima de las 5 particiones: si una deja de recibir lecturas, no se cierra ninguna ventana. Flink permite marcar esa partición como inactiva. Además, un sensor callado debería generar su propia alerta.
- **Caída del detector.** El mío guarda las ventanas en memoria y las pierde si se cae. Flink las recupera con *checkpoints*.

**Por qué Kinesis y no MSK.** El caudal es pequeño (500 registros/s y 69,5 KB/s) y cabe en 1 shard, que admite 1.000 registros/s. No hay que dimensionar brokers. MSK interesaría si la planta ya usara Kafka. Con un solo shard no hay margen para que se duplique el número de sensores: habría que añadir otro (unos 12 dólares más al mes).

**Coste.** Los ≈ 230 dólares al mes del apartado 4 no incluyen Managed Flink, SNS ni Step Functions, que habría que sumar.

## 7. Ruta reto
<!-- opcional -->

### R1 · Dos detectores

### R2 · Esperar más

### R3 · Ventanas largas

### R4 · Regla nueva
