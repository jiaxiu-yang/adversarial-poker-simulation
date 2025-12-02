"""
Agent vs Agent Poker Simulation with Variable Kelly Betting

This script implements a poker simulation where both players use Kelly criterion
for betting decisions with different style adjustments (accurate, aggressive, conservative).

Key features:
- Both players use Kelly-based decision making (no "always caller")
- Variable bet sizing based on Kelly fraction (not fixed $1)
- Symmetric game structure with Player 1 acting first
- 9 matchup combinations tested with controlled hand seeding
- Independent bankrolls for each matchup pair
- Perspective-specific win probability calculations

Author: Based on test_5_agents_differentation.py
Date: October 23, 2025
"""

import random
from rlcard.utils.utils import init_standard_deck
from collections import Counter
from itertools import combinations
import time

# ============================================================================
# CORE GAME FUNCTIONS (from test_5)
# ============================================================================

def deal_hands(num_players=2, hand_size=5):
    """Deal hands to players"""
    deck = init_standard_deck()
    random.shuffle(deck)
    hands = [deck[i*hand_size:(i+1)*hand_size] for i in range(num_players)]
    for h in hands:
        for c in h:
            deck.remove(c)
    return hands, deck

def evaluate_hand(hand):
    """Evaluate poker hand category"""
    ranks = [c.rank for c in hand]
    suits = [c.suit for c in hand]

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
    Returns: 1 if hand1 wins, -1 if hand2 wins, 0 if tie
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
        
        # Get ranks by frequency
        ranks_by_freq = []
        for count in sorted(set(rank_counts.values()), reverse=True):
            ranks_with_count = [rank for rank, freq in rank_counts.items() if freq == count]
            ranks_with_count.sort(key=lambda x: rank_order[x], reverse=True)
            ranks_by_freq.extend(ranks_with_count)
        
        ranks_by_freq_values = [rank_order[r] for r in ranks_by_freq]
        
        # Determine hand category
        if is_straight and is_flush:
            if values[0] == 14 and values[1] == 13:
                return (9, values)  # Royal flush
            else:
                return (8, values)  # Straight flush
        elif counts == [4, 1]:
            return (7, ranks_by_freq_values)  # Four of a kind
        elif counts == [3, 2]:
            return (6, ranks_by_freq_values)  # Full house
        elif is_flush:
            return (5, values)  # Flush
        elif is_straight:
            return (4, values)  # Straight
        elif counts == [3, 1, 1]:
            return (3, ranks_by_freq_values)  # Three of a kind
        elif counts == [2, 2, 1]:
            return (2, ranks_by_freq_values)  # Two pair
        elif counts == [2, 1, 1, 1]:
            return (1, ranks_by_freq_values)  # One pair
        else:
            return (0, values)  # High card
    
    hand1_value = get_hand_value(hand1)
    hand2_value = get_hand_value(hand2)
    
    # Compare category first, then tiebreakers
    if hand1_value[0] > hand2_value[0]:
        return 1
    elif hand1_value[0] < hand2_value[0]:
        return -1
    else:
        for v1, v2 in zip(hand1_value[1], hand2_value[1]):
            if v1 > v2:
                return 1
            elif v1 < v2:
                return -1
        return 0

def rule_based_discard(hand, opponent_hand, deck, max_discard=3):
    """Rule-based discard strategy"""
    category = evaluate_hand(hand)
    ranks = [c.rank for c in hand]
    rank_count = Counter(ranks)

    # Keep strong hands
    if category in ("Straight Flush", "Royal Flush", "Four of a Kind", "Full House", "Flush", "Straight"):
        return tuple()

    # Flush draw
    suit_groups = {}
    for c in hand:
        suit_groups.setdefault(c.suit, []).append(c)
    best_group = max(suit_groups.values(), key=lambda g: len(g))
    if len(best_group) == 4:
        discard = [c for c in hand if c not in best_group]
        return tuple(discard)

    # Straight draw
    rank_order = {'2':2,'3':3,'4':4,'5':5,'6':6,'7':7,'8':8,'9':9,'T':10,'J':11,'Q':12,'K':13,'A':14}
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

    # Two pair, three of a kind, one pair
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

    # High card - keep high cards
    if category == "High Card":
        suit_order = {'C':0,'D':1,'H':2,'S':3}
        sorted_desc = sorted(hand, key=lambda c: (-rank_order[c.rank], suit_order[c.suit]))
        keep = [c for c in sorted_desc if c.rank in ('A','K')]
        if not keep:
            keep = [sorted_desc[0]]
        sorted_hand_asc = sorted(hand, key=lambda c: (rank_order[c.rank], suit_order[c.suit]))
        remaining = [c for c in sorted_hand_asc if c not in keep]
        discard = remaining[:max_discard]
        return tuple(discard)

    return tuple()

