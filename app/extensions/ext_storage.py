import logging
from typing import Generator

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

from app.configs import app_config

logger = logging.getLogger(__name__)


class S3Storage:
    """S3协议的云存储"""

    def __init__(self):
        super().__init__()
        self.bucket_name = app_config.S3_BUCKET_NAME
        self.endpoint = app_config.S3_ENDPOINT
        if app_config.S3_USE_AWS_MANAGED_IAM:
            logger.info("Using AWS managed IAM role for S3")

            session = boto3.Session()
            region_name = app_config.S3_REGION
            self.client = session.client(service_name="s3", region_name=region_name)
        else:
            logger.info("Using ak and sk for S3")

            self.client = boto3.client(
                "s3",
                aws_secret_access_key=app_config.S3_SECRET_KEY,
                aws_access_key_id=app_config.S3_ACCESS_KEY,
                endpoint_url=app_config.S3_ENDPOINT,
                region_name=app_config.S3_REGION,
                config=Config(s3={"addressing_style": app_config.S3_ADDRESS_STYLE}),
            )
        # create bucket
        try:
            self.client.head_bucket(Bucket=self.bucket_name)
        except ClientError as e:
            # if bucket not exists, create it
            if e.response["Error"]["Code"] == "404":
                self.client.create_bucket(Bucket=self.bucket_name)
            # if bucket is not accessible, pass, maybe the bucket is existing but not accessible
            elif e.response["Error"]["Code"] == "403":
                pass
            else:
                # other error, raise exception
                raise

    def save(self, filename, data):
        self.client.put_object(Bucket=self.bucket_name, Key=filename, Body=data)

    def save_text(self, filename, data):
        self.client.put_object(Bucket=self.bucket_name, Key=filename, Body=data, ContentType="text/plain")

    def load_once(self, filename: str) -> bytes:
        try:
            data: bytes = self.client.get_object(Bucket=self.bucket_name, Key=filename)["Body"].read()
        except ClientError as ex:
            if ex.response["Error"]["Code"] == "NoSuchKey":
                raise FileNotFoundError("File not found")
            else:
                raise
        return data

    def load_stream(self, filename: str) -> Generator:
        try:
            response = self.client.get_object(Bucket=self.bucket_name, Key=filename)
            yield from response["Body"].iter_chunks()
        except ClientError as ex:
            if ex.response["Error"]["Code"] == "NoSuchKey":
                raise FileNotFoundError("file not found")
            elif "reached max retries" in str(ex):
                raise ValueError("please do not request the same file too frequently")
            else:
                raise

    def download(self, filename, target_filepath):
        self.client.download_file(self.bucket_name, filename, target_filepath)

    def exists(self, filename):
        try:
            self.client.head_object(Bucket=self.bucket_name, Key=filename)
            return True
        except Exception as e:
            logger.error(e)
            return False

    def delete(self, filename):
        self.client.delete_object(Bucket=self.bucket_name, Key=filename)

    def generate_presigned_url(self, filename: str) -> str:
        return self.client.generate_presigned_url(
            ClientMethod='get_object',
            Params={
                'Bucket': self.bucket_name,
                'Key': filename,
            },
            ExpiresIn=3600,
            HttpMethod='GET',
        )


storage = S3Storage()
