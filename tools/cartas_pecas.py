import cv2,numpy as np,json
L='/mnt/user-data/uploads/NBA no Bolso/imagens/Cartas/Bloqueio/'
EX=['Comum - Exemplo da carta com 1 de 3 bloqueado','Rara - Exemplo da carta com 1 de 4 bloqueado','Épico - Exemplo da carta com 1 de 5 bloqueado','Lendário - Exemplo da carta com 1 de 6 bloqueado']
H,W=2336,1752;yy,xx=np.mgrid[0:H,0:W]
yt=np.load('comum_top.npy');YT=yt[xx]
inx=(xx>=74)&(xx<=1678)
P={0:[inx&(yy>=YT+22)&(yy<YT+794), inx&(yy>=YT+794)&(yy<=2230)],
   1:[(xx>=870)&(yy<1190),(xx<882)&(yy>=1178),(xx>=870)&(yy>=1178)],
   2:[(xx>=862)&(yy<1168),(xx<628)&(yy>=1152),(xx>=612)&(xx<1133)&(yy>=1152),(xx>=1117)&(yy>=1152)],
   3:[(xx>=868)&(yy<790),(xx<884)&(yy>=772)&(yy<1566),(xx>=868)&(yy>=772)&(yy<1566),(xx<884)&(yy>=1548),(xx>=868)&(yy>=1548)]}
s=600/W;FW,FH=600,800
pieces=[];meta={}
for r in range(4):
    E=cv2.imread(L+EX[r]+'.jpeg');meta[r]=[]
    for m in P[r]:
        a=np.dstack([E,(m*255).astype(np.uint8)])
        a=cv2.resize(a,(FW,FH),interpolation=cv2.INTER_AREA)
        ys,xs=np.nonzero(a[...,3]>8);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
        pieces.append(a[y0:y1,x0:x1]);meta[r].append([int(x0),int(y0),int(x1-x0),int(y1-y0)])
# empacota em linhas
rowW=2400;x=y=rh=0;pos=[]
for p in pieces:
    h,w=p.shape[:2]
    if x+w>rowW:x=0;y+=rh;rh=0
    pos.append((x,y));x+=w;rh=max(rh,h)
sheet=np.zeros((y+rh,rowW,4),np.uint8)
for p,(px,py) in zip(pieces,pos):sheet[py:py+p.shape[0],px:px+p.shape[1]]=p
cv2.imwrite('pecas.webp',sheet,[cv2.IMWRITE_WEBP_QUALITY,80])
i=0;out={}
for r in range(4):
    out[r]=[]
    for (dx,dy,w,h) in meta[r]:out[r].append([pos[i][0],pos[i][1],w,h,dx,dy]);i+=1
json.dump({'W':rowW,'H':y+rh,'P':out},open('pecas.json','w'))
import os;print(os.path.getsize('pecas.webp'),sheet.shape)
# prévia: Rara com 2 de 4 e Lendária com 3 de 6 por cima dos modelos limpos
T=cv2.imread('cartas_sheet.png')
def comp(r,k):
    base=T[:,r*600:(r+1)*600].copy().astype(np.float32)
    for j in range(k,len(out[r])+1):
        if j-1<k-1:continue
    for j,(sx,sy,w,h,dx,dy) in enumerate(out[r]):
        if j+2<=k:continue
        p=sheet[sy:sy+h,sx:sx+w].astype(np.float32);al=p[...,3:4]/255
        base[dy:dy+h,dx:dx+w]=base[dy:dy+h,dx:dx+w]*(1-al)+p[...,:3]*al
    return base.astype(np.uint8)
cv2.imwrite('pecas_prev.jpg',cv2.hconcat([comp(0,1),comp(0,2),comp(1,2),comp(2,3),comp(3,4)]))
