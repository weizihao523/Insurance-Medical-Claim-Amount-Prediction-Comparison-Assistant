"""Rebuild the two report figures (optional visualization dependencies). """
import argparse
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import koreanize_matplotlib  # noqa: F401
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
from sklearn.model_selection import train_test_split

from common import FEATURES, ROOT
from service import Predictor
from train import SEED, TARGET, load_data

SURFACE, INK, INK2, GRID, BLUE = '#FDFDFF', '#1E2433', '#505A74', '#E2E6F0', '#1751D0'


def chart(title, x, y):
    fig, ax = plt.subplots(figsize=(7.2, 3.15), layout='constrained', facecolor=SURFACE)
    ax.set_facecolor(SURFACE)
    ax.grid(color=GRID, linewidth=.65)
    ax.set_axisbelow(True)
    ax.spines[['top', 'right']].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color('#CDD3E0')
    ax.tick_params(colors=INK2, labelsize=9)
    ax.set_title(title, loc='left', color=INK, fontsize=13, fontweight='bold', pad=9)
    ax.set_xlabel(x, color=INK2, fontsize=10)
    ax.set_ylabel(y, color=INK2, fontsize=10)
    ax.xaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
    return fig, ax


def save(fig, ax, path):
    fig.canvas.draw()
    area = ax.get_tightbbox(fig.canvas.get_renderer())
    assert area.x0 >= 0 and area.y0 >= 0 and area.x1 <= fig.bbox.width and area.y1 <= fig.bbox.height
    fig.savefig(path, dpi=180)
    plt.close(fig)


def main(data, path, output):
    _, df = load_data(data)
    tr, te = train_test_split(df, test_size=0.20, random_state=SEED, stratify=df['smoker'])
    output.mkdir(parents=True, exist_ok=True)
    fig, ax = chart('학습 데이터의 의료 청구액 분포', '관측 청구액 (USD)', '건수')
    ax.hist(tr[TARGET], bins=24, color=BLUE, edgecolor=SURFACE, linewidth=.7)
    ax.set_xlim(left=0)
    save(fig, ax, output / 'charge_distribution.png')

    pred = Predictor(path).pipeline.predict(te[list(FEATURES)])
    fig, ax = chart('테스트 데이터: 실제값과 예측값', '실제 청구액 (USD)', '예측 청구액 (USD)')
    lim = 70000
    ax.scatter(te[TARGET], pred, s=16, alpha=.5, color=BLUE, linewidths=0, label='테스트 관측값')
    ax.plot([0, lim], [0, lim], '--', color=INK2, linewidth=1, label='예측값 = 실제값')
    ax.set(xlim=(0, lim), ylim=(0, lim), xticks=range(0, lim + 1, 10000), yticks=range(0, lim + 1, 20000))
    ax.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
    ax.legend(frameon=False, loc='upper left', fontsize=9, labelcolor=INK2)
    save(fig, ax, output / 'actual_vs_predicted.png')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=ROOT / 'data' / 'insurance.csv')
    parser.add_argument('--model', type=Path, default=ROOT / 'artifacts' / 'insurance_model.joblib')
    parser.add_argument('--out', type=Path, default=ROOT / 'docs' / 'figures')
    args = parser.parse_args()
    main(args.data, args.model, args.out)
