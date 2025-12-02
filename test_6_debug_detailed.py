"""
Super detailed debug to see probability calculations
"""
import random
from test_6_agent_vs_agent import *

random.seed(100)

# Just run game 1
hands, deck = deal_hands()
new_hands, discards, discarded_cards, new_deck = apply_discards_and_draws(hands, deck)

player1_hand = new_hands[0]
player2_hand = new_hands[1]
player1_discard_count = discards[0]
player2_discard_count = discards[1]

print("="*70)
print("GAME 1 - DETAILED ANALYSIS")
print("="*70)

# Print actual hands
print("\nPlayer 1 hand (final):")
for card in player1_hand:
    print(f"  {card}")
print(f"Player 1 rank: {evaluate_hand(player1_hand)}")
print(f"Player 1 discarded: {player1_discard_count} cards")

print("\nPlayer 2 hand (final):")
for card in player2_hand:
    print(f"  {card}")
print(f"Player 2 rank: {evaluate_hand(player2_hand)}")
print(f"Player 2 discarded: {player2_discard_count} cards")

# True winner
winner = compare_poker_hands(player1_hand, player2_hand)
if winner > 0:
    print(f"\nTRUE WINNER: Player 1")
elif winner < 0:
    print(f"\nTRUE WINNER: Player 2")
else:
    print(f"\nTRUE WINNER: Tie")

print("\n" + "="*70)
print("PROBABILITY CALCULATIONS")
print("="*70)

# Player 1's perspective
print("\n--- Player 1's Perspective ---")
player1_knowledge_deck = [c for c in init_standard_deck() if c not in player1_hand]
print(f"Player 1 knows their own hand ({len(player1_hand)} cards)")
print(f"Player 1's knowledge deck size: {len(player1_knowledge_deck)} cards")
print(f"Player 1 knows opponent discarded: {player2_discard_count} cards")

p_player1_wins_opponent = estimate_opp_winprob_given_discards(
    agent_hand=player1_hand,
    opponent_discard_count=player2_discard_count,
    deck=player1_knowledge_deck,
    discard_func=rule_based_discard,
    n_samples=1000)

print(f"P(opponent beats Player 1) from P1's view: {p_player1_wins_opponent:.4f}")
p_player1_win = 1.0 - p_player1_wins_opponent
print(f"P(Player 1 wins) from P1's view: {p_player1_win:.4f} = {p_player1_win*100:.1f}%")

# Player 2's perspective
print("\n--- Player 2's Perspective ---")
player2_knowledge_deck = [c for c in init_standard_deck() if c not in player2_hand]
print(f"Player 2 knows their own hand ({len(player2_hand)} cards)")
print(f"Player 2's knowledge deck size: {len(player2_knowledge_deck)} cards")
print(f"Player 2 knows opponent discarded: {player1_discard_count} cards")

p_player2_wins_opponent = estimate_opp_winprob_given_discards(
    agent_hand=player2_hand,
    opponent_discard_count=player1_discard_count,
    deck=player2_knowledge_deck,
    discard_func=rule_based_discard,
    n_samples=1000)

print(f"P(opponent beats Player 2) from P2's view: {p_player2_wins_opponent:.4f}")
p_player2_win = 1.0 - p_player2_wins_opponent
print(f"P(Player 2 wins) from P2's view: {p_player2_win:.4f} = {p_player2_win*100:.1f}%")

print("\n" + "="*70)
print("SANITY CHECK")
print("="*70)
print(f"P1 thinks they win: {p_player1_win*100:.1f}%")
print(f"P2 thinks they win: {p_player2_win*100:.1f}%")
print(f"SUM: {(p_player1_win + p_player2_win)*100:.1f}%")
print(f"\n⚠️  These should NOT sum to 100% because they're independent perspectives!")
print(f"⚠️  But if BOTH are very high, something is wrong with the estimation!")
