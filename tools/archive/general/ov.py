import json,sys,re
from PIL import Image,ImageDraw,ImageFont
rid,out=sys.argv[1:3]; z=float(sys.argv[3]); boxes=[tuple(map(int,b.split(','))) for b in sys.argv[4:]]
R='/home/user/myskiruns/'; im=Image.open(R+f'public/maps/{rid}.jpg').convert('RGB'); W,H=im.size
T=json.load(open(R+f'src/data/resorts/{rid}/trailPaths.json'))['trails']
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
C=['#ff00ff','#ff7a00','#b000ff','#e00060','#007a7a','#7a3b00','#d4b000']
for n,(x0,y0,x1,y1) in enumerate(boxes):
    c=im.crop((x0,y0,x1,y1)).resize((int((x1-x0)*z),int((y1-y0)*z)),Image.LANCZOS); d=ImageDraw.Draw(c)
    for i,(k,v) in enumerate(T.items()):
        col=C[i%len(C)]; ss=v.get('segments') or []
        pts=[[((a*W/100-x0)*z,(b*H/100-y0)*z) for a,b in (s['points'] if isinstance(s,dict) else s)] for s in ss]
        for p in pts: d.line(p,fill=col,width=2); d.ellipse((p[0][0]-4,p[0][1]-4,p[0][0]+4,p[0][1]+4),outline=col,width=2)
        vis=[q for p in pts for q in p if 0<q[0]<c.width-60 and 0<q[1]<c.height-10]
        if v.get('label') and not pts:
            l=v['label']; q=((l[0]*W/100-x0)*z,(l[1]*H/100-y0)*z); d.ellipse((q[0]-7,q[1]-7,q[0]+7,q[1]+7),outline=col,width=3); vis=[q]
        if vis:
            q=vis[len(vis)//2]; d.text((q[0]+5,q[1]-6),k,font=f,fill=col,stroke_width=3,stroke_fill='white')
    c.save(f'{out}{n}.png'); print(c.size)
