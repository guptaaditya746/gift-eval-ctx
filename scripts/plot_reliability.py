"""Replot conditional gate results."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

report=json.loads(Path('results/reliability.json').read_text())
colors=['#595e70','#057078','#b44717']
fig, axes=plt.subplots(1,2,figsize=(9,3.8),layout="constrained",sharey=True)
for ax,(label,record) in zip(axes,report['conditions'].items()):
    vals=[record['scores'][k] for k in ('history','always','gate32')]
    bars=ax.barh([2,1,0],vals,color=colors,height=.58)
    ax.set_yticks([2,1,0],['History only','Always apply','Learned gate'])
    ax.bar_label(bars,fmt='%.3f',padding=4)
    ax.set_xlim(0,1.42)
    ax.set_title('Correct hints' if label=='clean' else 'Wrong hints (first shuffle)',loc='left',weight='bold')
    ax.axvline(1,lw=.8,ls='--',color='#727479')
    ax.spines[['top','right','left']].set_visible(False)
    ax.set_xlabel('Relative MASE (lower is better)')
fig.suptitle('Future-derived hints on nine held-out sources',weight='bold')
Path('docs/figures').mkdir(exist_ok=True)
fig.savefig('docs/figures/reliability.png',dpi=200)
