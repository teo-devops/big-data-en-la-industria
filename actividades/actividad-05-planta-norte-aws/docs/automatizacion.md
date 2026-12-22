# El laboratorio con Terraform y Python

La guía crea los recursos a mano en la consola. Aquí se reparte así:

| Pieza | Quién la hace |
|---|---|
| Bucket, cifrado, etiquetas, base de datos, crawlers, Kinesis y Firehose | `terraform/` |
| Subir el lago y enviar lecturas | `scripts/` del kit |
| Lanzar crawlers y consultas, y medir lo escaneado | `consola_aws.py` |
| Capturas y crédito del Learner Lab | A mano, en la consola |

Terraform describe **qué recursos existen**. Los datos y las consultas son acciones,
y por eso siguen en Python.

**Comprobado:** `terraform validate` es correcto y las consultas se separan bien.
**Sin comprobar:** no se ha lanzado contra AWS. Si el Learner Lab deniega algún
permiso, crea ese recurso a mano con la guía.

## Preparar

Credenciales del Learner Lab en `~/.aws/credentials` y, desde esta actividad:

```bash
uv sync
cp terraform/terraform.tfvars.example terraform/terraform.tfvars   # pon tu bucket y tu nombre
uv run python scripts/00_comprobar_aws.py
terraform -chdir=terraform init
```

## Partes 1 a 3 · Lago, catálogo y consultas

```bash
terraform -chdir=terraform apply        # lee el plan antes de escribir «yes»
uv run python scripts/01_subir_lago.py --bucket <bucket> --propietario <nombre>
uv run python consola_aws.py crawler planta-norte
uv run python consola_aws.py athena athena/01_bronze_tabla.sql
uv run python consola_aws.py athena athena/02_preguntas_negocio.sql
uv run python consola_aws.py athena athena/03_medir.sql
```

`<bucket>` y `<nombre>` deben ser los mismos que en `terraform.tfvars`.

## Parte 4 · Streaming

Desde aquí se cobra por hora.

```bash
terraform -chdir=terraform apply -var streaming=true
uv run python scripts/02_productor_kinesis.py --minutos 10
# espera 1-5 minutos a que haya ficheros en bronze/stream/
uv run python consola_aws.py crawler planta-stream
uv run python consola_aws.py athena athena/04_streaming.sql
```

La última sentencia de `04_streaming.sql` crea la vista del reto R1.

## Ruta reto

Solo cuando `stream` ya cuente 30.000 lecturas ([por qué](ruta-reto.md)):

```bash
terraform -chdir=terraform apply -var streaming=true -var por_hora=true
uv run python scripts/02_productor_kinesis.py --minutos 10 --velocidad 30
# espera 1-5 minutos a que haya ficheros en bronze/stream-hora/hora=HH/
uv run python consola_aws.py crawler planta-stream-hora
uv run python consola_aws.py athena athena/05_reto.sql --hora <HH>
```

`<HH>` es la hora UTC de la carpeta que haya aparecido.

## Parte 5 · Limpieza

```bash
terraform -chdir=terraform apply        # sin -var: borra Kinesis y Firehose
```

El streaming está apagado por defecto: un `apply` sin opciones siempre deja la
cuenta sin nada que cobre por hora. Compruébalo en la consola y haz la captura.

- **No mezcles las dos limpiezas.** Si borras con `03_limpieza.py`, Terraform verá que
  falta el stream y lo volverá a crear en el siguiente `apply` con `streaming=true`.
- **El bucket se conserva** para el informe final. `terraform destroy` borraría el
  catálogo, y fallaría con el bucket mientras tenga datos.
- **Guarda `terraform.tfstate`** hasta acabar: sin él, Terraform no sabe qué ha creado.
  No se versiona porque lleva el número de cuenta.

## Capturas

Los recursos y las consultas aparecen en la consola igual que si se hicieran a mano.
Las de Athena, con sus datos escaneados, están en *Recent queries*.
