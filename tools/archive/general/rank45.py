import re,html,sys
s=open('/home/user/myskiruns/work/rank/wiki.html',errors='replace').read()
have=re.findall(r"(?:oneMap|panels)\('[^']+', (?:'([^']+)'|\"([^\"]+)\")",open('/home/user/myskiruns/src/resorts.ts').read())
have=[(a or b).lower() for a,b in have]
def txt(c): return ' '.join(html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<(sup|style)[^>]*>.*?</\1>','',c,flags=re.S))).split())
rows=[]
for t in re.findall(r'<table class="wikitable.*?</table>',s,re.S):
    hd=[txt(c) for c in re.findall(r'<th[^>]*>(.*?)</th>',t,re.S)]
    print(hd[:20],file=sys.stderr)
    ti=next((i for i,h in enumerate(hd) if re.search('trail|run',h,re.I)),None)
    for r in re.findall(r'<tr.*?</tr>',t,re.S):
        c=[txt(x) for x in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>',r,re.S)]
        if ti is None or len(c)<=ti or not re.match(r'[\d,]+',c[ti]): continue
        rows.append((int(re.match(r'[\d,]+',c[ti])[0].replace(',','')),c[0],c[1:4],c[-1][:12]))
rows.sort(reverse=True)
def got(n):
    n=n.lower(); return any(h in n or n in h for h in have)
print(len(have),'have;',len(rows),'rows')
for r in rows:
    if r[0]>=45: print('   HAVE' if got(r[1]) else '-------',r)
