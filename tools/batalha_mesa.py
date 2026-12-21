import numpy as np,cv2
A=cv2.imread('/mnt/user-data/uploads/56c19a47-image.png');H,W=A.shape[:2];k=2720/2576
R=lambda x0,y0,x1,y1:[int(v*k) for v in (x0,y0,x1,y1)]
B=A.astype(np.float32).copy()
def fillH(b):  # interpola cada linha entre a coluna à esquerda e a da direita
    x0,y0,x1,y1=b;L=B[y0:y1,x0-1:x0].copy();Rr=B[y0:y1,x1:x1+1].copy();t=np.linspace(0,1,x1-x0)[None,:,None];B[y0:y1,x0:x1]=L*(1-t)+Rr*t
def fillV(b,top=True):
    x0,y0,x1,y1=b
    if y0==0:B[0:y1,x0:x1]=B[y1:y1+1,x0:x1];return
    T=B[y0-1:y0,x0:x1].copy();Bo=B[y1:y1+1,x0:x1].copy();t=np.linspace(0,1,y1-y0)[:,None,None];B[y0:y1,x0:x1]=T*(1-t)+Bo*t
def noise(b,s=4):
    x0,y0,x1,y1=b;B[y0:y1,x0:x1]+=np.random.normal(0,s,(y1-y0,x1-x0,1))
def mirror(b,f=10):
    x0,y0,x1,y1=b;src=A[y0:y1,W-x1:W-x0][:,::-1].astype(np.float32);h,w=y1-y0,x1-x0;m=np.zeros((h,w),np.float32);m[f:h-f,f:w-f]=1;m=cv2.GaussianBlur(m,(0,0),f/2)[...,None];B[y0:y1,x0:x1]=src*m+B[y0:y1,x0:x1]*(1-m)
pad=lambda b,p:[b[0]-p,max(0,b[1]-p),b[2]+p,min(H,b[3]+p)]
fillV(pad(R(1060,0,1512,60),6))            # faixa RODADA (chão)
fillH(pad(R(1128,70,1450,152),6));noise(pad(R(1128,70,1450,152),6),2)   # JOGADOR 3 (moldura)
fillV(pad(R(2324,28,2550,138),6))          # SAIR (chão)
fillH(pad(R(1144,1312,1432,1426),6));noise(pad(R(1144,1312,1432,1426),6),2)  # VOCÊ
fillV(pad(R(42,682,364,768),6));fillV(pad(R(2220,682,2544,768),6))      # JOGADOR 4 / 2
mirror(pad(R(522,855,722,1040),10));mirror(pad(R(1808,438,2004,568),10));mirror(pad(R(1558,928,1748,1122),10))
# fichas do topo: interpola por colunas (faixas horizontais) e refaz a linha central
b=pad(R(1118,172,1494,412),6);fillH(b);noise(b,3)
col=A[:,W//2-60].astype(int);x0,y0,x1,y1=b
# linha central branca: copia as colunas centrais logo abaixo da região, para cima até a linha de fundo
cx=W//2;band=A[y1+5:y1+6,cx-8:cx+8].astype(np.float32)
for y in range(y0,y1):
    # só na quadra (abaixo da linha de fundo branca)
    if y>int(330*k)+4:B[y,cx-8:cx+8]=band
C=np.clip(B,0,255).astype(np.uint8)
cv2.imwrite('mesa_limpa.png',C);cv2.imwrite('stage1s.png',cv2.resize(C,(1360,765)))
from PIL import Image
Image.fromarray(cv2.cvtColor(cv2.resize(C,(1600,900),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)).save('mesa.webp',quality=82,method=6)
