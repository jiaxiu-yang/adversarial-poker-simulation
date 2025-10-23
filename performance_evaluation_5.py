"""
Performance evaluation for test_5_agents_differentation.py
Runs multiple simulations and tracks bankroll performance of all three agents:
- Accurate agent (Kelly criterion)
- Aggressive agent (>90% calling probability)
- Conservative agent (<10% calling probability)
"""

import subprocess
import re
import statistics
from datetime import datetime

def extract_final_bankrolls(output_text):
    """
    Extract final bankrolls for all three agents from the simulation output
    Returns: (accurate_bankroll, aggressive_bankroll, conservative_bankroll)
    """
    # Look for final bankroll patterns from the summary section
    accurate_pattern = r"Accurate agent bankroll: \$([0-9]+\.[0-9]+)"
    aggressive_pattern = r"Aggressive agent bankroll: \$([0-9]+\.[0-9]+)"
    conservative_pattern = r"Conservative agent bankroll: \$([0-9]+\.[0-9]+)"
    
    accurate_match = re.search(accurate_pattern, output_text)
    aggressive_match = re.search(aggressive_pattern, output_text)
    conservative_match = re.search(conservative_pattern, output_text)
    
    if not all([accurate_match, aggressive_match, conservative_match]):
        # Try alternative patterns if the above don't match
        print("Warning: Could not find all final bankrolls in expected format")
        print("Looking for patterns:")
        print(f"  Accurate: {'Found' if accurate_match else 'Not found'}")
        print(f"  Aggressive: {'Found' if aggressive_match else 'Not found'}")  
        print(f"  Conservative: {'Found' if conservative_match else 'Not found'}")
        print("Output sample (last 1000 chars):")
        print("-" * 50)
        print(output_text[-1000:])  # Print last 1000 chars for debugging
        print("-" * 50)
        return None, None, None
    
    return (
        float(accurate_match.group(1)),
        float(aggressive_match.group(1)),
        float(conservative_match.group(1))
    )

def run_simulation():
    """
    Run a single simulation and return the final bankrolls
    Returns: (accurate, aggressive, conservative) or (None, None, None) if failed
    """
    try:
        # Run the test_5_agents_differentation.py script
        result = subprocess.run(
            ['python3', 'test_5_agents_differentation.py'],
            capture_output=True,
            text=True,
            timeout=60  # Increased to 60 second timeout per simulation
        )
        
        if result.returncode != 0:
            print(f"Simulation failed with return code {result.returncode}")
            print(f"Error: {result.stderr}")
            return None, None, None
            
        return extract_final_bankrolls(result.stdout)
        
    except subprocess.TimeoutExpired:
        print("Simulation timed out")
        return None, None, None
    except Exception as e:
        print(f"Error running simulation: {e}")
        return None, None, None

def calculate_statistics(values):
    """Calculate basic statistics for a list of values"""
    if not values:
        return {"mean": 0, "median": 0, "std": 0, "min": 0, "max": 0}
    
    return {
        "mean": statistics.mean(values),
        "median": statistics.median(values),
        "std": statistics.stdev(values) if len(values) > 1 else 0,
        "min": min(values),
        "max": max(values)
    }

