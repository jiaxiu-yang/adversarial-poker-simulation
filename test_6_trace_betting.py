"""
Trace through the betting decision logic to see what's happening
"""
import random
from test_6_agent_vs_agent import *

random.seed(100)

# Game 1
hands, deck = deal_hands()
new_hands, discards, discarded_cards, new_deck = apply_discards_and_draws(hands, deck)

player1_hand = new_hands[0]
player2_hand = new_hands[1]
player1_discard_count = discards[0]
player2_discard_count = discards[1]

print("="*70)
print("TRACING GAME 1 DECISION MAKING")
print("="*70)

# Simulate the decision process
player1_bankroll = 100000.0
player2_bankroll = 100000.0
ante = 1.0

print(f"\nStarting bankrolls: P1=${player1_bankroll:.2f}, P2=${player2_bankroll:.2f}")

# Deduct antes
player1_bankroll -= ante
player2_bankroll -= ante
pot = ante * 2

print(f"After antes: P1=${player1_bankroll:.2f}, P2=${player2_bankroll:.2f}")
print(f"Pot: ${pot:.2f}")

# Calculate probabilities (Player 1's perspective)
player1_knowledge_deck = [c for c in init_standard_deck() if c not in player1_hand]
p_player1_wins_opponent = estimate_opp_winprob_given_discards(
    agent_hand=player1_hand,
    opponent_discard_count=player2_discard_count,
    deck=player1_knowledge_deck,
    discard_func=rule_based_discard,
    n_samples=1000)

p_player1_win = 1.0 - p_player1_wins_opponent

print(f"\nPlayer 1's perspective:")
print(f"  P(opponent wins) = {p_player1_wins_opponent:.4f}")
print(f"  P(Player 1 wins) = {p_player1_win:.4f} = {p_player1_win*100:.1f}%")

# Apply style adjustment (accurate = 1.0, no change)
p_player1_adjusted = adjust_probability_by_style(p_player1_win, 1.0)
print(f"  After style adjustment (accurate): {p_player1_adjusted:.4f} = {p_player1_adjusted*100:.1f}%")

# Kelly decision for Player 1
print(f"\nPlayer 1 Kelly calculation:")
print(f"  Bankroll: ${player1_bankroll:.2f}")
print(f"  Pot: ${pot:.2f}")
print(f"  Win probability: {p_player1_adjusted:.4f}")

edge = 2.0 * p_player1_adjusted - 1.0
print(f"  Edge (2p - 1): {edge:.4f}")

# Using the NEW formula
bet_formula_result = pot * edge * 1.0  # kelly_multiplier=1.0
print(f"  Formula: bet = pot * edge * kelly_multiplier")
print(f"  Formula: bet = {pot} * {edge:.4f} * 1.0 = ${bet_formula_result:.4f}")

# What calculate_kelly_bet_size returns
bet_amount, kelly_fraction, should_bet = calculate_kelly_bet_size(
    p_player1_adjusted, player1_bankroll, pot, kelly_multiplier=1.0)

print(f"\n  calculate_kelly_bet_size returns:")
print(f"    bet_amount: ${bet_amount:.4f}")
print(f"    kelly_fraction: {kelly_fraction:.6f} ({kelly_fraction*100:.4f}% of bankroll)")
print(f"    should_bet: {should_bet}")

# What kelly_decision_player1 does
p1_action, p1_amount, p1_kelly = kelly_decision_player1(
    p_player1_adjusted, player1_bankroll, pot, kelly_multiplier=1.0)

print(f"\n  kelly_decision_player1 returns:")
print(f"    action: {p1_action}")
print(f"    amount: ${p1_amount:.4f}")
print(f"    kelly_fraction: {p1_kelly:.6f}")

print("\n" + "="*70)
print("ANALYSIS")
print("="*70)
print(f"\nWith pot=${pot} and win probability={p_player1_adjusted:.1%}:")
print(f"  Edge = {edge:.4f}")
print(f"  Bet = {pot} * {edge:.4f} = ${bet_formula_result:.4f}")
print(f"\nThis is only {(bet_formula_result/player1_bankroll)*100:.6f}% of the ${player1_bankroll:.0f} bankroll!")
print(f"\nThe problem: Pot is too small ($2) relative to bankroll ($100,000)")
print(f"So even with 67% win rate, the bet is less than $1")
