from typing import Optional

from pydantic import Field, PositiveInt, NonNegativeInt
from pydantic_settings import BaseSettings


class SecurityConfig(BaseSettings):
    """
    Security-related configurations for the application
    """

    SECRET_KEY: str = Field(
        description="用于安全会话cookie签名的密钥"
                    "确保使用强密钥为部署更改此密钥"
                    "使用`openssl rand -base64 42`或通过SECRET_KEY环境变量设置生成一个强密钥",
        default="",
    )


class LoggingConfig(BaseSettings):
    """
    Configuration for application logging
    """

    LOG_LEVEL: str = Field(
        description="Logging level, default to INFO. Set to ERROR for production environments.",
        default="INFO",
    )

    LOG_FILE: Optional[str] = Field(
        description="File path for log output.",
        default=None,
    )

    LOG_FILE_MAX_SIZE: PositiveInt = Field(
        description="Maximum file size for file rotation retention, the unit is megabytes (MB)",
        default=20,
    )

    LOG_FILE_BACKUP_COUNT: PositiveInt = Field(
        description="Maximum file backup count file rotation retention",
        default=5,
    )

    LOG_FORMAT: str = Field(
        description="Format string for log messages",
        default="%(asctime)s.%(msecs)03d %(levelname)s [%(threadName)s] [%(filename)s:%(lineno)d] - %(message)s",
    )

    LOG_DATEFORMAT: Optional[str] = Field(
        description="Date format string for log timestamps",
        default=None,
    )

    LOG_TZ: Optional[str] = Field(
        description="Timezone for log timestamps (e.g., 'America/New_York')",
        default="UTC",
    )


class FileUploadConfig(BaseSettings):
    UPLOAD_FILE_SIZE_LIMIT: NonNegativeInt = Field(
        description="文件上传最大限制",
        default=100,
    )


class EndpointConfig(BaseSettings):
    SERVICE_API_URL: str = Field(
        description="Base URL for the service API, displayed to users for API access",
        default="http://127.0.0.1:8000",
    )


class FeatureConfig(
    LoggingConfig,
    SecurityConfig,
    FileUploadConfig,
    EndpointConfig,
):
    pass
