import os
from collections.abc import Generator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker


def build_engine(database_url: str | None = None) -> Engine:
    resolved_url = database_url or os.getenv("DATABASE_URL")
    if not resolved_url:
        raise RuntimeError("DATABASE_URL must be configured before database access.")
    return create_engine(resolved_url, pool_pre_ping=True)


def build_session_factory(database_url: str | None = None) -> sessionmaker[Session]:
    return sessionmaker(bind=build_engine(database_url), expire_on_commit=False)


@lru_cache(maxsize=1)
def _configured_session_factory() -> sessionmaker[Session]:
    return build_session_factory()


def get_session() -> Generator[Session, None, None]:
    factory = _configured_session_factory()
    with factory() as session:
        yield session
