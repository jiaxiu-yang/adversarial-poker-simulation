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

# Initialize bankrolls for both players
player1_bankroll = 100.0
player2_bankroll = 100.0

# Persistent bankrolls for each agent type (maintain across games)
accurate_agent_bankroll = 100.0
aggressive_agent_bankroll = 100.0
conservative_agent_bankroll = 100.0

# Separate opponent bankrolls for each agent type (independent opponents)
accurate_opponent_bankroll = 100.0
aggressive_opponent_bankroll = 100.0
conservative_opponent_bankroll = 100.0

# Collect antes from both players
ante_amount = 1.0
player1_bankroll -= ante_amount
player2_bankroll -= ante_amount
initial_pot = ante_amount * 2

print("Player 1's hand:", [str(card) for card in hands[0]])
print("Player 2's hand:", [str(card) for card in hands[1]])
print(f"Player 1 bankroll: ${player1_bankroll:.2f} (after ${ante_amount:.2f} ante)")
print(f"Player 2 bankroll: ${player2_bankroll:.2f} (after ${ante_amount:.2f} ante)")
print(f"Initial pot: ${initial_pot:.2f}")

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

def compare_poker_hands(hand1, hand2):
    """
    Compare two poker hands following full poker rules including kickers.
    Returns:
        1 if hand1 wins
        -1 if hand2 wins  
        0 if tie
    """
    def get_hand_value(hand):
        ranks = [c.rank for c in hand]
        suits = [c.suit for c in hand]
        
        rank_order = {'2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9, 'T': 10, 'J': 11, 'Q': 12, 'K': 13, 'A': 14}
        values = sorted([rank_order[r] for r in ranks], reverse=True)
        
        rank_counts = Counter(ranks)
        is_flush = len(set(suits)) == 1
        is_straight = (max(values) - min(values) == 4) and (len(set(values)) == 5)
        
        # Check for special A-2-3-4-5 straight (wheel)
        if values == [14, 5, 4, 3, 2]:
            is_straight = True
            values = [5, 4, 3, 2, 1]  # Ace low in wheel
        
        # Get counts in descending order
        counts = sorted(rank_counts.values(), reverse=True)
        
        # Get ranks by frequency (most frequent first, then by rank value)
        ranks_by_freq = []
        for count in sorted(set(rank_counts.values()), reverse=True):
            ranks_with_count = [rank for rank, freq in rank_counts.items() if freq == count]
            # Sort by rank value (high to low)
            ranks_with_count.sort(key=lambda x: rank_order[x], reverse=True)
            ranks_by_freq.extend(ranks_with_count)
        
        # Convert to numeric values for comparison
        ranks_by_freq_values = [rank_order[r] for r in ranks_by_freq]
        
        # Determine hand category and return (category_strength, tiebreakers)
        if is_straight and is_flush:
            if values[0] == 14 and values[1] == 13:  # Royal flush
                return (9, values)
            else:  # Straight flush
                return (8, values)
        elif counts == [4, 1]:  # Four of a kind
            return (7, ranks_by_freq_values)
        elif counts == [3, 2]:  # Full house
            return (6, ranks_by_freq_values)
        elif is_flush:  # Flush
            return (5, values)
        elif is_straight:  # Straight
            return (4, values)
        elif counts == [3, 1, 1]:  # Three of a kind
            return (3, ranks_by_freq_values)
        elif counts == [2, 2, 1]:  # Two pair
            return (2, ranks_by_freq_values)
        elif counts == [2, 1, 1, 1]:  # One pair
            return (1, ranks_by_freq_values)
        else:  # High card
            return (0, values)
    
    hand1_value = get_hand_value(hand1)
    hand2_value = get_hand_value(hand2)
    
    # Compare category first
    if hand1_value[0] > hand2_value[0]:
        return 1
    elif hand1_value[0] < hand2_value[0]:
        return -1
    else:
        # Same category, compare tiebreakers
        for v1, v2 in zip(hand1_value[1], hand2_value[1]):
            if v1 > v2:
                return 1
            elif v1 < v2:
                return -1
        return 0  # Complete tie

def adjust_probability_by_style(p, style_multiplier):
    """
    Adjust probability based on agent style using odds-based scaling.
    
    Args:
        p: baseline probability (0 < p < 1)
        style_multiplier: agent style multiplier
            - m > 1: aggressive (e.g., 1.5)
            - m < 1: conservative (e.g., 0.5) 
            - m = 1: accurate (no change)
    
    Returns:
        p_prime: adjusted probability
    """
    # Handle edge cases
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0
    
    # Convert probability to odds
    odds = p / (1 - p)
    
    # Apply style multiplier
    odds_prime = odds * style_multiplier
    
    # Convert back to probability
    p_prime = odds_prime / (1 + odds_prime)
    
    # Ensure result is in valid range
    return max(0.0, min(1.0, p_prime))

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


def simulate_round(n_samples_for_estimate=2000):
    """Deal a fresh round, apply discards/draws and estimate p_agent_win.

    This updates module-level globals used by the agent functions so each
    call represents an independent dealt game.
    Returns the computed p_agent_win (float).
    """
    global hands, deck, new_hands, discards, discarded_cards, new_deck, p_agent_win

    # Deal fresh hands and deck
    hands, deck = deal_hands()

    # Apply discards/draws using existing strategy
    new_hands, discards, discarded_cards, new_deck = apply_discards_and_draws(hands, deck)

    # Create agent's knowledge deck: full deck minus agent's known cards
    # Agent knows its own final hand but NOT the opponent's cards
    from rlcard.utils.utils import init_standard_deck
    full_deck = init_standard_deck()
    agent_knowledge_deck = [c for c in full_deck if c not in new_hands[0]]
    
    # Estimate opponent win probability given observed opponent discards
    k_obs = discards[1]
    p_opp = estimate_opp_winprob_given_discards(
        agent_hand=new_hands[0],
        opponent_discard_count=k_obs,
        deck=agent_knowledge_deck,  # FIXED: Use agent's knowledge deck, not game state deck
        discard_func=rule_based_discard,
        n_samples=n_samples_for_estimate)

    if p_opp is None:
        p_opp = 0.5

    p_agent_win = 1.0 - p_opp

    return p_agent_win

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
                                        n_samples=50000, require_min_samples=1000):
    """
    Monte Carlo estimate of P(opponent beats agent | opponent discarded k cards).

    Args:
      agent_hand: list of Card objects (agent's FINAL hand, after agent drew).
      opponent_discard_count: observed integer k (0..3) that opponent discarded.
      deck: list of cards from agent's knowledge perspective (full deck minus agent's known cards).
            Must include opponent's actual cards to sample correctly.
      discard_func: function(op_hand, agent_hand, deck) -> discard_set (used to test what the opponent *would* do)
      n_samples: number of samples to attempt (sampling may skip many because sampled op hands
                 might not match the observed k)
      require_min_samples: if too few accepted samples are found, function returns None (caller should handle)

    Returns:
      p_opp_win: estimated probability opponent wins (float in [0,1]), or None if not enough samples.
    """
    # Verify that agent's known cards are not in the sampling deck
    agent_cards = set(str(card) for card in agent_hand)
    deck_cards = set(str(card) for card in deck)
    assert agent_cards.isdisjoint(deck_cards), f"Agent cards {agent_cards} found in sampling deck! Deck should exclude agent's known cards."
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

        # Use detailed poker comparison instead of simple category comparison
        comparison_result = compare_poker_hands(op_final, agent_hand)
        
        if comparison_result > 0:  # opponent wins
            wins += 1.0
        elif comparison_result == 0:  # tie
            wins += 0.5
        # else opponent loses -> add 0

        trials += 1

    if trials < require_min_samples:
        # not enough accepted samples to give a reliable estimate
        return None

    p_opp_win = wins / trials
    return p_opp_win

