# 17차시 「이차함수의 그래프와 직선」 그림 — python3 ws/figs/make_fig17.py
from figlib16 import *
# ① 생각 열기: y = x² 과 y = x + 2 가 만나는 점 (−1, 1) · (2, 4)
fig, ax = plt.subplots(figsize=(2.5, 2.1)); xr, yr = (-2.6, 3.2), (-1.2, 6.2)
axes(ax, xr, yr); curve(ax, lambda t: t**2, (-2.4, 2.45)); curve(ax, lambda t: t + 2, (-2.5, 3.1), lw=1.1, ls='--')
for r in (-1, 2): dot(ax, r, r**2); ax.plot([r, r], [0, r**2], color='0.55', lw=0.7, ls=':'); ax.text(r, -0.25, f'{r}'.replace('-', '−'), ha='center', va='top', fontsize=9, color=ACC)
ax.text(2.5, 5.9, 'y = x²', fontsize=8.5); ax.text(3.15, 4.3, 'y = x + 2', fontsize=8.5, ha='right', va='bottom')
save(fig, 'f17_open')
# ② STEP 2: 직선을 내리면 두 점 → 접한다 → 만나지 않는다
fig, axs = plt.subplots(1, 3, figsize=(4.6, 1.75))
for ax, n, cap in zip(axs, (1.0, -0.25, -1.4), ('D > 0\n두 점에서 만난다', 'D = 0\n한 점에서 만난다 (접한다)', 'D < 0\n만나지 않는다')):
    xr, yr = (-2.2, 2.6), (-2.2, 4.4); axes(ax, xr, yr, o=False); curve(ax, lambda t: t**2, (-2.0, 2.05)); curve(ax, lambda t, n=n: t + n, (-2.1, 2.5), lw=1.1, ls='--')
    d = 1 + 4 * n
    if d > 1e-9: [dot(ax, r, r**2) for r in ((1 - d**.5) / 2, (1 + d**.5) / 2)]
    elif abs(d) < 1e-9: dot(ax, 0.5, 0.25)
    ax.set_title(cap, fontsize=8, y=-0.42)
fig.subplots_adjust(wspace=0.25); save(fig, 'f17_pos')