def apply_discards_and_draws(hands, deck, discard_func=rule_based_discard):
    """Apply discards and draws for both players"""
    new_hands = []
    discards_info = []
    discarded_cards = []
    used_cards = set([c for h in hands for c in h])

    for i, hand in enumerate(hands):
        opponent_hand = hands[1 - i]
        discard = discard_func(hand, opponent_hand, deck)
        draw_count = len(discard)

        remaining_deck = [c for c in deck if c not in used_cards]
        new_cards = random.sample(remaining_deck, draw_count)
        new_hand = [c for c in hand if c not in discard] + new_cards

        new_hands.append(new_hand)
        discards_info.append(draw_count)
        discarded_cards.append(discard)
        used_cards.update(new_cards)

    new_deck = [c for c in deck if c not in used_cards]
    return new_hands, discards_info, discarded_cards, new_deck

def estimate_opp_winprob_given_discards(agent_hand, opponent_discard_count,
                                        deck, discard_func,
                                        n_samples=1000, require_min_samples=500):
    """
    Monte Carlo estimate of P(opponent beats agent | opponent discarded k cards).
    FROM THE AGENT'S PERSPECTIVE - agent knows only their own hand.
    """
    # Verify agent's cards are not in deck
    agent_cards = set(str(card) for card in agent_hand)
    deck_cards = set(str(card) for card in deck)
    assert agent_cards.isdisjoint(deck_cards), f"Agent cards {agent_cards} found in sampling deck!"
    
    wins = 0.0
    trials = 0
    unseen = list(deck)

    if len(unseen) < 5:
        return None

    attempts = 0
    max_attempts = n_samples * 10

    while trials < n_samples and attempts < max_attempts:
        attempts += 1
        op_orig = random.sample(unseen, 5)

        discard_set = discard_func(op_orig, agent_hand, deck)
        if len(discard_set) != opponent_discard_count:
            continue

        remaining_for_draw = [c for c in unseen if c not in op_orig]
        if len(remaining_for_draw) < opponent_discard_count:
            continue

        new_cards = random.sample(remaining_for_draw, opponent_discard_count)
        op_final = [c for c in op_orig if c not in discard_set] + new_cards

        comparison_result = compare_poker_hands(op_final, agent_hand)
        
        if comparison_result > 0:
            wins += 1.0
        elif comparison_result == 0:
            wins += 0.5

        trials += 1

    if trials < require_min_samples:
        return None

    p_opp_win = wins / trials
    return p_opp_win

def adjust_probability_by_style(p, style_multiplier):
    """
    Adjust probability based on agent style using odds-based scaling.
    
    Args:
        p: baseline probability (0 < p < 1)
        style_multiplier: 
            - m > 1: aggressive (e.g., 1.5)
            - m < 1: conservative (e.g., 0.5)
            - m = 1: accurate (no change)
    
    Returns:
        p_prime: adjusted probability
    """
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0
    
    # Convert to odds, apply multiplier, convert back
    odds = p / (1 - p)
    odds_prime = odds * style_multiplier
    p_prime = odds_prime / (1 + odds_prime)
    
    return max(0.0, min(1.0, p_prime))

# ============================================================================
# NEW: KELLY-BASED VARIABLE BETTING FUNCTIONS
# ============================================================================

def calculate_kelly_bet_size(p_win, bankroll, pot, kelly_multiplier=1.0):
    """
    Calculate Kelly bet size for INITIATING a bet (not calling).
    
    For initiating bets, we should only bet when we have positive edge (p > 0.5).
    This is because we're creating pot odds for opponent, not responding to them.
    
    Kelly formula for initiating bet:
    optimal_bet = (p * bankroll * pot) / (pot + q * bankroll)
    where q = 1 - p
    
    Args:
        p_win: Probability of winning (0-1)
        bankroll: Current bankroll
        pot: Current pot size
        kelly_multiplier: Default 1.0 for full Kelly
    
    Returns:
        (bet_amount, kelly_fraction, should_bet)
    """
    # For INITIATING bets: only bet with positive edge
    if p_win <= 0.5:
        return 0.0, 0.0, False
    
    q = 1.0 - p_win
    
    # Kelly optimal bet size for initiating
    optimal_bet = (p_win * bankroll * pot) / (pot + q * bankroll)
    
    # Check if Kelly gives negative (shouldn't with p > 0.5)
    if optimal_bet <= 0:
        return 0.0, 0.0, False
    
    # Apply Kelly multiplier
    bet_amount = optimal_bet * kelly_multiplier
    
    # Cap at bankroll
    bet_amount = min(bet_amount, bankroll)
    
    # Calculate kelly fraction
    kelly_fraction = bet_amount / bankroll if bankroll > 0 else 0.0
    
    # Should we bet?
    should_bet = bet_amount > 0.01
    
    return bet_amount, kelly_fraction, should_bet