def kelly_call_decision_using_p(p_agent, bankroll, pot=3.0, call_cost=1.0):
    """
    p_agent: probability agent wins the pot (float)
    bankroll: current bankroll of the agent
    pot: current pot size before agent calls (does NOT include the call cost; e.g., 2 antes = 2 by default)
    call_cost: cost to call (default 1)
    Returns: (decision_str, f_star, actual_call_amount)
    

    Note:
        'pot' should be the amount in the pot before the agent calls.
        f_star is the Kelly fraction to bet (0 = fold, 1 = call max)
        actual_call_amount is the amount to actually call based on bankroll and f_star
        
        Correct pot odds: agent wins (pot + call_cost) but pays call_cost
        So net odds b = pot / call_cost
        Agent should call if p > call_cost / (pot + call_cost)
    """
    p = p_agent
    q = 1.0 - p
    
    # Correct pot odds calculation: 
    # Agent wins (pot + call_cost) for risking call_cost
    # Net profit if win = pot, net loss if lose = call_cost
    # So b = pot / call_cost (this was actually correct)
    b = pot / call_cost
    
    # Correct Kelly formula for call/fold decision:
    # Call if: p * (pot + call_cost) > call_cost
    # Rearranged: p > call_cost / (pot + call_cost)  
    # This is equivalent to: b * p > 1, or p > 1/(b+1)
    
    # Kelly fraction: f* = (bp - q) / b for continuous betting
    # For binary call/fold: call if bp - q > 0, i.e., if p > q/b = (1-p)/b = 1/(b+1)
    break_even_p = 1.0 / (b + 1)
    
    if p > break_even_p:
        # Calculate Kelly fraction for position sizing (even though we'll call full amount)
        f_star = (b * p - q) / b
        decision = f"Call ${call_cost:.2f} (Kelly positive: {f_star:.3f})"
        actual_call_amount = min(call_cost, bankroll)
    else:
        f_star = (b * p - q) / b  # Will be negative
        decision = "Fold (Kelly negative)"
        actual_call_amount = 0.0

    return decision, f_star, actual_call_amount


