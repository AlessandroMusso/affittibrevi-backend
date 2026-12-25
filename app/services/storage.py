import os
import boto3
from app.config import settings

# Legge direttamente le variabili Railway, con fallback ai nomi S3_*
endpoint = os.getenv("ENDPOINT") or os.getenv("S3_ENDPOINT") or settings.S3_ENDPOINT
access_key = os.getenv("ACCESS_KEY_ID") or os.getenv("S3_ACCESS_KEY") or settings.S3_ACCESS_KEY
secret_key = os.getenv("SECRET_ACCESS_KEY") or os.getenv("S3_SECRET_KEY") or settings.S3_SECRET_KEY
bucket = os.getenv("BUCKET") or os.getenv("S3_BUCKET") or settings.S3_BUCKET
region = os.getenv("REGION") or os.getenv("S3_REGION") or settings.S3_REGION

s3 = boto3.client(
    "s3",
    endpoint_url=endpoint or None,
    aws_access_key_id=access_key,
    aws_secret_access_key=secret_key,
    region_name=region or "auto",
)
