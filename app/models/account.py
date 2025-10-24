from sqlmodel import Field

from app.models.base import SnowflakeSQLModel


class Account(SnowflakeSQLModel, table=True):
    __tablename__ = 'accounts'

    api_key: str = Field(max_length=255, unique=True, nullable=False)
    user_id: str = Field(max_length=255, nullable=False)
    username: str = Field(max_length=255, nullable=False)
