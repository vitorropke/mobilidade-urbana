from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path('../1_matsim_outputs')
SEEDS = ['4711', '4712', '4713', '4714', '4715']
SCENARIOS = ['scenario_a', 'scenario_b', 'scenario_c', 'scenario_d', 'scenario_e']

fig, axes = plt.subplots(1, 5, figsize=(18, 3.8), sharey=False)

for ax, sc in zip(axes, SCENARIOS):
    dfs = []
    for seed in SEEDS:
        sc_dir = BASE_DIR / seed / sc

        # Compatível com scorestats.csv ou scorestats.txt
        file_path = sc_dir / 'scorestats.csv'
        if not file_path.exists():
            file_path = sc_dir / 'scorestats.txt'

        df = pd.read_csv(file_path, sep=None, engine='python')
        df.columns = [c.strip().lower() for c in df.columns]

        # Identifica coluna de iteração e pontuação média executada
        iter_col = [c for c in df.columns if 'iter' in c][0]
        exec_col = [c for c in df.columns if 'executed' in c][0]

        sub = df[[iter_col, exec_col]].rename(
            columns={iter_col: 'iter', exec_col: 'avg_executed'},
        )
        sub['seed'] = seed
        dfs.append(sub)

    all_seeds = pd.concat(dfs, ignore_index=True)
    summary = all_seeds.groupby('iter')['avg_executed'].agg(['mean', 'min', 'max'])

    ax.plot(summary.index, summary['mean'], linewidth=1.8)
    ax.fill_between(summary.index, summary['min'], summary['max'], alpha=0.2)
    ax.set_title(sc.replace('_', ' ').title())
    ax.set_xlabel('Iteration')
    ax.grid(True, linestyle='--', alpha=0.4)

axes[0].set_ylabel('Avg. Executed Score')
plt.tight_layout()
plt.savefig('convergence_scorestats.png', dpi=300, bbox_inches='tight')
print('Gráfico salvo em convergence_scorestats.png')
