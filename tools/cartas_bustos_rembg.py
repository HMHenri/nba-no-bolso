# Bustos recortados (cabeça + ombros, fundo transparente) para as cartas no modelo do usuário.
import sys,json,re,ast
sys.path.insert(0,'/home/claude/nba/v15')
import numpy as np, cv2
from PIL import Image
from detect import cards
from names import N,ORDER
from rembg import remove,new_session
import os
SES=new_session(os.environ.get('RBM','isnet-anime'))
src=open('/home/claude/nba-no-bolso/index.html').read()
F=ast.literal_eval(re.search(r'FACE_ORD=(\[.*?\]);',src,re.S).group(1))
CW,CH=160,142
U='/mnt/user-data/uploads/'
def cut(A,box,frac=0.80,corners='both',TH=58):
    x0,y0,x1,y1=[int(v) for v in box];w=x1-x0;h=y1-y0
    if w>1.4*h:frac=0.79
    R=A[max(0,y0):y0+int(frac*h),max(0,x0):x1].copy();rh=R.shape[0]
    if corners=='both':samp=np.concatenate([R[int(0.5*rh):int(0.6*rh),int(0.05*w):int(0.09*w)].reshape(-1,3),R[int(0.5*rh):int(0.6*rh),int(0.91*w):int(0.95*w)].reshape(-1,3)])
    else:samp=R[int(0.08*rh):int(0.22*rh),int(0.84*w):int(0.94*w)].reshape(-1,3)
    cc=np.median(samp,axis=0).astype(np.uint8)
    b=int(0.035*w)
    R[:,:b]=cc;R[:,w-b:]=cc;R[:b]=cc
    R[:int(0.37*rh),:int(0.33*w)]=cc
    if corners=='both':R[:int(0.37*rh),w-int(0.31*w):]=cc
    AL=np.asarray(remove(Image.fromarray(R),session=SES,only_mask=True)).astype(np.float32)/255
    BL=float(os.environ.get('BANDL','0.17'));BT=float(os.environ.get('BANDT','0.03'))
    AL[:int(0.55*rh),:int(BL*w)]=0;AL[:int(0.5*rh),int(0.83*w):]=0;AL[:int(BT*rh)]=0
    m=(AL>0.3).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(m,8)
    best=None;bs=0
    for i in range(1,n):
        x,y,ww,hh,a=st[i];cx=x+ww/2
        if a<0.02*m.size:continue
        score=a*(1-abs(cx-w/2)/w)
        if score>bs:bs=score;best=i
    if best is None:return None
    mk=(lab==best).astype(np.uint8)
    ff=mk.copy();msk2=np.zeros((rh+2,w+2),np.uint8);cv2.floodFill(ff,msk2,(0,0),2);mk[ff!=2]=1
    ys,xs=np.nonzero(mk);top=ys.min()
    H=ys.max()-top;rows=[np.nonzero(mk[r])[0] for r in range(top,top+int(0.45*H))]
    q=[xx for xx in rows[len(rows)//4:len(rows)//2+1] if len(xx)]
    hw=np.median([xx.max()-xx.min() for xx in q]);hx=np.mean([(xx.max()+xx.min())/2 for xx in rows[:len(rows)//2] if len(xx)])
    Wc=hw/0.36;Hc=Wc*CH/CW;tp=top-0.06*Hc;lf=hx-Wc/2
    cm=cv2.dilate((lab==best).astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool);al=np.where(cm,np.clip((AL-0.08)/0.35,0,1),0).astype(np.float32);al=np.maximum(al,cv2.erode(mk,np.ones((5,5),np.uint8)).astype(np.float32))
    im=Image.fromarray(np.dstack([R,(al*255).astype(np.uint8)]),'RGBA')
    out=Image.new('RGBA',(int(Wc),int(Hc)),(0,0,0,0));out.paste(im,(int(-lf),int(-tp)),im)
    out=out.resize((CW,CH),Image.LANCZOS)
    a=np.asarray(out)[...,3]
    cov=(a>128).mean();head=(a[int(0.08*CH):int(0.45*CH),int(0.3*CW):int(0.7*CW)]>128).mean()
    span=((a>128).any(axis=0)).mean()
    if cov>0.80 or cov<0.15 or head<0.40 or span<0.45:return ('fail',A,box,frac)
    a2=np.asarray(out).copy();rows=(a2[...,3]>128).sum(axis=1)
    for r in range(int(0.15*CH)):
        if rows[r]>0.5*CW or (rows[r]>0 and rows[r]<4):a2[r,:,3]=0
    return Image.fromarray(a2,'RGBA')
def vig(A,box,frac):
    # plano B: recorte retangular centrado pela cabeça com máscara de busto suave
    x0,y0,x1,y1=[int(v) for v in box];w=x1-x0;h=y1-y0
    if w>1.4*h:frac=0.79
    R=A[max(0,y0):y0+int(frac*h),max(0,x0):x1].copy();rh=R.shape[0]
    cc=np.median(R[int(0.08*rh):int(0.22*rh),int(0.84*w):int(0.94*w)].reshape(-1,3),axis=0)
    R[:int(0.37*rh),:int(0.33*w)]=cc.astype(np.uint8)
    d=np.abs(R.astype(int)-cc).sum(axis=2)>70;d[:,:int(0.12*w)]=0;d[:,w-int(0.12*w):]=0;d[:int(0.03*rh)]=0
    ys,xs=np.nonzero(d);top=ys.min() if len(ys) else int(0.05*rh)
    if top>0.2*rh:top=int(0.04*rh)
    band=(ys>=top)&(ys<top+int(0.25*w));hx=xs[band].mean() if band.any() else w/2
    Wc=0.98*min(w,1.25*h*frac);Hc=Wc*CH/CW;tp=top-0.05*Hc;lf=hx-Wc/2
    im=Image.fromarray(R).convert('RGBA');out=Image.new('RGBA',(int(Wc),int(Hc)),(0,0,0,0));out.paste(im,(int(-lf),int(-tp)))
    out=out.resize((CW,CH),Image.LANCZOS)
    m=np.zeros((CH,CW),np.uint8);cv2.ellipse(m,(CW//2,int(0.36*CH)),(int(0.25*CW),int(0.33*CH)),0,0,360,255,-1)
    cv2.ellipse(m,(CW//2,CH+int(0.10*CH)),(int(0.47*CW),int(0.42*CH)),0,0,360,255,-1)
    m=cv2.GaussianBlur(m,(0,0),4)
    a=np.asarray(out).copy();a[...,3]=np.minimum(a[...,3],m);return Image.fromarray(a,'RGBA')
def load(img):return np.asarray(Image.open(U+img+'-image.png').convert('RGB'))
res={}
ONLY=set(sys.argv[1:])
# 30 astros
A=load('3c4f62f0');_,bx=cards('3c4f62f0')
for i,b in enumerate(bx[:30]):
    if not ONLY or F[i] in ONLY:res[F[i]]=cut(A,b,corners='left')
# lendas (26) - coordenadas do script de recorte original
k=1752/1659;L=[]
for y in [356,717,1077,1438]:
    for x in [78,386,694,1002,1310]:L.append((x,y,272))
for x in [78,334,590,846,1102,1357]:L.append((x,1798,227))
A=load('920c75d0')
for j,(x,y,w) in enumerate(L):
    if not ONLY or F[30+j] in ONLY:res[F[30+j]]=cut(A,(x*k,y*k,(x+w)*k,(y+w*1.22)*k),frac=0.62)
# destaques atuais (20 + 23): detecção de cartões, na ordem
for img,base,cnt in [('66b761a7',56,20),('b94a512e',76,23)]:
    A=load(img);_,bx=cards(img)
    if img=='66b761a7':
        bx=[];
        for y in [311,685,1058,1432,1806]:
            for x in [92,470,848,1226]:bx.append((x*k,y*k-0.10*342*k,(x+342)*k,(y+342*0.95)*k))
    for j,b in enumerate(bx[:cnt]):
      if not ONLY or F[base+j] in ONLY:res[F[base+j]]=cut(A,b,frac=0.70,corners='left',TH=75)
# elencos
NEW=set(json.load(open('/home/claude/nba/v15/new_names.json')))
for img in ORDER:
    A=load(img);_,bx=cards(img)
    for nm,b in zip(N[img].split('|'),bx):
        if nm in NEW and nm not in res and (not ONLY or nm in ONLY):res[nm]=cut(A,b,frac=0.76,corners='left')
fb=[]
for nm,v in list(res.items()):
    if isinstance(v,tuple):res[nm]=vig(*v[1:]);fb.append(nm)
print('plano B',len(fb),fb[:40])
print('feitos',sum(1 for v in res.values() if v is not None),'de',len(F),'faltam',[n for n in F if res.get(n) is None][:20])
sp=Image.new('RGBA',(23*CW,22*CH),(0,0,0,0))
for i,nm in enumerate(F):
    t=res.get(nm)
    if t is not None:sp.paste(t,((i%23)*CW,(i//23)*CH))
sp.save(os.environ.get('OUT','bustos.png'));json.dump(fb,open(os.environ.get('FB','fb.json'),'w'))
pass
import os;print(os.path.getsize('bustos.webp'))
import os
os.makedirs('tiles',exist_ok=True)
for nm,t in res.items():
    if t is not None and not isinstance(t,tuple):t.save('tiles/'+re.sub(r'[^A-Za-z0-9]','_',nm)+'.png')
