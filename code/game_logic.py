"""GUI-independent rules and state for the card game 21."""

import random


class Game21:
    """Manage a round and expose hands, totals and turn state to a GUI."""

    PLAYER = "player"
    DEALER = "dealer"

    PLAYER_TURN = "player_turn"
    DEALER_TURN = "dealer_turn"
    ROUND_OVER = "round_over"

    def __init__(self):
        """Create the game and start a round with two cards in each hand."""
        self.new_round()

    def new_round(self):
        """Shuffle a new deck, reset round state, and deal both opening hands.

        ``deck_position`` tracks the next card in the shuffled ``deck``.
        Hands, turn, result and dealer reveal state are reset.
        """
        self.deck = self.create_deck()
        random.shuffle(self.deck)
        self.deck_position = 0

        self.player_hand = []
        self.dealer_hand = []
        self.dealer_hidden_revealed = False
        self.round_state = self.PLAYER_TURN
        self.current_turn = self.PLAYER
        self.round_result = None

        self.deal_initial_cards()

    def deal_initial_cards(self):
        """Deal two cards to each hand, player first.

        ``new_round`` calls this automatically. Repeated calls are a no-op
        once either hand has cards.
        """
        if self.player_hand or self.dealer_hand:
            return

        self.player_hand = [self.draw_card(), self.draw_card()]
        self.dealer_hand = [self.draw_card(), self.draw_card()]

    def create_deck(self):
        """Return 52 unique rank-and-suit card strings; the deck is not shuffled."""
        ranks = ["A"] + [str(number) for number in range(2, 11)] + ["J", "Q", "K"]
        suits = ["♠", "♥", "♦", "♣"]
        return [f"{rank}{suit}" for rank in ranks for suit in suits]

    def draw_card(self):
        """Return the next card and advance ``deck_position``; raise if empty."""
        if self.deck_position >= len(self.deck):
            raise RuntimeError("The deck is empty.")

        card = self.deck[self.deck_position]
        self.deck_position += 1
        return card

    def card_value(self, card):
        """Score card string ``card``: numbers as marked, faces as 10, Ace as 11.

        ``hand_total`` lowers an Ace to 1 when needed to keep the hand at or
        below 21.
        """
        rank = card[:-1]

        if rank in ("J", "Q", "K"):
            return 10
        if rank == "A":
            return 11
        return int(rank)

    def hand_total(self, hand):
        """Return the best total for list ``hand``, lowering Aces as needed.

        Start with each Ace at 11, then subtract 10 per Ace while the total is
        over 21. This handles hands containing several Aces.
        """
        total = sum(self.card_value(card) for card in hand)
        aces = sum(1 for card in hand if card[:-1] == "A")

        while total > 21 and aces:
            total -= 10
            aces -= 1

        return total

    def player_hit(self):
        """Draw and return one card during the player's turn, else return None.

        A bust reveals the dealer card and resolves the round immediately.
        The returned card lets the GUI update its display.
        """
        if self.round_state != self.PLAYER_TURN or self.current_turn != self.PLAYER:
            return None

        card = self.draw_card()
        self.player_hand.append(card)

        if self.player_total() > 21:
            self.dealer_hidden_revealed = True
            self.decide_winner()

        return card

    def player_total(self):
        """Return the best total for ``player_hand``."""
        return self.hand_total(self.player_hand)

    def visible_dealer_hand(self):
        """Return a display-safe copy of the dealer hand, masking its first card.

        The full hand is returned after ``dealer_hidden_revealed`` is set.
        """
        if not self.dealer_hand:
            return []
        if self.dealer_hidden_revealed:
            return list(self.dealer_hand)
        return ["??", *self.dealer_hand[1:]]

    def dealer_total(self):
        """Return a GUI-safe total, excluding the first card until reveal."""
        if not self.dealer_hidden_revealed:
            return self.hand_total(self.dealer_hand[1:])
        return self.hand_total(self.dealer_hand)

    def reveal_dealer_card(self):
        """Reveal the first dealer card only on the dealer turn or after a round.

        A call during the player's turn has no effect.
        """
        if self.current_turn == self.DEALER or self.round_state == self.ROUND_OVER:
            self.dealer_hidden_revealed = True

    def player_stand(self):
        """Stand, reveal the dealer card, play the dealer hand and resolve.

        Return True if accepted, otherwise False when it is no longer the
        player's turn.
        """
        if self.round_state != self.PLAYER_TURN or self.current_turn != self.PLAYER:
            return False

        self.round_state = self.DEALER_TURN
        self.current_turn = self.DEALER
        self.reveal_dealer_card()
        self.play_dealer_turn()
        self.decide_winner()
        return True

    def play_dealer_turn(self):
        """On the dealer turn, draw below 17 and stand at 17, including soft 17."""
        if self.round_state != self.DEALER_TURN or self.current_turn != self.DEALER:
            return

        while self.hand_total(self.dealer_hand) < 17:
            self.dealer_hand.append(self.draw_card())

    def decide_winner(self):
        """Store and return the result; repeated calls return the same result.

        A player bust can resolve immediately. Otherwise compare both full
        hands after the dealer turn, then reveal the dealer card and end the
        round.
        """
        if self.round_state == self.ROUND_OVER:
            return self.round_result

        player_score = self.player_total()
        dealer_score = self.hand_total(self.dealer_hand)

        if player_score <= 21 and self.round_state == self.PLAYER_TURN:
            return None

        if player_score > 21:
            result = "Player busts. Dealer wins!"
        elif dealer_score > 21:
            result = "Dealer busts. Player wins!"
        elif player_score > dealer_score:
            result = "Player wins!"
        elif dealer_score > player_score:
            result = "Dealer wins!"
        else:
            result = "Push (tie)."

        self.dealer_hidden_revealed = True
        self.round_state = self.ROUND_OVER
        self.current_turn = None
        self.round_result = result
        return result
