"""
Test the CORRECTED Kelly formula with pot odds
"""
import random
from test_6_agent_vs_agent import *

print("="*70)
print("TESTING CORRECTED KELLY FORMULA (with pot odds)")
print("="*70)

bankroll = 100000.0
pot = 2.0

print(f"\nBankroll: ${bankroll:.0f}")
print(f"Pot: ${pot:.0f}")
print("\nCorrect Kelly formula: f* = p - q/b, where b = pot/bet")
print("Optimal bet = (p * bankroll * pot) / (pot + q * bankroll)")
print()

test_cases = [
    ("Slight edge", 0.52),
    ("Moderate edge", 0.60),
    ("Strong edge", 0.70),
    ("Very strong edge", 0.80),
    ("Overwhelming edge", 0.90),
]

print(f"{'Scenario':<20} {'Win Prob':<10} {'Bet (0.25x)':<15} {'% Bankroll':<15} {'Pot Odds b':<12}")
print("-"*75)

for scenario, p_win in test_cases:
    bet, kelly_frac, should_bet = calculate_kelly_bet_size(p_win, bankroll, pot, kelly_multiplier=0.25)
    pct_bankroll = (bet / bankroll) * 100
    # b = pot / bet (pot odds)
    pot_odds_b = pot / bet if bet > 0 else 0
    print(f"{scenario:<20} {p_win:<10.1%} ${bet:<14.2f} {pct_bankroll:<14.3f}% {pot_odds_b:<11.4f}")

print("\n" + "="*70)
print("COMPARE: Old formula vs New formula")
print("="*70)

p_win = 0.674  # 67.4% like in Game 1
q = 1 - p_win

# Old formula (WRONG)
edge_old = 2 * p_win - 1
kelly_frac_old = edge_old * 0.25
bet_old = kelly_frac_old * bankroll

# New formula (CORRECT)
bet_new = (p_win * bankroll * pot) / (pot + q * bankroll) * 0.25

print(f"\nWin probability: {p_win:.1%}")
print(f"Bankroll: ${bankroll:.0f}")
print(f"Pot: ${pot:.0f}")
print()
print(f"OLD formula (2p-1): bet = ${bet_old:.2f} ({(bet_old/bankroll)*100:.2f}% of bankroll)")
print(f"NEW formula (pot odds): bet = ${bet_new:.2f} ({(bet_new/bankroll)*100:.2f}% of bankroll)")
print()
print(f"Difference: ${abs(bet_new - bet_old):.2f}")
print(f"NEW bet is {bet_new/bet_old:.2f}x the OLD bet")

print("\n" + "="*70)
print("RUNNING 10 GAMES WITH CORRECTED FORMULA")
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
