import json, re, sys
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', '..'))
from cm1lib import J
def want(tok, pair):
    t = re.sub(r'[\s)\]}」]+$', '', tok)
    if not t: return None
    if t[-1] in '²³⁴⁵⁶⁷⁸⁹': return '으로' if pair == '으로' else pair[0]
    if not re.search(r'[0-9a-zA-Z]$', t): return None
    t = re.sub(r'(\d+)/\d+$', r'\1', t)
    return J(t, pair)[len(t):]
PAIRS = {'을': '을를', '를': '을를', '이': '이가', '가': '이가', '은': '은는', '는': '은는', '으로': '으로', '로': '으로', '과': '과와', '와': '과와'}
bad = {}
for no in range(1, 10):
    P = json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', '..', 'out', f'cm1-{no:02d}.json')))
    its = [(m, v, it) for m, mm in P['mons'].items() for v, l in enumerate(mm['vers']) for it in l] + [('b', v, it) for v, l in enumerate(P['boss']['vers']) for it in l]
    for m, v, it in its:
        for txt in [it['q'], it['sol']] + it['ch']:
            for mm in re.finditer(r'(\S+) (을|를|이|가|은|는|으로|로|과|와)(?=[\s.,?]|$)', txt):
                tok, p = mm.group(1), mm.group(2); w = want(tok, PAIRS[p])
                if w and w != p:
                    k = (no, txt[max(0, mm.start() - 15):mm.end() + 3]); bad.setdefault((no, m, tok[-4:] + ' ' + p), txt[:110])
for k, v in sorted(bad.items())[:80]: print(k, '|', v)
print(len(bad))
