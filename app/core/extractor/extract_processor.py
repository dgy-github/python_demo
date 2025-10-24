import json
import os
import tempfile

from app.configs import app_config
from app.core.extractor import Document
from app.core.extractor.csv_extractor import CSVExtractor
from app.core.extractor.excel_extractor import ExcelExtractor
from app.core.extractor.html_extractor import HtmlExtractor
from app.core.extractor.markdown_extractor import MarkdownExtractor
from app.core.extractor.mineru_extractor import MinerUExtractor
from app.core.extractor.pdf_extractor import PdfExtractor
from app.core.extractor.pptx_extractor import PptxExtractor
from app.core.extractor.text_extractor import TextExtractor
from app.core.extractor.word_extractor import WordExtractor
from app.core.extractor.xml_extractor import XmlExtractor
from app.extensions.ext_storage import storage

from app.models import UploadFile



class ExtractProcessor:

    @classmethod
    def extract(
            cls,
            upload_file: UploadFile,
            **kwargs
    ) -> list[Document]:
        file_extension = upload_file.extension.lower()
        if file_extension == "pdf" and kwargs.get("mineru", False):
            tenant_id = kwargs.get("tenant_id")
            user_id = kwargs.get("user_id")
            db_session = kwargs.get("db_session")
            return_images = kwargs.get("return_images", True)
            mineru_api = f"{app_config.MINERU_HOST}:{app_config.MINERU_API_PORT}"
            extractor = MinerUExtractor(tenant_id, user_id, mineru_api, db_session, upload_file.key, return_images)
            return extractor.extract()

        if file_extension == "pptx":
            extractor = PptxExtractor(app_config.FILE_READER_ENDPOINT, upload_file.key)
            return extractor.extract()

        temp_dir = tempfile.mkdtemp()
        file_path = os.path.join(temp_dir, f"{upload_file.id}.{file_extension}")
        with open(file_path, "wb") as f:
            f.write(storage.load_once(upload_file.key))

        try:
            if file_extension in {"xlsx", "xls"}:
                extractor = ExcelExtractor(file_path=file_path, file_extension=file_extension)
            elif file_extension == "csv":
                extractor = CSVExtractor(file_path, autodetect_encoding=True)
            elif file_extension == "pdf":
                extractor = PdfExtractor(file_path)
            elif file_extension == "md":
                extractor = MarkdownExtractor(file_path)
            elif file_extension == "html":
                extractor = HtmlExtractor(file_path)
            elif file_extension == "xml":
                extractor = XmlExtractor(file_path)
            # elif file_extension == "pptx":
            #     extractor = PptxExtractor(file_path)
            elif file_extension in {"doc", "docx"}:
                extractor = WordExtractor(file_path, str(upload_file.tenant_id), str(upload_file.created_by))
            else:
                # 默认文本解析
                extractor = TextExtractor(file_path, autodetect_encoding=True)
            return extractor.extract()
        finally:
            # 3. 清理临时文件
            if os.path.exists(temp_dir):
                import shutil
                shutil.rmtree(temp_dir)


