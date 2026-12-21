# Caixas: arte individual (Caixa comum/rara/lendária.jpeg, 2048x2048) recortada sem o nome, em 3 quadrados de 360 px -> img/caixas.webp
# Uso: python3 tools/caixas_arte.py <pasta com c_comum.jpg c_rara.jpg c_lend.jpg> <pasta de saída>
import sys
SRC=sys.argv[1] if len(sys.argv)>1 else 'src'
OUT=sys.argv[2] if len(sys.argv)>2 else 'img'
import numpy as np,cv2
from PIL import Image
from rembg import new_session,remove
S=new_session('isnet-general-use')
out=Image.new('RGBA',(360*3,360))
for k,n in enumerate(['comum','rara','lend']):
    im=Image.open(SRC+'/c_%s.jpg'%n).convert('RGB').crop((0,0,2048,1560))  # tira o nome embaixo
    a=np.asarray(im);B=np.median(a[:80].reshape(-1,3),0)
    m=np.asarray(remove(im,session=S,only_mask=True)).astype(np.float32)/255
    mb=(m>0.45).astype(np.uint8);n_,l,st,_=cv2.connectedComponentsWithStats(mb);i=1+np.argmax(st[1:,4]);x,y,w,h,_=st[i]
    C=a.astype(np.float32);Bf=B.astype(np.float32)
    up=np.clip((C-Bf)/(255-Bf),0,1).max(2);al=np.clip((up-0.06)/0.94,0,1)
    cs,_=cv2.findContours(mb,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);mf=np.zeros_like(mb);cv2.drawContours(mf,[c for c in cs if cv2.contourArea(c)>2000],-1,1,-1)
    mf=cv2.GaussianBlur(cv2.erode(mf,np.ones((3,3),np.uint8)).astype(np.float32),(5,5),0)
    d=np.abs(C-Bf).max(2);mf=mf*np.clip((d-10)/14,0,1)
    A=np.maximum(al,mf);F=np.where(A[...,None]>0.01,(C-(1-A[...,None])*Bf)/np.maximum(A[...,None],1e-3),0);F=np.where(mf[...,None]>0.5,C,F)
    rgba=np.dstack([np.clip(F,0,255),A*255]).astype(np.uint8)
    # quadrado em volta da caixa com folga para o brilho
    cx,cy=x+w//2,y+h//2;sd=int(max(w,h)*1.18)//2
    sq=Image.fromarray(rgba,'RGBA').crop((cx-sd,cy-sd,cx+sd,cy+sd)).resize((360,360),Image.LANCZOS)
    out.paste(sq,(k*360,0));print(n,x,y,w,h)
out.save(OUT+'/caixas.webp',quality=86,method=6);out.save(OUT+'/prev_caixas.png')
pv=Image.new('RGBA',(1080,720),(245,245,247,255));pv.alpha_composite(out,(0,0));d=Image.new('RGBA',(1080,360),(28,28,30,255));d.alpha_composite(out);pv.paste(d,(0,360));pv.convert('RGB').save(OUT+'/prev_caixas_pv.jpg')
