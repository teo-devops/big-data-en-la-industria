output "bucket" {
  value = aws_s3_bucket.lago.bucket
}

output "cobra_por_hora" {
  description = "Aviso de lo que sigue encendido"
  value       = var.streaming ? "SÍ: ${var.shards} shard(s) de Kinesis. Apágalo con: terraform apply" : "No"
}
