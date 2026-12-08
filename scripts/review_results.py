"""Independently check stored results and regenerate the portfolio figures."""
from pathlib import Path
from data_files import ensure_retail_data
import gzip
import hashlib
import json
import textwrap

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'results'
ASSETS = ROOT / 'assets'
BLUE = '#1d5b83'
TEAL = '#168a86'
INK = '#182f46'


def save_figure(fig, name):
    fig.savefig(ASSETS / name, dpi=180, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def main():
    ASSETS.mkdir(exist_ok=True)
    raw = pd.read_csv(ensure_retail_data(ROOT), dtype={'InvoiceNo': 'string', 'StockCode': 'string'})
    manifest = json.loads((ROOT / 'docs/source_manifest.json').read_text())
    with gzip.open(ensure_retail_data(ROOT), 'rb') as source:
        checksum = hashlib.sha256(source.read()).hexdigest()
    assert checksum == manifest['online_retail.csv']['sha256'], 'Compressed CSV differs from the supplied source'
    assert len(raw) == 541909 and raw.InvoiceNo.nunique() == 25900
    valid = raw.dropna(subset=['Country', 'Quantity', 'UnitPrice']).copy()
    valid = valid[valid.Country.str.strip().ne('')]
    valid['line_value'] = valid.Quantity * valid.UnitPrice
    expected_net = valid.groupby('Country').agg(InvoiceLines=('Country', 'size'), NetQuantity=('Quantity', 'sum'), NetRecordedValueGBP=('line_value', 'sum'))
    actual_net = pd.read_csv(RESULTS / 'retail/spark_country_net.csv').set_index('Country')
    assert set(actual_net.index) == set(expected_net.index)
    for column in ['InvoiceLines', 'NetQuantity', 'NetRecordedValueGBP']:
        assert np.allclose(actual_net.sort_index()[column], expected_net.sort_index()[column], rtol=0, atol=1e-5)
    positive = valid[(valid.Quantity > 0) & (valid.UnitPrice > 0)]
    expected_positive = positive.groupby('Country').line_value.sum()
    actual_positive = pd.read_csv(RESULTS / 'retail/spark_country_positive.csv').set_index('Country').PositiveLineSalesGBP
    assert np.allclose(actual_positive.sort_index(), expected_positive.sort_index(), rtol=0, atol=1e-5)
    mr_positive = pd.read_csv(RESULTS / 'retail/mapreduce_task3.tsv', sep='\t', header=None, names=['Country', 'value']).set_index('Country').value
    assert np.allclose(mr_positive.sort_index(), expected_positive.sort_index(), rtol=0, atol=0.006)

    baskets = raw.dropna(subset=['InvoiceNo', 'StockCode']).groupby('InvoiceNo').StockCode.agg(frozenset)
    rules = pd.read_csv(RESULTS / 'retail/spark_top_association_rules.csv', dtype={'antecedent': 'string', 'consequent': 'string'})
    for row in rules.itertuples():
        left, right = frozenset(row.antecedent.split('|')), frozenset(row.consequent.split('|'))
        n_left = sum(left.issubset(basket) for basket in baskets)
        n_right = sum(right.issubset(basket) for basket in baskets)
        n_both = sum((left | right).issubset(basket) for basket in baskets)
        expected = [n_both / len(baskets), n_both / n_left, (n_both / n_left) / (n_right / len(baskets))]
        assert np.allclose([row.support, row.confidence, row.lift], expected, rtol=0, atol=1e-10)
    assert len(rules) == 10

    meta = json.loads((RESULTS / 'grocery/metadata.json').read_text())
    singles = pd.read_csv(RESULTS / 'grocery/frequent_items_top30.csv').set_index('item')
    pairs = pd.read_csv(RESULTS / 'grocery/frequent_pairs.csv')
    grocery_rules = pd.read_csv(RESULTS / 'grocery/association_rules.csv')
    n = meta['baskets']
    assert np.allclose(singles.support, singles['count'] / n, rtol=0, atol=1e-12)
    assert np.allclose(pairs.support, pairs['count'] / n, rtol=0, atol=1e-12)
    reconstructed = []
    for row in pairs.itertuples():
        for left, right in [(row.i, row.j), (row.j, row.i)]:
            confidence = row.count / singles.loc[left, 'count']
            lift = confidence / (singles.loc[right, 'count'] / n)
            if confidence >= meta['min_confidence']:
                reconstructed.append({'antecedent': left, 'consequent': right, 'pair_count': row.count,
                                      'support': row.count / n, 'confidence': confidence, 'lift': lift})
    rebuilt = pd.DataFrame(reconstructed).set_index(['antecedent', 'consequent']).sort_index()
    saved = grocery_rules.set_index(['antecedent', 'consequent']).sort_index()
    assert rebuilt.index.equals(saved.index)
    assert np.allclose(rebuilt.values, saved[rebuilt.columns].values, rtol=0, atol=1e-12)
    assert len(pairs) == 9 and len(grocery_rules) == 13

    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.spines.top': False,
                         'axes.spines.right': False, 'axes.labelcolor': INK, 'text.color': INK})
    net = expected_net.sort_values('NetRecordedValueGBP', ascending=False)
    uk_share = net.loc['United Kingdom', 'NetRecordedValueGBP'] / net.NetRecordedValueGBP.sum()
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw={'width_ratios': [1, 1.8]})
    axes[0].barh(['UK', 'Other countries'], [uk_share, 1 - uk_share], color=[BLUE, '#b9cedb'], height=.5)
    axes[0].set_xlim(0, 1)
    axes[0].xaxis.set_major_formatter(PercentFormatter(1))
    axes[0].set_title('Share of net recorded value', loc='left', fontweight='bold')
    for i, value in enumerate([uk_share, 1 - uk_share]):
        axes[0].text(value + .025, i, f'{value:.1%}', va='center', fontweight='bold')
    others = net.drop(index='United Kingdom').head(7).sort_values('NetRecordedValueGBP')
    axes[1].barh(others.index, others.NetRecordedValueGBP / 1000, color=TEAL, height=.65)
    axes[1].set_xlabel('Net recorded value, GBP thousands')
    axes[1].set_title('Largest countries outside the UK', loc='left', fontweight='bold')
    fig.suptitle('Online Retail: where recorded invoice value is concentrated', x=.03, ha='left', fontsize=16, fontweight='bold')
    fig.text(.03, -.01, '541,909 invoice lines. Includes negative quantities and adjustments; this is not profit.', fontsize=10, color='#586b7d')
    fig.tight_layout(pad=2.0)
    save_figure(fig, 'retail_market_concentration.png')

    view = rules.head(5).iloc[::-1]
    def short_label(value):
        value = value.replace('REGENCY TEACUP AND SAUCER', 'teacup & saucer').replace('GARDENERS KNEELING PAD', 'kneeling pad')
        return '\n'.join(textwrap.wrap(value, width=46))
    labels = [short_label(f'{row.antecedent_products} → {row.consequent_products}') for row in view.itertuples()]
    fig, ax = plt.subplots(figsize=(13, 7))
    ax.barh(np.arange(len(view)), view.lift, color=[TEAL] * (len(view)-1) + [BLUE], height=.6)
    ax.set_yticks(np.arange(len(view)), labels)
    ax.axvline(1, linestyle='--', color='#8194a5', linewidth=1)
    ax.set_xlim(0, view.lift.max() * 1.38)
    for y, row in enumerate(view.itertuples()):
        ax.text(row.lift + .35, y, f'{row.lift:.2f} lift\n{row.confidence:.1%} confidence', va='center', fontsize=10)
    ax.set_xlabel('Lift = observed association relative to independent product presence')
    ax.set_title('Matching variants lead the retail association rules', loc='left', fontweight='bold', pad=20)
    fig.text(.02, .01, 'Original definition: all 25,900 invoice IDs, including cancellations. Support ≥ 2%; confidence ≥ 30%.', fontsize=9, color='#586b7d')
    fig.tight_layout(rect=[0, .04, 1, 1])
    save_figure(fig, 'retail_product_affinities.png')

    positive_pairs = pairs.copy()
    positive_pairs['lift'] = [row.count * n / (singles.loc[row.i, 'count'] * singles.loc[row.j, 'count']) for row in pairs.itertuples()]
    positive_pairs = positive_pairs[positive_pairs.lift > 1].sort_values('lift')
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.barh([f'{r.i} + {r.j}' for r in positive_pairs.itertuples()], positive_pairs.lift, color=BLUE, height=.6)
    ax.axvline(1, linestyle='--', color='#8194a5')
    ax.set_xlim(0, 2.35)
    for y, row in enumerate(positive_pairs.itertuples()):
        ax.text(row.lift + .035, y, f'{row.lift:.2f}', va='center', fontweight='bold')
    ax.set_xlabel('Lift; values above 1 indicate positive association')
    ax.set_title('Grocery case: four pairs with positive affinity', loc='left', fontweight='bold', pad=18)
    fig.text(.02, .01, 'Saved Databricks aggregates, 391,447 member/day baskets. Original grocery table not reexecuted.', fontsize=9, color='#586b7d')
    fig.tight_layout(rect=[0, .05, 1, 1])
    save_figure(fig, 'grocery_product_affinities.png')

    summary = {'status': 'passed', 'retail_invoice_lines': len(raw), 'retail_invoice_ids': len(baskets),
               'retail_countries': int(raw.Country.nunique()), 'retail_rules_checked': len(rules),
               'uk_share_of_net_recorded_value': uk_share,
               'net_recorded_value_gbp': float(valid.line_value.sum()),
               'positive_line_sales_value_gbp': float(positive.line_value.sum()),
               'grocery_exported_pairs_checked': len(pairs), 'grocery_exported_rules_checked': len(grocery_rules),
               'grocery_positive_lift_directional_rules': int((grocery_rules.lift > 1).sum()),
               'grocery_raw_data_reexecuted': False,
               'hadoop_cluster_reexecuted': False,
               'validation': ['retail source checksum', 'Spark country totals against pandas', 'Streaming positive revenue against pandas',
                              'retail displayed rule counts against CSV baskets', 'grocery aggregate arithmetic']}
    (RESULTS / 'validation_summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
