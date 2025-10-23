"""
Diagnostic script to analyze the Kelly criterion accuracy and agent performance
"""
import sys
import os

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from test_5_agents_differentation import *
import random

def analyze_kelly_decisions(num_samples=100):
    """Analyze Kelly criterion decisions vs actual outcomes"""
    print("=== KELLY CRITERION DIAGNOSTIC ANALYSIS ===")
    print(f"Analyzing {num_samples} hands...\n")
    
    # Track decision outcomes
    kelly_call_outcomes = []  # True if won when Kelly said call
    kelly_fold_outcomes = []  # True if would have won when Kelly said fold
    win_rate_estimates = []
    actual_win_rates = []
    bankroll_progression = []
    
    bankroll = 100.0
    wins = 0
    losses = 0
    folds = 0
    
    for i in range(num_samples):
        # Generate fresh hands and calculate win probability
        hands, deck = deal_hands()
        new_hands, discards, discarded_cards, new_deck = apply_discards_and_draws(hands, deck)
        
        k_obs = discards[1]
        agent_knowledge_deck = [c for c in init_standard_deck() if c not in new_hands[0]]
        
        # Estimate win probability (use fewer samples for speed)
        p_opp_win = estimate_opp_winprob_given_discards(
            agent_hand=new_hands[0],
            opponent_discard_count=k_obs,
            deck=agent_knowledge_deck,
            discard_func=rule_based_discard,
            n_samples=1000)
        
        if p_opp_win is None:
            p_opp_win = 0.5
            
        p_agent_win = 1.0 - p_opp_win
        win_rate_estimates.append(p_agent_win)
        
        # Calculate actual outcome
        comparison_result = compare_poker_hands(new_hands[0], new_hands[1])
        agent_actually_won = comparison_result > 0
        actual_win_rates.append(1.0 if agent_actually_won else 0.0)
        
        # Kelly decision (simplified)
        pot = 3.0  # 2 antes + 1 opponent bet
        call_cost = 1.0
        break_even_p = call_cost / (pot + call_cost)  # = 1/4 = 0.25
        
        kelly_says_call = p_agent_win > break_even_p
        
        # Simulate bankroll impact
        if kelly_says_call and bankroll >= call_cost:
            # Agent follows Kelly and calls
            bankroll -= call_cost
            if agent_actually_won:
                bankroll += (pot + call_cost)  # Win total pot
                kelly_call_outcomes.append(True)
                wins += 1
            else:
                kelly_call_outcomes.append(False)
                losses += 1
        elif kelly_says_call:
            # Kelly says call but insufficient bankroll
            folds += 1
        else:
            # Kelly says fold
            if agent_actually_won:
                kelly_fold_outcomes.append(True)  # Missed opportunity
            else:
                kelly_fold_outcomes.append(False)  # Good fold
            folds += 1
        
        bankroll_progression.append(bankroll)
        
        if i % 20 == 0:
            print(f"Hand {i+1}: Est win={p_agent_win:.2%}, Actual={'Win' if agent_actually_won else 'Loss'}, Kelly={'Call' if kelly_says_call else 'Fold'}, Bankroll=${bankroll:.2f}")
    
    # Analysis
    print(f"\n=== RESULTS AFTER {num_samples} HANDS ===")
    print(f"Final bankroll: ${bankroll:.2f}")
    print(f"Wins: {wins}, Losses: {losses}, Folds: {folds}")
    print(f"Win rate when calling: {wins/(wins+losses) if (wins+losses) > 0 else 0:.2%}")
    print(f"Average estimated win rate: {sum(win_rate_estimates)/len(win_rate_estimates):.2%}")
    print(f"Average actual win rate: {sum(actual_win_rates)/len(actual_win_rates):.2%}")
    
    # Kelly accuracy
    correct_calls = sum(kelly_call_outcomes)
    incorrect_calls = len(kelly_call_outcomes) - correct_calls
    missed_opportunities = sum(kelly_fold_outcomes)
    good_folds = len(kelly_fold_outcomes) - missed_opportunities
    
    print(f"\n=== KELLY DECISION ANALYSIS ===")
    print(f"When Kelly said CALL:")
    print(f"  Correct calls (won): {correct_calls}")
    print(f"  Incorrect calls (lost): {incorrect_calls}")
    print(f"  Call accuracy: {correct_calls/(correct_calls + incorrect_calls) if (correct_calls + incorrect_calls) > 0 else 0:.2%}")
    
    print(f"When Kelly said FOLD:")
    print(f"  Good folds (would have lost): {good_folds}")
    print(f"  Missed opportunities (would have won): {missed_opportunities}")
    print(f"  Fold accuracy: {good_folds/(good_folds + missed_opportunities) if (good_folds + missed_opportunities) > 0 else 0:.2%}")
    
    # Check for systematic bias
    estimation_errors = [est - actual for est, actual in zip(win_rate_estimates, actual_win_rates)]
    avg_error = sum(estimation_errors) / len(estimation_errors)
    print(f"\n=== PROBABILITY ESTIMATION ANALYSIS ===")
    print(f"Average estimation error: {avg_error:.3f}")
    print(f"Estimation bias: {'Overconfident' if avg_error > 0.05 else 'Underconfident' if avg_error < -0.05 else 'Reasonable'}")
    
    return {
        'final_bankroll': bankroll,
        'win_rate_estimates': win_rate_estimates,
        'actual_win_rates': actual_win_rates,
        'bankroll_progression': bankroll_progression,
        'estimation_errors': estimation_errors
    }

