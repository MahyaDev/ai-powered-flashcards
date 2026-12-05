import pytest
import time
from sqlalchemy import select, text
from sqlalchemy.exc import (
    OperationalError,
    DataError,
    IntegrityError,
    StatementError
)
from flashcards.models.models import User, Deck, Card, Difficulty

@pytest.mark.parametrize("name_input", [
    "abc",
    "a_c",
    "ab1",
    "a12",
    "user_name",
    "my-app_2",
    "a-_-b",
    "a" * 32,
])
def test_create_user_with_valid_name_inputs(session, name_input):
    user = User(name=name_input, email="valid.test.email@example.com")
    session.add(user)
    session.commit()
    session.refresh(user)

    assert user.id is not None
    assert user.name == name_input
    assert user.email == "valid.test.email@example.com"

# NOTE: With MySQL, CHECK constraint violations may be raised as OperationalError
# (error 3819) by SQLAlchemy, depending on the database driver and error mapping.
# This behavior may differ across database drivers and dialects.

@pytest.mark.parametrize("name_input", [
    "",
    "   ",
    "a",
    "abc ",
    "a b",
    "1abc",
    "-abc",
    "_abc",
    "abc-",
    "abc_",
    "a@b",
])
def test_create_user_invalid_name_raises_error(session, name_input):
    user = User(name=name_input, email="test.email@example.com")
    session.add(user)

    with pytest.raises(OperationalError):
        session.commit()

def test_create_user_too_long_name_raises_error(session):
    user = User(name="a" * 64, email="test.email@example.com")
    session.add(user)

    with pytest.raises(DataError):
        session.commit()

@pytest.mark.parametrize("field", ["name", "email"])
def test_create_user_fails_when_required_field_is_null(session, field):
    values = {"name": "john_doe", "email": "john.doe@example.com"}
    values[field] = None

    user = User(**values)
    session.add(user)

    with pytest.raises(IntegrityError):
        session.commit()

def test_duplicate_user_name_raises_error(session):
    user1 = User(name="duplicate_name", email="user1.test@example.com")
    session.add(user1)
    session.commit()
    session.refresh(user1)

    user2 = User(name="duplicate_name", email="user2.test@example.com")
    session.add(user2)

    with pytest.raises(IntegrityError):
        session.commit()

def test_duplicate_user_email_raises_error(session):
    user1 = User(name="john_doe", email="duplicate.email@example.com")
    session.add(user1)
    session.commit()
    session.refresh(user1)

    user2 = User(name="jane_doe", email="duplicate.email@example.com")
    session.add(user2)

    with pytest.raises(IntegrityError):
        session.commit()

def test_create_deck_without_description(session, make_user):
    user = make_user()
    deck = Deck(name="No.1 Test Deck", user_id=user.id)
    session.add(deck)
    session.commit()
    session.refresh(deck)

    assert deck.id is not None
    assert deck.name == "No.1 Test Deck"
    assert deck.description is None
    assert deck.user_id == user.id

def test_create_deck_with_description(session, make_user):
    user = make_user()
    deck = Deck(
        name="No.2 Test Deck",
        description="A Deck for Test",
        user_id=user.id
    )
    session.add(deck)
    session.commit()
    session.refresh(deck)

    assert deck.id is not None
    assert deck.name == "No.2 Test Deck"
    assert deck.description == "A Deck for Test"
    assert deck.user_id == user.id

def test_deck_ids_are_unique(session, make_user):
    user = make_user()
    deck1 = Deck(name="Deck A", user_id=user.id)
    deck2 = Deck(name="Deck B", user_id=user.id)
    session.add_all([deck1, deck2])
    session.commit()
    for deck in [deck1, deck2]:
        session.refresh(deck)

    assert deck1.id is not None
    assert deck2.id is not None
    assert deck1.id != deck2.id

def test_duplicate_deck_name_for_same_user_raises_error(session, make_user):
    user = make_user()
    deck1 = Deck(name="Duplicate", user_id=user.id)
    session.add(deck1)
    session.commit()
    session.refresh(deck1)

    deck2 = Deck(name="Duplicate", user_id=user.id)
    session.add(deck2)

    with pytest.raises(IntegrityError):
        session.commit()

def test_duplicate_deck_name_for_different_users_is_allowed(session, make_user):
    user1 = make_user(name="john_doe", email="john.doe@example.com")
    user2 = make_user(name="jane_doe", email="jane.doe@example.com")

    deck1 = Deck(name="Duplicate", user_id=user1.id)
    deck2 = Deck(name="Duplicate", user_id=user2.id)

    session.add_all([deck1, deck2])
    session.commit()
    for deck in [deck1, deck2]:
        session.refresh(deck)

    assert deck1.name == deck2.name == "Duplicate"
    assert deck1.user_id != deck2.user_id

