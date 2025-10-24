from datetime import datetime
from typing import Optional

from pydantic import BaseModel
from sqlmodel import SQLModel, Field, func

from app.lib.snowflake import next_id


class SnowflakeSQLModel(SQLModel):
    id: str = Field(
        default_factory=next_id,
        max_length=32,
        primary_key=True
    )
    created_by: str = Field(nullable=False)
    created_at: datetime = Field(
        default=None,
        sa_column_kwargs={"server_default": func.current_timestamp()}
    )
    updated_by: Optional[str] = Field(nullable=True, default=None)
    updated_at: Optional[datetime] = Field(
        default=None,
        sa_column_kwargs={"server_default": func.current_timestamp(),
                          "onupdate": func.current_timestamp()}
    )
    is_deleted: bool = Field(
            default=False,
            nullable=False,
            description="软删除标识，True表示已删除"
        )

class Message(BaseModel):
    detail: Optional[str] = "操作成功"

    model_config = {
        "json_schema_extra": {
            "example": {
                "detail": "操作成功",
            }
        }
    }

class CurrentAccount(BaseModel):
    id: str
    name: str
    role: str
    tenant_admin: Optional[bool] = False
    current_tenant_id: str
    status: str
    created_at: float
    current_tenant_name: str
    dataset_support: bool
    tenant_account_id: str
    tenant_graph_server_endpoint: Optional[str | None] = None
    tenant_graph_server_api_key: Optional[str | None] = None