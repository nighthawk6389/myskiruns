import json,sys
R=json.load(open('/home/user/myskiruns/tools/trailmap/resorts/killington/review.json'))['reviews']
for t in sys.argv[1:]:
    r=R[t]; print(t,r['status'],r.get('labelAt'))
    for s in r.get('line',[]): print('   ',[(round(x),round(y)) for x,y in (s if len(s)<14 else s[::max(1,len(s)//12)]+[s[-1]])])
