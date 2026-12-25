import os
import boto3
from botocore.config import Config

endpoint = os.environ["ENDPOINT"]
access_key = os.environ["ACCESS_KEY_ID"]
secret_key = os.environ["SECRET_ACCESS_KEY"]
bucket = os.environ["BUCKET"]
region = os.environ.get("REGION", "auto")

s3 = boto3.client(
    "s3",
    endpoint_url=endpoint,
    aws_access_key_id=access_key,
    aws_secret_access_key=secret_key,
    region_name=region,
    config=Config(
        signature_version="s3v4",
        s3={"addressing_style": "virtual"},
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
