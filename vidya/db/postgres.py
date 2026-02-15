from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from vidya.settings import settings

engine = create_async_engine(settings.DATABASE_URL, echo=settings.DB_ECHO)

AsyncSessionLocal = async_sessionmaker(
    engine, expire_on_commit=False
)


async def get_db() -> AsyncSession:  # pragma: no cover
    async with AsyncSessionLocal() as session:
        yield session
