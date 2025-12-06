from sqlalchemy.ext.asyncio.session import AsyncSession


from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from .settings import settings

engine = create_async_engine(settings.db_url)

new_session = async_sessionmaker[AsyncSession](engine, expire_on_commit=False)


async def get_session() -> AsyncSession:
    async with new_session() as session:
        yield session
