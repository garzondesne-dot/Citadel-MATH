# 25차시 그림 (이차부등식 = 그래프가 x축 위 · 아래) — python3 ws/figs/make_fig25.py
import os, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams['svg.fonttype'] = 'none'; plt.rcParams['font.family'] = 'DejaVu Sans'; plt.rcParams['font.size'] = 10
KR = 'Noto Sans CJK KR'   # 한글 글자 = 학습지와 같은 글꼴(pdffonts 에 다른 글꼴이 끼지 않게)
HERE = os.path.dirname(os.path.abspath(__file__)); AC = '#c0392b'; BL = '#2a4a8a'

def save(fig, name):
    fig.savefig(os.path.join(HERE, name + '.svg'), bbox_inches='tight', pad_inches=0.04, transparent=True); plt.close(fig)

def axes(ax, xl, yl):
    ax.axhline(0, color='black', lw=0.9); ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_yticks([])
    for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_visible(False)

# ① y = x² − x − 6 (생각 열기 · 몬스터와 다른 식) : x축 아래(< 0) = 두 근 사이 · x축 위(> 0) = 바깥
fig, ax = plt.subplots(figsize=(3.2, 2.4))
xs = np.linspace(-3.4, 4.4, 300); ys = xs ** 2 - xs - 6
ax.plot(xs, ys, color='black', lw=1.6)
ax.fill_between(xs, ys, 0, where=ys < 0, color=BL, alpha=0.18)
ax.plot([-2, 3], [0, 0], color=BL, lw=4, solid_capstyle='butt')
ax.plot([-2, 3], [0, 0], 'o', mfc='white', mec=BL, ms=6, mew=1.5)
for lo, hi in ((-3.4, -2), (3, 4.4)): ax.plot([lo, hi], [0, 0], color=AC, lw=4, solid_capstyle='butt', alpha=0.8)
ax.text(0.5, -2.6, '< 0', color=BL, ha='center', fontsize=11); ax.text(-3.2, 2.4, '> 0', color=AC, fontsize=11); ax.text(3.75, 2.4, '> 0', color=AC, fontsize=11)
ax.text(-2, 0.55, '−2', ha='center'); ax.text(3, 0.55, '3', ha='center'); ax.text(4.5, -0.3, 'x', fontfamily='DejaVu Serif', style='italic')
ax.text(1.2, 5.6, 'y = x² − x − 6', fontsize=10)
ax.set_xticks([]); axes(ax, (-3.6, 4.8), (-7, 7))
save(fig, 'f25_sign')

# ② a > 0 일 때 D > 0 · D = 0 · D < 0 — 그래프와 x축
fig, axs = plt.subplots(1, 3, figsize=(4.6, 1.6))
for ax, (c, lab) in zip(axs, ((-1.2, 'D > 0'), (0, 'D = 0'), (0.8, 'D < 0'))):
    xs = np.linspace(-1.9, 1.9, 200); ys = xs ** 2 + c
    ax.plot(xs, ys, color='black', lw=1.4)
    ax.fill_between(xs, ys, 0, where=ys < 0, color=BL, alpha=0.2)
    if c < 0: ax.plot([-1.095, 1.095], [0, 0], 'o', mfc='white', mec=BL, ms=4)
    if c == 0: ax.plot([0], [0], 'o', color=AC, ms=4)
    ax.set_title(lab, fontsize=10, color=AC if c >= 0 else BL); ax.set_xticks([]); axes(ax, (-2.0, 2.0), (-1.6, 3.6))
fig.tight_layout(w_pad=0.6)
save(fig, 'f25_cases')
print('ok')
