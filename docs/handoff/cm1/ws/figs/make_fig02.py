# 2차시 생각 열기 그림: 가로 a + b, 세로 x + y 인 직사각형을 네 구역으로 (검산 방 · 2026-12-06)
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['svg.fonttype'] = 'none'; plt.rcParams['font.family'] = 'DejaVu Sans'
fig, ax = plt.subplots(figsize=(3.2, 2.2))
A, B, X, Y = 3.0, 2.0, 2.0, 1.2
ax.add_patch(plt.Rectangle((0, 0), A + B, X + Y, fill=False, lw=1.6, ec='#222'))
ax.plot([A, A], [0, X + Y], color='#222', lw=1.2); ax.plot([0, A + B], [Y, Y], color='#222', lw=1.2)
for (cx, cy, t, hi) in [(A / 2, Y + X / 2, 'ax', 0), (A + B / 2, Y + X / 2, 'bx', 0), (A / 2, Y / 2, 'ay', 0), (A + B / 2, Y / 2, '?', 1)]:
    ax.text(cx, cy, t, ha='center', va='center', fontsize=13, style='italic', color='#c0392b' if hi else '#222')
ax.text(A / 2, X + Y + 0.25, 'a', ha='center', fontsize=12, style='italic'); ax.text(A + B / 2, X + Y + 0.25, 'b', ha='center', fontsize=12, style='italic')
ax.text(-0.3, Y + X / 2, 'x', va='center', fontsize=12, style='italic'); ax.text(-0.3, Y / 2, 'y', va='center', fontsize=12, style='italic')
ax.set_xlim(-0.6, A + B + 0.2); ax.set_ylim(-0.2, X + Y + 0.6); ax.set_aspect('equal'); ax.axis('off')
plt.savefig('f02_area.svg', bbox_inches='tight', transparent=True)
