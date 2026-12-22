# Carta Vintage: moldura e peça com cadeado a partir das imagens do usuário (pasta imagens/Cartas, 1752x2336).
# Uso: python3 tools/cartas_vintage.py <Vintage.jpeg> <Vintage - Exemplo da carta com 8 de 8 bloqueado.jpeg> <pasta de saída>
# Saída: carta-vintage.webp (600x800, bandeira de exemplo tirada, margem marrom transparente) e peca-vintage.webp (300x200, cadeado sem distorcer).
import sys,cv2,numpy as np
from PIL import Image
fr,lk,OUT=sys.argv[1],sys.argv[2],sys.argv[3]
a=cv2.imread(fr)
# bandeira de exemplo -> interior escuro do escudo (a bandeira de cada jogador entra por cima)
hsv=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);fx0,fy0,fx1,fy1=600,60,1160,420
g=((hsv[fy0:fy1,fx0:fx1,0]>35)&(hsv[fy0:fy1,fx0:fx1,0]<90)&(hsv[fy0:fy1,fx0:fx1,1]>90)).astype(np.uint8)
rows=np.nonzero(g.sum(1)>40)[0];cols=np.nonzero(g.sum(0)>40)[0];bx0,by0,bx1,by1=fx0+cols.min(),fy0+rows.min(),fx0+cols.max(),fy0+rows.max()
a[by0-2:by1+3,bx0-2:bx1+3]=(24,22,26)
# margem marrom fora da borda -> transparente (preenchimento a partir das bordas da imagem)
bg=np.median(np.concatenate([a[:12].reshape(-1,3),a[-12:].reshape(-1,3)]),0)
d=np.abs(a.astype(np.int16)-bg.astype(np.int16)).max(2)
near=(d<16).astype(np.uint8);H,W=near.shape;ff=np.zeros((H+2,W+2),np.uint8);m=near.copy()
for p in [(0,0),(W-1,0),(0,H-1),(W-1,H-1),(W//2,0),(W//2,H-1),(0,H//2),(W-1,H//2)]:
    if m[p[1],p[0]]==1:cv2.floodFill(m,ff,p,2)
al=np.where(m==2,0,255).astype(np.uint8);al=cv2.GaussianBlur(al,(5,5),0)
rgba=np.dstack([cv2.cvtColor(a,cv2.COLOR_BGR2RGB),al])
Image.fromarray(rgba,'RGBA').resize((600,800),Image.LANCZOS).save(OUT+'/carta-vintage.webp',quality=88,method=6)
# peça: célula de cima à esquerda do exemplo de bloqueio
b=cv2.cvtColor(cv2.imread(lk),cv2.COLOR_BGR2RGB);cell=b[132:592,50:868].copy();ch,cw=cell.shape[:2]
plate=cv2.resize(cell,(300,200),interpolation=cv2.INTER_AREA)
# cadeado: recorte no centro da célula, reduzido sem distorcer
px0,py0,px1,py1=330,110,510,325;L=cell[py0:py1,px0:px1];sc=200/ch;L2=cv2.resize(L,(int(L.shape[1]*sc),int(L.shape[0]*sc)),interpolation=cv2.INTER_AREA)
lh=cv2.cvtColor(L2,cv2.COLOR_RGB2HSV);lm=((lh[...,1]>90)&(lh[...,2]>95)).astype(np.uint8)
lm=cv2.morphologyEx(lm,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8));n,l,st,_=cv2.connectedComponentsWithStats(lm);k=1+np.argmax(st[1:,4]);lm=(l==k).astype(np.uint8)
lm=cv2.dilate(lm,np.ones((3,3),np.uint8));lmf=cv2.GaussianBlur(lm.astype(np.float32),(3,3),0)[...,None]
# tira o cadeado esticado da placa
ph=cv2.cvtColor(plate,cv2.COLOR_RGB2HSV);bm=np.zeros((200,300),np.uint8);sl=(slice(35,165),slice(105,200))
bm[sl]=((ph[...,1]>90)&(ph[...,2]>95))[sl].astype(np.uint8);bm=cv2.dilate(bm,np.ones((7,7),np.uint8));plate=cv2.inpaint(plate,bm,6,cv2.INPAINT_TELEA)
cx=int(((px0+px1)/2)/cw*300);cy=int(((py0+py1)/2)/ch*200);oy=cy-L2.shape[0]//2;ox=cx-L2.shape[1]//2
reg=plate[oy:oy+L2.shape[0],ox:ox+L2.shape[1]].astype(np.float32);reg=reg*(1-lmf)+L2*lmf;plate[oy:oy+L2.shape[0],ox:ox+L2.shape[1]]=reg.astype(np.uint8)
Image.fromarray(plate).save(OUT+'/peca-vintage.webp',quality=88,method=6)
print('ok bandeira',bx0,by0,bx1,by1,'fundo',bg)
