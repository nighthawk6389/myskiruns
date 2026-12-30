import json,sys,math
sys.path.insert(0,'/home/user/myskiruns/tools/trailmap')
import carry_review as c
D,F,W=c.paths('killington'); w,h=c.size(W+'/map.png')
R=json.load(open(F+'/review.json'))['reviews']; L={r[0]:r[1] for r in json.load(open(F+'/last_trails.json'))}
rev=json.load(open(F+'/reviewed.json'))
N=json.load(open(W+'/names.json')) if 1 else {}
names=N.get('names',N)
for p in json.load(open(W+'/pieces.json'))['polylines']:
    pts=c.dense([(x*w/100,y*h/100) for x,y in p['points']],5)
    if min(math.dist(pts[len(pts)//2],r[:2]) for r in rev)<3: continue
    seg=[]
    for q in pts:
        s=frozenset(L[t] for t,r in R.items() if r.get('line') and c.dist(q,r['line'])<=7)
        if seg and seg[-1][0]==s: seg[-1][1].append(q)
        else: seg.append([s,[q]])
    # merge tiny
    m=[]
    for s,q in seg:
        if m and (len(q)<4 or m[-1][0]==s): m[-1][1]+=q
        else: m.append([s,list(q)])
    f=lambda q:f'({q[0]:.0f},{q[1]:.0f})'
    print(p['id'],p['cls'],round(p['lengthPx']),' | '.join('+'.join(sorted(s)) or '-' for s,_ in m[:0]),' ; '.join(f"{'+'.join(sorted(s)) or '-'} {f(q[0])}-{f(q[-1])}" for s,q in m))