def main():
    print("=== Performance Evaluation for test_5_agents_differentation.py ===")
    print("Running multiple simulations to evaluate agent performance...")
    
    # Configuration
    num_simulations = 1000
    
    # Storage for results
    accurate_bankrolls = []
    aggressive_bankrolls = []
    conservative_bankrolls = []
    
    failed_simulations = 0
    
    # Run simulations
    for i in range(num_simulations):
        if (i + 1) % 100 == 0:
            print(f"Completed {i + 1}/{num_simulations} simulations...")
        
        accurate, aggressive, conservative = run_simulation()
        
        if accurate is not None:
            accurate_bankrolls.append(accurate)
            aggressive_bankrolls.append(aggressive)
            conservative_bankrolls.append(conservative)
        else:
            failed_simulations += 1
    
    successful_simulations = len(accurate_bankrolls)
    
    print(f"\n=== Simulation Complete ===")
    print(f"Successful simulations: {successful_simulations}")
    print(f"Failed simulations: {failed_simulations}")
    
    if successful_simulations == 0:
        print("No successful simulations to analyze!")
        return
    
    # Calculate statistics
    accurate_stats = calculate_statistics(accurate_bankrolls)
    aggressive_stats = calculate_statistics(aggressive_bankrolls)
    conservative_stats = calculate_statistics(conservative_bankrolls)
    
    # Calculate win rates (bankroll > initial $100)
    accurate_wins = sum(1 for b in accurate_bankrolls if b > 100.0)
    aggressive_wins = sum(1 for b in aggressive_bankrolls if b > 100.0)
    conservative_wins = sum(1 for b in conservative_bankrolls if b > 100.0)
    
    accurate_win_rate = accurate_wins / successful_simulations * 100
    aggressive_win_rate = aggressive_wins / successful_simulations * 100
    conservative_win_rate = conservative_wins / successful_simulations * 100
    
    # Prepare results
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    results = f"""
=== AGENT PERFORMANCE EVALUATION ===
Test file: test_5_agents_differentation.py
Evaluation date: {timestamp}
Number of simulations: {successful_simulations}
Failed simulations: {failed_simulations}
Initial bankroll per agent: $100.00

=== ACCURATE AGENT (Kelly Criterion) ===
Mean final bankroll: ${accurate_stats['mean']:.2f}
Median final bankroll: ${accurate_stats['median']:.2f}
Standard deviation: ${accurate_stats['std']:.2f}
Min bankroll: ${accurate_stats['min']:.2f}
Max bankroll: ${accurate_stats['max']:.2f}
Win rate (>$100): {accurate_win_rate:.1f}% ({accurate_wins}/{successful_simulations})
Average profit/loss: ${accurate_stats['mean'] - 100:.2f}

=== AGGRESSIVE AGENT (>90% Calling) ===
Mean final bankroll: ${aggressive_stats['mean']:.2f}
Median final bankroll: ${aggressive_stats['median']:.2f}
Standard deviation: ${aggressive_stats['std']:.2f}
Min bankroll: ${aggressive_stats['min']:.2f}
Max bankroll: ${aggressive_stats['max']:.2f}
Win rate (>$100): {aggressive_win_rate:.1f}% ({aggressive_wins}/{successful_simulations})
Average profit/loss: ${aggressive_stats['mean'] - 100:.2f}

=== CONSERVATIVE AGENT (<10% Calling) ===
Mean final bankroll: ${conservative_stats['mean']:.2f}
Median final bankroll: ${conservative_stats['median']:.2f}
Standard deviation: ${conservative_stats['std']:.2f}
Min bankroll: ${conservative_stats['min']:.2f}
Max bankroll: ${conservative_stats['max']:.2f}
Win rate (>$100): {conservative_win_rate:.1f}% ({conservative_wins}/{successful_simulations})
Average profit/loss: ${conservative_stats['mean'] - 100:.2f}

=== AGENT COMPARISON ===
Best performing agent (highest mean): {"Accurate" if accurate_stats['mean'] >= max(aggressive_stats['mean'], conservative_stats['mean']) else "Aggressive" if aggressive_stats['mean'] >= conservative_stats['mean'] else "Conservative"}
Most consistent agent (lowest std): {"Accurate" if accurate_stats['std'] <= min(aggressive_stats['std'], conservative_stats['std']) else "Aggressive" if aggressive_stats['std'] <= conservative_stats['std'] else "Conservative"}
Highest win rate: {"Accurate" if accurate_win_rate >= max(aggressive_win_rate, conservative_win_rate) else "Aggressive" if aggressive_win_rate >= conservative_win_rate else "Conservative"}

=== RAW DATA SUMMARY ===
Accurate bankrolls range: ${min(accurate_bankrolls):.2f} to ${max(accurate_bankrolls):.2f}
Aggressive bankrolls range: ${min(aggressive_bankrolls):.2f} to ${max(aggressive_bankrolls):.2f}
Conservative bankrolls range: ${min(conservative_bankrolls):.2f} to ${max(conservative_bankrolls):.2f}
"""
    
    # Print to console
    print(results)
    
    # Write to file
    try:
        with open('agent_evaluation.txt', 'w', encoding='utf-8') as f:
            f.write(results)
        print(f"\n✓ Results saved to agent_evaluation.txt")
    except Exception as e:
        print(f"\n✗ Error saving to file: {e}")
    
    print("\n=== Evaluation Complete ===")

if __name__ == "__main__":
    main()