# Step 2: apply discards and draws
new_hands, discards, discarded_cards, new_deck = apply_discards_and_draws(hands, deck)

print("\nAfter discard & draw:")
for i in range(2):
    print(f"Player {i+1} new hand:", [str(c) for c in new_hands[i]], 
          "Discarded:", [str(c) for c in discarded_cards[i]], 
          "Count:", discards[i])


# discards_count[1] is how many cards opponent (player 2) discarded
k_obs = discards[1]

# Create agent's knowledge deck for probability estimation
# Agent knows its own final hand but NOT the opponent's cards
agent_knowledge_deck = [c for c in init_standard_deck() if c not in new_hands[0]]

# We want to estimate P(opponent beats agent | opp discarded k_obs)
p_opp_win = estimate_opp_winprob_given_discards(
                agent_hand=new_hands[0],
                opponent_discard_count=k_obs,
                deck=agent_knowledge_deck,    # FIXED: use agent's knowledge deck 
                discard_func=rule_based_discard,
                n_samples=20000)

if p_opp_win is None:
    # fallback to conservative default (e.g., use category table)
    p_opp_win = 0.5

p_agent_win = 1.0 - p_opp_win

def accurate_agent():
    """Accurate agent with no probability adjustment (m=1.0)"""
    global accurate_agent_bankroll, accurate_opponent_bankroll
    
    # Use persistent bankrolls, deduct ante for this game
    if accurate_agent_bankroll < ante_amount:
        print("Accurate agent cannot afford ante! Bankroll too low.")
        return accurate_agent_bankroll, accurate_opponent_bankroll
    
    # Both players pay ante
    accurate_agent_bankroll -= ante_amount
    accurate_opponent_bankroll -= ante_amount
    
    # Opponent must pay additional mandatory bet of $1
    bet_amount = 1.0
    if accurate_opponent_bankroll < bet_amount:
        print("Opponent cannot afford mandatory bet! Bankroll too low.")
        return accurate_agent_bankroll, accurate_opponent_bankroll
    
    accurate_opponent_bankroll -= bet_amount
    current_pot = ante_amount * 2 + bet_amount  # $2 antes + $1 opponent bet = $3
    
    # No style adjustment for accurate agent
    p_adjusted = p_agent_win
    
    # Kelly decision
    decision, f_star, call_amount = kelly_call_decision_using_p(p_adjusted, accurate_agent_bankroll, pot=current_pot)
    
    print("\n=== ACCURATE AGENT ===")
    print("--- Kelly decision for Player 1 ---")
    print(f"Current bankroll: ${accurate_agent_bankroll:.2f}")
    print(f"Winrate: {p_adjusted:.2%}")
    print("Kelly fraction:", f"{f_star:.2f}")
    print("Decision:", decision)
    print(f"Call amount: ${call_amount:.2f}")
    
    # Execute the decision and update bankrolls
    _execute_decision_for_agent(call_amount, current_pot, "accurate")
    
    print(f"\n--- Final Bankrolls ---")
    print(f"Accurate agent bankroll: ${accurate_agent_bankroll:.2f}")
    print(f"Accurate opponent bankroll: ${accurate_opponent_bankroll:.2f}")
    
    return accurate_agent_bankroll, accurate_opponent_bankroll

