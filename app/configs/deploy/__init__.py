from pydantic import Field
from pydantic_settings import BaseSettings


class DeploymentConfig(BaseSettings):
    DEBUG: bool = Field(
        description="是否开启调试模式",
        default=False,
    )
    GRPC_PORT: str = Field(
        description="GRPC的端口",
        default="8001",
    )
    GRPC_MAX_WORKERS: int = Field(
        description="GRPC的workers数量",
        default=10,
    )
    ACCOUNT_GRPC_CLIENT_SERVER: str = Field(
        description="account-grpc服务地址",
        default="localhost:8001",
    )