def calculate_kelly_call(p_win, bankroll, pot_size, call_amount, kelly_multiplier=1.0):
    """
    Calculate whether to call a bet using Kelly criterion with pot odds.
    
    This is STRICT KELLY for calling: considers pot odds, can call with p < 0.5
    if pot odds are favorable enough.
    
    Kelly formula for calling: f* = (p * b - q) / b
    where b = pot_odds = pot_we_can_win / amount_we_must_call
    
    Args:
        p_win: Probability of winning (0-1)
        bankroll: Current bankroll
        pot_size: Total pot we can win if we call (includes opponent's bet)
        call_amount: Amount we must call
        kelly_multiplier: Default 1.0 for full Kelly
    
    Returns:
        (should_call, kelly_fraction, max_profitable_call)
    """
    if call_amount <= 0:
        return False, 0.0, 0.0
    
    if call_amount > bankroll:
        # Can't afford to call
        return False, 0.0, 0.0
    
    # Calculate pot odds
    pot_odds = pot_size / call_amount  # b in Kelly formula
    
    # Minimum probability needed to break even
    p_breakeven = 1.0 / (1.0 + pot_odds)
    
    if p_win <= p_breakeven:
        # Don't have pot odds to call (negative EV)
        return False, 0.0, 0.0
    
    q = 1.0 - p_win
    
    # Kelly fraction for this call: f* = (p * b - q) / b
    kelly_fraction_raw = (p_win * pot_odds - q) / pot_odds
    
    if kelly_fraction_raw <= 0:
        # Kelly says don't call (shouldn't happen if p > p_breakeven, but safety)
        return False, 0.0, 0.0
    
    # Apply kelly multiplier
    kelly_fraction = kelly_fraction_raw * kelly_multiplier
    
    # Maximum amount Kelly says we should risk
    max_kelly_call = kelly_fraction * bankroll
    
    # Should we call? Yes if Kelly says risk at least call_amount
    should_call = max_kelly_call >= call_amount
    
    return should_call, kelly_fraction, max_kelly_call

def kelly_decision_player1(p_win_adjusted, bankroll, pot, kelly_multiplier=1.0):
    """
    Player 1's decision to bet using STRICT Kelly criterion.
    
    Player 1 is INITIATING a bet, so should only bet with p > 0.5 (positive edge).
    
    Returns:
        (action, bet_amount, kelly_fraction)
        action: "bet" or "check"
    """
    bet_amount, kelly_fraction, should_bet = calculate_kelly_bet_size(
        p_win_adjusted, bankroll, pot, kelly_multiplier)
    
    if should_bet:
        bet_amount = min(bet_amount, bankroll)
        bet_amount = round(bet_amount, 2)
        return ("bet", bet_amount, kelly_fraction)
    else:
        # No positive edge, check
        return ("check", 0.0, 0.0)

