"""
Debug version to see what's happening in agent vs agent games
"""
import random
from test_6_agent_vs_agent import *

# Run just the first 5 games with full debug output
random.seed(100)

player1_bankroll = 100.0
player2_bankroll = 100.0

player1_style = "accurate"
player2_style = "accurate"

print(f"Starting bankrolls: P1=${player1_bankroll:.2f}, P2=${player2_bankroll:.2f}")
print("="*70)

for game_num in range(1, 6):
    print(f"\n{'='*70}")
    print(f"GAME {game_num}")
    print(f"{'='*70}")
    print(f"Before game: P1=${player1_bankroll:.2f}, P2=${player2_bankroll:.2f}")
    
    # Deal hands
    hands, deck = deal_hands()
    new_hands, discards, discarded_cards, new_deck = apply_discards_and_draws(hands, deck)
    
    player1_hand = new_hands[0]
    player2_hand = new_hands[1]
    player1_discard_count = discards[0]
    player2_discard_count = discards[1]
    
    print(f"\nPlayer 1 hand: {player1_hand}")
    print(f"Player 1 discarded: {player1_discard_count} cards")
    print(f"Player 2 hand: {player2_hand}")
    print(f"Player 2 discarded: {player2_discard_count} cards")
    
    # Evaluate hands
    p1_rank = evaluate_hand(player1_hand)
    p2_rank = evaluate_hand(player2_hand)
    print(f"\nPlayer 1 rank: {p1_rank}")
    print(f"Player 2 rank: {p2_rank}")
    
    winner = compare_poker_hands(player1_hand, player2_hand)
    if winner > 0:
        actual_winner = "Player 1"
    elif winner < 0:
        actual_winner = "Player 2"
    else:
        actual_winner = "Tie"
    print(f"Actual winner (if showdown): {actual_winner}")
    
    # Play the game with verbose output
    player1_bankroll, player2_bankroll, game_info = play_single_game(
        player1_hand, player2_hand,
        player1_discard_count, player2_discard_count,
        player1_bankroll, player2_bankroll,
        player1_style, player2_style,
        kelly_multiplier=1.0,
        verbose=True
    )
    
    print(f"\nGame result: {game_info['result']}")
    print(f"After game: P1=${player1_bankroll:.2f}, P2=${player2_bankroll:.2f}")
    
    # Check for bankruptcy
    if player1_bankroll <= 0:
        print(f"\n!!! PLAYER 1 BANKRUPT !!!")
        break
    elif player2_bankroll <= 0:
        print(f"\n!!! PLAYER 2 BANKRUPT !!!")
        break

print(f"\n{'='*70}")
print(f"FINAL: P1=${player1_bankroll:.2f}, P2=${player2_bankroll:.2f}")
print(f"{'='*70}")
