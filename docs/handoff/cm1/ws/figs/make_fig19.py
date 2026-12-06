# 19차시 그림 (학습지 도움 그림 · 문항 글만으로도 풀림) — python3 ws/figs/make_fig19.py
import os, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
plt.rcParams['svg.fonttype'] = 'none'; plt.rcParams['font.family'] = 'DejaVu Sans'; plt.rcParams['font.size'] = 11
KR = 'Noto Sans CJK KR'   # 한글 글자 = 학습지와 같은 글꼴(pdffonts 에 다른 글꼴이 끼지 않게)
HERE = os.path.dirname(os.path.abspath(__file__)); AC = '#c0392b'; GR = '#555555'

def save(fig, name):
    fig.savefig(os.path.join(HERE, name + '.svg'), bbox_inches='tight', pad_inches=0.04, transparent=True); plt.close(fig)

# ① 두 벽면 + 「ㄴ」자 울타리 꽃밭 (문제 1 · 생각 열기)
fig, ax = plt.subplots(figsize=(3.0, 2.3))
ax.plot([0, 0], [0, 6.2], color=GR, lw=5, solid_capstyle='butt'); ax.plot([0, 9.2], [6.2, 6.2], color=GR, lw=5, solid_capstyle='butt')
for t in range(0, 9):                                   # 벽 빗금
    ax.plot([t + 0.2, t + 0.8], [6.35, 6.75], color=GR, lw=0.8)
for t in range(0, 6):
    ax.plot([-0.15, -0.55], [t + 0.2, t + 0.8], color=GR, lw=0.8)
ax.add_patch(Rectangle((0, 2.0), 6.5, 4.2, facecolor='#f6e9e7', edgecolor='none'))
ax.plot([0, 6.5, 6.5], [2.0, 2.0, 6.2], color=AC, lw=2.2)
ax.text(3.25, 1.35, 'x', ha='center', va='center', fontfamily='DejaVu Serif', style='italic', fontsize=13)
ax.text(7.0, 4.1, '12 − x', ha='left', va='center', fontsize=12)
ax.text(3.25, 4.1, '꽃밭', ha='center', va='center', fontsize=11, fontfamily=KR, color=GR)
ax.text(4.6, 7.3, '벽', ha='center', va='center', fontsize=10, fontfamily=KR, color=GR); ax.text(-1.0, 3.1, '벽', ha='center', va='center', fontsize=10, fontfamily=KR, color=GR)
ax.text(8.2, 1.2, '울타리 12 m', ha='center', va='center', fontsize=9, fontfamily=KR, color=AC)
ax.set_xlim(-1.6, 10.2); ax.set_ylim(0.6, 7.8); ax.set_aspect('equal'); ax.axis('off')
save(fig, 'f19_fence')

# ② 직각삼각형 안의 직사각형 (문제 4 · 산)
fig, ax = plt.subplots(figsize=(2.6, 3.0))
a, b, x = 4, 8, 1.6
ax.add_patch(Polygon([(0, 0), (a, 0), (0, b)], closed=True, facecolor='none', edgecolor='black', lw=1.6))
ax.add_patch(Rectangle((0, 0), x, b - 2 * x, facecolor='#f6e9e7', edgecolor=AC, lw=2.0))
ax.plot([0, 0.35, 0.35], [0.35, 0.35, 0], color='black', lw=0.8)
ax.plot([x], [b - 2 * x], 'o', color=AC, ms=4)
ax.text(x / 2, -0.55, 'x', ha='center', va='center', fontfamily='DejaVu Serif', style='italic', fontsize=13, color=AC)
ax.text(a / 2 + 0.6, -0.55, '', ha='center')
ax.annotate('', xy=(a, -1.25), xytext=(0, -1.25), arrowprops=dict(arrowstyle='<->', lw=0.8))
ax.text(a / 2, -1.7, '4', ha='center', va='center', fontsize=12)
ax.annotate('', xy=(-0.7, b), xytext=(-0.7, 0), arrowprops=dict(arrowstyle='<->', lw=0.8))
ax.text(-1.1, b / 2, '8', ha='center', va='center', fontsize=12)
ax.annotate('8 − 2x', xy=(x, (b - 2 * x) * 0.55), xytext=(3.1, 3.2), fontsize=11, color=AC, va='center', arrowprops=dict(arrowstyle='-', color=AC, lw=0.7))
ax.set_xlim(-1.6, a + 2.6); ax.set_ylim(-2.1, b + 0.3); ax.set_aspect('equal'); ax.axis('off')
save(fig, 'f19_triangle')

# ③ 넓이 그래프 y = x(12 − x) — 꼭짓점이 최대 (개념 STEP 2)
import numpy as np
fig, ax = plt.subplots(figsize=(3.0, 2.2))
xs = np.linspace(0, 12, 200); ax.plot(xs, xs * (12 - xs), color='black', lw=1.6)
ax.plot([6], [36], 'o', color=AC, ms=5); ax.plot([6, 6], [0, 36], ls='--', color=AC, lw=0.9); ax.plot([0, 6], [36, 36], ls='--', color=AC, lw=0.9)
ax.text(6.3, 38.5, '(6, 36)  최대', color=AC, fontsize=10, fontfamily=KR)
ax.axhline(0, color='black', lw=0.8); ax.axvline(0, color='black', lw=0.8)
ax.set_xticks([0, 6, 12]); ax.set_yticks([36]); ax.set_ylim(-3, 45); ax.set_xlim(-0.8, 13.2)
ax.text(13.3, -2.5, 'x', fontfamily='DejaVu Serif', style='italic'); ax.text(-0.6, 43, 'y', fontfamily='DejaVu Serif', style='italic')
for s in ('top', 'right'): ax.spines[s].set_visible(False)
ax.spines['left'].set_visible(False); ax.spines['bottom'].set_visible(False)
save(fig, 'f19_graph')
print('ok')
