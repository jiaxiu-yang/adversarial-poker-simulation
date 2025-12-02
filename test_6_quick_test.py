"""
Quick test of new Kelly formula with larger bankroll
"""
import random
from test_6_agent_vs_agent import *

# Test the new Kelly formula
print("="*70)
print("TESTING NEW KELLY FORMULA")
print("="*70)

bankroll = 100000.0
pot = 2.0

test_cases = [
    ("Weak edge", 0.52),
    ("Moderate edge", 0.60),
    ("Strong edge", 0.70),
    ("Very strong edge", 0.80),
    ("Overwhelming edge", 0.90),
]

print("\nWith pot=$2, bankroll=$100,000:")
print(f"{'Scenario':<20} {'Win Prob':<10} {'Bet Amount':<15} {'% of Bankroll':<15} {'% of Pot':<10}")
print("-"*70)

for scenario, p_win in test_cases:
    bet, kelly_frac, should_bet = calculate_kelly_bet_size(p_win, bankroll, pot, kelly_multiplier=1.0)
    pct_bankroll = (bet / bankroll) * 100
    pct_pot = (bet / pot) * 100
    print(f"{scenario:<20} {p_win:<10.1%} ${bet:<14.2f} {pct_bankroll:<14.3f}% {pct_pot:<9.1f}%")

print("\n" + "="*70)
print("RUNNING 10 GAMES: ACCURATE vs ACCURATE")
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
        kelly_multiplier=1.0,
        verbose=True
    )
    
    print(f"  Result: {game_info['result']}")
    print(f"  After: P1=${player1_bankroll:.2f}, P2=${player2_bankroll:.2f}")

print(f"\n{'='*70}")
print(f"FINAL AFTER 10 GAMES:")
print(f"Player 1: ${player1_bankroll:.2f}")
print(f"Player 2: ${player2_bankroll:.2f}")
print(f"Change: P1={player1_bankroll - 100000:.2f}, P2={player2_bankroll - 100000:.2f}")
print(f"{'='*70}")
