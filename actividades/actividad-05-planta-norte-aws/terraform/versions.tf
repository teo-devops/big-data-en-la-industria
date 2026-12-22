terraform {
  required_version = ">= 1.5"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

# Lee las credenciales del Learner Lab de ~/.aws/credentials, perfil [default].
provider "aws" {
  region = var.region

  default_tags {
    tags = local.etiquetas
  }
}
