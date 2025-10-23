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

# Hand evaluation function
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

# Probability calculation function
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

            probs = {cat: count/total_cases for cat, count in results.items()}
            strategy_results[tuple(str(c) for c in discard_set)] = probs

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

# Rule-based discard strategy
def rule_based_discard(hand, opponent_hand, deck, max_discard=3):
    category = evaluate_hand(hand)
    ranks = [c.rank for c in hand]
    rank_count = Counter(ranks)

    if category in ("Straight Flush", "Royal Flush", "Four of a Kind", "Full House", "Flush", "Straight"):
        return tuple()

    # Flush draw: only when 4 suited cards
    suit_groups = {}
    for c in hand:
        suit_groups.setdefault(c.suit, []).append(c)
    best_group = max(suit_groups.values(), key=lambda g: len(g))
    if len(best_group) == 4:
        discard = [c for c in hand if c not in best_group]
        return tuple(discard)

    # Straight draw: open-ended and gutshot
    from itertools import combinations
    rank_order = {'2':2,'3':3,'4':4,'5':5,'6':6,'7':7,'8':8,'9':9,
                  'T':10,'J':11,'Q':12,'K':13,'A':14}
    open_draw_found = None
    gutshot_candidates = []
    for subset in combinations(hand, 4):
        vals = sorted([rank_order[c.rank] for c in subset])
        unique_vals = len(set(vals))
        spread = max(vals) - min(vals)
        if unique_vals == 4 and spread == 3:
            open_draw_found = subset
            break
        if unique_vals == 4 and spread == 4:
            gutshot_candidates.append(subset)
    if open_draw_found is not None:
        odd_card = [c for c in hand if c not in open_draw_found]
        return tuple(odd_card)
    if gutshot_candidates:
        best_score = -1
        best_subset = None
        for subset in gutshot_candidates:
            vals = [rank_order[c.rank] for c in subset]
            score = sum(vals)
            if score > best_score:
                best_score = score
                best_subset = subset
        odd_card = [c for c in hand if c not in best_subset]
        return tuple(odd_card)

    if category == "Two Pair":
        keep_ranks = [r for r,count in rank_count.items() if count==2]
        discard = [c for c in hand if c.rank not in keep_ranks]
        return tuple(discard[:1])

    if category == "Three of a Kind":
        trips = [r for r,count in rank_count.items() if count==3][0]
        discard = [c for c in hand if c.rank != trips]
        return tuple(discard)

    if category == "One Pair":
        pair = [r for r,count in rank_count.items() if count==2][0]
        discard = [c for c in hand if c.rank != pair]
        return tuple(discard)

    if category == "High Card":
        rank_order = {'2':2,'3':3,'4':4,'5':5,'6':6,'7':7,'8':8,'9':9,
                      'T':10,'J':11,'Q':12,'K':13,'A':14}
        suit_order = {'C':0,'D':1,'H':2,'S':3}
        sorted_hand_asc = sorted(hand, key=lambda c: (rank_order[c.rank], suit_order[c.suit]))
        sorted_desc = sorted(hand, key=lambda c: (-rank_order[c.rank], suit_order[c.suit]))
        keep = [c for c in sorted_desc if c.rank in ('A','K')]
        if not keep:
            keep = [sorted_desc[0]]
        remaining = [c for c in sorted_hand_asc if c not in keep]
        discard = remaining[:max_discard]
        return tuple(discard)

    best, _ = exact_probs_all_discards(hand, opponent_hand, max_discard)
    return best

# Probability-based discard strategy
def prob_based_discard(hand, opponent_hand, deck, max_discard=3):
    best, _ = exact_probs_all_discards(hand, opponent_hand, max_discard)
    return best

def kelly_call_decision(hand, opponent_hand, deck, discard_func=rule_based_discard):
    # Step 1: Use discard strategy and draw new cards
    discard = discard_func(hand, opponent_hand, deck)
    draw_count = len(discard)
    remaining_deck = [c for c in deck if c not in hand and c not in opponent_hand]
    new_cards = random.sample(remaining_deck, draw_count)
    new_hand = [c for c in hand if c not in discard] + new_cards

    # Step 2: Evaluate the new hand
    category = evaluate_hand(new_hand)

    # Step 3: Winrate mapping (based on your table)
    winrate_map = {
        "High Card": 0.2533,
        "One Pair": 0.7112,
        "Two Pair": 0.9454,
        "Three of a Kind": 0.9795,
        "Straight": 0.9949,
        "Flush": 0.9947,
        "Full House": 0.9985,
        "Four of a Kind": 0.9999,
        "Straight Flush": 0.9999,
        "Royal Flush": 0.9999,
    }
    p = winrate_map.get(category, 0.25)
    q = 1 - p

    # Step 4: Pot size and call cost
    pot = 2 + 1   # 2 antes + opponent bet
    call_cost = 1
    b = pot / call_cost

    # Step 5: Kelly fraction
    f_star = (b * p - q) / b

    # Step 6: Decision logic
    if f_star > 1:
        decision = "Call (max)"
    elif f_star > 0:
        decision = f"Call with fraction {f_star:.2f}"
    else:
        decision = "Fold"

    return decision, new_hand, category, p, f_star

decision, new_hand, cat, p, f = kelly_call_decision(hands[0], hands[1], deck)
print("New hand:", [str(c) for c in new_hand], "Category:", cat)
print(f"Winrate: {p:.2%}, Kelly fraction: {f:.2f}")
print("Decision:", decision)


