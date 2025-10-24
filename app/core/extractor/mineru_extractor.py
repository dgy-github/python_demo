import base64
import logging
from io import BytesIO

import requests

from app.core.extractor import Document
from app.core.extractor.extractor_base import BaseExtractor
from app.extensions.ext_storage import storage
from app.services.upload_file_service import UploadFileService

logger = logging.getLogger(__name__)


class MinerUExtractor(BaseExtractor):

    def __init__(
            self,
            tenant_id: str,
            user_id: str,
            mineru_api: str,
            db_session,
            file_path: str,
            return_images: bool = True
    ):
        """Initialize with file path."""
        self._tenant_id = tenant_id
        self._user_id = user_id
        self._mineru_api = mineru_api
        self._db_session = db_session
        self._file_path = file_path
        self._return_images = return_images

    def extract(self) -> list[Document]:
        data = {
            'return_images': self._return_images
        }
        file_stream = BytesIO(storage.load_once(self._file_path))
        files = [('files', (self._file_path, file_stream, 'application/pdf'))]

        response = requests.post(f"{self._mineru_api}/file_parse", data=data, files=files)
        response_json = response.json()
        logger.debug(f"MinerUExtractor: {response.status_code}, response: {response_json}")
        if response.status_code == 200:
            results = response_json.get("results")
            for filename, value in results.items():
                logger.info(f"MinerUExtractor load filename: {filename}")
                md_content = value.get("md_content")

                if self._return_images:
                    images = value.get("images")
                    for image_key, image_data in images.items():
                        if ',' in image_data:
                            base64_str = image_data.split(',')[1]
                        else:
                            base64_str = image_data
                        try:
                            # 将 Base64 转换为 bytes
                            image_bytes = base64.b64decode(base64_str)
                        except Exception as e:
                            logger.error(f"Base64 解码失败 image: {image_key} error: {e}")
                            continue
                        extension = image_key.split(".")[-1].lower()
                        _, image_url = UploadFileService.create_private(
                            session=self._db_session, storage=storage, tenant_id=self._tenant_id,
                            user_id=self._user_id, file_content=image_bytes, file_extension=extension,
                            folder=f"mineru_files/{filename}/images"
                        )
                        md_content = md_content.replace(f"![](images/{image_key})", f"![image]({image_url})")

                return [
                    Document(
                        page_content=md_content,
                        metadata={"source": self._file_path},
                    )
                ]
        else:
            raise RuntimeError(f"Error loading {self._file_path}")

        return []
