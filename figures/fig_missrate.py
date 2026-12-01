"""Figure 2 of the paper: worst share of single-bit misreads missed on the 63 x 65 floor.

Over all 144 registers, against the number of bits read. The numbers come from
expected/full/check03_petriu_and_wider.txt (6x2: 99.98%) and
expected/full/check09_rows_vs_columns.txt (7x2, 8x2, 9x2 maxima and 6x3 = 0).

    pip install matplotlib
    python figures/fig_missrate.py      # writes figures/fig-missrate.pdf
"""
from pathlib import Path
import matplotlib
matplotlib.rcParams['pdf.fonttype'] = 42   # TrueType fonts, so the text in the PDF is selectable
matplotlib.rcParams['font.family'] = 'serif'
matplotlib.rcParams['font.serif'] = ['STIXGeneral', 'DejaVu Serif']
matplotlib.rcParams['mathtext.fontset'] = 'stix'
import matplotlib.pyplot as plt
rows = [  # label, worst-case miss %, is the extra-column read
    ('6 × 2, no extra read (12 bits)', 99.98, False),
    ('7 × 2, one more row (14 bits)', 57.13, False),
    ('8 × 2, two more rows (16 bits)', 37.49, False),
    ('9 × 2, three more rows (18 bits)', 22.22, False),
    ('6 × 3, one more column (18 bits)', 0.0, True),
]
fig, ax = plt.subplots(figsize=(6.0, 2.1))
ys = list(range(len(rows)))[::-1]
for y, (lab, v, col) in zip(ys, rows):
    ax.barh(y, v, height=0.6, color='#2f5fa7' if col else '#8fa9d6')
    if v == 0:
        ax.plot([0], [y], marker='D', color='#2f5fa7', markersize=6, clip_on=False)
    ax.text(v + 1.5, y, f'{v:.2f}%' if v not in (0.0, 99.98) else ('0%' if v == 0 else '99.98%'), va='center', fontsize=9)
ax.set_yticks(ys); ax.set_yticklabels([r[0] for r in rows], fontsize=9)
ax.set_xlim(0, 112); ax.set_xticks([0, 25, 50, 75, 100]); ax.tick_params(axis='x', labelsize=8)
ax.set_xlabel('worst-case share of single-bit misreads missed (%)', fontsize=9)
for s in ('top', 'right'): ax.spines[s].set_visible(False)
fig.tight_layout()
out = Path(__file__).resolve().parent / 'fig-missrate.pdf'
fig.savefig(out)
print('wrote', out)
