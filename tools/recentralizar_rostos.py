# Recorta de novo os rostos dos cartões de elenco, centralizando pela cabeça (não pelo topo do cartão).
import sys,json,re,ast,unicodedata
sys.path.insert(0,'/home/claude/nba/v15')
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage as ndi
from detect import cards
from names import N,ORDER
src=open('/home/claude/nba-no-bolso/index.html').read()
F=ast.literal_eval(re.search(r'FACE_ORD=(\[.*?\]);',src,re.S).group(1))
NEW=set(json.load(open('/home/claude/nba/v15/new_names.json')))
OUT=80;tiles={};info={}
for img in ORDER:
    im,boxes=cards(img);A=np.asarray(im).astype(int)
    bg=np.median(A[1100:1300,5:40].reshape(-1,3),axis=0)
    m=ndi.binary_opening(np.abs(A-bg).sum(axis=2)>22,structure=np.ones((7,7)))
    for nm,(x0,y0,x1,y1) in zip(N[img].split('|'),boxes):
        if nm not in NEW or nm in tiles:continue
        w,h=x1-x0,y1-y0
        bt=y0
        for y in range(y0,y0+int(0.35*h)):
            if m[y,x0:x1].mean()>0.9: bt=y;break
        cc=A[min(bt+int(0.5*(y1-bt)),y1-1),x0+int(0.05*w)]
        pad=120
        W=np.asarray(im.crop((x0-pad,y0-pad,x1+pad,y1))).astype(int).copy();ox,oy=x0-pad,y0-pad
        # fora do cartão, a borda e a logo viram a cor do cartão
        inner=np.zeros(W.shape[:2],bool);b=int(0.035*w)
        inner[bt-oy+b:,x0-ox+b:x1-ox-b]=True
        W[~inner]=cc
        W[bt-oy:bt-oy+int(0.37*(y1-bt)),x0-ox:x0-ox+int(0.33*w)]=cc
        # cabeça = o que difere da cor do cartão acima da camisa
        d=np.abs(W-cc).sum(axis=2);mk=d>70
        mk[:,:x0-ox+int(0.12*w)]=False;mk[:,x1-ox-int(0.12*w):]=False
        mk[:bt-oy+int(0.03*h)]=False;mk[y0-oy+int(0.62*h):]=False
        mk=ndi.binary_opening(mk,iterations=2)
        lab,n=ndi.label(mk)
        if not n:print('sem cabeça',nm);continue
        sz=ndi.sum(mk,lab,range(1,n+1));mk=lab==(1+int(np.argmax(sz)))
        ys,xs=np.nonzero(mk);top=ys.min()
        band=(ys>=top)&(ys<top+int(0.26*min(w,h)));hx=xs[band].mean()
        # cabelo da mesma cor do fundo (ex.: preto no azul-marinho): a cabeça começa perto do topo do cartão
        if top-(y0-oy)>0.15*h: top=bt-oy+int(0.02*h)
        s=int(min(0.58*h,0.52*w));ty=int(top-0.08*s);cx=hx
        cr=Image.fromarray(W.astype('uint8')).crop((int(cx-s/2),ty,int(cx-s/2)+s,ty+s)).resize((OUT*4,OUT*4),Image.LANCZOS).convert('RGBA')
        mm=Image.new('L',(OUT*4,OUT*4),0);ImageDraw.Draw(mm).ellipse((0,0,OUT*4-1,OUT*4-1),fill=255);cr.putalpha(mm)
        tiles[nm]=cr.resize((OUT,OUT),Image.LANCZOS);info[nm]=(img,int(top-(y0-oy)),round(hx-(x0-ox)-w/2,1))
print(len(tiles),'de',len(NEW))
sp=Image.open('/home/claude/nba-no-bolso/img/jogadores.webp').convert('RGBA');old=sp.copy()
for nm,t in tiles.items():
    k=F.index(nm);x,y=(k%23)*80,(k//23)*80
    sp.paste(Image.new('RGBA',(80,80),(0,0,0,0)),(x,y));sp.paste(t,(x,y))
sp.save('jogadores_new.webp','WEBP',quality=88,method=6)
sp.save('jogadores_new.png')
# antes x depois
pick=[F.index(n) for n in ['Bronny James','Jaden Hardy','Quentin Grimes','Collin Sexton','Kevon Looney','Chris Manon']]+list(range(99,495,9))[:42]
cmp=Image.new('RGBA',(len(pick[:24])*84,2*84),'white')
for j,k in enumerate(pick[:24]):
    x,y=(k%23)*80,(k//23)*80
    a=old.crop((x,y,x+80,y+80));b=sp.crop((x,y,x+80,y+80));cmp.paste(a,(j*84,0),a);cmp.paste(b,(j*84,84),b)
cmp.save('cmp.png')
cmp2=Image.new('RGBA',(24*84,2*84),'white')
for j,k in enumerate(pick[24:48]):
    x,y=(k%23)*80,(k//23)*80
    a=old.crop((x,y,x+80,y+80));b=sp.crop((x,y,x+80,y+80));cmp2.paste(a,(j*84,0),a);cmp2.paste(b,(j*84,84),b)
cmp2.save('cmp2.png')
for nm in ['Payton Pritchard','Derrick White','Mike Conley','Devin Carter','Sam Hauser','Mitchell Robinson']:print(nm,info.get(nm))
