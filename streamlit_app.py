import streamlit as st

st.title("🎈 card draw")
st.write(

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, List

import pandas as pd
import streamlit as st


@dataclass(frozen=True)
class Couple:
    number: int
    husband_name: str
    wife_name: str


class Deck:
    def __init__(self, cards: List[str]) -> None:
        self.original_cards = cards[:]
        self.cards = cards[:]
        self.shuffle()

    def shuffle(self) -> None:
        random.shuffle(self.cards)

    def draw(self) -> str:
        if not self.cards:
            raise ValueError("Deck is empty.")
        return self.cards.pop()

    def replace_random(self, card: str) -> None:
        insert_index = random.randint(0, len(self.cards))
        self.cards.insert(insert_index, card)

    def reset(self) -> None:
        self.cards = self.original_cards[:]
        self.shuffle()

    def remaining(self) -> int:
        return len(self.cards)

    def counts(self) -> Dict[str, int]:
        result: Dict[str, int] = {}

        for card in self.cards:
            result[card] = result.get(card, 0) + 1

        return dict(sorted(result.items()))


class DrawSystem:
    def __init__(self, couples: List[Couple]) -> None:
        self.couples = couples

        self.deck1 = Deck(self.build_winner_cards())
        self.deck2 = Deck(self.build_loser_cards())
        self.deck3 = Deck(self.build_wife_cards())
        self.deck4 = Deck(self.build_husband_cards())

    @staticmethod
    def extract_number(card: str) -> int:
        return int(card[1:])

    @staticmethod
    def build_winner_cards() -> List[str]:
        cards = ["C1"] * 4

        for i in range(2, 11):
            cards.extend([f"C{i}"] * 2)

        return cards

    @staticmethod
    def build_loser_cards() -> List[str]:
        cards: List[str] = []

        for i in range(1, 11):
            cards.extend([f"C{i}"] * 2)

        return cards

    @staticmethod
    def build_wife_cards() -> List[str]:
        cards = ["W1"] * 2

        for i in range(2, 11):
            cards.extend([f"W{i}"] * 3)

        return cards

    @staticmethod
    def build_husband_cards() -> List[str]:
        cards = ["H1"] * 6

        for i in range(2, 11):
            cards.extend([f"H{i}"] * 3)

        return cards

    def draw_unique_valid_card(
        self,
        deck: Deck,
        blocked_numbers: set[int],
        already_drawn_numbers: set[int],
    ) -> str:
        attempts = 0

        while attempts < 500:
            attempts += 1

            card = deck.draw()
            number = self.extract_number(card)

            if number in blocked_numbers:
                deck.replace_random(card)
                continue

            if number in already_drawn_numbers:
                deck.replace_random(card)
                continue

            return card

        raise RuntimeError("Unable to find a valid card.")

    def run_round(
        self,
        wife_draw_count: int,
        husband_draw_count: int,
    ) -> Dict[str, object]:

        winner_card = self.deck1.draw()
        winner_number = self.extract_number(winner_card)

        while True:
            loser_card = self.deck2.draw()
            loser_number = self.extract_number(loser_card)

            if loser_number == winner_number:
                self.deck2.replace_random(loser_card)
                continue

            break

        blocked_numbers = {
            winner_number,
            loser_number,
        }

        wife_cards: List[str] = []
        wife_numbers: set[int] = set()

        for _ in range(wife_draw_count):
            card = self.draw_unique_valid_card(
                deck=self.deck3,
                blocked_numbers=blocked_numbers,
                already_drawn_numbers=wife_numbers,
            )

            wife_cards.append(card)
            wife_numbers.add(self.extract_number(card))

        husband_cards: List[str] = []
        husband_numbers: set[int] = set()

        for _ in range(husband_draw_count):
            card = self.draw_unique_valid_card(
                deck=self.deck4,
                blocked_numbers=blocked_numbers,
                already_drawn_numbers=husband_numbers,
            )

            husband_cards.append(card)
            husband_numbers.add(self.extract_number(card))

        return {
            "winner": winner_card,
            "loser": loser_card,
            "wives": wife_cards,
            "husbands": husband_cards,
        }

    def reset_all_decks(self) -> None:
        self.deck1.reset()
        self.deck2.reset()
        self.deck3.reset()
        self.deck4.reset()


def initialize_session() -> None:
    if "couples" not in st.session_state:
        st.session_state.couples = [
            Couple(
                number=i,
                husband_name=f"Husband {i}",
                wife_name=f"Wife {i}",
            )
            for i in range(1, 11)
        ]

    if "draw_system" not in st.session_state:
        st.session_state.draw_system = DrawSystem(
            st.session_state.couples
        )

    if "history" not in st.session_state:
        st.session_state.history = []

    if "round_number" not in st.session_state:
        st.session_state.round_number = 1


def get_display_name(card: str) -> str:
    card_type = card[0]
    number = int(card[1:])

    couples: List[Couple] = st.session_state.couples

    couple = next(c for c in couples if c.number == number)

    if card_type == "C":
        return f"C{number}"

    if card_type == "W":
        return couple.wife_name

    if card_type == "H":
        return couple.husband_name

    return card


def render_deck(title: str, deck: Deck) -> None:
    st.subheader(title)

    counts = deck.counts()

    if not counts:
        st.error("Deck Empty")
        return

    df = pd.DataFrame(
        {
            "Card": list(counts.keys()),
            "Remaining": list(counts.values()),
        }
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
    )


st.set_page_config(
    page_title="Weighted Draw System",
    layout="wide",
)

initialize_session()

st.title("🎲 Weighted Draw System")

with st.sidebar:
    st.header("Couple Names")

    updated_couples: List[Couple] = []

    for i in range(1, 11):
        existing = st.session_state.couples[i - 1]

        wife_name = st.text_input(
            f"W{i}",
            value=existing.wife_name,
            key=f"wife_{i}",
        )

        husband_name = st.text_input(
            f"H{i}",
            value=existing.husband_name,
            key=f"husband_{i}",
        )

        updated_couples.append(
            Couple(
                number=i,
                husband_name=husband_name,
                wife_name=wife_name,
            )
        )

    if st.button("Update Names"):
        st.session_state.couples = updated_couples
        st.success("Names updated.")

draw_system: DrawSystem = st.session_state.draw_system

controls_col1, controls_col2, controls_col3 = st.columns(3)

with controls_col1:
    wife_draw_count = st.selectbox(
        "Wife Draw Count",
        options=[1, 2, 3, 4],
        index=3,
    )

with controls_col2:
    husband_draw_count = st.selectbox(
        "Husband Draw Count",
        options=[0, 1, 2, 3, 4],
        index=3,
    )

with controls_col3:
    if st.button("🔄 Reset & Reshuffle"):
        st.session_state.draw_system = DrawSystem(
            st.session_state.couples
        )

        st.session_state.history = []
        st.session_state.round_number = 1

        st.rerun()

if st.button("🎯 Run Round", use_container_width=True):
    try:
        result = draw_system.run_round(
            wife_draw_count=wife_draw_count,
            husband_draw_count=husband_draw_count,
        )

        round_result = {
            "Round": st.session_state.round_number,
            "Winner": get_display_name(result["winner"]),
            "Loser": get_display_name(result["loser"]),
            "Wives": ", ".join(
                get_display_name(card)
                for card in result["wives"]
            ),
            "Husbands": ", ".join(
                get_display_name(card)
                for card in result["husbands"]
            ),
        }

        st.session_state.history.append(round_result)
        st.session_state.round_number += 1

        st.success("Round completed.")

    except Exception as error:
        st.error(str(error))

st.divider()

if st.session_state.history:
    latest = st.session_state.history[-1]

    st.header("Latest Round")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Winner", latest["Winner"])

    with col2:
        st.metric("Loser", latest["Loser"])

    st.write(f"**Wives:** {latest['Wives']}")
    st.write(f"**Husbands:** {latest['Husbands']}")

st.divider()

st.header("Round History")

if st.session_state.history:
    history_df = pd.DataFrame(st.session_state.history)

    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("No rounds yet.")

st.divider()

st.header("Live Deck Visualization")

deck_col1, deck_col2 = st.columns(2)
deck_col3, deck_col4 = st.columns(2)

with deck_col1:
    render_deck(
        "Deck 1 — Winners",
        draw_system.deck1,
    )

with deck_col2:
    render_deck(
        "Deck 2 — Losers",
        draw_system.deck2,
    )

with deck_col3:
    render_deck(
        "Deck 3 — Wives",
        draw_system.deck3,
    )

with deck_col4:
    render_deck(
        "Deck 4 — Husbands",
        draw_system.deck4,
    )