def aggressive_agent():
    """Aggressive agent with probability boost (m=1.5)"""
    global aggressive_agent_bankroll, aggressive_opponent_bankroll
    
    # Use persistent bankrolls, deduct ante for this game
    if aggressive_agent_bankroll < ante_amount:
        print("Aggressive agent cannot afford ante! Bankroll too low.")
        return aggressive_agent_bankroll, aggressive_opponent_bankroll
    
    # Both players pay ante
    aggressive_agent_bankroll -= ante_amount
    aggressive_opponent_bankroll -= ante_amount
    
    # Opponent must pay additional mandatory bet of $1
    bet_amount = 1.0
    if aggressive_opponent_bankroll < bet_amount:
        print("Opponent cannot afford mandatory bet! Bankroll too low.")
        return aggressive_agent_bankroll, aggressive_opponent_bankroll
    
    aggressive_opponent_bankroll -= bet_amount
    current_pot = ante_amount * 2 + bet_amount  # $2 antes + $1 opponent bet = $3
    
    # COMMENTED OUT: Original Kelly-based decision making
    # Apply aggressive style adjustment
    # style_multiplier = 1.5
    # p_adjusted = adjust_probability_by_style(p_agent_win, style_multiplier)
    # 
    # Kelly decision
    # decision, f_star, call_amount = kelly_call_decision_using_p(p_adjusted, aggressive_agent_bankroll, pot=current_pot)
    
    # NEW: Simple aggressive strategy - calls >90% of the time randomly
    import random
    call_probability = random.uniform(0.90, 0.99)  # Random between 90-99%
    will_call = random.random() < call_probability
    
    if will_call and aggressive_agent_bankroll >= 1.0:
        call_amount = 1.0
        decision = f"Call ${call_amount:.2f} (Aggressive: {call_probability:.1%} chance)"
        f_star = 0.95  # Dummy value for logging
    else:
        call_amount = 0.0
        decision = f"Fold (Aggressive: {call_probability:.1%} chance, but insufficient funds or unlucky)"
        f_star = 0.0
    
    print("\n=== AGGRESSIVE AGENT ===")
    print("--- Simple aggressive decision (>90% calling) ---")
    print(f"Current bankroll: ${aggressive_agent_bankroll:.2f}")
    print(f"Original winrate: {p_agent_win:.2%}")
    print(f"Call probability this round: {call_probability:.1%}")
    print("Decision:", decision)
    print(f"Call amount: ${call_amount:.2f}")
    
    # Execute the decision and update bankrolls
    _execute_decision_for_agent(call_amount, current_pot, "aggressive")
    
    print(f"\n--- Final Bankrolls ---")
    print(f"Aggressive agent bankroll: ${aggressive_agent_bankroll:.2f}")
    print(f"Aggressive opponent bankroll: ${aggressive_opponent_bankroll:.2f}")
    
    return aggressive_agent_bankroll, aggressive_opponent_bankroll

def conservative_agent():
    """Conservative agent with probability reduction (m=0.8)"""
    global conservative_agent_bankroll, conservative_opponent_bankroll
    
    # Use persistent bankrolls, deduct ante for this game
    if conservative_agent_bankroll < ante_amount:
        print("Conservative agent cannot afford ante! Bankroll too low.")
        return conservative_agent_bankroll, conservative_opponent_bankroll
    
    # Both players pay ante
    conservative_agent_bankroll -= ante_amount
    conservative_opponent_bankroll -= ante_amount
    
    # Opponent must pay additional mandatory bet of $1
    bet_amount = 1.0
    if conservative_opponent_bankroll < bet_amount:
        print("Opponent cannot afford mandatory bet! Bankroll too low.")
        return conservative_agent_bankroll, conservative_opponent_bankroll
    
    conservative_opponent_bankroll -= bet_amount
    current_pot = ante_amount * 2 + bet_amount  # $2 antes + $1 opponent bet = $3
    
    # COMMENTED OUT: Original Kelly-based decision making
    # Apply conservative style adjustment
    # style_multiplier = 0.5
    # p_adjusted = adjust_probability_by_style(p_agent_win, style_multiplier)
    # 
    # Kelly decision
    # decision, f_star, call_amount = kelly_call_decision_using_p(p_adjusted, conservative_agent_bankroll, pot=current_pot)
    
    # NEW: Simple conservative strategy - calls <10% of the time randomly
    import random
    call_probability = random.uniform(0.01, 0.10)  # Random between 1-10%
    will_call = random.random() < call_probability
    
    if will_call and conservative_agent_bankroll >= 1.0:
        call_amount = 1.0
        decision = f"Call ${call_amount:.2f} (Conservative: {call_probability:.1%} chance)"
        f_star = 0.05  # Dummy value for logging
    else:
        call_amount = 0.0
        decision = f"Fold (Conservative: {call_probability:.1%} chance)"
        f_star = 0.0
    
    print("\n=== CONSERVATIVE AGENT ===")
    print("--- Simple conservative decision (<10% calling) ---")
    print(f"Current bankroll: ${conservative_agent_bankroll:.2f}")
    print(f"Original winrate: {p_agent_win:.2%}")
    print(f"Call probability this round: {call_probability:.1%}")
    print("Decision:", decision)
    print(f"Call amount: ${call_amount:.2f}")
    
    # Execute the decision and update bankrolls
    _execute_decision_for_agent(call_amount, current_pot, "conservative")
    
    print(f"\n--- Final Bankrolls ---")
    print(f"Conservative agent bankroll: ${conservative_agent_bankroll:.2f}")
    print(f"Conservative opponent bankroll: ${conservative_opponent_bankroll:.2f}")
    
    return conservative_agent_bankroll, conservative_opponent_bankroll

