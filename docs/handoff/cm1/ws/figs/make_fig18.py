# 18차시 「이차함수의 최대, 최소」 그림 — python3 ws/figs/make_fig18.py
from figlib16 import *
f = lambda t: (t - 1)**2 - 2      # y = (x − 1)² − 2 (꼭짓점 (1, −2)) · 몬스터 숫자와 다르게
def panel(ax, lo, hi, cap):
    xr, yr = (-1.4, 4.8), (-3.0, 8.2); axes(ax, xr, yr, o=False)
    curve(ax, f, (-1.2, 3.9), color='0.7', lw=1.0)
    curve(ax, f, (lo, hi), lw=2.0)
    for t in (lo, hi): ax.plot([t, t], [0, f(t)], color='0.55', lw=0.7, ls=':'); ax.text(t, 0.35 if f(t) < 0 else -0.35, f'{t:g}', ha='center', va='bottom' if f(t) < 0 else 'top', fontsize=8)
    cand = [lo, hi] + ([1] if lo <= 1 <= hi else [])
    ys = [f(t) for t in cand]; tM, tm = cand[ys.index(max(ys))], cand[ys.index(min(ys))]
    dot(ax, tM, f(tM)); ax.text(tM + 0.15, f(tM), '최대', fontsize=7.5, color=ACC, va='center')
    dot(ax, tm, f(tm), c='#2a4a8a'); ax.text(tm + 0.15, f(tm) - 0.2, '최소', fontsize=7.5, color='#2a4a8a', va='top')
    ax.set_title(cap, fontsize=8, y=-0.3)
# ① STEP 2: 꼭짓점이 범위 안 · 밖
fig, axs = plt.subplots(1, 2, figsize=(3.4, 1.9))
panel(axs[0], 0, 3, '꼭짓점이 범위 안 (0 ≤ x ≤ 3)'); panel(axs[1], 2, 3.5, '꼭짓점이 범위 밖 (2 ≤ x ≤ 3.5)')
fig.subplots_adjust(wspace=0.2); save(fig, 'f18_range')
# ② STEP 1: 아래로 볼록 · 위로 볼록 (실수 전체)
fig, axs = plt.subplots(1, 2, figsize=(3.4, 1.7))
for ax, s, cap in zip(axs, (1, -1), ('a > 0 : 최솟값 q', 'a < 0 : 최댓값 q')):
    xr, yr = (-0.6, 4.2), (-3.4, 3.4); axes(ax, xr, yr, o=False); g = lambda t, s=s: s * ((t - 2)**2 - 1.3)
    curve(ax, g, (0.2, 3.8)); dot(ax, 2, g(2)); ax.text(2.15, g(2), '(p, q)', fontsize=7.5, color=ACC, va='top' if s > 0 else 'bottom')
    ax.set_title(cap, fontsize=8, y=-0.28)
fig.subplots_adjust(wspace=0.2); save(fig, 'f18_whole')
