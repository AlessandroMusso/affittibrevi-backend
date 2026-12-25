import os
import boto3
from botocore.config import Config

endpoint = os.environ.get("ENDPOINT") or os.environ.get("S3_ENDPOINT") or None
access_key = os.environ.get("ACCESS_KEY_ID") or os.environ.get("S3_ACCESS_KEY")
secret_key = os.environ.get("SECRET_ACCESS_KEY") or os.environ.get("S3_SECRET_KEY")
bucket = os.environ.get("BUCKET") or os.environ.get("S3_BUCKET")
region = os.environ.get("REGION") or os.environ.get("S3_REGION") or "auto"

s3 = boto3.client(
    "s3",
    endpoint_url=endpoint,  # None se vuoto, non ""
    aws_access_key_id=access_key,
    aws_secret_access_key=secret_key,
    region_name=region,
    config=Config(
        signature_version="s3v4",
        s3={"addressing_style": "path"},  # Railway richiede path style [citation:5]
    ),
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
