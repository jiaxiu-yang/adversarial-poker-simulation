"""
Simple plotter for agent evaluation data - handles any encoding
"""
import re
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

# Config
INPUT = Path("agent_evaluation_2.txt")
OUTDIR = Path("figures")
OUTDIR.mkdir(exist_ok=True)

# Read file with robust encoding detection
content = None
for enc in ['utf-8', 'utf-16', 'utf-16-le', 'utf-16-be', 'utf-8-sig', 'latin-1']:
    try:
        with open(INPUT, 'r', encoding=enc) as f:
            content = f.read()
        print(f"✓ File read successfully with {enc} encoding")
        break
    except (UnicodeDecodeError, UnicodeError):
        continue

if not content:
    raise RuntimeError("Could not read file with any encoding")

# Parse data
time_re = re.compile(r"After\s+(\d+)\s+games:\s+P1=\$(\d+(?:\.\d+)?),\s+P2=\$(\d+(?:\.\d+)?)")
matchup_re = re.compile(r"MATCHUP:\s+(\w+)\s+\(P1\)\s+vs\s+(\w+)\s+\(P2\)")

data = {}
current = None

for line in content.splitlines():
    # New matchup
    m = matchup_re.search(line)
    if m:
        p1, p2 = m.group(1).lower(), m.group(2).lower()
        current = f"{p1}_vs_{p2}"
        data[current] = {'games': [0], 'p1': [500], 'p2': [500]}
        continue
    
    # Time series
    m = time_re.search(line)
    if m and current:
        games = int(m.group(1))
        p1_val = float(m.group(2))
        p2_val = float(m.group(3))
        data[current]['games'].append(games)
        data[current]['p1'].append(p1_val)
        data[current]['p2'].append(p2_val)

print(f"✓ Parsed {len(data)} matchups")

# Plot 1: Individual matchups
for matchup, d in data.items():
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(d['games'], d['p1'], 'b-', label='Player 1', linewidth=2)
    ax.plot(d['games'], d['p2'], 'r-', label='Player 2', linewidth=2)
    ax.axhline(500, color='gray', linestyle='--', alpha=0.5, label='Starting bankroll')
    ax.set_xlabel('Games Played', fontsize=12)
    ax.set_ylabel('Bankroll ($)', fontsize=12)
    ax.set_title(matchup.replace('_', ' ').title(), fontsize=14, fontweight='bold')
    ax.legend(loc='best')
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTDIR / f"{matchup}.png", dpi=300)
    plt.close()
    print(f"  • {matchup}.png")

# Plot 2: 3x3 Grid
styles = ['accurate', 'aggressive', 'conservative']
fig, axes = plt.subplots(3, 3, figsize=(15, 12), sharex=True, sharey=True)
fig.suptitle('Bankroll Trajectories: Full Kelly ($500 Starting Bankroll)', fontsize=16, fontweight='bold')

for i, p1 in enumerate(styles):
    for j, p2 in enumerate(styles):
        ax = axes[i, j]
        matchup = f"{p1}_vs_{p2}"
        
        if matchup in data:
            d = data[matchup]
            ax.plot(d['games'], d['p1'], 'b-', linewidth=1.5, label='P1')
            ax.plot(d['games'], d['p2'], 'r-', linewidth=1.5, label='P2')
            ax.axhline(500, color='gray', linestyle='--', alpha=0.3)
        
        # Labels
        ax.set_title(f"{p1.capitalize()} vs {p2.capitalize()}", fontsize=10)
        if i == 2:
            ax.set_xlabel('Games')
        if j == 0:
            ax.set_ylabel('Bankroll ($)')
        ax.grid(alpha=0.2)
        
        # Only show legend on first plot
        if i == 0 and j == 0:
            ax.legend(loc='upper left', fontsize=8)

plt.tight_layout()
plt.savefig(OUTDIR / "all_matchups_grid.png", dpi=300)
plt.close()
print(f"  • all_matchups_grid.png")

# Plot 3: Final bankrolls
finals = {}
for matchup, d in data.items():
    finals[matchup] = (d['p1'][-1], d['p2'][-1])

fig, ax = plt.subplots(figsize=(12, 6))
matchups = list(finals.keys())
p1_finals = [finals[m][0] for m in matchups]
p2_finals = [finals[m][1] for m in matchups]

x = np.arange(len(matchups))
width = 0.35

ax.bar(x - width/2, p1_finals, width, label='Player 1', color='steelblue')
ax.bar(x + width/2, p2_finals, width, label='Player 2', color='coral')
ax.axhline(500, color='gray', linestyle='--', alpha=0.5, label='Starting bankroll')

ax.set_xlabel('Matchup', fontsize=12)
ax.set_ylabel('Final Bankroll ($)', fontsize=12)
ax.set_title('Final Bankrolls by Matchup', fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels([m.replace('_', '\n') for m in matchups], rotation=0, ha='center', fontsize=8)
ax.legend()
ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig(OUTDIR / "final_bankrolls.png", dpi=300)
plt.close()
print(f"  • final_bankrolls.png")

# Plot 4: Heatmap
heatmap_data = np.zeros((3, 3))
for i, p1 in enumerate(styles):
    for j, p2 in enumerate(styles):
        matchup = f"{p1}_vs_{p2}"
        if matchup in finals:
            heatmap_data[i, j] = finals[matchup][0]  # P1's final bankroll

fig, ax = plt.subplots(figsize=(8, 7))
im = ax.imshow(heatmap_data, cmap='RdYlGn', aspect='auto', vmin=0, vmax=1000)

# Labels
ax.set_xticks(np.arange(3))
ax.set_yticks(np.arange(3))
ax.set_xticklabels([s.capitalize() for s in styles])
ax.set_yticklabels([s.capitalize() for s in styles])
ax.set_xlabel('Player 2 Style', fontsize=12)
ax.set_ylabel('Player 1 Style', fontsize=12)
ax.set_title('Player 1 Final Bankroll Heatmap', fontsize=14, fontweight='bold')

# Annotate cells
for i in range(3):
    for j in range(3):
        text = ax.text(j, i, f"${heatmap_data[i, j]:.0f}",
                      ha="center", va="center", color="black", fontsize=11)

# Colorbar
cbar = plt.colorbar(im, ax=ax)
cbar.set_label('Final Bankroll ($)', rotation=270, labelpad=20)

plt.tight_layout()
plt.savefig(OUTDIR / "exploitation_heatmap.png", dpi=300)
plt.close()
print(f"  • exploitation_heatmap.png")

print(f"\n✓ All plots saved to: {OUTDIR.absolute()}")