def test_deck_user_id_is_required(session):
    deck = Deck(name="Orphan Deck")
    session.add(deck)

    with pytest.raises(IntegrityError):
        session.commit()

def test_deck_user_id_must_reference_existing_user(session):
    deck = Deck(name="Orphan Deck", user_id=99999)
    session.add(deck)

    with pytest.raises(IntegrityError):
        session.commit()

def test_timestamps_are_set(session, make_user):
    user = make_user()
    deck = Deck(name="Timestamp Test", user_id=user.id)
    session.add(deck)
    session.commit()
    session.refresh(deck)

    assert deck.created_at is not None
    assert deck.updated_at is not None
    assert deck.created_at <= deck.updated_at

def test_updated_at_changes_on_update(session, make_user):
    user = make_user()
    deck = Deck(name="To Be Updated", user_id=user.id)
    session.add(deck)
    session.commit()
    session.refresh(deck)
    original_updated_at = deck.updated_at

    time.sleep(1)

    deck.name = "Updated Deck"
    session.commit()
    session.refresh(deck)

    assert deck.updated_at > original_updated_at

def test_create_card_with_all_fields_set(session, make_deck):
    deck = make_deck()
    card = Card(
        question="Q",
        answer="A",
        difficulty=Difficulty.HARD,
        is_starred=True,
        deck_id=deck.id
    )
    session.add(card)
    session.commit()
    session.refresh(card)

    assert card.id is not None
    assert card.question == "Q"
    assert card.answer == "A"
    assert card.difficulty == Difficulty.HARD
    assert card.is_starred is True
    assert card.deck_id == deck.id

def test_create_card_with_only_required_fields_set(session, make_deck):
    deck = make_deck()
    card = Card(
        question="Question Without Answer",
        deck_id=deck.id
    )
    session.add(card)
    session.commit()
    session.refresh(card)

    assert card.id is not None
    assert card.question == "Question Without Answer"
    assert card.answer is None
    assert card.difficulty == Difficulty.MEDIUM
    assert card.is_starred is False
    assert card.deck_id == deck.id

def test_card_ids_are_unique(session, make_deck):
    deck1 = make_deck(name="Deck A")
    deck2 = make_deck(name="Deck B")

    card1 = Card(
        question="Q1",
        answer="A1",
        deck_id=deck1.id
    )
    card2 = Card(
        question="Q2",
        answer="A2",
        deck_id=deck1.id
    )
    card3 = Card(
        question="Q3",
        answer="A3",
        deck_id=deck2.id
    )
    session.add_all([card1, card2, card3])
    session.commit()
    for card in [card1, card2, card3]:
        session.refresh(card)

    assert card1.id != card2.id
    assert card1.id != card3.id
    assert card2.id != card3.id

def test_card_question_is_required(session, make_deck):
    deck = make_deck()
    card = Card(deck_id=deck.id)
    session.add(card)

    with pytest.raises(IntegrityError):
        session.commit()

def test_card_deck_id_is_required(session):
    card = Card(
        question="Orphan",
        answer="Orphelin(e) (adj.)"
    )
    session.add(card)

    with pytest.raises(IntegrityError):
        session.commit()

def test_card_deck_id_must_reference_existing_deck(session):
    card = Card(question="Q", deck_id=99999)
    session.add(card)

    with pytest.raises(IntegrityError):
        session.commit()

def test_difficulty_enum_stored_as_value_not_name(session, make_deck):
    deck = make_deck()
    card = Card(
        question="Q",
        difficulty=Difficulty.EASY,
        deck_id=deck.id
    )
    session.add(card)
    session.commit()
    session.refresh(card)

    raw = session.execute(
        text("SELECT difficulty FROM cards WHERE id = :id"), {"id": card.id}
    ).scalar()

    assert raw == "Easy"

def test_card_invalid_difficulty_is_rejected(session, make_deck):
    deck = make_deck()
    card = Card(
        question="Q",
        difficulty="NotAValue",
        deck_id=deck.id
    )
    session.add(card)

    with pytest.raises(StatementError, match="NotAValue"):
        session.commit()

def test_removing_card_from_deck_deletes_it(session, make_deck):
    deck = make_deck()
    card = Card(question="Q", deck=deck)
    session.add(card)
    session.commit()
    removed_card_id = card.id

    deck.cards.remove(card)
    session.commit()

    assert session.get(Card, removed_card_id) is None

