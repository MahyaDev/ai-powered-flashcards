from typing import List, Optional
from datetime import datetime
from enum import Enum
from sqlalchemy import (
    MetaData,
    ForeignKey,
    String,
    DateTime,
    Text,
    Boolean,
    Enum as SQLEnum,
    UniqueConstraint,
    CheckConstraint,
    false,
    func
)
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship
)

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s"
}

class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

class Difficulty(Enum):
    EASY = "Easy"
    MEDIUM = "Medium"
    HARD = "Hard"

class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(254), unique=True, nullable=False)

    __table_args__ = (
        CheckConstraint(
            "CHAR_LENGTH(name) BETWEEN 3 AND 32",
            name="name_length"
        ),
        CheckConstraint(
            "REGEXP_LIKE(name, '^[a-z][a-z0-9_-]*[a-z0-9]$', 'c')",
            name="name_allowed_chars"
        ),
    )

    decks: Mapped[List["Deck"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"User(id={self.id!r}, name={self.name!r}, email={self.email!r})"

class Deck(TimestampMixin, Base):
    __tablename__ = "decks"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )

    __table_args__ = (
        UniqueConstraint("name", "user_id"),
    )

    user: Mapped["User"] = relationship(back_populates="decks")
    cards: Mapped[List["Card"]] = relationship(
        back_populates="deck", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"Deck(id={self.id!r}, name={self.name!r})"

class Card(TimestampMixin, Base):
    __tablename__ = "cards"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    question: Mapped[str] = mapped_column(Text, nullable=False)
    answer: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    difficulty: Mapped[Difficulty] = mapped_column(
        SQLEnum(
            Difficulty,
            values_callable=lambda enum_cls: [
                member.value for member in enum_cls
            ],
            validate_strings=True
        ),
        default=Difficulty.MEDIUM,
        server_default=Difficulty.MEDIUM.value,
        nullable=False
    )
    is_starred: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=false(), nullable=False
    )
    deck_id: Mapped[int] = mapped_column(
        ForeignKey("decks.id", ondelete="CASCADE"), index=True, nullable=False
    )

    deck: Mapped["Deck"] = relationship(back_populates="cards")
    
    def __repr__(self) -> str:
        q = self.question
        show = (q[:30] + "...") if q and len(q) > 30 else q
        return f"Card(id={self.id!r}, deck_id={self.deck_id!r}, question={show!r})"