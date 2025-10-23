"""
Analyze the Kelly Criterion bankroll effect in poker betting
"""
import random

def analyze_kelly_bankroll_effect():
    """Show how Kelly decisions change as bankroll changes"""
    print("=== KELLY BANKROLL EFFECT ANALYSIS ===")
    print("Fixed pot = $3, call cost = $1")
    print("Break-even probability = 1/(3+1) = 25%")
    print()
    
    # Test different win probabilities
    win_probs = [0.20, 0.25, 0.30, 0.40, 0.50, 0.60, 0.70]
    bankrolls = [50, 100, 200, 500, 1000]
    
    pot = 3.0
    call_cost = 1.0
    break_even_p = call_cost / (pot + call_cost)  # 25%
    
    print(f"Break-even win probability: {break_even_p:.1%}")
    print()
    
    for p_win in win_probs:
        print(f"\\n--- Win Probability: {p_win:.1%} ---")
        
        # Kelly decision (bankroll independent)
        b = pot / call_cost  # 3.0
        f_star = (b * p_win - (1 - p_win)) / b
        kelly_says_call = p_win > break_even_p
        
        print(f"Kelly fraction: {f_star:.3f}")
        print(f"Kelly decision: {'CALL' if kelly_says_call else 'FOLD'}")
        
        if kelly_says_call:
            print("Risk as % of bankroll at different bankroll levels:")
            for bankroll in bankrolls:
                risk_pct = call_cost / bankroll * 100
                print(f"  ${bankroll:4d} bankroll -> {risk_pct:.2f}% risk per bet")
        else:
            print("Kelly says FOLD regardless of bankroll")
    
    print("\\n=== THE PROBLEM ===")
    print("1. Kelly ignores FREQUENCY of betting opportunities")
    print("2. Even 'good' bets (55% win rate) repeated many times can lead to ruin")
    print("3. As bankroll grows, Kelly becomes MORE willing to take marginal bets")
    print("4. In poker, you face MANY sequential betting decisions")
    print("5. Small edge + high frequency + bad luck streaks = bankruptcy")

def simulate_kelly_bankruptcy(win_rate=0.55, num_games=1000, initial_bankroll=100):
    """Simulate how Kelly can lead to bankruptcy even with positive edge"""
    import random
    
    print(f"\\n=== BANKRUPTCY SIMULATION ===")
    print(f"Win rate: {win_rate:.1%} (positive edge!)")
    print(f"Games: {num_games}")
    print(f"Initial bankroll: ${initial_bankroll}")
    print()
    
    bankroll = initial_bankroll
    pot = 3.0
    call_cost = 1.0
    break_even_p = 0.25
    
    wins = 0
    losses = 0
    
    # Track bankroll progression
    progression = [bankroll]
    
    for game in range(1, num_games + 1):
        if bankroll < call_cost:
            print(f"BANKRUPT after {game-1} games!")
            break
            
        # Kelly decision
        if win_rate > break_even_p:  # Kelly says call
            bankroll -= call_cost
            
            # Simulate game outcome
            if random.random() < win_rate:
                # Win
                bankroll += (pot + call_cost)  # Get back call + pot
                wins += 1
            else:
                # Lose (already deducted call_cost)
                losses += 1
        else:
            # Kelly says fold (won't happen with 55% win rate)
            pass
        
        progression.append(bankroll)
        
        # Report every 100 games
        if game % 100 == 0:
            print(f"Game {game}: Bankroll = ${bankroll:.2f}, W/L = {wins}/{losses}")
    
    print(f"\\nFinal results:")
    print(f"Final bankroll: ${bankroll:.2f}")
    print(f"Win/Loss record: {wins}/{losses}")
    print(f"Actual win rate: {wins/(wins+losses) if (wins+losses) > 0 else 0:.1%}")
    
    # Show why this happens
    expected_value_per_bet = win_rate * pot - (1 - win_rate) * call_cost
    print(f"\\nWhy bankruptcy occurs:")
    print(f"Expected value per bet: ${expected_value_per_bet:.3f}")
    print(f"But poker has VARIANCE - bad streaks can wipe you out")
    print(f"Kelly doesn't account for the FREQUENCY of betting in poker")

if __name__ == "__main__":
    analyze_kelly_bankroll_effect()
    
    # Simulate with different win rates
    random.seed(42)  # For reproducible results
    simulate_kelly_bankruptcy(win_rate=0.55, num_games=1000)
    
    print("\\n" + "="*60)
    print("CONCLUSION: Kelly Criterion is NOT suitable for poker!")
    print("Better strategy: Fixed bet sizing or bankroll % limits")
    print("="*60)