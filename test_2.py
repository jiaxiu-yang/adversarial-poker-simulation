# Hand generator
import random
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

# Rule-based discard strategy (0 to 3 cards)
def rule_based_discard(hand, opponent_hand, deck, max_discard=3):
    """
    Rule-based discard decisions with simplified flush/straight logic.
    - Keeps existing rules for made hands, two pair, trips, pair, high-card.
    - Flush: **only** act when 4 suited cards are present (discard the odd card).
    - Straight: detect both open-ended 4-card sequences (open-ended straight draw)
      and gutshot (inside) 4-card sequences. Open-ended draws are prioritized.
      Gutshot draws are considered if no open-ended draw exists.
    - Otherwise, discard the lowest-ranked cards up to max_discard.
    """
    category = evaluate_hand(hand)
    ranks = [c.rank for c in hand]
    rank_count = Counter(ranks)

    # Strong made hands → discard 0
    if category in ("Straight Flush", "Royal Flush", "Four of a Kind", "Full House", "Flush", "Straight"):
        return tuple()

    # --- Flush rule: only when 4 suited cards (one card away) ---
    suit_groups = {}
    for c in hand:
        suit_groups.setdefault(c.suit, []).append(c)
    best_group = max(suit_groups.values(), key=lambda g: len(g))
    if len(best_group) == 4:
        discard = [c for c in hand if c not in best_group]
        # return the odd card (1-card discard)
        return tuple(discard)

    # --- Straight rule: check all 4-card subsets for open-ended or gutshot draws ---
    from itertools import combinations
    rank_order = {'2':2,'3':3,'4':4,'5':5,'6':6,'7':7,'8':8,'9':9,
                  'T':10,'J':11,'Q':12,'K':13,'A':14}

    open_draw_found = None
    gutshot_candidates = []

    # iterate each subset of 4 cards from the 5
    for subset in combinations(hand, 4):
        vals = sorted([rank_order[c.rank] for c in subset])
        unique_vals = len(set(vals))
        spread = max(vals) - min(vals)

        # open-ended: 4 consecutive ranks (e.g., 5,6,7,8)
        if unique_vals == 4 and spread == 3:
            open_draw_found = subset
            break
        # gutshot (inside): 4 distinct ranks that span 5 ranks (e.g., 4,5,6,8 -> missing 7)
        if unique_vals == 4 and spread == 4:
            # collect candidate (we'll pick the best gutshot later if no open-ended)
            gutshot_candidates.append(subset)

    if open_draw_found is not None:
        # discard the card not in the 4-card sequence
        odd_card = [c for c in hand if c not in open_draw_found]
        return tuple(odd_card)

    # If no open-ended, consider gutshot candidates (inside draws)
    if gutshot_candidates:
        # choose the gutshot with the highest average rank (prefer stronger draws)
        best_score = -1
        best_subset = None
        for subset in gutshot_candidates:
            vals = [rank_order[c.rank] for c in subset]
            score = sum(vals)  # simple heuristic: higher-sum => stronger
            if score > best_score:
                best_score = score
                best_subset = subset
        odd_card = [c for c in hand if c not in best_subset]
        return tuple(odd_card)

    # Two Pair → discard 1 (the kicker)
    if category == "Two Pair":
        keep_ranks = [r for r,count in rank_count.items() if count==2]
        discard = [c for c in hand if c.rank not in keep_ranks]
        # return single kicker
        return tuple(discard[:1])

    # Three of a Kind → discard 2 (non-trips)
    if category == "Three of a Kind":
        trips = [r for r,count in rank_count.items() if count==3][0]
        discard = [c for c in hand if c.rank != trips]
        return tuple(discard)

    # One Pair → discard 3 (non-pair)
    if category == "One Pair":
        pair = [r for r,count in rank_count.items() if count==2][0]
        discard = [c for c in hand if c.rank != pair]
        return tuple(discard)

    # High Card → keep A/K if present, else top card, discard rest (lowest first)
    if category == "High Card":
        # deterministic sorting: by rank asc (worst->best), tie-break by suit order
        suit_order = {'C':0,'D':1,'H':2,'S':3}
        sorted_hand_asc = sorted(hand, key=lambda c: (rank_order[c.rank], suit_order[c.suit]))

        # find keep cards: prioritize A/K if exist, else keep top card
        sorted_desc = sorted(hand, key=lambda c: ( -rank_order[c.rank], suit_order[c.suit]))
        keep = [c for c in sorted_desc if c.rank in ('A','K')]
        if not keep:
            keep = [sorted_desc[0]]

        # discard lowest-ranked cards first
        remaining = [c for c in sorted_hand_asc if c not in keep]
        discard = remaining[:max_discard]
        return tuple(discard)

    # Fallback: use exact_probs_all_discards
    best, _ = exact_probs_all_discards(hand, opponent_hand, max_discard)
    return best

# Probability-based discard strategy (maximize expected value)
def prob_based_discard(hand, opponent_hand, deck, max_discard=3):
    best, _ = exact_probs_all_discards(hand, opponent_hand, max_discard)
    return best

# Example usage
rule_discard = rule_based_discard(hands[0], hands[1], deck, max_discard=3)
print("\nRule-based discard suggestion for Player 1:", [str(c) for c in rule_discard])

prob_discard = prob_based_discard(hands[0], hands[1], deck, max_discard=3)
print("Probability-based discard suggestion for Player 1:", [str(c) for c in prob_discard])
