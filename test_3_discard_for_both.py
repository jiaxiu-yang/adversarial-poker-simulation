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

def apply_discards_and_draws(hands, deck, discard_func=rule_based_discard):
    """
    Apply discards and draws for both players independently.
    
    Args:
        hands: list of hands [player1_hand, player2_hand]
        deck: remaining deck
        discard_func: strategy function (rule_based_discard, prob_based_discard, etc.)
        
    Returns:
        new_hands: updated list of hands after draw
        discards_info: list of discard counts per player
        discarded_cards: list of discarded cards per player
        new_deck: updated deck after draws
    """
    new_hands = []
    discards_info = []
    discarded_cards = []
    used_cards = set([c for h in hands for c in h])  # already dealt

    for i, hand in enumerate(hands):
        opponent_hand = hands[1 - i]  # only works for 2 players
        discard = discard_func(hand, opponent_hand, deck)
        draw_count = len(discard)

        # Exclude all cards already used from the deck
        remaining_deck = [c for c in deck if c not in used_cards]

        # Draw replacements
        new_cards = random.sample(remaining_deck, draw_count)
        new_hand = [c for c in hand if c not in discard] + new_cards

        # Save updates
        new_hands.append(new_hand)
        discards_info.append(draw_count)
        discarded_cards.append(discard)

        # Mark new cards as used
        used_cards.update(new_cards)

    # New deck = old deck minus everything in new_hands
    new_deck = [c for c in deck if c not in used_cards]

    return new_hands, discards_info, discarded_cards, new_deck

import random
from itertools import combinations

def category_strength(cat):
    """Return numeric strength for categories (higher is stronger)."""
    order = {
        "High Card": 0,
        "One Pair": 1,
        "Two Pair": 2,
        "Three of a Kind": 3,
        "Straight": 4,
        "Flush": 5,
        "Full House": 6,
        "Four of a Kind": 7,
        "Straight Flush": 8,
        "Royal Flush": 9
    }
    return order.get(cat, 0)

def estimate_opp_winprob_given_discards(agent_hand, opponent_discard_count,
                                        deck, discard_func,
                                        n_samples=20000, require_min_samples=100):
    """
    Monte Carlo estimate of P(opponent beats agent | opponent discarded k cards).

    Args:
      agent_hand: list of Card objects (agent's FINAL hand, after agent drew).
      opponent_discard_count: observed integer k (0..3) that opponent discarded.
      deck: list of unseen cards available to be dealt (this is simulator's unseen deck,
            typically the 'deck' variable in your code with both initial hands removed).
      discard_func: function(op_hand, agent_hand, deck) -> discard_set (used to test what the opponent *would* do)
      n_samples: number of samples to attempt (sampling may skip many because sampled op hands
                 might not match the observed k)
      require_min_samples: if too few accepted samples are found, function returns None (caller should handle)

    Returns:
      p_opp_win: estimated probability opponent wins (float in [0,1]), or None if not enough samples.
    """
    wins = 0.0
    trials = 0
    # We will sample candidate original opponent 5-card hands from `deck`.
    # deck must not contain agent_hand cards (i.e., it's the universe of unseen cards).
    unseen = list(deck)

    if len(unseen) < 5:
        # not enough unknown cards to sample opponent hands (should not happen in normal flow)
        return None

    attempts = 0
    max_attempts = n_samples * 10  # allow some oversampling so we get enough accepted candidates

    while trials < n_samples and attempts < max_attempts:
        attempts += 1
        # sample a candidate original opponent 5-card hand (without replacement)
        op_orig = random.sample(unseen, 5)

        # check what discard the opponent would do for this original hand (given our agent_hand)
        # NOTE: discard_func should follow the policy we assume opponent uses.
        discard_set = discard_func(op_orig, agent_hand, deck)
        if len(discard_set) != opponent_discard_count:
            continue  # this original hand wouldn't produce the observed k -> reject

        # simulate opponent's draw (draw k replacement cards from the rest of the deck)
        # remaining cards for opponent's draw: unseen minus op_orig
        remaining_for_draw = [c for c in unseen if c not in op_orig]

        # If not enough cards remain to draw (edge case), skip
        if len(remaining_for_draw) < opponent_discard_count:
            continue

        new_cards = random.sample(remaining_for_draw, opponent_discard_count)
        op_final = [c for c in op_orig if c not in discard_set] + new_cards

        # Evaluate categories
        opp_cat = evaluate_hand(op_final)
        agent_cat = evaluate_hand(agent_hand)

        # Simple category comparison:
        opp_strength = category_strength(opp_cat)
        agent_strength = category_strength(agent_cat)

        if opp_strength > agent_strength:
            wins += 1.0
        elif opp_strength == agent_strength:
            # tie -> count as half a win for the opponent
            wins += 0.5
        # else opponent loses -> add 0

        trials += 1

    if trials < require_min_samples:
        # not enough accepted samples to give a reliable estimate
        return None

    p_opp_win = wins / trials
    return p_opp_win

def kelly_call_decision_using_p(p_agent, pot=3.0, call_cost=1.0):
    """
    p_agent: probability agent wins the pot (float)
    pot: current pot size before agent calls (does NOT include the call cost; e.g., 2 antes + opponent bet = 3 by default)
    call_cost: cost to call (default 1)
    Returns: (decision_str, f_star)
    

    Note:
        'pot' should be the amount in the pot before the agent calls (i.e., the amount the agent stands to win if they call and win).
        f_star is the Kelly fraction to bet (0 = fold, 1 = call max), don't interpret f_star > 1 as "bet more than you have" - it just means "call max".
        in this code we still haven't the concept of bankroll, so f_star > 0 means "call" and f_star <= 0 means "fold".
    """
    p = p_agent
    q = 1.0 - p
    b = pot / call_cost
    f_star = (b * p - q) / b

    if f_star > 1:
        decision = "Call (max)"
    elif f_star > 0:
        decision = f"Call with fraction {f_star:.3f}"
    else:
        decision = "Fold"

    return decision, f_star


# Step 2: apply discards and draws
new_hands, discards, discarded_cards, new_deck = apply_discards_and_draws(hands, deck)

print("\nAfter discard & draw:")
for i in range(2):
    print(f"Player {i+1} new hand:", [str(c) for c in new_hands[i]], 
          "Discarded:", [str(c) for c in discarded_cards[i]], 
          "Count:", discards[i])


# discards_count[1] is how many cards opponent (player 2) discarded
k_obs = discards[1]

# We want to estimate P(opponent beats agent | opp discarded k_obs)
p_opp_win = estimate_opp_winprob_given_discards(
                agent_hand=new_hands[0],
                opponent_discard_count=k_obs,
                deck=deck,                    # use the simulator's deck (unseen cards)
                discard_func=rule_based_discard,
                n_samples=20000)

if p_opp_win is None:
    # fallback to conservative default (e.g., use category table)
    p_opp_win = 0.5

p_agent_win = 1.0 - p_opp_win

# now plug p_agent_win into Kelly (as your p)
decision, f_star = kelly_call_decision_using_p(p_agent_win)

print("\n--- Kelly decision for Player 1 ---")
print("Winrate:", f"{p_agent_win:.2%}")
print("Kelly fraction:", f"{f_star:.2f}")
print("Decision:", decision)



