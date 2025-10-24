import logging
from collections.abc import Generator
from datetime import datetime
from typing import Annotated, Optional

from fastapi import Header, Depends
from sqlmodel import Session
from pydantic import BaseModel

from app.configs import app_config
from app.core.database import engine
from app.extensions.ext_storage import S3Storage
from typing import Annotated  # 移除 Optional

logger = logging.getLogger(__name__)


class CurrentAccount(BaseModel):
    """当前用户信息模型"""
    id: int
    name: str
    role: str
    tenant_admin: bool
    current_tenant_id: int
    status: str
    created_at: datetime
    current_tenant_name: str
    dataset_support: bool
    tenant_account_id: int
    tenant_graph_server_endpoint: str | None = None
    tenant_graph_server_api_key: str | None = None


class TenantReply(BaseModel):
    """租户信息模型"""
    id: int
    name: str
    status: str
    created_at: datetime


# async def get_current_user(authorization: Annotated[str, Header()]) -> CurrentAccount:
#     """
#     获取当前用户信息（写死返回固定管理员）
#     """
#     logger.debug(f"get_current_user authorization: {authorization}")
#
#     # 写死返回固定管理员用户
#     return CurrentAccount(
#         id=1,
#         name="Admin",
#         role="admin",
#         tenant_admin=True,
#         current_tenant_id=1,
#         status="active",
#         created_at=datetime(2024, 1, 1, 0, 0, 0),
#         current_tenant_name="默认租户",
#         dataset_support=True,
#         tenant_account_id=1,
#         tenant_graph_server_endpoint="http://localhost:8080",
#         tenant_graph_server_api_key="mock-api-key-123456"
#     )

async def get_current_user(
    authorization: Annotated[Optional[str], Header()] = "mock-token-for-dev"  # 设置默认值
) -> CurrentAccount:
    """
    获取当前用户信息（开发环境写死返回固定管理员）
    """
    logger.debug(f"get_current_user authorization: {authorization}")

    # 写死返回固定管理员用户
    return CurrentAccount(
        id=1,
        name="Admin",
        role="admin",
        tenant_admin=True,
        current_tenant_id=1,
        status="active",
        created_at=datetime(2024, 1, 1, 0, 0, 0),
        current_tenant_name="默认租户",
        dataset_support=True,
        tenant_account_id=1,
        tenant_graph_server_endpoint="http://localhost:8080",
        tenant_graph_server_api_key="mock-api-key-123456"
    )

async def get_current_tenant(authorization: Annotated[str, Header()]) -> TenantReply:
    """
    获取当前租户信息（写死返回固定租户）
    """
    logger.debug(f"get_current_tenant authorization: {authorization}")

    # 写死返回固定租户信息
    return TenantReply(
        id=1,
        name="默认租户",
        status="active",
        created_at=datetime(2024, 1, 1, 0, 0, 0)
    )


async def get_token_header(authorization: Annotated[str, Header()]) -> str:
    """
    获取请求头中的 Authorization Token
    """
    return authorization


def get_db() -> Generator[Session, None, None]:
    """
    获取数据库会话
    """
    with Session(engine) as session:
        yield session


def get_storage() -> S3Storage:
    """
    获取存储实例
    """
    return S3Storage()


# ==================== 依赖注入类型别名 ====================

# 获取DB Session
SessionDep = Annotated[Session, Depends(get_db)]

# 当前用户
CurrentUser = Annotated[CurrentAccount, Depends(get_current_user)]

# 当前租户
CurrentTenant = Annotated[TenantReply, Depends(get_current_tenant)]

# 当前token
CurrentToken = Annotated[str, Depends(get_token_header)]

# 存储
Storage = Annotated[S3Storage, Depends(get_storage)]
