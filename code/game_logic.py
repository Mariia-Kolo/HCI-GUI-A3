"""game rules and state for 21"""

import random


class Game21:
    """run a round and share its hands and state with the gui"""

    PLAYER = "player"
    DEALER = "dealer"

    PLAYER_TURN = "player_turn"
    DEALER_TURN = "dealer_turn"
    ROUND_OVER = "round_over"

    def __init__(self, initial_balance=1000, min_bet=100):
        """start a new game with stats, betting balance, and opening hands"""
        self.initial_balance = initial_balance
        self.min_bet = min_bet
        self.balance = initial_balance
        self.current_bet = min_bet

        self.wins = 0
        self.losses = 0
        self.ties = 0

        self.new_round()


    def set_bet(self, amount):
        """validate and set the current bet (minimum 100, up to current balance)"""
        if self.balance < self.min_bet:
            self.current_bet = 0
            return False

        if amount < self.min_bet:
            amount = self.min_bet
        elif amount > self.balance:
            amount = self.balance

        self.current_bet = int(amount)
        return True

    def place_bet_and_start_round(self, amount=None):
        """apply the chosen bet and start a new round"""
        if amount is not None:
            if not self.set_bet(amount):
                return False
        elif self.balance < self.min_bet:
            return False

        self.new_round()
        return True

    def record_outcome(self, result_text):
        """update wins/losses/ties and adjust balance based on round result"""
        if not result_text:
            return
        if "Player wins" in result_text:
            self.wins += 1
            self.balance += self.current_bet
        elif "Dealer wins" in result_text:
            self.losses += 1
            self.balance -= self.current_bet
        else:
            self.ties += 1

    def get_money_summary(self):
        """return initial balance, current balance, and active bet"""
        return {
            "initial": self.initial_balance,
            "current": self.balance,
            "bet": self.current_bet,
        }

    def get_stats_summary(self):
        """return win, loss, and tie counts"""
        return {
            "wins": self.wins,
            "losses": self.losses,
            "ties": self.ties,
        }

    def reset_game_state(self):
        """reset balance to initial amount and clear stats"""
        self.balance = self.initial_balance
        self.current_bet = self.min_bet
        self.wins = 0
        self.losses = 0
        self.ties = 0
        self.new_round()

    def new_round(self):
        """start a new round and deal the opening hands.

        ``deck_position`` points to the next card. this also resets the hands
        the turn the result and the dealer card reveal.
        """
        if self.balance >= self.min_bet and (
            self.current_bet < self.min_bet or self.current_bet > self.balance
        ):
            self.current_bet = min(self.min_bet, self.balance)
        elif self.balance < self.min_bet:
            self.current_bet = 0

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
        """deal two cards to each hand. the player gets cards first.

        ``new_round`` calls this. calling it again does nothing once either
        hand has cards.
        """
        if self.player_hand or self.dealer_hand:
            return

        self.player_hand = [self.draw_card(), self.draw_card()]
        self.dealer_hand = [self.draw_card(), self.draw_card()]

    def create_deck(self):
        """make 52 different cards. this method does not shuffle them"""
        ranks = ["A"] + [str(number) for number in range(2, 11)] + ["J", "Q", "K"]
        suits = ["♠", "♥", "♦", "♣"]
        return [f"{rank}{suit}" for rank in ranks for suit in suits]

    def draw_card(self):
        """return the next card and move ``deck_position`` forward.

        raise an error if there are no cards left.
        """
        if self.deck_position >= len(self.deck):
            raise RuntimeError("The deck is empty.")

        card = self.deck[self.deck_position]
        self.deck_position += 1
        return card

    def card_value(self, card):
        """get the value of card ``card``.

        number cards keep their value. j q and k are worth 10. an ace starts
        at 11. ``hand_total`` can lower it to 1.
        """
        rank = card[:-1]

        if rank in ("J", "Q", "K"):
            return 10
        if rank == "A":
            return 11
        return int(rank)

    def hand_total(self, hand):
        """get the best total for the cards in ``hand``.

        count each ace as 11 first. if the hand is over 21 lower an ace by 10.
        repeat for more aces until the hand is safe or there are no aces left.
        """
        total = sum(self.card_value(card) for card in hand)
        aces = sum(1 for card in hand if card[:-1] == "A")

        while total > 21 and aces:
            total -= 10
            aces -= 1

        return total

    def player_hit(self):
        """give the player a card during their turn.

        return the card so the gui can show it. return None if it is not the
        player's turn. if the player busts reveal the dealer card and end the
        round.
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
        """get the best total for the player's hand"""
        return self.hand_total(self.player_hand)

    def visible_dealer_hand(self):
        """return the dealer cards that are ok to show.

        show ?? for the first card until ``dealer_hidden_revealed`` is true.
        return a copy so the gui cannot change the real hand.
        """
        if not self.dealer_hand:
            return []
        if self.dealer_hidden_revealed:
            return list(self.dealer_hand)
        return ["??", *self.dealer_hand[1:]]

    def dealer_total(self):
        """get the dealer total to show. leave out the hidden card until reveal"""
        if not self.dealer_hidden_revealed:
            return self.hand_total(self.dealer_hand[1:])
        return self.hand_total(self.dealer_hand)

    def reveal_dealer_card(self):
        """show the first dealer card on the dealer turn.

        calling this during the player's turn does nothing.
        """
        if self.current_turn == self.DEALER or self.round_state == self.ROUND_OVER:
            self.dealer_hidden_revealed = True

    def player_stand(self):
        """end the player's turn and play the dealer hand.

        return True if the stand worked. return False if it is not the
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
        """the dealer draws below 17 and stands at 17 including soft 17"""
        if self.round_state != self.DEALER_TURN or self.current_turn != self.DEALER:
            return

        while self.hand_total(self.dealer_hand) < 17:
            self.dealer_hand.append(self.draw_card())

    def decide_winner(self):
        """work out the winner and save the result.

        a player bust ends the round right away. otherwise compare both hands
        after the dealer turn. show the hidden card and end the round. calling
        this again returns the saved result.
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
        self.record_outcome(result)
        return result
