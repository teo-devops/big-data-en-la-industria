"""Configuración común: conexión a DynamoDB Local sin cuenta de AWS."""
import os

import boto3

ENDPOINT = os.environ.get("DDB_ENDPOINT", "http://localhost:8000")
REGION = "eu-west-1"
TABLA = "Telemetria"
GSI_ALARMAS = "GSI_Alarmas"
FICHERO_DATOS = os.path.join(os.path.dirname(__file__), "..", "datos", "telemetria.jsonl")

# DynamoDB Local acepta cualquier credencial: estas son ficticias.
_CRED = dict(
    endpoint_url=ENDPOINT,
    region_name=REGION,
    aws_access_key_id="local",
    aws_secret_access_key="local",
)


def cliente():
    return boto3.client("dynamodb", **_CRED)


def recurso():
    return boto3.resource("dynamodb", **_CRED)


def cliente_streams():
    return boto3.client("dynamodbstreams", **_CRED)
