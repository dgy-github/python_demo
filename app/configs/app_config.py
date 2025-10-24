import logging
import os

from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict

from .database import DatabaseConfig
from .deploy import DeploymentConfig
from .feature import FeatureConfig
from .middleware import MiddlewareConfig

logger = logging.getLogger(__name__)


class FarbricConfig(
    # 数据库信息
    DatabaseConfig,
    # 部署配置信息
    DeploymentConfig,
    # 功能配置信息
    FeatureConfig,
    # 使用的中间件配置信息
    MiddlewareConfig,
):
    model_config = SettingsConfigDict(
        env_file=os.getenv('ENV_FILE_PATH') or ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
    """
    为了更好的可读性和可维护性
    在添加任何配置之前，请正确新增配置或添加到已有的配置中
    """

    @classmethod

    def settings_customise_sources(
            cls,
            settings_cls: type[BaseSettings],
            init_settings: PydanticBaseSettingsSource,
            env_settings: PydanticBaseSettingsSource,
            dotenv_settings: PydanticBaseSettingsSource,
            file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return (
            init_settings,
            env_settings,
            dotenv_settings,
            file_secret_settings,
        )
