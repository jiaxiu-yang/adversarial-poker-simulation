# Hand generator
import random
from rlcard.utils.utils import init_standard_deck

deck = init_standard_deck()

random.shuffle(deck)

player1_hand = deck[:5]
player2_hand = deck[5:10]
for c in player1_hand + player2_hand:
    deck.remove(c)

print("Player 1's hand:", [str(card) for card in player1_hand])
print("Player 2's hand:", [str(card) for card in player2_hand])

# Hand evaluation function: to tell the rank of the hand
from collections import Counter

def evaluate_hand(hand):
    ranks = [c.rank for c in hand]
    suits =  [c.suit for c in hand]

    rank_order = {'2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9, 'T': 10, 'J': 11, 'Q': 12, 'K': 13, 'A': 14}
    values = sorted([rank_order[r] for r in ranks])

    rank_counts = Counter(ranks).values()
    is_flush = len(set(suits)) == 1
    is_straight = (max(values) - min(values) == 4) and (len(set(values)) == 5)

    if sorted(rank_counts) == [2, 3]:
        return "Full House"
    elif is_flush:
        return "Flush"
    elif is_straight:
        return "Straight"
    elif 3 in rank_counts:
        return "Three of a Kind"
    elif list(rank_counts).count(2) == 2:
        return "Two Pair"   
    elif 2 in rank_counts:
        return "One Pair"
    else:
        return "High Card"
    
print("Player 1's hand evaluation:", evaluate_hand(player1_hand))
print("Player 2's hand evaluation:", evaluate_hand(player2_hand))

# Probability calculation function: to calculate the probability of getting a specific hand
import itertools
from rlcard.utils.utils import init_standard_deck
from collections import Counter

def exact_probs_all_discards(hand, hand_2, max_discard = 3):
    deck = init_standard_deck()
    for card in hand + hand_2:
        deck.remove(card)
    
    
    best_strategy = None
    best_value = -1
    strategy_results = {}

    # Try to discard 0 to max_discard cards
    for k in range(max_discard + 1):
        for discard_set in itertools.combinations(hand, k):
            keep = [card for card in hand if card not in discard_set]
            results = Counter()
            total_cases = 0
            for replacement in itertools.combinations(deck, k):
                new_hand = keep + list(replacement)
                category = evaluate_hand(new_hand)
                results[category] += 1
                total_cases += 1

            # Normalize to get probabilities
            probs = {cat: count/total_cases for cat, count in results.items()}
            strategy_results[tuple(str(c) for c in discard_set)] = probs

            # Example scoring rules
            score_map = {
                "High Card": 0,
                "One Pair": 1,
                "Two Pair": 2,
                "Three of a Kind": 3,
                "Straight": 4,
                "Flush": 5,
                "Full House": 6,
            }

            exp_value = sum(score_map[cat] * p for cat,p in probs.items())
            if exp_value > best_value:
                best_value = exp_value
                best_strategy = discard_set

    return best_strategy, strategy_results

best, all_probs = exact_probs_all_discards(player1_hand,  player2_hand, max_discard=3)
print("\nBest discard strategy for Player 1:", [str(c) for c in best])
print("\nAll strategies:")
for discard, probs in all_probs.items():
    print(f"Discard {discard}: {probs}")