def _execute_decision_for_agent(call_amount, current_pot, agent_type):
    """Helper function to execute the betting decision and determine winner for specific agent"""
    global accurate_agent_bankroll, aggressive_agent_bankroll, conservative_agent_bankroll
    global accurate_opponent_bankroll, aggressive_opponent_bankroll, conservative_opponent_bankroll
    
    # Get the appropriate agent bankroll
    if agent_type == "accurate":
        agent_bankroll_ref = "accurate_agent_bankroll"
    elif agent_type == "aggressive":
        agent_bankroll_ref = "aggressive_agent_bankroll"
    elif agent_type == "conservative":
        agent_bankroll_ref = "conservative_agent_bankroll"
    
    if call_amount > 0:
        # Agent decides to call
        print(f"\n{agent_type.capitalize()} agent calls with ${call_amount:.2f}")
        
        # Update agent bankroll for the call
        if agent_type == "accurate":
            accurate_agent_bankroll -= call_amount
        elif agent_type == "aggressive":
            aggressive_agent_bankroll -= call_amount
        elif agent_type == "conservative":
            conservative_agent_bankroll -= call_amount
            
        total_pot = current_pot + call_amount
        
        # Determine winner using detailed poker comparison
        player1_category = evaluate_hand(new_hands[0])
        player2_category = evaluate_hand(new_hands[1])
        
        print(f"Agent final hand: {player1_category}")
        print(f"Opponent final hand: {player2_category}")
        
        # Use detailed poker comparison
        comparison_result = compare_poker_hands(new_hands[0], new_hands[1])
        
        if comparison_result > 0:  # Agent wins
            print(f"{agent_type.capitalize()} agent wins the pot!")
            if agent_type == "accurate":
                accurate_agent_bankroll += total_pot
            elif agent_type == "aggressive":
                aggressive_agent_bankroll += total_pot
            elif agent_type == "conservative":
                conservative_agent_bankroll += total_pot
        elif comparison_result < 0:  # Opponent wins
            print("Opponent wins the pot!")
            if agent_type == "accurate":
                accurate_opponent_bankroll += total_pot
            elif agent_type == "aggressive":
                aggressive_opponent_bankroll += total_pot
            elif agent_type == "conservative":
                conservative_opponent_bankroll += total_pot
        else:  # Tie
            print("It's a tie! Pot is split.")
            # Split the pot fairly
            pot_split = total_pot / 2
            if agent_type == "accurate":
                accurate_agent_bankroll += pot_split
                accurate_opponent_bankroll += pot_split
            elif agent_type == "aggressive":
                aggressive_agent_bankroll += pot_split
                aggressive_opponent_bankroll += pot_split
            elif agent_type == "conservative":
                conservative_agent_bankroll += pot_split
                conservative_opponent_bankroll += pot_split
            
    else:
        print(f"\n{agent_type.capitalize()} agent folds.")
        print("Opponent wins the pot by default!")
        # Opponent gets the entire pot (both antes)
        if agent_type == "accurate":
            accurate_opponent_bankroll += current_pot
        elif agent_type == "aggressive":
            aggressive_opponent_bankroll += current_pot
        elif agent_type == "conservative":
            conservative_opponent_bankroll += current_pot

