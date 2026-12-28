# Informe · Lab 5, La Planta Norte en AWS

Autor: Mateo Gil Martinez
Repositorio: [github.com/teo-devops/big-data-en-la-industria](https://github.com/teo-devops/big-data-en-la-industria) · [código de este laboratorio](https://github.com/teo-devops/big-data-en-la-industria/tree/main/actividades/actividad-05-planta-norte-aws)
Fecha:
Ruta elegida (reto / caso propio): reto

## 1. El lago en S3

| Zona | Ficheros | Tamaño en S3 | Tamaño en local |
|---|---|---|---|
| Bronze | | | 236,4 MB |
| Silver | | | 7,3 MB |
| Gold | | | 0,25 MB |

| Propiedad del bucket | Valor |
|---|---|
| Cifrado predeterminado | |
| Etiquetas | |

![Prefijos del bucket](capturas/01_bucket.png)

![Cifrado y etiquetas](capturas/02_cifrado_etiquetas.png)

## 2. Catálogo con AWS Glue

![Tablas de planta_norte](capturas/03_catalogo.png)

![Esquema y particiones de telemetria](capturas/04_telemetria_particiones.png)

### Reflexión 1 · Qué guarda el catálogo
<!-- BORRADOR: revísalo y pásalo a tus palabras antes de entregar -->

El catálogo guarda **metadatos**: el nombre de cada tabla, sus columnas y tipos, el formato, la ruta en S3 y la lista de particiones. Los datos siguen en S3. Athena consulta el catálogo para saber qué ficheros leer y cómo interpretarlos.

Si alguien subiera un Parquet con otro esquema y nadie relanzara el crawler, Athena seguiría usando el esquema antiguo:

- **Columna nueva:** no se vería, aunque estuviera en el fichero.
- **Columna renombrada o eliminada:** saldría vacía (`NULL`) en esas filas, sin ningún error. Es el caso más peligroso, porque las medias y los recuentos cambian en silencio.
- **Tipo incompatible:** la consulta fallaría al leer ese fichero.
- **Partición nueva** (otra fecha o línea): sus datos no aparecerían hasta registrarla.

Lo evitaría validando el esquema antes de escribir en silver y relanzando el crawler después de cada carga.

## 3. Consultas en Athena

| Comprobación | En local | En Athena |
|---|---|---|
| Líneas en bronze | 1.447.055 | |
| P1 · Línea y turno con más alarmas | L2 tarde, 9.276 | |
| P2 · Sensor con más alarmas | S042, 535 | |
| P3 · Media de S042 a las 23 h del 2/12 | 92,646 °C | |

| Consulta | Tiempo | Datos escaneados | Coste aprox. (5 USD/TB) |
|---|---|---|---|
| A · Bronze (JSON) | | | |
| B · Silver (Parquet + poda) | | | |
| C · Gold (KPI) | | | |

![Consulta A sobre bronze](capturas/05_athena_bronze.png)

![Consulta B sobre silver](capturas/06_athena_silver.png)

![Consulta C sobre gold](capturas/07_athena_gold.png)

### Reflexión 2 · Coste mensual por capa
<!-- BORRADOR: revísalo y pásalo a tus palabras antes de entregar -->

Son 200 consultas al día durante 30 días: 6.000 al mes. Athena cobra 5 USD/TB, con un mínimo de 10 MB por consulta. Coste mensual = MB cobrados × 6.000 ÷ 1.000.000 × 5.

| Consulta | MB escaneados | MB cobrados | Coste al mes (USD) |
|---|---|---|---|
| A · Bronze | | | |
| B · Silver | | | |
| C · Gold | | | |

Para el cuadro de mando consultaría **gold**. Ya tiene la media y las alarmas por línea y hora, así que responde sin recalcular nada y todos ven las mismas cifras.

Con tan pocos datos, silver y gold cuestan lo mismo, porque ambas quedan por debajo del mínimo de 10 MB. La diferencia aparece al crecer: bronze se lee entero en cada consulta y su coste aumenta con el histórico, mientras que silver solo lee la partición del día y la línea. Bronze lo dejaría para reprocesar.

## 4. Streaming gestionado

| Medida | Valor |
|---|---|
| Lecturas enviadas | |
| Rechazos reintentados | |
| Lecturas contadas en Athena | |

![Ficheros de Firehose en S3](capturas/08_stream_s3.png)

![Recuento del streaming en Athena](capturas/09_stream_athena.png)

### Reflexión 3 · Reenvíos y duplicados
<!-- BORRADOR: revísalo y pásalo a tus palabras antes de entregar -->

Las lecturas reenviadas **quedarían duplicadas en bronze**. En el Lab 4, repetir un bloque sobrescribía el mismo fichero. Firehose crea un fichero nuevo en cada entrega, y ni Kinesis ni Firehose comprueban si una lectura ya había llegado. Los recuentos y las alarmas saldrían inflados.

Las eliminaría **al pasar de bronze a silver**, dejando una sola fila por `sensor_id` y `ts`, como en el Lab 3, donde se quitaron 7.061. Bronze conservaría todo lo recibido, para poder auditar y reprocesar. No lo haría en Firehose: solo ve el bloque que está entregando y no sabe qué se entregó antes.

El detector de alertas también tiene que descartar repetidas dentro de cada ventana, porque no puede esperar a silver.

## 5. Coste y limpieza

| Medida | Valor |
|---|---|
| Crédito al empezar | |
| Crédito al terminar | |
| Estimación del Lab 4 | ≈ 230 USD al mes, para 500 lecturas/s de forma continua |

![Kinesis y Firehose sin recursos](capturas/10_limpieza.png)

### Reflexión 4 · Un shard olvidado
<!-- BORRADOR: revísalo y pásalo a tus palabras antes de entregar -->

Un shard aprovisionado cuesta 0,015 USD por hora en `us-east-1`, reciba datos o no: 0,015 × 730 horas ≈ **11 USD al mes**. Firehose, en cambio, cobra por los datos que procesa, así que parado no cuesta nada.

- **AWS Budgets** me habría avisado por correo al pasar de un importe. Tendría que ser bajo, por ejemplo 5 USD: con uno de 50 no habría saltado. Además, los datos de gasto llegan con horas de retraso.
- **Una alarma de CloudWatch** sobre los registros recibidos avisaría antes: si el stream pasa una hora sin recibir nada, está encendido para nada.
- **Las etiquetas** no avisan, pero permiten saber de qué proyecto y de quién es el gasto.

Lo mejor es no depender del aviso y que la limpieza forme parte del trabajo.

## 6. Ruta reto

### R1 · Vista de alarmas por línea y turno

![Vista v_alarmas_linea_turno](capturas/11_reto_vista.png)

Qué he observado:

### R2 · Particiones por hora

| Consulta sobre `stream_hora` | Lecturas | Datos escaneados |
|---|---|---|
| Hora con datos | | |
| Hora sin datos | | |

![Consulta con partición por hora](capturas/12_reto_particiones.png)

Qué he observado:

### R3 · Rechazos a ×30

| Medida | ×10 | ×30 |
|---|---|---|
| Lecturas enviadas | | |
| Rechazos reintentados | | |
| Lecturas contadas en Athena | | |

![Salida del productor a ×30](capturas/13_reto_rechazos.png)

Qué he observado:
