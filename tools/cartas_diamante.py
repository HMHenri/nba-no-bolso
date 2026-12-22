# Carta Diamante: tira o jogador de exemplo e a bandeira da imagem do usuário (1752x2336) e gera a moldura 600x800 (7º quadro de img/cartas.webp).
# Janela: espelho da quadra (simétrica) + interpolação por linha no centro; escudo da bandeira pintado de escuro.
# Peças com cadeado: tile da Lendária recolorido (azul-gelo/roxo) em 300x184, colado em img/pecas.webp (y=1000), ver dia_pecas no fim.
import cv2,numpy as np
from PIL import Image
from rembg import new_session,remove
import sys
a=cv2.imread(sys.argv[1] if len(sys.argv)>1 else 'assets/carta-diamante.jpg');H,W=a.shape[:2];print(W,H)
X0,Y0,X1,Y1=262,462,1488,1432
win=a[Y0:Y1,X0:X1]
S=new_session('isnet-general-use')
m=np.asarray(remove(Image.fromarray(cv2.cvtColor(win,cv2.COLOR_BGR2RGB)),session=S,only_mask=True))
pm=(m>60).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats(pm);k=1+np.argmax(st[1:,4]);pm=(l==k).astype(np.uint8)
poly=np.array([[700-X0,990-Y0],[1052-X0,990-Y0],[1395-X0,1170-Y0],[1395-X0,Y1-Y0],[365-X0,Y1-Y0],[365-X0,1170-Y0]],np.int32)
cv2.fillPoly(pm,[poly],1);cv2.ellipse(pm,(876-X0,800-Y0),(255,320),0,0,360,1,-1)
pm=cv2.dilate(pm,np.ones((25,25),np.uint8))
cv2.imwrite('/tmp/pm.png',pm*255)
w=win.astype(np.float32);h_,w_=pm.shape;cx=(w_-1)/2.0
out=w.copy();filled=np.zeros_like(pm)
# 1) espelho: a quadra é simétrica em relação ao centro da janela
for y in range(h_):
    xs=np.nonzero(pm[y])[0]
    for x in xs:
        xm=int(round(2*cx-x))
        if 0<=xm<w_ and not pm[y,xm]:out[y,x]=w[y,xm];filled[y,x]=1
# 2) o que sobrou (centro): interpolação por linha entre as bordas
rem=(pm&(1-filled)).astype(np.uint8)
for y in range(h_):
    xs=np.nonzero(rem[y])[0]
    if not len(xs):continue
    # agrupa trechos
    segs=np.split(xs,np.where(np.diff(xs)>1)[0]+1)
    for s in segs:
        l_,r_=s[0],s[-1];cl=out[y,max(0,l_-6):l_].mean(0) if l_>0 else None;cr=out[y,r_+1:r_+7].mean(0) if r_<w_-1 else None
        if cl is None:cl=cr
        if cr is None:cr=cl
        t=np.linspace(0,1,r_-l_+1)[:,None];out[y,l_:r_+1]=cl*(1-t)+cr*t
bl=cv2.GaussianBlur(out,(0,0),5);mm=rem.astype(bool);out[mm]=bl[mm]
soft=cv2.GaussianBlur(pm.astype(np.float32),(0,0),2)[...,None];out=w*(1-soft)+out*soft
a2=a.astype(np.float32);a2[Y0:Y1,X0:X1]=out
# bandeira: interior do escudo escuro (a bandeira de cada jogador entra por cima)
hsv=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);fx0,fy0,fx1,fy1=640,60,1110,380
reg=hsv[fy0:fy1,fx0:fx1];g=((reg[...,0]>35)&(reg[...,0]<90)&(reg[...,1]>90)).astype(np.uint8)
rows=np.nonzero(g.sum(1)>40)[0];cols=np.nonzero(g.sum(0)>40)[0];bx0,by0,bx1,by1=fx0+cols.min(),fy0+rows.min(),fx0+cols.max(),fy0+rows.max();print('flag',bx0,by0,bx1,by1)
a2[by0:by1+1,bx0:bx1+1]=np.array([28,24,22],np.float32)
res=np.clip(a2,0,255).astype(np.uint8);cv2.imwrite('dia_frame_full.png',res)
fr=cv2.resize(res,(600,800),interpolation=cv2.INTER_AREA);cv2.imwrite('dia_frame.png',fr)


# ---- peças ----
import cv2,numpy as np
from PIL import Image
P=Image.open('/home/claude/nba-no-bolso/img/pecas.webp').convert('RGBA')
t=np.asarray(P.crop((916,594,916+303,594+273))).copy()
rgb=cv2.cvtColor(t[...,:3],cv2.COLOR_RGBA2RGB) if False else t[...,:3].copy()
hsv=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV).astype(np.int32)
# dourado/marrom -> azul-gelo; fundo escuro -> roxo-azulado (como a moldura Diamante)
hsv[...,0]=np.where(hsv[...,1]>70,(hsv[...,0]+75)%180,(hsv[...,0]+120)%180)
hsv[...,1]=np.clip(hsv[...,1]*0.85,0,255)
v=hsv[...,2];hsv[...,2]=np.clip(np.where(v>150,v*1.08,v),0,255)
rec=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2RGB)
tile=np.dstack([rec,t[...,3]])
# placa esticada para 300x184 e cadeado colado sem distorcer
plate=cv2.resize(tile,(300,184),interpolation=cv2.INTER_AREA)
ys,xs=np.nonzero(tile[60:220,90:215,3]>0)
L=tile[70:205,100:205];h,w=L.shape[:2];sc=0.72;L2=cv2.resize(L,(int(w*sc),int(h*sc)),interpolation=cv2.INTER_AREA)
# só o cadeado: pixels claros/saturados no recorte
lh=cv2.cvtColor(L2[...,:3],cv2.COLOR_RGB2HSV);lm=((lh[...,2]>110)|(lh[...,1]>120)).astype(np.float32)
lm=cv2.GaussianBlur(cv2.morphologyEx(lm,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)),(3,3),0)[...,None]
oy=(184-L2.shape[0])//2;ox=(300-L2.shape[1])//2
reg=plate[oy:oy+L2.shape[0],ox:ox+L2.shape[1]].astype(np.float32)
# limpa o cadeado esticado da placa antes (pinta com a cor média do centro)
ph=cv2.cvtColor(plate[...,:3],cv2.COLOR_RGB2HSV);bm=np.zeros((184,300),np.uint8)
bx=(slice(30,160),slice(95,205));sub=((ph[...,2]>95)|(ph[...,1]>110))[bx];bm[bx]=sub.astype(np.uint8)
bm=cv2.dilate(bm,np.ones((7,7),np.uint8));rgbp=cv2.inpaint(np.ascontiguousarray(plate[...,:3]),bm,6,cv2.INPAINT_TELEA);plate[...,:3]=rgbp
reg=plate[oy:oy+L2.shape[0],ox:ox+L2.shape[1]].astype(np.float32)
reg[...,:3]=reg[...,:3]*(1-lm)+L2[...,:3]*lm
plate[oy:oy+L2.shape[0],ox:ox+L2.shape[1]]=reg.astype(np.uint8)
Image.fromarray(plate,'RGBA').save('dia_tile.png')