def test_user_decks_relationship(session):
    user = User(name="test_user", email="test.user@example.com")
    user.decks = [
        Deck(name="D1"),
        Deck(name="D2")
    ]
    session.add(user)
    session.commit()
    session.refresh(user)

    assert len(user.decks) == 2
    assert all(d.user_id == user.id for d in user.decks)

def test_deck_cards_relationship(session, make_user):
    user = make_user()
    deck = Deck(name="Test Deck", user_id=user.id)
    deck.cards = [
        Card(question="Q1"),
        Card(question="Q2")
    ]
    session.add(deck)
    session.commit()
    session.refresh(deck)

    assert len(deck.cards) == 2
    assert all(c.deck_id == deck.id for c in deck.cards)

def test_user_decks_back_populates(session, make_user):
    user = make_user()
    deck = Deck(name="Test Deck", user=user)
    session.add(deck)
    session.commit()
    session.refresh(deck)

    assert deck.user is user
    assert deck.user_id == user.id

def test_deck_cards_back_populates(session, make_deck):
    deck = make_deck()
    card = Card(question="Q", deck=deck)
    session.add(card)
    session.commit()
    session.refresh(card)

    assert card.deck is deck
    assert card.deck_id == deck.id

def test_deleting_user_cascades_all_decks(session, make_user):
    user = make_user()
    user.decks = [
        Deck(name="D1"),
        Deck(name="D2")
    ]
    session.commit()
    session.refresh(user)

    deleted_user_id = user.id
    session.delete(user)
    session.commit()

    stmt = select(Deck).where(Deck.user_id == deleted_user_id)
    remaining_orphan_decks = session.scalars(stmt).all()

    assert remaining_orphan_decks == []

def test_db_level_cascade_on_user_delete(session, make_user):
    user = make_user()
    user.decks = [
        Deck(name="D1"),
        Deck(name="D2")
    ]
    session.commit()
    session.refresh(user)

    deleted_user_id = user.id
    session.execute(
        text("DELETE FROM users WHERE id = :id"), {"id": deleted_user_id}
    )
    session.commit()

    stmt = select(Deck).where(Deck.user_id == deleted_user_id)
    remaining_orphan_decks = session.scalars(stmt).all()

    assert remaining_orphan_decks == []

def test_deleting_deck_cascades_all_cards(session, make_deck):
    deck = make_deck()
    deck.cards = [
        Card(question="Q1"),
        Card(question="Q2")
    ]
    session.commit()
    session.refresh(deck)

    deleted_deck_id = deck.id
    session.delete(deck)
    session.commit()

    stmt = select(Card).where(Card.deck_id == deleted_deck_id)
    remaining_orphan_cards = session.scalars(stmt).all()

    assert remaining_orphan_cards == []

def test_db_level_cascade_on_deck_delete(session, make_deck):
    deck = make_deck()
    deck.cards = [Card(question="Q")]
    session.commit()

    deleted_deck_id = deck.id
    session.execute(
        text("DELETE FROM decks WHERE id = :id"), {"id": deleted_deck_id}
    )
    session.commit()

    stmt = select(Card).where(Card.deck_id == deleted_deck_id)
    remaining_orphan_cards = session.scalars(stmt).all()

    assert remaining_orphan_cards == []

def test_deleting_user_cascades_all_cards(session, make_user, make_deck):
    user = make_user()
    deck = make_deck(user=user)
    deck.cards = [
        Card(question="Q1"),
        Card(question="Q2")
    ]
    session.commit()

    deleted_user_id = user.id
    session.delete(user)
    session.commit()

    stmt = (
        select(Card)
        .join(Card.deck)
        .where(Deck.user_id == deleted_user_id)
    )
    remaining_orphan_cards = session.scalars(stmt).all()

    assert remaining_orphan_cards == []

def test_db_level_cascade_on_user_delete_cascades_to_cards(session, make_user, make_deck):
    user = make_user()
    deck = make_deck(user=user)
    deck.cards = [
        Card(question="Q1"),
        Card(question="Q2")
    ]
    session.commit()

    deleted_user_id = user.id
    session.execute(
        text("DELETE FROM users WHERE id = :id"), {"id": deleted_user_id}
    )
    session.commit()

    stmt = (
        select(Card)
        .join(Card.deck)
        .where(Deck.user_id == deleted_user_id)
    )
    remaining_orphan_cards = session.scalars(stmt).all()

    assert remaining_orphan_cards == []
