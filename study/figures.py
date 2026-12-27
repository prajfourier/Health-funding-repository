"""Static export figures for the frozen maternal health pilot."""
from collections import Counter

import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import PercentFormatter

from analyze import CORE, DIRECT, PROXIES, partitions, profile

INK, TEAL, BLUE, GOLD = '#16354b', '#087b73', '#4676a0', '#df9f47'
plt.rcParams.update({'font.size': 10, 'text.color': INK, 'axes.labelcolor': INK,
                     'xtick.color': INK, 'ytick.color': INK, 'axes.spines.top': False,
                     'axes.spines.right': False, 'axes.spines.bottom': False,
                     'axes.spines.left': False, 'xtick.major.size': 0, 'ytick.major.size': 0})


def save(out, name, fig):
    fig.savefig(out / (name+'.png'), dpi=240, bbox_inches='tight', pad_inches=.1)
    plt.close(fig)


def years(out, rows):
    periods = ['<2015'] + list(range(2015, 2028)) + ['Missing']
    def period(r):
        y = r['year']
        return 'Missing' if y is None else '<2015' if y < 2015 else y

    fig, ax = plt.subplots(figsize=(9, 2.55))
    base = [0] * len(periods)
    for scope, name, color in [(True, 'Research flag true', TEAL), (False, 'False', BLUE),
                               (None, 'Unknown', GOLD)]:
        counts = Counter(period(r) for r in rows if r['scope'] is scope)
        vals = [counts[y] for y in periods]
        ax.bar(range(len(periods)), vals, bottom=base, label=name, color=color, width=.72)
        base = [b + v for b, v in zip(base, vals)]
    for i, n in enumerate(base):
        ax.text(i, n+4, str(n), ha='center', fontsize=9)
    ax.set_xticks(range(len(periods)), periods, fontsize=8.5)
    ax.set_ylim(0, 225)
    ax.set_ylabel('Award records')
    ax.legend(loc='upper left', bbox_to_anchor=(.095, 1), frameon=False)
    ax.margins(x=.025)
    save(out, 'starts', fig)


def heatmap(out, rows):
    groups = partitions(rows, 'provenance')
    shown = groups[:8] + [('Other feeds pooled', [r for _, g in groups[8:] for r in g])]
    matrix = [[profile(g)[k+'_missing_pct'] for k in CORE] for _, g in shown]
    fig, ax = plt.subplots(figsize=(6.1, 3.25))
    cmap = LinearSegmentedColormap.from_list('missing', ['#eef6f5','#f4ce87','#a03d28'])
    ax.imshow(matrix, cmap=cmap, aspect='auto', vmin=0, vmax=100)
    ax.set_yticks(range(len(shown)), [f'{k}   ({len(g)})' for k, g in shown])
    ax.set_xticks(range(len(CORE)), ['Geography','Scope','USD','Start year','Topic'])
    ax.xaxis.tick_top()
    for i, row in enumerate(matrix):
        for j, v in enumerate(row):
            ax.text(j, i, f'{v:g}%' if v in (0, 100) else f'{v:.1f}%',
                    ha='center', va='center', color='white' if v > 76 else INK)
    save(out, 'missing', fig)


def countries(out, rows):
    names = dict(US='United States', CA='Canada', GB='United Kingdom', JP='Japan',
                 AU='Australia', CH='Switzerland', Other='Other single countries',
                 Multiple='Multiple countries')
    fig, ax = plt.subplots(figsize=(7.25, 3.1))
    base = [0]*len(names)
    for evidence, color, label in [(DIRECT, TEAL, 'Recipient evidence'),
                                   (PROXIES, BLUE, 'Institution proxy')]:
        counts = Counter(r['country'] if r['country'] in names else 'Other'
                         for r in rows if r['country_basis'] in evidence)
        vals = [counts[k] for k in names]
        ax.barh(range(len(names)), vals, left=base, color=color, label=label, height=.65)
        base = [b + v for b, v in zip(base, vals)]
    for i, n in enumerate(base):
        ax.text(n+3, i, str(n), va='center')
    ax.set_yticks(range(len(names)), list(names.values()))
    ax.invert_yaxis()
    ax.set_xlim(0, 250)
    ax.set_xlabel('Records with assigned geography')
    ax.legend(loc='center right', frameon=False)
    save(out, 'geography', fig)


def amounts(out, groups):
    labels = ['≤0', '0–100k', '100k–500k', '500k–1m', '1m–5m', '5m–10m', '>10m']
    fig, ax = plt.subplots(figsize=(9, 2.65))
    for key, offset, color in [('All', -.19, BLUE), ('Research', .19, TEAL)]:
        vals = [r['amount_usd'] for r in groups[key]
                if not r['child_award'] and r['amount_usd'] is not None]
        bins = Counter(sum(v > limit for limit in [0, 100000, 500000, 10**6, 5*10**6, 10**7])
                       for v in vals)
        bars = ax.bar([i+offset for i in range(len(labels))],
                      [bins[i]/len(vals) for i in range(len(labels))], width=.36,
                      color=color, label=f'{key} (n = {len(vals)})')
        ax.bar_label(bars, labels=[str(bins[i]) for i in range(len(labels))], padding=3, fontsize=9)
    ax.set_xticks(range(len(labels)), labels)
    ax.set_ylim(0, ax.get_ylim()[1]*1.38)
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.set_ylabel('Share within group')
    ax.legend(ncol=2, loc='upper right', frameon=False)
    save(out, 'values', fig)


def render(out, groups):
    rows = groups['All']
    years(out, rows)
    heatmap(out, rows)
    countries(out, rows)
    amounts(out, groups)
