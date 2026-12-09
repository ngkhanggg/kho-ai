import logging
from os import getenv

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

logger = logging.getLogger(__name__)


def presign_product_image(object_key: str | None) -> str | None:
    bucket = getenv("KHOAI_IMAGE_BUCKET")
    if not bucket or not object_key:
        return None

    try:
        s3 = boto3.client("s3", config=Config(signature_version="s3v4"))
        return s3.generate_presigned_url(
            ClientMethod="get_object",
            Params={"Bucket": bucket, "Key": object_key},
            ExpiresIn=300,
        )
    except (BotoCoreError, ClientError):
        logger.warning("Could not sign product image URL", exc_info=True)
        return None
