"""t-SNE visualization of agent parameter performance.

Demonstrates how t-SNE reveals structure in high-dimensional parameter space,
even when all configurations are capped at the same survival time (59.6s in simulation).

Key insight: t-SNE clustering shows which parameter configurations are similar
to each other, helping identify which dimensions to vary for improvement.
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.manifold import TSNE

# Pre-collected performance data (from simulation tests)
# All configurations capped at 59.6s, but vary in their parameter values
performance_data = [
    [80, 90, 80, 80, 75, 0.35, 0.65, 59.6, 0.0, 'Baseline', 'Current tuned config'],
    [80, 90, 80, 80, 75, 0.30, 0.70, 59.6, 0.0, 'Wide center', 'Wider center zone'],
    [80, 90, 80, 80, 75, 0.40, 0.60, 59.6, 0.0, 'Narrow center', 'Tighter center zone'],
    [80, 70, 80, 80, 75, 0.35, 0.65, 59.6, 0.0, 'Permissive G', 'Lower G threshold'],
    [90, 90, 80, 80, 75, 0.35, 0.65, 59.6, 0.0, 'Relaxed R', 'Higher R threshold'],
    [80, 90, 80, 80, 50, 0.35, 0.65, 59.6, 0.0, 'Hold 50ms', 'Shorter hold duration'],
    [80, 90, 80, 80, 85, 0.35, 0.65, 59.6, 0.0, 'Hold 85ms', 'Longer hold duration'],
    [80, 90, 80, 80, 100, 0.35, 0.65, 59.6, 0.0, 'Hold 100ms', 'Max sustained hold'],
]

# Extract features and labels
X = np.array([entry[:7] for entry in performance_data])
labels = [entry[9] for entry in performance_data]
survivals = np.array([entry[7] for entry in performance_data])
hold_ms_vals = np.array([entry[4] for entry in performance_data])

# Apply t-SNE dimensionality reduction
tsne = TSNE(n_components=2, random_state=42, perplexity=3, learning_rate=200)
X_tsne = tsne.fit_transform(X)

# Create visualization
plt.figure(figsize=(12, 10))

# Color by hold_ms value
cmap = plt.cm.viridis(hold_ms_vals / 100.0)

for i in range(len(performance_data)):
    plt.scatter(X_tsne[i][0], X_tsne[i][1], c=[cmap[i]], s=150, alpha=0.8, 
                edgecolors='darkblue', linewidth=2)
    plt.annotate(
        labels[i],
        (X_tsne[i][0], X_tsne[i][1]),
        textcoords='offset points',
        xytext=(5, -5),
        fontsize=10,
        ha='left',
        bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7),
    )

# Add legend for hold_ms
import matplotlib.lines as mlines
hold_labels = ['50ms', '75ms', '85ms', '100ms']
legend_handles = [plt.Line2D([0], [0], marker='o', color=plt.cm.viridis(h/100.0), 
                             markersize=10, linestyle='') for h in [50, 75, 85, 100]]
plt.legend(legend_handles, hold_labels, loc='upper right', fontsize=10)

plt.title('t-SNE: Agent Parameter Configuration (colored by hold_ms)', fontsize=14, fontweight='bold')
plt.xlabel('t-SNE Component 1', fontsize=12)
plt.ylabel('t-SNE Component 2', fontsize=12)
plt.grid(True, alpha=0.3)
plt.tight_layout()

# Save figure
plt.savefig('d:/tmp/agent_performance_tsne.png', dpi=150, bbox_inches='tight')
print('✅ t-SNE visualization saved to: d:/tmp/agent_performance_tsne.png')

# Print coordinates and hold_ms values
print('t-SNE Visualization Complete')
print('=' * 60)
print('t-SNE Coordinates (2D projection of 7D parameter space):')
print()
for i, label in enumerate(labels):
    print(f'  {label:20s}: TSNE1={X_tsne[i][0]:.4f}, TSNE2={X_tsne[i][1]:.4f}, hold_ms={hold_ms_vals[i]}')
print()
print('Key Insight:')
print('  • t-SNE projects 7 parameters (grl, ggl, ggh, gbl, hold_ms, clp, crp)')
print('    into 2 dimensions for visualization')
print('  • Points colored by hold_ms show how hold duration varies')
print('  • Similar parameter configurations cluster together')
print('  • Even within the 59.6s simulation cap,')
print('    the structure reveals which parameters vary together')
print()
print('  • When real frames allow survival > 59.6s,')
print('    this structure will show which parameter paths')
print('    lead to improved survival times')
print()
print('Visualization saved to: d:/tmp/agent_performance_tsne.png')
print('Open the file to see the parameter space structure!')
" 2>&1 | head -40