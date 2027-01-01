
import os

import boto3
from botocore.config import Config
from dotenv import load_dotenv

load_dotenv()


def get_storage_client():
    """Create a Neon S3-compatible storage client."""

    required_vars = [
        "AWS_ENDPOINT_URL_S3",
        "AWS_ACCESS_KEY_ID",
        "AWS_SECRET_ACCESS_KEY",
        "AWS_REGION",
    ]

    missing = [
        var for var in required_vars
        if not os.getenv(var)
    ]

    if missing:
        raise RuntimeError(
            f"Missing environment variables: {missing}"
        )

    return boto3.client(
        "s3",
        endpoint_url=os.getenv("AWS_ENDPOINT_URL_S3"),
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
        region_name=os.getenv("AWS_REGION"),
        config=Config(
            signature_version="s3v4",
            s3={"addressing_style": "path"},
            connect_timeout=15,
            read_timeout=30,
        ),
    )


def test_connection():
    """Test storage connectivity and list buckets."""

    client = get_storage_client()

    response = client.list_buckets()
    buckets = response.get("Buckets", [])

    print("Neon Object Storage connection successful!")
    print(f"Total buckets: {len(buckets)}")

    print("\nAvailable buckets:")

    for bucket in buckets:
        print(f" - {bucket['Name']}")


if __name__ == "__main__":
    test_connection()

def upload_file(local_path, bucket, object_key):
    """Upload a local file to Neon S3-compatible object storage."""
    client = get_storage_client()
    client.upload_file(local_path, bucket, object_key)
    print(f"Uploaded: {local_path} -> s3://{bucket}/{object_key}")
