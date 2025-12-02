"""
Plot Agent Evaluation Results - Publication Ready Charts

This script parses agent_evaluation_2.txt and generates line charts showing:
1. Individual matchup bankroll trajectories
2. 3x3 grid of all matchups
3. Final bankroll bar chart
4. Exploitation heatmap

Author: Generated for Duke Research Project
Date: October 29, 2025
"""

import re
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# ============================================================================
# CONFIGURATION
# ============================================================================

INPUT_FILE = Path(__file__).parent / "agent_evaluation_2.txt"
OUTPUT_DIR = Path(__file__).parent / "figures"
OUTPUT_DIR.mkdir(exist_ok=True)

# Chart styling for publication
plt.rcParams.update({
    'font.size': 10,
    'font.family': 'serif',
    'axes.labelsize': 11,
    'axes.titlesize': 12,
    'xtick.labelsize': 9,
    'ytick.labelsize': 9,
    'legend.fontsize': 9,
    'figure.titlesize': 13,
    'lines.linewidth': 1.5,
    'grid.alpha': 0.3
})

# ============================================================================
# DATA PARSING
# ============================================================================

def parse_simulation_data(filepath):
    """
    Parse agent_evaluation_2.txt to extract time-series and summary data.
    
    Returns:
        time_series: dict of matchup -> list of (game_num, p1_bankroll, p2_bankroll)
        summary: dict of matchup -> (p1_final, p2_final, games_played)
    """
    time_re = re.compile(r"After\s+(\d+)\s+games:\s+P1=\$(\d+(?:\.\d+)?),\s+P2=\$(\d+(?:\.\d+)?)")
    matchup_re = re.compile(r"MATCHUP:\s+(\w+)\s+\(P1\)\s+vs\s+(\w+)\s+\(P2\)")
    final_re = re.compile(r"Player 1 \((\w+)\):\s+\$(\d+(?:\.\d+)?)")
    final_p2_re = re.compile(r"Player 2 \((\w+)\):\s+\$(\d+(?:\.\d+)?)")
    games_played_re = re.compile(r"Games played:\s+(\d+)")
    
    time_series = {}
    summary = {}
    current_matchup = None
    current_p1_style = None
    current_p2_style = None
    temp_p1_final = None
    temp_p2_final = None
    temp_games = None
    
    # Try different encodings to handle the file
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except UnicodeDecodeError:
        try:
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                lines = f.readlines()
        except UnicodeDecodeError:
            with open(filepath, 'r', encoding='latin-1') as f:
                lines = f.readlines()
    
    for line in lines:
            # Detect new matchup
            m = matchup_re.search(line)
            if m:
                current_p1_style = m.group(1).lower()
                current_p2_style = m.group(2).lower()
                current_matchup = f"{current_p1_style}_vs_{current_p2_style}"
                time_series[current_matchup] = [(0, 500.0, 500.0)]  # Starting point
                continue
            
            # Parse time series data
            m = time_re.search(line)
            if m and current_matchup:
                games = int(m.group(1))
                p1 = float(m.group(2))
                p2 = float(m.group(3))
                time_series[current_matchup].append((games, p1, p2))
                continue
            
            # Parse final results
            m = final_re.search(line)
            if m and current_matchup:
                temp_p1_final = float(m.group(2))
                continue
            
            m = final_p2_re.search(line)
            if m and current_matchup:
                temp_p2_final = float(m.group(2))
                continue
            
            m = games_played_re.search(line)
            if m and current_matchup and temp_p1_final is not None and temp_p2_final is not None:
                temp_games = int(m.group(1))
                summary[current_matchup] = (temp_p1_final, temp_p2_final, temp_games)
                temp_p1_final = None
                temp_p2_final = None
                temp_games = None
                continue
    
    return time_series, summary

# ============================================================================
# PLOTTING FUNCTIONS
# ============================================================================

def plot_single_matchup(matchup_name, data, output_path, show_bankruptcy=True):
    """Plot single matchup bankroll trajectory."""
    games = [d[0] for d in data]
    p1_bankroll = [d[1] for d in data]
    p2_bankroll = [d[2] for d in data]
    
    fig, ax = plt.subplots(figsize=(8, 5))
    
    # Plot lines
    ax.plot(games, p1_bankroll, label='Player 1', color='#2E86AB', linewidth=2)
    ax.plot(games, p2_bankroll, label='Player 2', color='#A23B72', linewidth=2)
    
    # Add starting line
    ax.axhline(y=500, color='gray', linestyle='--', linewidth=1, alpha=0.5, label='Starting bankroll')
    
    # Detect bankruptcy
    if show_bankruptcy:
        if p1_bankroll[-1] < 10:
            ax.axhline(y=0, color='red', linestyle=':', linewidth=1, alpha=0.7)
            ax.text(games[-1]*0.5, 50, 'P1 Bankrupt!', color='red', fontweight='bold')
        elif p2_bankroll[-1] < 10:
            ax.axhline(y=0, color='red', linestyle=':', linewidth=1, alpha=0.7)
            ax.text(games[-1]*0.5, 50, 'P2 Bankrupt!', color='red', fontweight='bold')
    
    # Formatting
    ax.set_xlabel('Games Played', fontweight='bold')
    ax.set_ylabel('Bankroll ($)', fontweight='bold')
    ax.set_title(matchup_name.replace('_', ' ').title(), fontweight='bold', pad=15)
    ax.legend(loc='best', framealpha=0.9)
    ax.grid(True, alpha=0.3)
    ax.set_xlim(0, games[-1])
    ax.set_ylim(0, max(max(p1_bankroll), max(p2_bankroll)) * 1.05)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved: {output_path.name}")

