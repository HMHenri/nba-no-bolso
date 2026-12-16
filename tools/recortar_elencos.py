from PIL import Image,ImageDraw
import numpy as np, json, re, unicodedata
from scipy import ndimage as ndi
from detect import cards
from names import N,ORDER
src=open('/home/claude/nba/v14/index.html').read()
FACE=eval('['+re.search(r"const FACE_ORD=\[([\s\S]*?)\];",src).group(1)+']')
fn=lambda n:re.sub(r'\s+',' ',re.sub(r'[^a-z ]','',unicodedata.normalize('NFD',n).encode('ascii','ignore').decode().lower())).strip()
have=set(fn(x) for x in FACE)
S=128;tiles=[];names=[];skipped=[]
for img in ORDER:
    im,boxes=cards(img);A=np.asarray(im).astype(int)
    bg=np.median(A[1100:1300,5:40].reshape(-1,3),axis=0)
    m=ndi.binary_opening(np.abs(A-bg).sum(axis=2)>22,structure=np.ones((7,7)))
    for nm,(x0,y0,x1,y1) in zip(N[img].split('|'),boxes):
        if fn(nm) in have: skipped.append(nm);continue
        have.add(fn(nm))
        w,h=x1-x0,y1-y0
        bt=y0
        for y in range(y0,y0+int(0.35*h)):
            if m[y,x0:x1].mean()>0.9: bt=y;break
        work=im.crop((x0-40,y0-60,x1+40,y1)).copy();W=np.asarray(work).astype(int).copy()
        ox,oy=x0-40,y0-60
        cc=tuple(int(v) for v in A[min(bt+int(0.5*(y1-bt)),y1-1),x0+int(0.05*w)])
        # page bg above card body -> card colour
        top=W[:bt-oy];mk=(top[...,2]>top[...,0]+6)&(top.max(axis=2)<80)&(np.abs(top-bg).sum(axis=2)<40)
        top[mk]=cc;W[:bt-oy]=top
        # logo area
        W[bt-oy+3:bt-oy+int(0.37*(y1-bt)),40+3:40+int(0.31*w)]=cc
        work=Image.fromarray(W.astype('uint8'))
        s=int(min(0.58*h,0.52*w));cx=(x0+x1)/2-ox;ty=y0-oy-int(0.04*s)
        cr=work.crop((int(cx-s/2),ty,int(cx+s/2),ty+s)).resize((S*4,S*4),Image.LANCZOS).convert('RGBA')
        mm=Image.new('L',(S*4,S*4),0);ImageDraw.Draw(mm).ellipse((0,0,S*4-1,S*4-1),fill=255);cr.putalpha(mm)
        tiles.append(cr.resize((S,S),Image.LANCZOS));names.append(nm)
print(len(names),'new faces; skipped',len(skipped),skipped)
json.dump(names,open('new_names.json','w'))
cols=20;rows=(len(tiles)+cols-1)//cols
sheet=Image.new('RGBA',(cols*S,rows*S),(245,245,247,255))
for i,t in enumerate(tiles):sheet.alpha_composite(t,((i%cols)*S,(i//cols)*S))
sheet.save('new_sheet.png')
import pickle;pickle.dump([t.tobytes() for t in tiles],open('new_tiles.pkl','wb'))
for k in range(0,rows,6):
    sheet.crop((0,k*S,cols*S,min(rows,k+6)*S)).resize((cols*64,(min(rows,k+6)-k)*64)).save(f'part{k//6}.png')
