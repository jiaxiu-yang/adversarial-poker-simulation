# Hand generator
import random
# Please run with python3 test.py, not python test.py when running on local laptop
from rlcard.utils.utils import init_standard_deck 


# Deal hands
def deal_hands(num_players=2, hand_size=5):
    deck = init_standard_deck()
    random.shuffle(deck)
    hands = [deck[i*hand_size:(i+1)*hand_size] for i in range(num_players)]
    for h in hands:
        for c in h:
            deck.remove(c)
    return hands, deck

hands, deck = deal_hands()

print("Player 1's hand:", [str(card) for card in hands[0]])
print("Player 2's hand:", [str(card) for card in hands[1]])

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
    
print("Player 1's hand evaluation:", evaluate_hand(hands[0]))
print("Player 2's hand evaluation:", evaluate_hand(hands[1]))

# Probability calculation function: to calculate the probability of getting a specific hand
import itertools
from rlcard.utils.utils import init_standard_deck
from collections import Counter

def exact_probs_all_discards(hand, opponent_hand, max_discard = 3):
    deck = init_standard_deck()
    for card in hand + opponent_hand:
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
            # Here I am still uncertain about the scoring rules, please adjust as needed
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

def aggressive_probs_all_discards(hand, opponent_hand, boost=1.0, max_discard=3):
    _, base_results = exact_probs_all_discards(hand, opponent_hand, max_discard)
    
    best_strategy = None
    best_value = -1
    boost_results = {}

    for discard_set, probs in base_results.items():
        adjusted = {}
        for cat, p in probs.items():
            adjusted[cat] = p ** boost   # exponential boost for aggression
        total = sum(adjusted.values())
        normalized = {cat: v/total for cat,v in adjusted.items()}
        boost_results[discard_set] = normalized

        # scoring to find best strategy under aggressive perspective
        score_map = {
            "High Card": 0,
            "One Pair": 1,
            "Two Pair": 2,
            "Three of a Kind": 3,
            "Straight": 4,
            "Flush": 5,
            "Full House": 6,
        }
        exp_value = sum(score_map[cat] * p for cat,p in normalized.items())
        if exp_value > best_value:
            best_value = exp_value
            best_strategy = discard_set

    return best_strategy, boost_results

best, all_probs = exact_probs_all_discards(hands[0], hands[1], max_discard=3)
print("\nBest discard strategy for Player 1:", [str(c) for c in best])
print("\nAll strategies:")
for discard, probs in all_probs.items():
    print(f"Discard {discard}: {probs}")

agg_best, agg_probs = aggressive_probs_all_discards(hands[0], hands[1], 0.8, max_discard=3) # aggressive with boost < 1
print("\nBest discard strategy for Player 1 (Aggressive):", [str(c) for c in agg_best])
for discard, probs in agg_probs.items():
    print(f"Aggressive Discard {discard}: {probs}")

con_best, con_probs = aggressive_probs_all_discards(hands[0], hands[1], 1.2, max_discard=3) # conservative with boost > 1
print("\nBest discard strategy for Player 1 (Conservative):", [str(c) for c in con_best])
for discard, probs in con_probs.items():
    print(f"Conservative Discard {discard}: {probs}")