def plot_all_matchups_grid(time_series, output_path):
    """Plot 3x3 grid of all matchup trajectories."""
    styles = ['accurate', 'aggressive', 'conservative']
    
    fig, axes = plt.subplots(3, 3, figsize=(15, 12))
    fig.suptitle('Bankroll Trajectories: All Matchups (Full Kelly, $500 start)', 
                 fontweight='bold', fontsize=14, y=0.995)
    
    for i, p1_style in enumerate(styles):
        for j, p2_style in enumerate(styles):
            ax = axes[i, j]
            matchup = f"{p1_style}_vs_{p2_style}"
            
            if matchup in time_series:
                data = time_series[matchup]
                games = [d[0] for d in data]
                p1_bankroll = [d[1] for d in data]
                p2_bankroll = [d[2] for d in data]
                
                ax.plot(games, p1_bankroll, color='#2E86AB', linewidth=1.5, label='P1')
                ax.plot(games, p2_bankroll, color='#A23B72', linewidth=1.5, label='P2')
                ax.axhline(y=500, color='gray', linestyle='--', linewidth=0.8, alpha=0.4)
                
                # Mark bankruptcy
                if p1_bankroll[-1] < 10 or p2_bankroll[-1] < 10:
                    ax.set_facecolor('#ffeeee')
            
            # Formatting
            ax.set_title(f"{p1_style.capitalize()} vs {p2_style.capitalize()}", 
                        fontsize=10, fontweight='bold')
            ax.grid(True, alpha=0.2)
            ax.set_xlim(0, 5000)
            ax.set_ylim(0, 1000)
            
            # Labels only on edges
            if i == 2:
                ax.set_xlabel('Games', fontsize=9)
            if j == 0:
                ax.set_ylabel('Bankroll ($)', fontsize=9)
    
    # Shared legend
    handles = [
        mpatches.Patch(color='#2E86AB', label='Player 1'),
        mpatches.Patch(color='#A23B72', label='Player 2'),
        mpatches.Patch(facecolor='#ffeeee', edgecolor='black', label='Bankruptcy occurred')
    ]
    fig.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.5, 0.99), 
               ncol=3, framealpha=0.9, fontsize=10)
    
    plt.tight_layout(rect=[0, 0, 1, 0.985])
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved: {output_path.name}")

