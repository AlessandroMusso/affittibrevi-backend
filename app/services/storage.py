import os
import boto3
from botocore.config import Config
from app.config import settings

endpoint = os.getenv("ENDPOINT") or os.getenv("S3_ENDPOINT") or getattr(settings, "S3_ENDPOINT", "")
access_key = os.getenv("ACCESS_KEY_ID") or os.getenv("S3_ACCESS_KEY") or getattr(settings, "S3_ACCESS_KEY", "")
secret_key = os.getenv("SECRET_ACCESS_KEY") or os.getenv("S3_SECRET_KEY") or getattr(settings, "S3_SECRET_KEY", "")
bucket = os.getenv("BUCKET") or os.getenv("S3_BUCKET") or getattr(settings, "S3_BUCKET", "")
region = os.getenv("REGION") or os.getenv("S3_REGION") or getattr(settings, "S3_REGION", "auto")

s3 = boto3.client(
    "s3",
    endpoint_url=endpoint or None,
    aws_access_key_id=access_key,
    aws_secret_access_key=secret_key,
    region_name=region or "auto",
    config=Config(s3={"addressing_style": "path"}),
)


def upload_bytes(data: bytes, key: str, content_type: str = "application/octet-stream") -> str:
    s3.put_object(Bucket=bucket, Key=key, Body=data, ContentType=content_type)
    return f"s3://{bucket}/{key}"


def download_bytes(path: str) -> bytes:
    key = path.split(f"s3://{bucket}/", 1)[-1] if path.startswith("s3://") else path
    return s3.get_object(Bucket=bucket, Key=key)["Body"].read()


def delete_file(path: str) -> None:
    key = path.split(f"s3://{bucket}/", 1)[-1] if path.startswith("s3://") else path
    s3.delete_object(Bucket=bucket, Key=key)
