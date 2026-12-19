"""sr 패치(sr/*.json) → 문항JSON 층마다 새 판 폴더(v+1)에 넣기. --dry 면 검사만."""
import json,glob,re,os,shutil,sys
SRC='/mnt/project-files/문항JSON'; SRD='/mnt/project-files/몬스터무리-서술형-1219/sr'
dry='--dry' in sys.argv
BL=re.compile(r'⟪(.*?)⟫')
sr={}
for f in sorted(glob.glob(SRD+'/*.json')): sr.update(json.load(open(f)))
def ver(s): return [int(x) for x in re.findall(r'\d+',s.split('-v')[-1])]
probs=[];used=set()
def check(pid,x):
  e=[]
  for k in ('q','lines','basis','flow','dare'):
    if k not in x: e.append('no '+k)
  if e: return e
  if not (3<=len(x['lines'])<=5): e.append(f"lines {len(x['lines'])}")
  for ln in x['lines'][:-1]:
    if not BL.search(ln): e.append('no blank: '+ln[:30])
  if not x['lines'][-1].startswith('그러므로'): e.append('last not 그러므로')
  if not BL.search(x['lines'][-1]): e.append('last no blank')
  if '[[' in ''.join(x['lines']) and '⟪' not in ''.join(x['lines']): pass
  for t in [x['q']]+x['lines']+[x['dare'].get('q','')]:
    if re.search(r'[①②③④⑤]',t): e.append('choice mark')
  if not x['dare'].get('q') or not x['dare'].get('lines'): e.append('dare empty')
  return e
newdirs=[]
for b in ['M1','M2','M3','C1','C2']:
  for fl in range(1,8):
    ds=sorted(glob.glob(f'{SRC}/{b}-{fl}-v*'),key=ver)
    if not ds: continue
    d=ds[-1]; v=ver(d); nv=f"{b}-{fl}-v{v[0]}.{v[1]+1}" if len(v)>1 else f"{b}-{fl}-v{v[0]}.1"
    tot=[x for x in glob.glob(d+'/*.json') if '전체' in x][0]
    D=json.load(open(tot)); n=0
    for r in D['rooms']:
      for p in r['problems']:
        if p.get('sec')!='soraid': continue
        x=sr.get(p['id'])
        if not x: probs.append((p['id'],'missing')); continue
        er=check(p['id'],x)
        if er: probs.append((p['id'],er)); continue
        p['vers'][0]['sr']=x; used.add(p['id']); n+=1
    if dry: continue
    nd=f'{SRC}/{nv}'
    os.makedirs(nd,exist_ok=False)
    for f in glob.glob(d+'/*'):
      if f!=tot and f.endswith('.json'):
        R=json.load(open(f))
        if isinstance(R,dict) and 'problems' in R:
          for p in R['problems']:
            if p['id'] in used: p['vers'][0]['sr']=sr[p['id']]
        json.dump(R,open(nd+'/'+os.path.basename(f),'w'),ensure_ascii=False,indent=1)
      elif f!=tot: shutil.copy(f,nd)
    json.dump(D,open(nd+'/'+os.path.basename(tot),'w'),ensure_ascii=False,indent=1)
    newdirs.append((nv,n))
print('sr loaded',len(sr),'applied',len(used),'problems',len(probs))
for p in probs[:60]: print(p)
print(newdirs)
