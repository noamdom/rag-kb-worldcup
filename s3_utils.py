import os
import boto3
from dotenv import load_dotenv

load_dotenv()


def upload_to_s3(file_obj, filename: str) -> None:
    s3 = boto3.client(
        "s3",
        region_name=os.getenv("AWS_REGION"),
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    )
    prefix = os.getenv("S3_PREFIX", "").strip("/")
    key = f"{prefix}/{filename}" if prefix else filename
    s3.upload_fileobj(file_obj, os.getenv("S3_BUCKET"), key)
