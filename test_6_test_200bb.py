"""
Test with $200 starting bankroll (200 BB depth)
"""
import random
from test_6_agent_vs_agent import *

print("="*70)
print("TESTING WITH $200 STARTING BANKROLL (200 BB)")
print("="*70)
print("Ante: $1 (= 1 BB)")
print("Starting stack: $200 (= 200 BB)")
print("This is standard poker cash game depth")
print()

random.seed(100)
player1_bankroll = 200.0
player2_bankroll = 200.0

print("Running 20 games: Accurate vs Accurate")
print("="*70)

for game_num in range(1, 21):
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
    
    # Check for bankruptcy
    if player1_bankroll <= 0:
        print(f"\n!!! PLAYER 1 BANKRUPT after {game_num} games !!!")
        break
    elif player2_bankroll <= 0:
        print(f"\n!!! PLAYER 2 BANKRUPT after {game_num} games !!!")
        break

print(f"\n{'='*70}")
print(f"FINAL AFTER {game_num} GAMES:")
print(f"Player 1: ${player1_bankroll:.2f} (change: {player1_bankroll - 200:+.2f}, {((player1_bankroll/200)-1)*100:+.1f}%)")
print(f"Player 2: ${player2_bankroll:.2f} (change: {player2_bankroll - 200:+.2f}, {((player2_bankroll/200)-1)*100:+.1f}%)")
print(f"{'='*70}")

# Show bet sizes relative to stack
print("\nBet sizes with $200 stack:")
bankroll = 200.0
pot = 2.0

test_probs = [0.55, 0.65, 0.75, 0.85, 0.95]
print(f"\n{'Win Prob':<12} {'Bet Size':<12} {'% of Stack':<12} {'% of Pot':<12}")
print("-"*50)
for p in test_probs:
    bet, _, _ = calculate_kelly_bet_size(p, bankroll, pot, kelly_multiplier=0.25)
    pct_stack = (bet / bankroll) * 100
    pct_pot = (bet / pot) * 100
    print(f"{p:<12.0%} ${bet:<11.2f} {pct_stack:<11.2f}% {pct_pot:<11.0f}%")
