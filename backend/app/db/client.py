import os
import asyncpg
from pathlib import Path

_pool: asyncpg.Pool | None = None


async def init_db() -> None:
    """Create the connection pool and run schema.sql."""
    global _pool
    _pool = await asyncpg.create_pool(os.environ["DATABASE_URL"])

    schema = Path(__file__).parent / "schema.sql"
    async with _pool.acquire() as conn:
        await conn.execute(schema.read_text())

    print("Database initialized")


async def close_db() -> None:
    """Close the connection pool."""
    global _pool
    if _pool:
        await _pool.close()
        _pool = None


def get_pool() -> asyncpg.Pool:
    """Return the connection pool. Call init_db() first."""
    if _pool is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return _pool