def kelly_decision_player2_response(p_win_adjusted, bankroll, pot, player1_bet, kelly_multiplier=1.0):
    """
    Player 2's response using STRICT Kelly criterion with proper pot odds.
    
    KEY DIFFERENCE: When calling a bet, can call with p < 0.5 if pot odds justify it!
    When initiating a bet (P1 checked), only bet with p > 0.5.
    
    Args:
        p_win_adjusted: Player 2's adjusted win probability
        bankroll: Player 2's current bankroll
        pot: Current pot size (BEFORE Player 1's bet is added)
        player1_bet: Amount Player 1 bet (0 if Player 1 checked)
        kelly_multiplier: 1.0 for full Kelly
    
    Returns:
        (action, amount, kelly_fraction)
        action: "call", "bet", "check", or "fold"
    """
    if player1_bet > 0:
        # Player 1 bet, Player 2 must decide call or fold using POT ODDS
        
        # Total pot Player 2 can win if they call
        # pot currently = antes ($2)
        # Player 1 already bet player1_bet, so pot now = pot + player1_bet
        # If P2 calls, total pot = pot + player1_bet + player1_bet
        pot_if_we_call = pot + player1_bet + player1_bet
        
        # Use Kelly calling formula with pot odds
        should_call, kelly_fraction, max_kelly_call = calculate_kelly_call(
            p_win_adjusted, bankroll, pot_if_we_call, player1_bet, kelly_multiplier)
        
        if should_call:
            return ("call", player1_bet, kelly_fraction)
        else:
            return ("fold", 0.0, kelly_fraction)
    
    else:
        # Player 1 checked, Player 2 can bet or check (INITIATING bet)
        # Use standard Kelly for initiating (need p > 0.5)
        bet_amount, kelly_fraction, should_bet = calculate_kelly_bet_size(
            p_win_adjusted, bankroll, pot, kelly_multiplier)
        
        if should_bet:
            bet_amount = min(bet_amount, bankroll)
            bet_amount = round(bet_amount, 2)
            return ("bet", bet_amount, kelly_fraction)
        else:
            return ("check", 0.0, 0.0)

# ============================================================================
# MAIN SIMULATION FUNCTIONS
# ============================================================================

