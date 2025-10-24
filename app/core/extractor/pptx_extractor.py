import logging
from io import BytesIO

import requests

from app.core.extractor.extractor_base import BaseExtractor
from app.core.extractor import Document
from app.extensions.ext_storage import storage

logger = logging.getLogger(__name__)


class PptxExtractor(BaseExtractor):

    def __init__(self, endpoint: str, file_path: str):
        """Initialize with file path."""
        self._file_path = file_path
        self._endpoint = endpoint

    def extract(self) -> list[Document]:
        file_stream = BytesIO(storage.load_once(self._file_path))
        files = [('file', (self._file_path, file_stream,
                           'application/vnd.openxmlformats-officedocument.presentationml.presentation'))]

        response = requests.post(f"{self._endpoint}/n-rag/api/pptx-reader", files=files)
        response_json = response.json()

        logger.debug(f"PptxExtractor: {response.status_code}, response: {response_json}")
        if response.status_code == 200:
            return [Document(page_content=item.get("page_content")) for item in response_json]

        return []
