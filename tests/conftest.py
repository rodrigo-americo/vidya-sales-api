from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
)

from vidya.db.postgres import get_db
from vidya.main import app
from vidya.models.sale import table_registry

engine = create_async_engine(
    'sqlite+aiosqlite:///:memory:',
)

AsyncSessionTest = async_sessionmaker(
    engine, expire_on_commit=False
)


@pytest.fixture
async def session():
    async with engine.begin() as conn:
        await conn.run_sync(table_registry.metadata.create_all)

    async with AsyncSessionTest() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(table_registry.metadata.drop_all)


@pytest.fixture
def mock_mongo():
    mock_collection = MagicMock()
    mock_collection.insert_one = AsyncMock()

    with patch(
        'vidya.services.sale_service.sale_text_collection',
        mock_collection,
    ):
        yield mock_collection


@pytest.fixture
async def client(session, mock_mongo):
    async def get_test_db():
        yield session

    app.dependency_overrides[get_db] = get_test_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url='http://test',
    ) as client:
        yield client

    app.dependency_overrides.clear()
