# Remove a marcação tracejada de baixo da mesa (img/mesa.webp), deixando 1 em cima e 3 na fileira do meio.
# Copia o piso da mesma altura um pouco à direita (as tábuas são horizontais) e refaz a linha central.
import sys,numpy as np
from PIL import Image
src,dst=sys.argv[1],sys.argv[2]
im=np.array(Image.open(src).convert('RGB')).astype(np.float32)
x0,x1,y0,y1=736,864,574,724          # caixa da marcação de baixo (com o brilho)
dx=150                                # piso limpo à direita, mesmas linhas
patch=im[y0:y1,x0+dx:x1+dx].copy()
# linha central: colunas da linha tiradas logo abaixo da marcação, repetidas na vertical
lx0,lx1=788,813
ref=im[726:742,lx0:lx1].mean(axis=0)  # perfil médio da faixa da linha
base=im[y0:y1,x0+dx+(lx0-x0):x0+dx+(lx1-x0)].mean(axis=0) # perfil do piso no mesmo lugar do remendo
prof=ref-base
patch[:,lx0-x0:lx1-x0]+=prof[None,:,:]
# borda suave para não aparecer o recorte
h,w=patch.shape[:2];f=10
yy=np.minimum(np.arange(h),np.arange(h)[::-1])[:,None];xx=np.minimum(np.arange(w),np.arange(w)[::-1])[None,:]
a=np.clip(np.minimum(yy,xx)/f,0,1)[...,None]
im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-a)+patch*a
Image.fromarray(np.clip(im,0,255).astype(np.uint8)).save(dst,'WEBP',quality=90,method=6)
