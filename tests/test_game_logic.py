"""Standard-library tests for the GUI-independent Game21 rules."""

from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CODE_DIRECTORY = PROJECT_ROOT / "code"
sys.path.insert(0, str(CODE_DIRECTORY))

from game_logic import Game21  # noqa: E402


class Game21Tests(unittest.TestCase):
    """Check deck, scoring, turn, visibility and round-resolution behavior."""

    def setUp(self):
        """Create a predictable game by disabling random deck reordering."""
        self.shuffle_patch = patch("game_logic.random.shuffle", side_effect=lambda deck: None)
        self.shuffle_mock = self.shuffle_patch.start()
        self.addCleanup(self.shuffle_patch.stop)
        self.game = Game21()

    def make_game(self, player_hand, dealer_hand, upcoming_cards=()):
        """Install unique deterministic hands and cards for one test scenario.

        ``player_hand`` and ``dealer_hand`` are the four opening cards, in
        player-then-dealer order. ``upcoming_cards`` are the exact cards that
        future hits will draw. The rest of the standard deck is appended so
        the test still operates on a 52-card, duplicate-free deck.
        """
        game = self.game
        opening_cards = list(player_hand) + list(dealer_hand)
        arranged_cards = opening_cards + list(upcoming_cards)
        self.assertEqual(len(arranged_cards), len(set(arranged_cards)))
        game.deck = arranged_cards + [
            card for card in game.create_deck() if card not in arranged_cards
        ]
        game.deck_position = len(opening_cards)
        game.player_hand = list(player_hand)
        game.dealer_hand = list(dealer_hand)
        game.dealer_hidden_revealed = False
        game.round_state = Game21.PLAYER_TURN
        game.current_turn = Game21.PLAYER
        game.round_result = None
        return game

    def test_deck_has_52_unique_cards(self):
        """The standard deck contains each rank and suit combination once."""
        deck = self.game.create_deck()

        self.assertEqual(len(deck), 52)
        self.assertEqual(len(set(deck)), 52)

    def test_initial_deal_gives_two_cards_to_each_hand(self):
        """A new game deals two cards to both hands and advances the pointer."""
        self.assertEqual(self.game.player_hand, ["A♠", "A♥"])
        self.assertEqual(self.game.dealer_hand, ["A♦", "A♣"])
        self.assertEqual(self.game.deck_position, 4)
        self.assertEqual(self.game.round_state, Game21.PLAYER_TURN)
        self.assertEqual(self.game.current_turn, Game21.PLAYER)

    def test_repeated_initial_dealing_does_not_change_the_hands(self):
        """Calling the initial deal helper again does not draw more cards."""
        player_hand = list(self.game.player_hand)
        dealer_hand = list(self.game.dealer_hand)

        self.game.deal_initial_cards()

        self.assertEqual(self.game.player_hand, player_hand)
        self.assertEqual(self.game.dealer_hand, dealer_hand)
        self.assertEqual(self.game.deck_position, 4)

    def test_number_and_face_card_values(self):
        """Number cards retain their number and face cards count as ten."""
        self.assertEqual(self.game.card_value("2♠"), 2)
        self.assertEqual(self.game.card_value("10♥"), 10)
        for face_card in ("J♠", "Q♥", "K♦"):
            with self.subTest(face_card=face_card):
                self.assertEqual(self.game.card_value(face_card), 10)

    def test_single_ace_is_high_or_low_when_needed(self):
        """A single Ace is 11 when safe and becomes 1 to avoid a bust."""
        self.assertEqual(self.game.hand_total(["A♠", "9♥"]), 20)
        self.assertEqual(self.game.hand_total(["A♠", "9♥", "5♦"]), 15)

    def test_multiple_aces_are_adjusted_one_at_a_time(self):
        """Several Aces can be high or low without forcing a valid hand to bust."""
        self.assertEqual(self.game.hand_total(["A♠", "A♥"]), 12)
        self.assertEqual(self.game.hand_total(["A♠", "A♥", "9♦"]), 21)
        self.assertEqual(self.game.hand_total(["A♠", "A♥", "9♦", "K♣"]), 21)

    def test_player_can_hit_repeatedly_and_then_stand(self):
        """Valid hits add cards while the turn stays with the player."""
        game = self.make_game(
            ["10♠", "6♥"], ["9♠", "8♥"], ["2♦", "3♦"]
        )

        self.assertEqual(game.player_hit(), "2♦")
        self.assertEqual(game.player_total(), 18)
        self.assertEqual(game.current_turn, Game21.PLAYER)
        self.assertEqual(game.player_hit(), "3♦")
        self.assertEqual(game.player_total(), 21)
        self.assertTrue(game.player_stand())
        self.assertEqual(game.round_state, Game21.ROUND_OVER)

    def test_player_bust_ends_round_and_reveals_dealer_card(self):
        """A hit over 21 resolves the loss immediately and reveals the hole card."""
        game = self.make_game(
            ["10♠", "7♥"], ["9♠", "8♥"], ["5♦"]
        )

        self.assertEqual(game.player_hit(), "5♦")
        self.assertEqual(game.player_total(), 22)
        self.assertEqual(game.round_result, "Player busts. Dealer wins!")
        self.assertTrue(game.dealer_hidden_revealed)
        self.assertEqual(game.round_state, Game21.ROUND_OVER)

    def test_dealer_hits_below_17_until_reaching_17_or_more(self):
        """The dealer draws repeatedly from 14 and stops after reaching 19."""
        game = self.make_game(
            ["10♠", "8♥"], ["10♦", "4♣"], ["2♥", "3♣"]
        )

        self.assertTrue(game.player_stand())
        self.assertEqual(game.dealer_hand, ["10♦", "4♣", "2♥", "3♣"])
        self.assertEqual(game.hand_total(game.dealer_hand), 19)
        self.assertEqual(game.deck_position, 6)

    def test_dealer_stands_at_17_and_above(self):
        """Hard totals of 17 and 18 do not cause the dealer to draw."""
        scenarios = (
            (["10♦", "7♣"], 17),
            (["10♦", "8♣"], 18),
        )
        for dealer_hand, expected_total in scenarios:
            with self.subTest(expected_total=expected_total):
                game = self.make_game(["10♠", "6♥"], dealer_hand, ["2♦"])
                self.assertTrue(game.player_stand())
                self.assertEqual(game.hand_total(game.dealer_hand), expected_total)
                self.assertEqual(game.deck_position, 4)

    def test_dealer_stands_on_soft_17(self):
        """Ace plus six is a soft 17 and the dealer stands without drawing."""
        game = self.make_game(
            ["10♠", "8♥"], ["A♣", "6♦"], ["2♠"]
        )

        self.assertTrue(game.player_stand())
        self.assertEqual(game.hand_total(game.dealer_hand), 17)
        self.assertEqual(game.deck_position, 4)

    def test_dealer_busts_after_drawing(self):
        """The dealer draws at 16, busts on 8, and awards the player the win."""
        game = self.make_game(
            ["10♠", "8♥"], ["10♦", "6♣"], ["8♠"]
        )

        self.assertTrue(game.player_stand())
        self.assertEqual(game.hand_total(game.dealer_hand), 24)
        self.assertEqual(game.round_result, "Dealer busts. Player wins!")

    def test_player_wins_with_higher_total(self):
        """A higher player total wins when neither hand busts."""
        game = self.make_game(["10♠", "K♥"], ["10♦", "9♣"])

        game.player_stand()

        self.assertEqual(game.round_result, "Player wins!")

    def test_dealer_wins_with_higher_total(self):
        """A higher dealer total wins when neither hand busts."""
        game = self.make_game(["10♠", "8♥"], ["10♦", "Q♣"])

        game.player_stand()

        self.assertEqual(game.round_result, "Dealer wins!")

    def test_equal_totals_result_in_a_push(self):
        """Equal totals resolve as a push rather than a win for either side."""
        game = self.make_game(["10♠", "Q♥"], ["K♦", "10♣"])

        game.player_stand()

        self.assertEqual(game.round_result, "Push (tie).")

    def test_new_round_resets_state_and_deals_a_fresh_hand(self):
        """Starting another round resets hands, pointer, turn, result and reveal."""
        self.game.player_stand()
        self.shuffle_mock.reset_mock()

        self.game.new_round()

        self.shuffle_mock.assert_called_once_with(self.game.deck)
        self.assertEqual(len(self.game.player_hand), 2)
        self.assertEqual(len(self.game.dealer_hand), 2)
        self.assertEqual(self.game.deck_position, 4)
        self.assertEqual(self.game.round_state, Game21.PLAYER_TURN)
        self.assertEqual(self.game.current_turn, Game21.PLAYER)
        self.assertFalse(self.game.dealer_hidden_revealed)
        self.assertIsNone(self.game.round_result)

    def test_actions_are_rejected_after_round_ends(self):
        """Further hits and stands do not change a completed round."""
        game = self.make_game(["10♠", "8♥"], ["10♦", "9♣"], ["2♦"])
        game.player_stand()
        saved_player_hand = list(game.player_hand)
        saved_dealer_hand = list(game.dealer_hand)
        saved_position = game.deck_position

        self.assertIsNone(game.player_hit())
        self.assertFalse(game.player_stand())
        self.assertEqual(game.player_hand, saved_player_hand)
        self.assertEqual(game.dealer_hand, saved_dealer_hand)
        self.assertEqual(game.deck_position, saved_position)

    def test_hidden_card_and_visible_dealer_total_are_display_safe(self):
        """The hidden Ace is masked and excluded until the player stands."""
        game = self.make_game(["10♦", "8♥"], ["A♠", "7♥"])

        self.assertEqual(game.visible_dealer_hand(), ["??", "7♥"])
        self.assertEqual(game.dealer_total(), 7)
        self.assertFalse(game.dealer_hidden_revealed)

        self.assertTrue(game.player_stand())

        self.assertEqual(game.visible_dealer_hand(), ["A♠", "7♥"])
        self.assertEqual(game.dealer_total(), 18)
        self.assertTrue(game.dealer_hidden_revealed)

    def test_dealer_card_cannot_be_revealed_during_player_turn(self):
        """A direct reveal request during the player's turn has no effect."""
        game = self.make_game(["10♦", "8♥"], ["A♠", "7♥"])

        game.reveal_dealer_card()

        self.assertFalse(game.dealer_hidden_revealed)
        self.assertEqual(game.visible_dealer_hand(), ["??", "7♥"])
        self.assertEqual(game.dealer_total(), 7)

    def test_repeated_winner_resolution_preserves_the_result_and_state(self):
        """Resolving an ended round again returns its saved result unchanged."""
        game = self.make_game(["10♠", "8♥"], ["10♦", "9♣"])
        game.player_stand()
        result = game.round_result
        player_hand = list(game.player_hand)
        dealer_hand = list(game.dealer_hand)
        deck_position = game.deck_position

        self.assertEqual(game.decide_winner(), result)
        self.assertEqual(game.round_result, result)
        self.assertEqual(game.player_hand, player_hand)
        self.assertEqual(game.dealer_hand, dealer_hand)
        self.assertEqual(game.deck_position, deck_position)

    def test_importing_game_logic_does_not_import_or_start_gui(self):
        """A clean process can import and instantiate logic without PyQt6."""
        script = (
            "import sys; from game_logic import Game21; Game21(); "
            "assert 'PyQt6' not in sys.modules; assert 'app' not in sys.modules"
        )
        completed = subprocess.run(
            [sys.executable, "-c", script],
            cwd=CODE_DIRECTORY,
            check=False,
            capture_output=True,
            text=True,
        )

        self.assertEqual(completed.returncode, 0, completed.stderr)


if __name__ == "__main__":
    unittest.main()