def _execute_decision(call_amount, current_pot):
    """Helper function to execute the betting decision and determine winner"""
    global player1_bankroll, player2_bankroll
    
    if call_amount > 0:
        # Player 1 decides to call
        print(f"\nPlayer 1 calls with ${call_amount:.2f}")
        
        # Update bankrolls for the call
        player1_bankroll -= call_amount
        total_pot = current_pot + call_amount
        
        # Determine winner using detailed poker comparison
        player1_category = evaluate_hand(new_hands[0])
        player2_category = evaluate_hand(new_hands[1])
        
        print(f"Player 1 final hand: {player1_category}")
        print(f"Player 2 final hand: {player2_category}")
        
        # Use detailed poker comparison
        comparison_result = compare_poker_hands(new_hands[0], new_hands[1])
        
        if comparison_result > 0:  # Player 1 wins
            print("Player 1 wins the pot!")
            player1_bankroll += total_pot
        elif comparison_result < 0:  # Player 2 wins
            print("Player 2 wins the pot!")
            player2_bankroll += total_pot
        else:  # Tie
            print("It's a tie! Pot is split.")
            # Split the pot fairly
            pot_split = total_pot / 2
            player1_bankroll += pot_split
            player2_bankroll += pot_split
            
    else:
        print("\nPlayer 1 folds.")
        print("Player 2 wins the pot by default!")
        # Player 2 gets the entire pot (both antes)
        player2_bankroll += current_pot

def run_agent_multiple_games(agent_name, agent_function, num_games=100, report_interval=10):
    """Run an agent for multiple games and report progress"""
    print(f"\n{agent_name.upper()} AGENT - {num_games} Games")
    print("-" * 40)
    
    # Initialize bankrolls
    agent_bankroll = 100.0
    opponent_bankroll = 100.0
    
    for game in range(1, num_games + 1):
        # GENERATE NEW HANDS FOR EACH GAME AND UPDATE ALL VARIABLES!
        global hands, deck, new_hands, p_agent_win, discards, discarded_cards, new_deck
        global k_obs, agent_knowledge_deck, p_opp_win, ante_amount, initial_pot, current_pot
        global player1_bankroll, player2_bankroll
        
        hands, deck = deal_hands()  # Fresh deal every game
        
        # Reset player bankrolls for display (not used in agent functions)
        player1_bankroll = 100.0
        player2_bankroll = 100.0
        
        # Process discard/draw for the new hands using existing function
        new_hands, discards, discarded_cards, new_deck = apply_discards_and_draws(hands, deck)
        
        # Update global deck
        deck = new_deck
        
        # ✅ RECALCULATE ALL GAME-SPECIFIC VARIABLES FOR EACH NEW GAME!
        
        # 1. Calculate opponent's discard count (public information)
        k_obs = discards[1]
        
        # 2. Create agent's knowledge deck (cards agent hasn't seen)
        agent_knowledge_deck = [c for c in init_standard_deck() if c not in new_hands[0]]
        
        # 3. Estimate opponent win probability using Monte Carlo (with timeout protection)
        try:
            p_opp_win = estimate_opp_winprob_given_discards(
                agent_hand=new_hands[0],
                opponent_discard_count=k_obs,
                deck=agent_knowledge_deck,
                discard_func=rule_based_discard,
                n_samples=1000)  # Reduced to 1000 for much faster execution
        except Exception as e:
            print(f"Warning: Monte Carlo estimation failed: {e}")
            p_opp_win = None
        
        # 4. Handle estimation failure
        if p_opp_win is None:
            p_opp_win = 0.5
            
        # 5. Calculate agent win probability
        p_agent_win = 1.0 - p_opp_win
        
        # 6. Reset betting structure variables
        ante_amount = 1.0
        initial_pot = ante_amount * 2  # $2 from both antes
        # current_pot will be calculated within agent functions based on opponent's mandatory bet
        
        # Set appropriate global bankroll variables based on agent type
        if agent_name.lower() == "accurate":
            globals()['accurate_agent_bankroll'] = agent_bankroll
            globals()['accurate_opponent_bankroll'] = opponent_bankroll
        elif agent_name.lower() == "aggressive":
            globals()['aggressive_agent_bankroll'] = agent_bankroll  
            globals()['aggressive_opponent_bankroll'] = opponent_bankroll
        elif agent_name.lower() == "conservative":
            globals()['conservative_agent_bankroll'] = agent_bankroll
            globals()['conservative_opponent_bankroll'] = opponent_bankroll
        
        # Suppress detailed output for individual games (except at report intervals)
        if game % report_interval != 0:
            # Store original print function
            import builtins
            original_print = builtins.print
            builtins.print = lambda *args, **kwargs: None
        
        try:
            # Run one game with fresh variables
            result_agent, result_opponent = agent_function()
            agent_bankroll = result_agent
            opponent_bankroll = result_opponent
        finally:
            # Restore print function
            if game % report_interval != 0:
                builtins.print = original_print
        
        # Report every N games
        if game % report_interval == 0:
            print(f"After {game} games: {agent_name} agent bankroll = ${agent_bankroll:.2f}")
            
        # Check if agent is bankrupt
        if agent_bankroll <= 0:
            print(f"*** {agent_name} agent went bankrupt after {game} games! ***")
            break
    
    return agent_bankroll

