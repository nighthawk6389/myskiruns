import sys
from PIL import Image
# old.py box zoom out : the 2025-26 map (as last committed) and this one, same box (new map px), one above the other
b=[int(v) for v in sys.argv[1].split(',')]; z=float(sys.argv[2])
m=(1.0068348,-7.9219978,1.0065417,-0.6028289)
o=Image.open('public/maps/killington.jpg').convert('RGB'); n=Image.open('work/killington/map.png').convert('RGB')
ob=[(b[0]-m[1])/m[0],(b[1]-m[3])/m[2],(b[2]-m[1])/m[0],(b[3]-m[3])/m[2]]
w,h=round((b[2]-b[0])*z),round((b[3]-b[1])*z)
A=o.transform((w,h),Image.EXTENT,ob,Image.BICUBIC); B=n.crop(b).resize((w,h),3)
side=len(sys.argv)>4
c=Image.new('RGB',(w*2+4,h) if side else (w,2*h+4),'red'); c.paste(A,(0,0)); c.paste(B,(w+4,0) if side else (0,h+4)); c.save(sys.argv[3],quality=88); print(c.size)
