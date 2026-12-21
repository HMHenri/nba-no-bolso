# Batalha: mãos dos adversários com 5 a 14 cartas ("Jogador 2/3/4 - Mãos com cada quantidade de cartas.jpeg", 2720x1530)
# Saída: maos_t.webp (3º, em cima), maos_r.webp (2º, direita), maos_l.webp (4º, esquerda): 10 quadros cada, de 5 a 14 cartas.
# Uso: python3 tools/batalha_maos_adv.py <pasta com j2.jpg j3.jpg j4.jpg> <pasta de saída>
import sys
SRC=sys.argv[1] if len(sys.argv)>1 else 'src'
OUT=sys.argv[2] if len(sys.argv)>2 else 'img'
import numpy as np,cv2,json
from PIL import Image
from rembg import new_session,remove
S=new_session('isnet-general-use')
CX=[(73,549),(597,1073),(1121,1597),(1645,2121),(2170,2645)];RY=[(289,767),(913,1390)]
def cells(f):
    a=np.asarray(Image.open(f).convert('RGB'));return a,[a[r[0]+5:r[1]-4,c[0]+5:c[1]-4] for r in RY for c in CX]
def cut(cell,B):
    C=cell.astype(np.float32);Bf=np.array(B,np.float32)
    m=np.asarray(remove(Image.fromarray(cell),session=S,only_mask=True)).astype(np.float32)/255
    d=np.abs(C-Bf).max(2)
    col=cv2.morphologyEx((d>24).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    mb=((m>0.45)|(col>0)).astype(np.uint8);mb=cv2.morphologyEx(mb,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    n_,l,st,_=cv2.connectedComponentsWithStats(mb);mf=np.isin(l,[i for i in range(1,n_) if st[i,4]>800]).astype(np.uint8)
    inv=(1-mf).astype(np.uint8);n2,l2,st2,_=cv2.connectedComponentsWithStats(inv)
    for i in range(1,n2):
        x,y,w_,h_,ar=st2[i]
        if ar<900:mf[l2==i]=1
    nb=(d<11).astype(np.uint8);n3,l3,st3,_=cv2.connectedComponentsWithStats(nb)
    big=np.isin(l3,[i for i in range(1,n3) if st3[i,4]>700]);big=cv2.erode(big.astype(np.uint8),np.ones((3,3),np.uint8))>0
    mf[big]=0
    mf=cv2.GaussianBlur(cv2.dilate(mf,np.ones((3,3),np.uint8)).astype(np.float32),(3,3),0)
    return np.dstack([C,mf*255]).astype(np.uint8)
REG={'j3':lambda h,w:(h-90,h,0,w),'j2':lambda h,w:(0,h,w-70,w),'j4':lambda h,w:(0,h,0,70)}
res={}
sheet=None;OUT=280
for row,(j,p) in enumerate([('j3','t'),('j2','r'),('j4','l')]):
    a,C=cells(SRC+'/%s.jpg'%j);B=np.median(a[1440:1520].reshape(-1,3),0)
    h,w=C[0].shape[:2];y0,y1,x0,x1=REG[j](h,w)
    G=[cv2.cvtColor(c,cv2.COLOR_RGB2GRAY) for c in C]
    sh=[]
    for k in range(10):
        # cuff band alignment vs frame 0 (search +-12 px)
        T=G[0][y0+12 if y0 else 12:y1-12,x0+12:x1-12];r=cv2.matchTemplate(G[k],T,cv2.TM_CCOEFF_NORMED);_,mv,_,ml=cv2.minMaxLoc(r)
        sh.append((ml[0]-(x0+12),ml[1]-(y0+12 if y0 else 12),round(mv,3)))
    if j=='j4':sh=[(0,0,1)]+[(x-sh[1][0],y-sh[1][1],v) for x,y,v in sh[1:]]
    print(j,sh)
    fr=[]
    for k in range(10):
        dx,dy,_=sh[k];M=np.float32([[1,0,-dx],[0,1,-dy]])
        rgba=cut(C[k],B);rgba=cv2.warpAffine(rgba,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
        fr.append(rgba)
    al=np.max([f[...,3] for f in fr],0);ys,xs=np.where(al>20);bb=(int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1)
    # cuffs touch the cell edge: extend bbox to that edge
    if j=='j3':bb=(bb[0],bb[1],bb[2],h)
    if j=='j2':bb=(bb[0],bb[1],w,bb[3])
    if j=='j4':bb=(0,bb[1],bb[2],bb[3])
    bw,bh=bb[2]-bb[0],bb[3]-bb[1];sc=OUT/max(bw,bh);ow,oh=round(bw*sc),round(bh*sc)
    res[p]={'w':ow,'h':oh,'bb':bb,'cell':[w,h]}
    imgs=[Image.fromarray(f[bb[1]:bb[3],bb[0]:bb[2]],'RGBA').resize((ow,oh),Image.LANCZOS) for f in fr]
    s=Image.new('RGBA',(ow*10,oh));[s.paste(im,(i*ow,0)) for i,im in enumerate(imgs)]
    s.save(OUT+'/maos_%s.webp'%p,quality=84,method=6);s.save(OUT+'/prev_maos_%s.png'%p)
json.dump(res,open(OUT+'/maos.json','w'));print(res)
