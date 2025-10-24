from app.core.exception import BadRequestException, NotSupportException


DOCUMENT_EXTENSIONS = ["txt", "md", "pdf", "docx", "html", "pptx", "xml"]
EXCEL_EXTENSIONS = ["xlsx", "csv"]
FEISHU_EXCEL_EXTENSIONS = ["bitable"]
IMAGE_EXTENSIONS = ["png", "jpg", "jpeg"]
ALL_EXTENSIONS = [*DOCUMENT_EXTENSIONS, *EXCEL_EXTENSIONS, *IMAGE_EXTENSIONS]

FILE_MIME_TYPE = {
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    "pdf": "application/pdf"
}

PREVIEW_LENGTH = 600


