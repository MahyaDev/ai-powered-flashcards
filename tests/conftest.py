import os
import pytest
import uuid
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from flashcards.models.models import Base, User, Deck

load_dotenv()

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise RuntimeError("The TEST_DATABASE_URL variable has not been defined in the .env file.")

engine = create_engine(
    TEST_DATABASE_URL,
    echo=False,
    pool_pre_ping=True
)

TestSessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)

@pytest.fixture(scope="session", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)

    yield

    Base.metadata.drop_all(bind=engine)
    engine.dispose()

@pytest.fixture
def session():
    connection = engine.connect()
    transaction = connection.begin()

    session = TestSessionLocal(
        bind=connection,
        join_transaction_mode="create_savepoint"
    )

    try:
        yield session
    finally:
        session.close()
        if transaction.is_active:
            transaction.rollback()
        connection.close()

@pytest.fixture
def make_user(session: Session):
    def _make_user(**kwargs) -> User:
        unique = uuid.uuid4().hex[:8]
        kwargs.setdefault("name", f"test_user_{unique}")
        kwargs.setdefault("email", f"test.user.{unique}@example.com")
        user = User(**kwargs)
        session.add(user)
        session.commit()
        session.refresh(user)
        return user
    return _make_user

@pytest.fixture
def make_deck(session: Session, make_user):
    def _make_deck(**kwargs) -> Deck:
        if "user" not in kwargs and "user_id" not in kwargs:
            kwargs["user"] = make_user()
        kwargs.setdefault("name", "Test Deck")
        deck = Deck(**kwargs)
        session.add(deck)
        session.commit()
        session.refresh(deck)
        return deck
    return _make_deck