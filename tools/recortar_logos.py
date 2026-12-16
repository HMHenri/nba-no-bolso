from PIL import Image,ImageDraw,ImageChops
import numpy as np
im=Image.open('/mnt/user-data/uploads/7bc0fc20-image.png').convert('RGB');A=np.asarray(im).astype(int)
H,W=A.shape[:2]
# find card columns/rows: card borders are lighter grey lines; use brightness profile of a horizontal strip in card area
keys='ATL BOS BKN CHA CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHX POR SAC SAS TOR UTA WAS'.split()
xs=[(74,372),(401,698),(728,1024),(1054,1351),(1380,1678)]
ys=[(333,630),(657,953),(980,1279),(1307,1605),(1635,1932),(1962,2260)]
S=128;out=[];info=[]
for i,k in enumerate(keys):
    r,c=divmod(i,5);x0,x1=xs[c];y0,y1=ys[r]
    ix0,ix1,iy0=x0+12,x1-12,y0+10;iy1=y0+int((y1-y0)*0.66)
    reg=A[iy0:iy1,ix0:ix1]
    bg=np.median(np.concatenate([reg[:6,:6].reshape(-1,3),reg[:6,-6:].reshape(-1,3)]),axis=0)
    d=np.abs(reg-bg).sum(axis=2)>45
    yy,xx=np.where(d)
    bx0,bx1,by0,by1=xx.min(),xx.max(),yy.min(),yy.max()
    w,h=bx1-bx0+1,by1-by0+1;side=int(max(max(w,h)*1.1,(w*w+h*h)**.5*1.0))
    BG=(22,36,52);face=Image.new('RGB',(side,side),BG)
    logo=im.crop((ix0+bx0-2,iy0+by0-2,ix0+bx1+3,iy0+by1+3))
    face.paste(logo,((side-logo.width)//2,(side-logo.height)//2))
    big=face.resize((S*4,S*4),Image.LANCZOS).convert('RGBA')
    m=Image.new('L',(S*4,S*4),0);ImageDraw.Draw(m).ellipse((0,0,S*4-1,S*4-1),fill=255);big.putalpha(m)
    crop=big.resize((S,S),Image.LANCZOS)
    info.append((k,tuple(int(v) for v in bg),bx1-bx0,by1-by0))
    out.append(crop)
sheet=Image.new('RGBA',(S*6,S*5),(0,0,0,0))
for i,c in enumerate(out):sheet.paste(c,((i%6)*S,(i//6)*S),c)
sheet.save('sprite.png');sheet.save('sprite.webp',quality=82,method=6);import os;print(os.path.getsize('sprite.webp'))
bgw=Image.new('RGBA',sheet.size,(245,245,247,255));bgw.alpha_composite(sheet);bgw.save('sprite_light.png')

