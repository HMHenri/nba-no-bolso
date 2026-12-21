import cv2,numpy as np
L='/mnt/user-data/uploads/NBA no Bolso/imagens/Cartas/'
names=['Comum','Rara','Épica','Lendária']
T=[cv2.imread(L+'Layout completo/'+f+'.jpeg') for f in names]
S=np.stack([t.astype(np.float32) for t in T]);sd=cv2.GaussianBlur(S.std(axis=0).mean(axis=2),(9,9),0)
pm=np.zeros(sd.shape,np.uint8)
X0,Y0,X1,Y1=262,462,1488,1432
pm[Y0:Y1,X0:X1]=(sd[Y0:Y1,X0:X1]<6).astype(np.uint8)
pm=cv2.morphologyEx(pm,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(pm);k=1+np.argmax(st[1:,4]);pm=(lab==k).astype(np.uint8)
pm=cv2.dilate(pm,np.ones((15,15),np.uint8))
ff=pm.copy();h,w=ff.shape;msk=np.zeros((h+2,w+2),np.uint8);cv2.floodFill(ff,msk,(0,0),2);pm[ff!=2]=1
out=[]
for nm,t in zip(names,T):
    a=t.copy().astype(np.float32)
    # cor de fundo por linha, tirada da janela fora do jogador e fora das linhas claras da quadra
    for y in range(Y0,Y1):
        xs=np.nonzero(pm[y,X0:X1])[0]
        if not len(xs):continue
        l=X0+xs.min();r=X0+xs.max()
        def col(x0,x1):
            px=a[y,max(X0,x0):min(X1,x1)]
            if not len(px):return None
            lum=px.mean(axis=1);return np.median(px[lum<=np.percentile(lum,60)],axis=0)
        cl=col(l-40,l-3);cr=col(r+3,r+40)
        if cl is None:cl=cr
        if cr is None:cr=cl
        t=np.linspace(0,1,r-l+1)[:,None];a[y,l:r+1]=cl*(1-t)+cr*t
    # suaviza só dentro da máscara para não deixar riscos horizontais
    bl=cv2.GaussianBlur(a,(0,0),6);mm=pm.astype(bool);a[mm]=bl[mm]
    soft=cv2.GaussianBlur(pm.astype(np.float32),(0,0),3)[...,None]
    blur=cv2.GaussianBlur(a,(0,0),2)
    a=a*(1-soft)+blur*soft
    # bandeira: interior do escudo vira escuro (a bandeira de cada jogador entra por cima)
    fx0,fy0,fx1,fy1=704,104,1056,342
    inner=a[fy0:fy1,fx0:fx1];inner[:]=np.array([28,24,22],np.float32)
    out.append(np.clip(a,0,255).astype(np.uint8))
back=cv2.imread(L+'Layout completo/Costas.jpeg');lock=cv2.imread(L+'Bloqueio/Exemplo de carta bloqueado.jpeg')
FW,FH=600,800
frames=[cv2.resize(x,(FW,FH),interpolation=cv2.INTER_AREA) for x in out+[back,lock]]
sheet=np.hstack(frames)
cv2.imwrite('cartas_sheet.png',sheet)
cv2.imwrite('cartas.webp',sheet,[cv2.IMWRITE_WEBP_QUALITY,82])
import os;print(os.path.getsize('cartas.webp'))
cv2.imwrite('cartas_prev.jpg',cv2.resize(sheet,(1800,400)))
