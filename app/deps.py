import logging
from collections.abc import Generator
from contextlib import contextmanager
from datetime import datetime
from typing import Annotated, Optional
import grpc
from fastapi import Header, Depends
from sqlmodel import Session
from pydantic import BaseModel

from account_pb2 import GetTenantRequest, LoginRequest, TenantReply
from account_pb2_grpc import AuthStub, AccountStub
from app.configs import app_config
from app.core.database import engine
from app.core.exception import UnauthorizedException, PermissionDeniedException
from app.extensions.ext_storage import S3Storage
from typing import Annotated  # 移除 Optional

from app.models.base import CurrentAccount
from app.models.enums import TenantAccountRole

logger = logging.getLogger(__name__)

async def get_current_user(authorization: Annotated[str, Header()]):
    # 根据authorization信息获取当前用户信息
    logger.debug(f"get_current_user authorization: {authorization}")
    with get_auth_grpc_client() as client:
        try:
            account_reply = client.LoginRequired(LoginRequest(token=authorization))
            if not account_reply.dataset_support:
                logger.info(f"current_user none dataset support, account_reply: {account_reply}")
                raise PermissionDeniedException()
            return CurrentAccount(
                id=account_reply.id,
                name=account_reply.name,
                role=account_reply.role,
                tenant_admin=account_reply.role in {TenantAccountRole.OWNER, TenantAccountRole.ADMIN},
                current_tenant_id=account_reply.current_tenant_id,
                status=account_reply.status,
                created_at=account_reply.created_at,
                current_tenant_name=account_reply.current_tenant_name,
                dataset_support=account_reply.dataset_support,
                tenant_account_id=account_reply.tenant_account_id,
                tenant_graph_server_endpoint=account_reply.tenant_graph_server_endpoint,
                tenant_graph_server_api_key=account_reply.tenant_graph_server_api_key,
            )
        except grpc.RpcError as e:
            logger.error(f"get_current_user authorization: {authorization}, error: {e}")
            raise UnauthorizedException()


async def get_current_tenant(authorization: Annotated[str, Header()]):
    # 校验authorization信息
    logger.debug(f"get_current_tenant authorization: {authorization}")
    auth_scheme, auth_token = authorization.split(None, 1)
    if auth_scheme.lower() != "bearer":
        raise UnauthorizedException(detail="无效的授权格式,要求'Bearer <api-key>'格式")
    with get_account_grpc_client() as client:
        try:
            tenant_reply = client.GetTenantInfo(GetTenantRequest(id=auth_token))
            return tenant_reply
        except grpc.RpcError as e:
            logger.error(f"get_current_tenant authorization: {authorization}, error: {e}")
            raise UnauthorizedException()


async def get_token_header(authorization: Annotated[str, Header()]):
    # 获取header中的参数
    return authorization


def get_db() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


@contextmanager
def get_auth_grpc_client() -> Generator[AuthStub, None, None]:
    channel = grpc.insecure_channel(app_config.ACCOUNT_GRPC_CLIENT_SERVER)
    try:
        yield AuthStub(channel)
    finally:
        channel.close()


@contextmanager
def get_account_grpc_client() -> Generator[AccountStub, None, None]:
    channel = grpc.insecure_channel(app_config.ACCOUNT_GRPC_CLIENT_SERVER)
    try:
        yield AccountStub(channel)
    finally:
        channel.close()


def get_storage():
    return Storage()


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
