"""
Test with 0.25 Kelly to see bet sizes
"""
import random
from test_6_agent_vs_agent import *

random.seed(100)

print("="*70)
print("TESTING 0.25 KELLY (QUARTER-KELLY)")
print("="*70)

# Game 1
hands, deck = deal_hands()
new_hands, discards, discarded_cards, new_deck = apply_discards_and_draws(hands, deck)

player1_hand = new_hands[0]
player2_hand = new_hands[1]
player1_discard_count = discards[0]
player2_discard_count = discards[1]

player1_bankroll = 100000.0
player2_bankroll = 100000.0

print("\nGame 1 Analysis:")
print(f"Bankroll: ${player1_bankroll:.0f}")

# Calculate P1 probability
player1_knowledge_deck = [c for c in init_standard_deck() if c not in player1_hand]
p_player1_wins_opponent = estimate_opp_winprob_given_discards(
    agent_hand=player1_hand,
    opponent_discard_count=player2_discard_count,
    deck=player1_knowledge_deck,
    discard_func=rule_based_discard,
    n_samples=1000)
p_player1_win = 1.0 - p_player1_wins_opponent

print(f"P1 win probability: {p_player1_win:.1%}")

# Calculate Kelly with 0.25 multiplier
edge = 2 * p_player1_win - 1
kelly_fraction = edge * 0.25
bet_amount = kelly_fraction * player1_bankroll

print(f"Edge (2p-1): {edge:.4f}")
print(f"Kelly fraction (0.25 * edge): {kelly_fraction:.4f}")
print(f"Bet amount (kelly_fraction * bankroll): ${bet_amount:.2f}")
print(f"This is {(bet_amount/player1_bankroll)*100:.2f}% of bankroll")

print("\n" + "="*70)
print("RUNNING 10 GAMES WITH 0.25 KELLY")
print("="*70)

random.seed(100)
player1_bankroll = 100000.0
player2_bankroll = 100000.0

for game_num in range(1, 11):
    hands, deck = deal_hands()
    new_hands, discards, discarded_cards, new_deck = apply_discards_and_draws(hands, deck)
    
    player1_hand = new_hands[0]
    player2_hand = new_hands[1]
    player1_discard_count = discards[0]
    player2_discard_count = discards[1]
    
    print(f"\nGame {game_num}: P1=${player1_bankroll:.2f}, P2=${player2_bankroll:.2f}")
    
    player1_bankroll, player2_bankroll, game_info = play_single_game(
        player1_hand, player2_hand,
        player1_discard_count, player2_discard_count,
        player1_bankroll, player2_bankroll,
        "accurate", "accurate",
        kelly_multiplier=0.25,
        verbose=True
    )
    
    print(f"  Result: {game_info['result']}")
    print(f"  After: P1=${player1_bankroll:.2f}, P2=${player2_bankroll:.2f}")

print(f"\n{'='*70}")
print(f"FINAL AFTER 10 GAMES:")
print(f"Player 1: ${player1_bankroll:.2f} (change: {player1_bankroll - 100000:+.2f})")
print(f"Player 2: ${player2_bankroll:.2f} (change: {player2_bankroll - 100000:+.2f})")
print(f"{'='*70}")
