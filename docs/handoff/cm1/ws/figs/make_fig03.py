# 3차시 문제 4 그림: 직육면체 (가로 a · 세로 b · 높이 c · 대각선) (검산 방 · 2026-12-06)
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['svg.fonttype'] = 'none'; plt.rcParams['font.family'] = 'DejaVu Sans'
fig, ax = plt.subplots(figsize=(3.0, 2.2))
a, c, dx, dy = 3.0, 1.8, 1.1, 0.8           # 가로 · 높이 · 비스듬한 세로(b)
F = [(0, 0), (a, 0), (a, c), (0, c)]; Bk = [(x + dx, y + dy) for x, y in F]
def L(p, q, **k): ax.plot([p[0], q[0]], [p[1], q[1]], color=k.get('c', '#222'), lw=k.get('lw', 1.4), ls=k.get('ls', '-'))
for i in range(4): L(F[i], F[(i + 1) % 4])
L(Bk[1], Bk[2]); L(Bk[2], Bk[3]); L(F[1], Bk[1]); L(F[2], Bk[2]); L(F[3], Bk[3])
L(F[0], Bk[0], ls='--', lw=1); L(Bk[0], Bk[1], ls='--', lw=1); L(Bk[0], Bk[3], ls='--', lw=1)
L(F[0], Bk[2], c='#c0392b', lw=1.8)          # 대각선
ax.text(a / 2, -0.32, 'a', ha='center', fontsize=12, style='italic'); ax.text(a + dx / 2 + 0.15, dy / 2 - 0.1, 'b', fontsize=12, style='italic')
ax.text(-0.3, c / 2, 'c', va='center', fontsize=12, style='italic'); ax.text(a * 0.3, c * 0.72, '대각선', fontsize=9, color='#c0392b', ha='center', family='Noto Sans CJK KR')
ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-0.5, a + dx + 0.5); ax.set_ylim(-0.5, c + dy + 0.2)
plt.savefig('f03_box.svg', bbox_inches='tight', transparent=True)