def play_single_game(player1_hand, player2_hand, player1_discard_count, player2_discard_count,
                     player1_bankroll, player2_bankroll, player1_style, player2_style,
                     kelly_multiplier=1.0, ante=1.0, verbose=False):
    """
    Play a single game between two players using Kelly criterion.
    
    Args:
        player1_hand, player2_hand: Final hands after draw
        player1_discard_count, player2_discard_count: Observable discard counts
        player1_bankroll, player2_bankroll: Current bankrolls
        player1_style, player2_style: "accurate", "aggressive", or "conservative"
        kelly_multiplier: 1.0 for full Kelly (default)
        ante: Ante amount (default $1)
        verbose: Print detailed game info
    
    Returns:
        (player1_new_bankroll, player2_new_bankroll, game_result_dict)
    """
    # Check if players can afford ante
    if player1_bankroll < ante or player2_bankroll < ante:
        if verbose:
            print("One or both players cannot afford ante!")
        return player1_bankroll, player2_bankroll, {"error": "insufficient_ante"}
    
    # Deduct antes
    player1_bankroll -= ante
    player2_bankroll -= ante
    pot = ante * 2
    
    # Calculate win probabilities from each player's perspective
    # Player 1's perspective
    player1_knowledge_deck = [c for c in init_standard_deck() if c not in player1_hand]
    p_player1_wins_opponent = estimate_opp_winprob_given_discards(
        agent_hand=player1_hand,
        opponent_discard_count=player2_discard_count,
        deck=player1_knowledge_deck,
        discard_func=rule_based_discard,
        n_samples=1000)
    
    if p_player1_wins_opponent is None:
        p_player1_wins_opponent = 0.5
    p_player1_win = 1.0 - p_player1_wins_opponent
    
    # Player 2's perspective
    player2_knowledge_deck = [c for c in init_standard_deck() if c not in player2_hand]
    p_player2_wins_opponent = estimate_opp_winprob_given_discards(
        agent_hand=player2_hand,
        opponent_discard_count=player1_discard_count,
        deck=player2_knowledge_deck,
        discard_func=rule_based_discard,
        n_samples=1000)
    
    if p_player2_wins_opponent is None:
        p_player2_wins_opponent = 0.5
    p_player2_win = 1.0 - p_player2_wins_opponent
    
    # Apply style adjustments
    style_multipliers = {
        "accurate": 1.0,
        "aggressive": 1.5,
        "conservative": 0.5
    }
    
    p_player1_adjusted = adjust_probability_by_style(p_player1_win, style_multipliers[player1_style])
    p_player2_adjusted = adjust_probability_by_style(p_player2_win, style_multipliers[player2_style])
    
    # Player 1 acts first
    p1_action, p1_amount, p1_kelly = kelly_decision_player1(
        p_player1_adjusted, player1_bankroll, pot, kelly_multiplier)
    
    if verbose:
        print(f"\nPlayer 1 ({player1_style}): {p1_action} ${p1_amount:.2f} (Kelly: {p1_kelly:.3f}, p_win: {p_player1_adjusted:.2%})")
    
    # Player 2 responds
    if p1_action == "bet":
        # P1 committed to bet, deduct from bankroll and add to pot
        player1_bankroll -= p1_amount
        pot += p1_amount
        
        # P2 responds - pass pot BEFORE P1's bet for correct calculation
        # (calculate_kelly_call will add P1's bet to calculate total pot)
        pot_before_p1_bet = pot - p1_amount  # This is just the antes ($2)
        
        p2_action, p2_amount, p2_kelly = kelly_decision_player2_response(
            p_player2_adjusted, player2_bankroll, pot_before_p1_bet, p1_amount, kelly_multiplier)
        
        if verbose:
            print(f"Player 2 ({player2_style}): {p2_action} ${p2_amount:.2f} (Kelly: {p2_kelly:.3f}, p_win: {p_player2_adjusted:.2%})")
        
        if p2_action == "call":
            player2_bankroll -= p2_amount
            pot += p2_amount
            # Showdown
            winner = compare_poker_hands(player1_hand, player2_hand)
            if winner > 0:
                player1_bankroll += pot
                result = "player1_wins"
            elif winner < 0:
                player2_bankroll += pot
                result = "player2_wins"
            else:
                split = pot / 2
                player1_bankroll += split
                player2_bankroll += split
                result = "tie"
        else:  # fold
            player1_bankroll += pot
            result = "player2_folds"
    
    elif p1_action == "check":
        # Player 2 can bet or check
        p2_action, p2_amount, p2_kelly = kelly_decision_player2_response(
            p_player2_adjusted, player2_bankroll, pot, 0, kelly_multiplier)
        
        if verbose:
            print(f"Player 2 ({player2_style}): {p2_action} ${p2_amount:.2f} (Kelly: {p2_kelly:.3f}, p_win: {p_player2_adjusted:.2%})")
        
        if p2_action == "bet":
            player2_bankroll -= p2_amount
            pot += p2_amount
            # Player 1 responds to Player 2's bet
            p1_response_action, p1_response_amount, p1_response_kelly = kelly_decision_player2_response(
                p_player1_adjusted, player1_bankroll, pot, p2_amount, kelly_multiplier)
            
            if verbose:
                print(f"Player 1 responds: {p1_response_action} ${p1_response_amount:.2f}")
            
            if p1_response_action == "call":
                player1_bankroll -= p1_response_amount
                pot += p1_response_amount
                # Showdown
                winner = compare_poker_hands(player1_hand, player2_hand)
                if winner > 0:
                    player1_bankroll += pot
                    result = "player1_wins"
                elif winner < 0:
                    player2_bankroll += pot
                    result = "player2_wins"
                else:
                    split = pot / 2
                    player1_bankroll += split
                    player2_bankroll += split
                    result = "tie"
            else:  # Player 1 folds
                player2_bankroll += pot
                result = "player1_folds"
        else:  # check
            # Both checked, showdown
            winner = compare_poker_hands(player1_hand, player2_hand)
            if winner > 0:
                player1_bankroll += pot
                result = "player1_wins"
            elif winner < 0:
                player2_bankroll += pot
                result = "player2_wins"
            else:
                split = pot / 2
                player1_bankroll += split
                player2_bankroll += split
                result = "tie"
    
    game_info = {
        "result": result,
        "pot": pot,
        "p1_action": p1_action,
        "p2_action": p2_action if 'p2_action' in locals() else None,
        "p1_kelly": p1_kelly,
        "p2_kelly": p2_kelly if 'p2_kelly' in locals() else None
    }
    
    return player1_bankroll, player2_bankroll, game_info

