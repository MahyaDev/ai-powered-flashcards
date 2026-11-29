import pytest
import time
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError, StatementError
from flashcards.models.models import Deck, Card, Difficulty

def test_create_deck_without_description(session):
    deck = Deck(name="No.1 Test Deck")
    session.add(deck)
    session.commit()
    session.refresh(deck)

    assert deck.id is not None
    assert deck.name == "No.1 Test Deck"
    assert deck.description is None

def test_create_deck_with_description(session):
    deck = Deck(
        name="No.2 Test Deck",
        description="A Deck for Test"
    )
    session.add(deck)
    session.commit()
    session.refresh(deck)

    assert deck.id is not None
    assert deck.name == "No.2 Test Deck"
    assert deck.description == "A Deck for Test"

def test_deck_ids_are_unique(session):
    deck1 = Deck(name="Deck A")
    deck2 = Deck(name="Deck B")
    session.add_all([deck1, deck2])
    session.commit()
    for deck in [deck1, deck2]:
        session.refresh(deck)

    assert deck1.id is not None
    assert deck2.id is not None
    assert deck1.id != deck2.id

def test_duplicate_deck_name_raises_error(session):
    deck1 = Deck(name="Duplicate")
    session.add(deck1)
    session.commit()
    session.refresh(deck1)

    deck2 = Deck(name="Duplicate")
    session.add(deck2)

    with pytest.raises(IntegrityError):
        session.commit()

def test_timestamps_are_set(session):
    deck = Deck(name="Timestamp Test")
    session.add(deck)
    session.commit()
    session.refresh(deck)

    assert deck.created_at is not None
    assert deck.updated_at is not None
    assert deck.created_at <= deck.updated_at

def test_updated_at_changes_on_update(session):
    deck = Deck(name="To Be Updated")
    session.add(deck)
    session.commit()
    session.refresh(deck)
    original_updated_at = deck.updated_at

    time.sleep(1)

    deck.name = "Updated Deck"
    session.commit()
    session.refresh(deck)

    assert deck.updated_at > original_updated_at

def test_create_card_with_all_fields_set(session):
    deck = Deck(name="Test Deck")
    session.add(deck)
    session.commit()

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

def test_create_card_with_only_required_fields_set(session):
    deck = Deck(name="Test Deck")
    session.add(deck)
    session.commit()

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

def test_card_ids_are_unique(session):
    deck1 = Deck(name="Deck A")
    deck2 = Deck(name="Deck B")
    session.add_all([deck1, deck2])
    session.commit()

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

def test_card_question_is_required(session):
    deck = Deck(name="Test Deck")
    session.add(deck)
    session.commit()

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

def test_difficulty_enum_stored_as_value_not_name(session):
    deck = Deck(name="Test Deck")
    session.add(deck)
    session.commit()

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

# NOTE: the DB-level ENUM restriction exists only on MySQL; SQLite doesn't enforce it.
# This test checks the ORM-level validation (validate_strings=True).

def test_card_invalid_difficulty_is_rejected(session):
    deck = Deck(name="Test Deck")
    session.add(deck)
    session.commit()

    card = Card(
        question="Q",
        difficulty="NotAValue",
        deck_id=deck.id
    )
    session.add(card)

    with pytest.raises(StatementError, match="NotAValue"):
        session.commit()

def test_removing_card_from_deck_deletes_it(session):
    deck = Deck(name="Test Deck")
    card = Card(question="Q")
    deck.cards = [card]
    session.add(deck)
    session.commit()
    removed_card_id = card.id

    deck.cards.remove(card)
    session.commit()

    assert session.get(Card, removed_card_id) is None

def test_deck_cards_relationship(session):
    deck = Deck(name="Test Deck")
    deck.cards = [
        Card(question="Q1"),
        Card(question="Q2")
    ]
    session.add(deck)
    session.commit()
    session.refresh(deck)

    assert len(deck.cards) == 2
    assert all(c.deck_id == deck.id for c in deck.cards)

def test_deck_cards_back_populates(session):
    deck = Deck(name="Test Deck")
    card = Card(question="Q", deck=deck)
    session.add(deck)
    session.commit()
    session.refresh(card)

    assert card.deck is deck
    assert card.deck_id == deck.id

def test_deleting_deck_cascades_all_cards(session):
    deck = Deck(name="To Be Deleted")
    deck.cards = [
        Card(question="Q1"),
        Card(question="Q2")
    ]
    session.add(deck)
    session.commit()
    session.refresh(deck)

    deleted_deck_id = deck.id
    session.delete(deck)
    session.commit()

    stmt = select(Card).where(Card.deck_id == deleted_deck_id)
    remaining_orphan_cards = session.scalars(stmt).all()

    assert remaining_orphan_cards == []

def test_db_level_cascade_on_deck_delete(session):
    deck = Deck(name="BD Level Delete")
    deck.cards = [Card(question="Q")]
    session.add(deck)
    session.commit()

    deleted_deck_id = deck.id
    session.execute(
        text("DELETE FROM decks WHERE id = :id"), {"id": deleted_deck_id}
    )
    session.commit()

    stmt = select(Card).where(Card.deck_id == deleted_deck_id)
    remaining_orphan_cards = session.scalars(stmt).all()

    assert remaining_orphan_cards == []
