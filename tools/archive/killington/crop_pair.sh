#!/bin/bash
# kc.sh box zoom out
cd /home/user/myskiruns; W=work/killington
python3 tools/trailmap/grid_crop.py --image $W/map.png --box $1 --zoom $2 --grid 100 --pieces $W/pieces_cut.json --names $W/names.json --out $3 >/dev/null
python3 - "$1" "$2" "$3" <<'P'
import sys
from PIL import Image
b=[int(v) for v in sys.argv[1].split(',')]; z=float(sys.argv[2])
a=Image.open('/home/user/myskiruns/work/killington/map.png').crop(b); a=a.resize((round(a.width*z),round(a.height*z)),3)
c=Image.open(sys.argv[3]).convert('RGB')
o=Image.new('RGB',(max(a.width,c.width),a.height+c.height+4),'red'); o.paste(a,(0,0)); o.paste(c,(0,a.height+4)); o.save(sys.argv[3].replace('.png','.jpg'),quality=88); print(o.size)
P
