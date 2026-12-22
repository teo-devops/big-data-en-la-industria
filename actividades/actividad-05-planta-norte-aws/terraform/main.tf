data "aws_caller_identity" "actual" {}

locals {
  # El Learner Lab no deja crear roles: se usa el que ya existe.
  rol = "arn:aws:iam::${data.aws_caller_identity.actual.account_id}:role/LabRole"

  # Las mismas etiquetas que pone 01_subir_lago.py, para que no se pisen.
  etiquetas = {
    proyecto    = "planta-norte"
    propietario = var.propietario
    asignatura  = "big-data-industria"
  }

  # Cada crawler, con las rutas que cataloga.
  crawlers = {
    "planta-norte"       = ["silver/", "gold/"]
    "planta-stream"      = ["bronze/stream/"]
    "planta-stream-hora" = ["bronze/stream-hora/"]
  }
}

# --- Parte 1 · El lago ------------------------------------------------------

# Sin force_destroy: Terraform no borra el bucket mientras tenga datos.
resource "aws_s3_bucket" "lago" {
  bucket = var.bucket
}

resource "aws_s3_bucket_server_side_encryption_configuration" "lago" {
  bucket = aws_s3_bucket.lago.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_public_access_block" "lago" {
  bucket                  = aws_s3_bucket.lago.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# --- Parte 2 · Catálogo -----------------------------------------------------

resource "aws_glue_catalog_database" "planta" {
  name = "planta_norte"
}

# Crear un crawler no lo ejecuta ni cobra: se lanza con consola_aws.py.
resource "aws_glue_crawler" "crawler" {
  for_each = local.crawlers

  name          = each.key
  database_name = aws_glue_catalog_database.planta.name
  role          = local.rol

  dynamic "s3_target" {
    for_each = each.value
    content {
      path = "s3://${aws_s3_bucket.lago.bucket}/${s3_target.value}"
    }
  }
}

# --- Parte 4 · Streaming ----------------------------------------------------

resource "aws_kinesis_stream" "telemetria" {
  count = var.streaming ? 1 : 0

  name                      = "planta-telemetria"
  shard_count               = var.shards
  enforce_consumer_deletion = true

  stream_mode_details {
    stream_mode = "PROVISIONED"
  }
}

resource "aws_kinesis_firehose_delivery_stream" "bronze" {
  count = var.streaming ? 1 : 0

  name        = "planta-a-bronze"
  destination = "extended_s3"

  kinesis_source_configuration {
    kinesis_stream_arn = aws_kinesis_stream.telemetria[0].arn
    role_arn           = local.rol
  }

  extended_s3_configuration {
    role_arn            = local.rol
    bucket_arn          = aws_s3_bucket.lago.arn
    prefix              = var.por_hora ? "bronze/stream-hora/hora=!{timestamp:HH}/" : "bronze/stream/"
    error_output_prefix = "bronze/stream-errores/"
    buffering_size      = 1
    buffering_interval  = 60
  }
}