def run_all_agents_same_hands(num_games=1000, report_interval=100):
    """Run all three agents on the exact same sequence of hands for fair comparison"""
    print("=== RUNNING ALL THREE AGENTS ON SAME HANDS ===")
    print(f"Number of games: {num_games}")
    print("Starting bankrolls: $100.00 each")
    print(f"Reporting progress every {report_interval} games")
    print("All agents play the SAME sequence of hands - only betting decisions differ!")
    print("="*60)
    
    # Initialize bankrolls for all three agents
    accurate_bankroll = 100.0
    aggressive_bankroll = 100.0
    conservative_bankroll = 100.0
    
    accurate_opponent_bankroll = 100.0
    aggressive_opponent_bankroll = 100.0
    conservative_opponent_bankroll = 100.0
    
    # Track which agent-opponent pairs are still active
    accurate_active = True
    aggressive_active = True
    conservative_active = True
    
    for game in range(1, num_games + 1):
        # GENERATE ONE SET OF HANDS FOR ALL AGENTS TO PLAY!
        global hands, deck, new_hands, p_agent_win, discards, discarded_cards, new_deck
        global k_obs, agent_knowledge_deck, p_opp_win, ante_amount, initial_pot, current_pot
        global player1_bankroll, player2_bankroll
        
        hands, deck = deal_hands()  # One fresh deal that all agents will play
        
        # Process discard/draw for the new hands
        new_hands, discards, discarded_cards, new_deck = apply_discards_and_draws(hands, deck)
        
        # Update global deck
        deck = new_deck
        
        # ✅ CALCULATE GAME-SPECIFIC VARIABLES ONCE (same for all agents!)
        
        # 1. Calculate opponent's discard count (public information)
        k_obs = discards[1]
        
        # 2. Create agent's knowledge deck (cards agent hasn't seen)
        agent_knowledge_deck = [c for c in init_standard_deck() if c not in new_hands[0]]
        
        # 3. Estimate opponent win probability using Monte Carlo
        try:
            p_opp_win = estimate_opp_winprob_given_discards(
                agent_hand=new_hands[0],
                opponent_discard_count=k_obs,
                deck=agent_knowledge_deck,
                discard_func=rule_based_discard,
                n_samples=1000)
        except Exception as e:
            print(f"Warning: Monte Carlo estimation failed: {e}")
            p_opp_win = None
        
        # 4. Handle estimation failure
        if p_opp_win is None:
            p_opp_win = 0.5
            
        # 5. Calculate agent win probability (same for all agents)
        p_agent_win = 1.0 - p_opp_win
        
        # 6. Reset betting structure variables
        ante_amount = 1.0
        initial_pot = ante_amount * 2  # $2 from both antes
        
        # Suppress detailed output for individual games
        import builtins
        original_print = builtins.print
        if game % report_interval != 0:
            builtins.print = lambda *args, **kwargs: None
        
        try:
            # ===== RUN ACCURATE AGENT ON THIS HAND (if still active) =====
            if accurate_active:
                globals()['accurate_agent_bankroll'] = accurate_bankroll
                globals()['accurate_opponent_bankroll'] = accurate_opponent_bankroll
                player1_bankroll = 100.0  # Display purposes
                player2_bankroll = 100.0
                
                result_accurate_agent, result_accurate_opponent = accurate_agent()
                accurate_bankroll = result_accurate_agent
                accurate_opponent_bankroll = result_accurate_opponent
                
                # Check for bankruptcy
                if accurate_bankroll <= 0:
                    accurate_bankroll = 0.0
                    accurate_opponent_bankroll = 200.0  # Gets all the money
                    accurate_active = False
                elif accurate_opponent_bankroll <= 0:
                    accurate_opponent_bankroll = 0.0
                    accurate_bankroll = 200.0  # Gets all the money
                    accurate_active = False
            
            # ===== RUN AGGRESSIVE AGENT ON SAME HAND (if still active) =====
            if aggressive_active:
                globals()['aggressive_agent_bankroll'] = aggressive_bankroll
                globals()['aggressive_opponent_bankroll'] = aggressive_opponent_bankroll
                player1_bankroll = 100.0  # Display purposes
                player2_bankroll = 100.0
                
                result_aggressive_agent, result_aggressive_opponent = aggressive_agent()
                aggressive_bankroll = result_aggressive_agent
                aggressive_opponent_bankroll = result_aggressive_opponent
                
                # Check for bankruptcy
                if aggressive_bankroll <= 0:
                    aggressive_bankroll = 0.0
                    aggressive_opponent_bankroll = 200.0  # Gets all the money
                    aggressive_active = False
                elif aggressive_opponent_bankroll <= 0:
                    aggressive_opponent_bankroll = 0.0
                    aggressive_bankroll = 200.0  # Gets all the money
                    aggressive_active = False
            
            # ===== RUN CONSERVATIVE AGENT ON SAME HAND (if still active) =====
            if conservative_active:
                globals()['conservative_agent_bankroll'] = conservative_bankroll
                globals()['conservative_opponent_bankroll'] = conservative_opponent_bankroll
                player1_bankroll = 100.0  # Display purposes
                player2_bankroll = 100.0
                
                result_conservative_agent, result_conservative_opponent = conservative_agent()
                conservative_bankroll = result_conservative_agent
                conservative_opponent_bankroll = result_conservative_opponent
                
                # Check for bankruptcy
                if conservative_bankroll <= 0:
                    conservative_bankroll = 0.0
                    conservative_opponent_bankroll = 200.0  # Gets all the money
                    conservative_active = False
                elif conservative_opponent_bankroll <= 0:
                    conservative_opponent_bankroll = 0.0
                    conservative_bankroll = 200.0  # Gets all the money
                    conservative_active = False
            
        finally:
            # Restore print function
            builtins.print = original_print
        
        # Report every N games
        if game % report_interval == 0:
            print(f"After {game} games:")
            if accurate_active:
                print(f"  Accurate agent bankroll = ${accurate_bankroll:.2f}")
            else:
                print(f"  Accurate agent bankroll = ${accurate_bankroll:.2f} (FINISHED - bankruptcy occurred)")
            
            if aggressive_active:
                print(f"  Aggressive agent bankroll = ${aggressive_bankroll:.2f}")
            else:
                print(f"  Aggressive agent bankroll = ${aggressive_bankroll:.2f} (FINISHED - bankruptcy occurred)")
            
            if conservative_active:
                print(f"  Conservative agent bankroll = ${conservative_bankroll:.2f}")
            else:
                print(f"  Conservative agent bankroll = ${conservative_bankroll:.2f} (FINISHED - bankruptcy occurred)")
            
        # Stop simulation if all agents are finished
        if not (accurate_active or aggressive_active or conservative_active):
            print(f"\n*** All agents finished by game {game} due to bankruptcies ***")
            break
    
    return accurate_bankroll, aggressive_bankroll, conservative_bankroll

# Choose which agent to run when script is executed directly
if __name__ == "__main__":
    # Run all three agents on the same 1000 hands
    final_accurate, final_aggressive, final_conservative = run_all_agents_same_hands(num_games=1000, report_interval=100)
    
    # Final Summary
    print("\n" + "="*60)
    print("=== FINAL SUMMARY AFTER 1000 GAMES (SAME HANDS) ===")
    print(f"Accurate agent bankroll: ${final_accurate:.2f}")
    print(f"Aggressive agent bankroll: ${final_aggressive:.2f}")
    print(f"Conservative agent bankroll: ${final_conservative:.2f}")
    print("\nALL AGENTS PLAYED THE EXACT SAME SEQUENCE OF HANDS!")
    print("Differences in performance are due to betting strategy only.")
    print("="*60)



