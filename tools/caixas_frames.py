# Caixas: recorta os 12 quadros de cada caixa ("Caixa comum/rara/lendária frame a frame.jpeg", 2720x1530, pasta imagens/Caixas)
# Saída: caixa_comum|rara|lend.webp (12 x 300x381, fundo transparente). No app: img/caixa-comum|rara|lendaria.webp
# Uso: python3 tools/caixas_frames.py <pasta com cf_comum.jpg cf_rara.jpg cf_lend.jpg> <pasta de saída> [nomes, ex. vintage,diamante]
# Alinhamento: a 2ª linha da grade fica 30 px mais baixa; o corpo da caixa é casado quadro a quadro (matchTemplate) para não tremer.
# Fundo: máscara do rembg (isnet-general-use) + "cor para alfa" no brilho e nos confetes.
import sys
SRC=sys.argv[1] if len(sys.argv)>1 else 'src'
OUT=sys.argv[2] if len(sys.argv)>2 else 'img'
import numpy as np,cv2,sys,io
from PIL import Image
CX=[(53,463),(493,904),(934,1345),(1374,1785),(1815,2226),(2256,2666)];RY=[(152,670),(795,1360)]
def cells(f):
    a=np.asarray(Image.open(f).convert('RGB'))
    out=[]
    for r in RY:
        for c in CX: out.append((a[r[0]+5:r[1]-4,c[0]+5:c[1]-4],c[0]+5,r[0]+5))
    return out
from rembg import new_session,remove
S=new_session('isnet-general-use')
def tm(a,b):
    A=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY);B=cv2.cvtColor(b,cv2.COLOR_RGB2GRAY)
    T=A[360:470,110:300];r=cv2.matchTemplate(B,T,cv2.TM_CCOEFF_NORMED);_,mv,_,ml=cv2.minMaxLoc(r);return ml[0]-110,ml[1]-360,mv
def c2a(img,B,mask):
    C=img.astype(np.float32);Bf=np.array(B,np.float32)
    up=np.clip((C-Bf)/(255-Bf),0,1).max(2)
    a=np.clip((up-0.06)/0.94,0,1)
    d=np.abs(C-Bf).max(2);near=np.clip((d-10)/14,0,1)
    mask=mask*near
    a=np.maximum(a,mask)
    F=np.where(a[...,None]>0.01,(C-(1-a[...,None])*Bf)/np.maximum(a[...,None],1e-3),0)
    F=np.where(mask[...,None]>0.5,C,F)
    return np.dstack([np.clip(F,0,255),a*255]).astype(np.uint8)
W,H=400,508;OW,OH=300,381
for name in (sys.argv[3] if len(sys.argv)>3 else 'comum,rara,lend').split(','):
    C=cells(SRC+'/cf_%s.jpg'%name)
    a=np.asarray(Image.open(SRC+'/cf_%s.jpg'%name).convert('RGB'))
    B=np.median(np.concatenate([a[1420:1520].reshape(-1,3),a[:60].reshape(-1,3)]),0)
    # chain shifts relative to frame 1
    sh=[(0,0)]*12;cur=(0,0)
    chain=[(0,3),(3,4),(4,5),(5,6),(6,7),(7,8),(8,9),(9,10),(10,11)]
    sh=list(sh)
    for p,q in chain:
        dx,dy,mv=tm(C[p][0],C[q][0]);cur=(cur[0]+dx,cur[1]+dy);sh[q]=cur
    print(name,B,sh)
    sheet=Image.new('RGBA',(OW*12,OH))
    for k,(cell,ox,oy) in enumerate(C):
        dx,dy=sh[k];x0=0+dx;y0=0+dy
        win=np.full((H,W,3),B,np.uint8)
        ys,xs=max(0,y0),max(0,x0);ye,xe=min(cell.shape[0],y0+H),min(cell.shape[1],x0+W)
        win[ys-y0:ye-y0,xs-x0:xe-x0]=cell[ys:ye,xs:xe]
        m=np.asarray(remove(Image.fromarray(win),session=S,only_mask=True)).astype(np.float32)/255
        mb=(m>0.45).astype(np.uint8)
        mb=cv2.morphologyEx(mb,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
        cs,_=cv2.findContours(mb,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        mf=np.zeros_like(mb);cv2.drawContours(mf,[c for c in cs if cv2.contourArea(c)>400],-1,1,-1)
        mf=cv2.erode(mf,np.ones((3,3),np.uint8))
        m=cv2.GaussianBlur(mf.astype(np.float32),(3,3),0)
        rgba=c2a(win,B,m)
        im=Image.fromarray(rgba,'RGBA').resize((OW,OH),Image.LANCZOS)
        sheet.paste(im,(k*OW,0))
    sheet.save(OUT+'/caixa_%s.webp'%name,quality=82,method=6)
    sheet.save(OUT+'/prev_caixa_%s.png'%name)
