import boto3
from app.config import settings

s3 = boto3.client("s3", endpoint_url=settings.S3_ENDPOINT, aws_access_key_id=settings.S3_ACCESS_KEY, aws_secret_access_key=settings.S3_SECRET_KEY, region_name=settings.S3_REGION)

def upload_bytes(data: bytes, key: str, content_type: str = "application/octet-stream") -> str:
    s3.put_object(Bucket=settings.S3_BUCKET, Key=key, Body=data, ContentType=content_type)
    return f"s3://{settings.S3_BUCKET}/{key}"

def download_bytes(path: str) -> bytes:
    key = path.split(f"s3://{settings.S3_BUCKET}/", 1)[-1] if path.startswith("s3://") else path
    return s3.get_object(Bucket=settings.S3_BUCKET, Key=key)["Body"].read()

def delete_file(path: str) -> None:
    key = path.split(f"s3://{settings.S3_BUCKET}/", 1)[-1] if path.startswith("s3://") else path
    s3.delete_object(Bucket=settings.S3_BUCKET, Key=key)
