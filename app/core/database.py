from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import create_engine

from app.configs import app_config

engine = create_engine(app_config.sqlalchemy_database_uri, echo=app_config.ECHO_SQL)
async_session = sessionmaker(
    create_async_engine(app_config.sqlalchemy_database_uri),
    class_=AsyncSession,
    expire_on_commit=False
)
