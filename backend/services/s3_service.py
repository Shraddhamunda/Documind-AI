import os
import boto3
import uuid

from dotenv import load_dotenv

load_dotenv()

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.getenv("AWS_REGION")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")

required_settings = {
    "AWS_ACCESS_KEY_ID": AWS_ACCESS_KEY_ID,
    "AWS_SECRET_ACCESS_KEY": AWS_SECRET_ACCESS_KEY,
    "AWS_REGION": AWS_REGION,
    "S3_BUCKET_NAME": S3_BUCKET_NAME
}

missing = [key for key, value in required_settings.items() if not value]

if missing:
    raise RuntimeError(
        f"Missing AWS environment variables: {missing}"
    )

s3_client = boto3.client(
    "s3",
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY
)


def generate_upload_url(filename: str):

    object_key = f"documents/{uuid.uuid4()}-{filename}"

    upload_url = s3_client.generate_presigned_url(
        ClientMethod="put_object",
        Params={
            "Bucket": S3_BUCKET_NAME,
            "Key": object_key,
            "ContentType": "application/pdf"
        },
        ExpiresIn=300
    )

    return {
        "upload_url": upload_url,
        "object_key": object_key
    }


def download_file_from_s3(object_key: str, destination_path: str):

    s3_client.download_file(
        S3_BUCKET_NAME,
        object_key,
        destination_path
    )

    return destination_path

def delete_file_from_s3(object_key: str):
    s3_client.delete_object(
        Bucket=S3_BUCKET_NAME,
        Key=object_key
    )
