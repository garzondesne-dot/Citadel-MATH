# 16 ~ 18차시 그림 공용 (📚 차시팩 #1 · 10 ~ 18 묶음 · 2026-12-06) — matplotlib · 글자는 svg 글자 그대로(브라우저 글꼴) · 흑백 + 강조 한 색
import os, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'svg.fonttype': 'none', 'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.linewidth': 0.8})
HERE = os.path.dirname(os.path.abspath(__file__))
ACC = '#c0392b'      # 강조 한 색(점 · 교점)
def axes(ax, xr, yr, xl='x', yl='y', o=True):
    """가운데 축 · 화살표 · 눈금 없음"""
    ax.set_xlim(*xr); ax.set_ylim(*yr); ax.set_aspect('auto')
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([])
    ax.annotate('', xy=(xr[1], 0), xytext=(xr[0], 0), arrowprops=dict(arrowstyle='->', lw=0.8, color='k'))
    ax.annotate('', xy=(0, yr[1]), xytext=(0, yr[0]), arrowprops=dict(arrowstyle='->', lw=0.8, color='k'))
    ax.text(xr[1], -0.06 * (yr[1] - yr[0]), xl, ha='right', va='top', style='italic')
    ax.text(0.03 * (xr[1] - xr[0]), yr[1], yl, ha='left', va='top', style='italic')
    if o: ax.text(-0.02 * (xr[1] - xr[0]), -0.02 * (yr[1] - yr[0]), 'O', ha='right', va='top', fontsize=8)
def curve(ax, f, xr, **kw):
    t = np.linspace(xr[0], xr[1], 300); ax.plot(t, f(t), color=kw.pop('color', 'k'), lw=kw.pop('lw', 1.4), **kw)
def dot(ax, x, y, c=ACC, s=16): ax.scatter([x], [y], s=s, color=c, zorder=5)
def save(fig, name):
    f = os.path.join(HERE, name + '.svg'); fig.savefig(f, bbox_inches='tight', pad_inches=0.02, transparent=True); plt.close(fig)
    t = open(f, encoding='utf8').read().replace("font-family: 'DejaVu Sans'", "font-family: 'DejaVu Sans', 'Noto Sans CJK KR'")   # 한글은 학습지와 같은 Noto 로
    open(f, 'w', encoding='utf8').write(t)
    print('그림', name)
