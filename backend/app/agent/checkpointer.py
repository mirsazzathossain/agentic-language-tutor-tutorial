import os

from langgraph.checkpoint.postgres import PostgresSaver
from psycopg_pool import ConnectionPool

_pool: ConnectionPool | None = None
_checkpointer: PostgresSaver | None = None


def init_checkpointer() -> None:
    """Open the connection pool and create the checkpoint tables."""
    global _pool, _checkpointer
    _pool = ConnectionPool(
        conninfo=os.environ["DATABASE_URL"],
        max_size=5,
        kwargs={"autocommit": True},
        open=True,
    )
    _checkpointer = PostgresSaver(_pool)
    _checkpointer.setup()
    print("Checkpointer initialized")


def close_checkpointer() -> None:
    """Close the connection pool."""
    global _pool, _checkpointer
    if _pool:
        _pool.close()
        _pool = None
        _checkpointer = None


def get_checkpointer() -> PostgresSaver:
    """Return the checkpointer. Call init_checkpointer() first."""
    if _checkpointer is None:
        raise RuntimeError("Checkpointer not initialized. Call init_checkpointer() first.")
    return _checkpointer
