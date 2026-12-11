from collections.abc import AsyncGenerator
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.ext.asyncio import (
    AsyncConnection,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

from app.core.database import get_db
from app.main import app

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
async def client(connection: AsyncConnection) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        async with test_session_factory(
            bind=connection, join_transaction_mode="create_savepoint"
        ) as test_session:
            try:
                yield test_session
                await test_session.commit()
            except Exception:
                await test_session.rollback()
                raise

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
        app.dependency_overrides.clear()


@pytest.fixture
async def connection() -> AsyncGenerator[AsyncConnection, None]:
    async with test_engine.connect() as conn:
        transaction = await conn.begin()
        yield conn
        await transaction.rollback()
