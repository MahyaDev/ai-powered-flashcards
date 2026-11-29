import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool, ConnectionPoolEntry
from sqlalchemy.engine import Engine
from collections.abc import Generator
from sqlite3 import (
    Connection as SQLiteConnection,
    Cursor as SQLiteCursor
)
from flashcards.models.models import Base

@pytest.fixture
def engine() -> Generator[Engine, None, None]:
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(
        dbapi_connection: SQLiteConnection,
        connection_record: ConnectionPoolEntry
    ) -> None:
        cursor: SQLiteCursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    try:
        Base.metadata.create_all(bind=engine)
        yield engine
    finally:
        engine.dispose()

@pytest.fixture
def session(engine: Engine) -> Generator[Session, None, None]:
    TestSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False
    )

    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()
