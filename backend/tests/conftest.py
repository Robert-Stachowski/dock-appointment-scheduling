from collections.abc import AsyncGenerator
from pathlib import Path

import pytest
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.ext.asyncio import (
    AsyncConnection,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

BASE_DIR = Path(__file__).resolve().parent.parent


class SettingsForTests(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(BASE_DIR / ".env.test"), env_file_encoding="utf-8"
    )
    test_database_url: SecretStr


settings = SettingsForTests()

test_engine = create_async_engine(
    settings.test_database_url.get_secret_value(), poolclass=NullPool
)


test_session_factory = async_sessionmaker(test_engine, expire_on_commit=False)


@pytest.fixture
async def connection() -> AsyncGenerator[AsyncConnection, None]:
    async with test_engine.connect() as conn:
        yield conn