def test_monte_carlo_accuracy(num_tests=20):
    """Test if Monte Carlo estimation is consistent"""
    print("\n=== MONTE CARLO CONSISTENCY TEST ===")
    
    # Generate one hand and test multiple times
    hands, deck = deal_hands()
    new_hands, discards, discarded_cards, new_deck = apply_discards_and_draws(hands, deck)
    
    k_obs = discards[1]
    agent_knowledge_deck = [c for c in init_standard_deck() if c not in new_hands[0]]
    
    print(f"Testing same hand {num_tests} times with different random seeds...")
    print(f"Agent hand: {[str(c) for c in new_hands[0]]}")
    print(f"Opponent discarded: {k_obs} cards")
    
    estimates = []
    for i in range(num_tests):
        random.seed(i)  # Different random seed each time
        p_opp_win = estimate_opp_winprob_given_discards(
            agent_hand=new_hands[0],
            opponent_discard_count=k_obs,
            deck=agent_knowledge_deck,
            discard_func=rule_based_discard,
            n_samples=1000)
        
        if p_opp_win is not None:
            estimates.append(p_opp_win)
            print(f"Test {i+1}: p_opp_win = {p_opp_win:.3f}")
        else:
            print(f"Test {i+1}: Failed (returned None)")
    
    if estimates:
        avg_estimate = sum(estimates) / len(estimates)
        std_dev = (sum((x - avg_estimate)**2 for x in estimates) / len(estimates)) ** 0.5
        print(f"\nMonte Carlo consistency:")
        print(f"Average: {avg_estimate:.3f}")
        print(f"Std deviation: {std_dev:.3f}")
        print(f"Range: {min(estimates):.3f} - {max(estimates):.3f}")
        print(f"Consistency: {'Good' if std_dev < 0.05 else 'Poor'}")

if __name__ == "__main__":
    # Test Monte Carlo consistency first
    test_monte_carlo_accuracy()
    
    # Then analyze Kelly decisions
    results = analyze_kelly_decisions(num_samples=50)
    
    # Simple visualization
    print("\n=== BANKROLL PROGRESSION ===")
    progression = results['bankroll_progression']
    for i in range(0, len(progression), 10):
        stars = '*' * int(progression[i] / 5)  # Scale for display
        print(f"Hand {i+1:2d}: ${progression[i]:6.2f} {stars}")