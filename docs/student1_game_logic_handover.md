# Student 1 Game Logic Handover

## Import and start a round

`Game21` is in `code/game_logic.py` and does not import PyQt6. Since the GUI
script is also in `code/`, Student 2 can use the existing import style:

```python
from game_logic import Game21

game = Game21()
```

Creating the object starts a round automatically: it creates and shuffles a
fresh 52-card deck, resets the round state, and deals two cards to each hand.
When the GUI's New Round button is pressed, call:

```python
game.new_round()
```

The new hands are already dealt when `new_round()` returns. The GUI does not
need to call `deal_initial_cards()`.

## Hit and Stand

Call `game.player_hit()` when the player presses Hit. It returns the drawn card
string (for example, `"7♣"`) so the GUI can add it to the player's display. It
returns `None` if the hit is rejected because it is not the player's turn. A
busting hit still returns its card, then reveals the dealer's hidden card and
resolves the round.

Call `game.player_stand()` when the player presses Stand. It returns `True` if
the action was accepted and `False` if the round is already over. On an
accepted stand it reveals the hidden card, plays the dealer's turn, and stores
the round result.

## Hands, totals, turn and result

- `game.player_hand` is the list of the player's card strings.
- `game.player_total()` returns the player's best total with Aces handled.
- `game.visible_dealer_hand()` returns the cards safe to show. Before reveal,
  its first item is `"??"`; after reveal, it returns the full hand.
- `game.dealer_total()` returns the display-safe dealer total. Before reveal,
  it counts only visible dealer cards; after reveal, it counts the full hand.
- `game.current_turn` is `Game21.PLAYER`, `Game21.DEALER`, or `None` after the
  round ends.
- `game.round_state` is `Game21.PLAYER_TURN`, `Game21.DEALER_TURN`, or
  `Game21.ROUND_OVER`.
- `game.round_result` is `None` while the round is active, then one of
  `"Player busts. Dealer wins!"`, `"Dealer busts. Player wins!"`,
  `"Player wins!"`, `"Dealer wins!"`, or `"Push (tie)."`.
- `game.dealer_hidden_revealed` is `False` until the player's turn ends, then
  becomes `True`. The stand action or a player bust reveals the card.

For the GUI's dealer display, use `visible_dealer_hand()` and `dealer_total()`
rather than calculating a total from `dealer_hand`. The latter contains the
real hidden card so the game logic can resolve the round correctly.

## Demonstration talking points

- `Game21` keeps the rules and round data in a standalone Python module, so it
  can be imported without creating a PyQt window.
- Each round builds one 52-card deck, shuffles it, and advances a deck pointer
  when drawing, preventing a card from being dealt twice.
- `hand_total()` starts Aces at 11 and subtracts 10 from an Ace when the hand
  would otherwise exceed 21. It repeats this for multiple Aces.
- The player may hit while their turn is active. A bust reveals the hole card
  and immediately resolves the round. Standing reveals it and starts the
  dealer's automatic turn.
- The dealer draws below 17 and stands at 17 or above. Because totals use the
  same Ace rules, the dealer stands on soft 17 as well.
- The GUI gets a masked dealer hand and a visible-only total until reveal;
  round resolution still uses the dealer's complete hand.
- Tests use Python's built-in `unittest` and fixed card sequences for repeatable
  checks of scoring, turn changes, results, hidden-card behavior and imports.

Run the logic tests from the project root with:

```bash
python3 -m unittest -v
```
