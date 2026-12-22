variable "bucket" {
  description = "Nombre único del bucket, en minúsculas. Ejemplo: planta-norte-mgm-2612"
  type        = string

  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{1,61}[a-z0-9]$", var.bucket))
    error_message = "Usa de 3 a 63 caracteres: minúsculas, números y guiones."
  }
}

variable "propietario" {
  description = "Valor de la etiqueta propietario. Debe coincidir con --propietario de 01_subir_lago.py"
  type        = string
}

variable "region" {
  description = "Región del Learner Lab"
  type        = string
  default     = "us-east-1"

  validation {
    condition     = contains(["us-east-1", "us-west-2"], var.region)
    error_message = "El Learner Lab solo permite us-east-1 y us-west-2."
  }
}

# Apagado por defecto: el stream cobra por hora aunque no reciba datos.
variable "streaming" {
  description = "Crea Kinesis y Firehose. Con false se borran: es la limpieza de la parte 5"
  type        = bool
  default     = false
}

variable "por_hora" {
  description = "Ruta reto: Firehose escribe en bronze/stream-hora/hora=HH/"
  type        = bool
  default     = false
}

variable "shards" {
  description = "Carriles de Kinesis. Cada uno admite 1.000 registros/s"
  type        = number
  default     = 1
}