def plot_final_bankrolls(summary, output_path):
    """Bar chart of final bankrolls for all matchups."""
    matchups = list(summary.keys())
    p1_finals = [summary[m][0] for m in matchups]
    p2_finals = [summary[m][1] for m in matchups]
    
    # Sort by P1 final (descending)
    sorted_indices = np.argsort(p1_finals)[::-1]
    matchups = [matchups[i] for i in sorted_indices]
    p1_finals = [p1_finals[i] for i in sorted_indices]
    p2_finals = [p2_finals[i] for i in sorted_indices]
    
    # Create labels
    labels = [m.replace('_vs_', '\nvs\n').replace('_', ' ').title() for m in matchups]
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    x = np.arange(len(matchups))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, p1_finals, width, label='Player 1 Final', 
                   color='#2E86AB', alpha=0.8, edgecolor='black', linewidth=0.5)
    bars2 = ax.bar(x + width/2, p2_finals, width, label='Player 2 Final', 
                   color='#A23B72', alpha=0.8, edgecolor='black', linewidth=0.5)
    
    # Add value labels on bars
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'${height:.0f}',
                   ha='center', va='bottom', fontsize=8)
    
    # Formatting
    ax.set_ylabel('Final Bankroll ($)', fontweight='bold', fontsize=11)
    ax.set_title('Final Bankrolls by Matchup', fontweight='bold', fontsize=13, pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.axhline(y=500, color='gray', linestyle='--', linewidth=1, alpha=0.5, label='Starting bankroll')
    ax.legend(loc='upper right', framealpha=0.9)
    ax.grid(axis='y', alpha=0.3)
    ax.set_ylim(0, 1050)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved: {output_path.name}")

def plot_exploitation_heatmap(summary, output_path):
    """Heatmap showing P1 final bankroll by style matchup."""
    styles = ['accurate', 'aggressive', 'conservative']
    
    # Create matrix
    matrix = np.zeros((3, 3))
    for i, p1_style in enumerate(styles):
        for j, p2_style in enumerate(styles):
            matchup = f"{p1_style}_vs_{p2_style}"
            if matchup in summary:
                matrix[i, j] = summary[matchup][0]
    
    fig, ax = plt.subplots(figsize=(8, 6))
    
    # Create heatmap
    im = ax.imshow(matrix, cmap='RdYlGn', aspect='auto', vmin=0, vmax=1000)
    
    # Add colorbar
    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label('Player 1 Final Bankroll ($)', rotation=270, labelpad=20, fontweight='bold')
    
    # Set ticks and labels
    ax.set_xticks(np.arange(3))
    ax.set_yticks(np.arange(3))
    ax.set_xticklabels([s.capitalize() for s in styles], fontweight='bold')
    ax.set_yticklabels([s.capitalize() for s in styles], fontweight='bold')
    ax.set_xlabel('Player 2 Style', fontweight='bold', fontsize=11)
    ax.set_ylabel('Player 1 Style', fontweight='bold', fontsize=11)
    ax.set_title('Exploitation Heatmap: P1 Final Bankroll', fontweight='bold', fontsize=13, pad=15)
    
    # Add text annotations
    for i in range(3):
        for j in range(3):
            text = ax.text(j, i, f'${matrix[i, j]:.0f}',
                          ha="center", va="center", color="black" if matrix[i,j] > 500 else "white",
                          fontweight='bold', fontsize=11)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved: {output_path.name}")

def plot_position_advantage(summary, output_path):
    """Bar chart showing position advantage (P1 profit across all matchups)."""
    styles = ['accurate', 'aggressive', 'conservative']
    p1_style_profits = {s: [] for s in styles}
    
    for matchup, (p1_final, p2_final, games) in summary.items():
        p1_style = matchup.split('_vs_')[0]
        profit = p1_final - 500  # Starting bankroll was $500
        p1_style_profits[p1_style].append(profit)
    
    # Calculate average profit per P1 style
    avg_profits = {s: np.mean(p1_style_profits[s]) for s in styles}
    
    fig, ax = plt.subplots(figsize=(8, 6))
    
    x = np.arange(len(styles))
    bars = ax.bar(x, [avg_profits[s] for s in styles], 
                  color=['#2E86AB', '#E63946', '#06A77D'],
                  alpha=0.8, edgecolor='black', linewidth=1.5)
    
    # Add value labels
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
               f'${height:.2f}',
               ha='center', va='bottom' if height > 0 else 'top', 
               fontweight='bold', fontsize=10)
    
    ax.set_ylabel('Average Profit ($)', fontweight='bold', fontsize=11)
    ax.set_title('Player 1 Position Advantage by Style', fontweight='bold', fontsize=13, pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels([s.capitalize() for s in styles], fontweight='bold')
    ax.axhline(y=0, color='black', linestyle='-', linewidth=1)
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved: {output_path.name}")

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main execution function."""
    print("="*70)
    print("AGENT EVALUATION PLOT GENERATOR")
    print("="*70)
    print(f"\nReading data from: {INPUT_FILE}")
    print(f"Output directory: {OUTPUT_DIR}\n")
    
    # Parse data
    print("Parsing simulation data...")
    time_series, summary = parse_simulation_data(INPUT_FILE)
    print(f"✓ Found {len(time_series)} matchups with time-series data")
    print(f"✓ Found {len(summary)} matchup summaries\n")
    
    # Generate plots
    print("Generating plots...")
    print("-" * 70)
    
    # 1. Individual matchup plots
    print("\n1. Individual matchup trajectories:")
    for matchup, data in time_series.items():
        output_file = OUTPUT_DIR / f"{matchup}_trajectory.png"
        plot_single_matchup(matchup, data, output_file)
    
    # 2. All matchups grid
    print("\n2. All matchups grid:")
    plot_all_matchups_grid(time_series, OUTPUT_DIR / "all_matchups_grid.png")
    
    # 3. Final bankrolls bar chart
    print("\n3. Final bankrolls bar chart:")
    plot_final_bankrolls(summary, OUTPUT_DIR / "final_bankrolls_bar.png")
    
    # 4. Exploitation heatmap
    print("\n4. Exploitation heatmap:")
    plot_exploitation_heatmap(summary, OUTPUT_DIR / "exploitation_heatmap.png")
    
    # 5. Position advantage
    print("\n5. Position advantage analysis:")
    plot_position_advantage(summary, OUTPUT_DIR / "position_advantage.png")
    
    print("\n" + "="*70)
    print("ALL PLOTS GENERATED SUCCESSFULLY!")
    print("="*70)
    print(f"\nPlots saved to: {OUTPUT_DIR}")
    print("\nGenerated files:")
    print("  • 9 individual matchup trajectory charts")
    print("  • 1 combined 3x3 grid chart")
    print("  • 1 final bankrolls bar chart")
    print("  • 1 exploitation heatmap")
    print("  • 1 position advantage chart")
    print("\nTotal: 13 publication-ready figures")

if __name__ == "__main__":
    main()