def run_matchup(player1_style, player2_style, num_games=5000, kelly_multiplier=1.0, 
                report_interval=50, seed=None, verbose=False):
    """
    Run a complete matchup between two player styles.
    
    Args:
        player1_style, player2_style: "accurate", "aggressive", or "conservative"
        num_games: Number of games to play
        kelly_multiplier: 1.0 for full Kelly (default)
        report_interval: Report progress every N games
        seed: Random seed for reproducibility
        verbose: Print detailed game info
    
    Returns:
        dict with matchup results
    """
    if seed is not None:
        random.seed(seed)
    
    print(f"\n{'='*70}")
    print(f"MATCHUP: {player1_style.upper()} (P1) vs {player2_style.upper()} (P2)")
    print(f"Games: {num_games}, Kelly Multiplier: {kelly_multiplier}x, Seed: {seed}")
    print(f"{'='*70}")
    
    # Starting bankroll: $500 (500 ante multiples - deep stack)
    player1_bankroll = 500.0
    player2_bankroll = 500.0
    
    game_results = []
    active = True
    
    for game_num in range(1, num_games + 1):
        if not active:
            break
        
        # Deal and process hands
        hands, deck = deal_hands()
        new_hands, discards, discarded_cards, new_deck = apply_discards_and_draws(hands, deck)
        
        player1_hand = new_hands[0]
        player2_hand = new_hands[1]
        player1_discard_count = discards[0]
        player2_discard_count = discards[1]
        
        # Play one game
        verbose_this_game = verbose and (game_num <= 3 or game_num % report_interval == 0)
        
        player1_bankroll, player2_bankroll, game_info = play_single_game(
            player1_hand, player2_hand,
            player1_discard_count, player2_discard_count,
            player1_bankroll, player2_bankroll,
            player1_style, player2_style,
            kelly_multiplier=kelly_multiplier,
            verbose=verbose_this_game
        )
        
        game_results.append(game_info)
        
        # Check for bankruptcy
        if player1_bankroll <= 0:
            player1_bankroll = 0.0
            player2_bankroll = 1000.0
            active = False
            print(f"\nGame {game_num}: Player 1 bankrupt! Player 2 wins all money.")
        elif player2_bankroll <= 0:
            player2_bankroll = 0.0
            player1_bankroll = 1000.0
            active = False
            print(f"\nGame {game_num}: Player 2 bankrupt! Player 1 wins all money.")
        
        # Progress report
        if game_num % report_interval == 0:
            print(f"After {game_num} games: P1=${player1_bankroll:.2f}, P2=${player2_bankroll:.2f}")
    
    # Final summary
    print(f"\n{'='*70}")
    print(f"FINAL RESULTS: {player1_style.upper()} vs {player2_style.upper()}")
    print(f"Player 1 ({player1_style}): ${player1_bankroll:.2f}")
    print(f"Player 2 ({player2_style}): ${player2_bankroll:.2f}")
    print(f"Games played: {len(game_results)}")
    print(f"{'='*70}\n")
    
    return {
        "player1_style": player1_style,
        "player2_style": player2_style,
        "player1_final": player1_bankroll,
        "player2_final": player2_bankroll,
        "games_played": len(game_results),
        "game_results": game_results
    }

def run_all_matchups(num_games=5000, kelly_multiplier=1.0, report_interval=50):
    """
    Run all 9 matchup combinations with controlled hand seeding.
    
    Strategy:
    - Group 1 (Accurate P1): seed 100, P2 varies
    - Group 2 (Aggressive P1): seed 200, P2 varies
    - Group 3 (Conservative P1): seed 300, P2 varies
    """
    styles = ["accurate", "aggressive", "conservative"]
    all_results = {}
    
    print("\n" + "="*70)
    print("RUNNING ALL 9 MATCHUP COMBINATIONS")
    print(f"Each matchup: {num_games} games")
    print(f"Kelly multiplier: {kelly_multiplier}x (Full Kelly)")
    print(f"Starting bankroll: $500 per player")
    print("="*70)
    
    # Group by Player 1 style for controlled comparison
    for p1_idx, player1_style in enumerate(styles):
        seed_base = (p1_idx + 1) * 100
        print(f"\n\n*** GROUP {p1_idx + 1}: {player1_style.upper()} (Player 1) vs All Player 2 Styles ***")
        print(f"Seed: {seed_base} (Player 2 gets same hands across all 3 matchups)")
        
        for player2_style in styles:
            matchup_key = f"{player1_style}_vs_{player2_style}"
            result = run_matchup(
                player1_style, player2_style,
                num_games=num_games,
                kelly_multiplier=kelly_multiplier,
                report_interval=report_interval,
                seed=seed_base
            )
            all_results[matchup_key] = result
    
    # Print summary table
    print("\n\n" + "="*70)
    print("SUMMARY TABLE: ALL 9 MATCHUPS")
    print("="*70)
    print(f"{'Player 1':<15} {'Player 2':<15} {'P1 Final':<12} {'P2 Final':<12} {'Games':<10}")
    print("-"*70)
    
    for matchup_key, result in all_results.items():
        print(f"{result['player1_style']:<15} {result['player2_style']:<15} "
              f"${result['player1_final']:<11.2f} ${result['player2_final']:<11.2f} "
              f"{result['games_played']:<10}")
    
    print("="*70)
    
    return all_results

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    # Run all 9 matchups with controlled hand seeding
    results = run_all_matchups(
        num_games=5000,
        kelly_multiplier=1.0,  # Full Kelly
        report_interval=50
    )
    
    print("\n\n" + "="*70)
    print("SIMULATION COMPLETE!")
    print("="*70)
