import numpy as np,re,ast,sys
from PIL import Image
from rembg import remove,new_session
from scipy import ndimage as nd
S=new_session('isnet-general-use')
F=ast.literal_eval(re.search(r'FACE_ORD=(\[.*?\]);',open('/home/claude/nba-no-bolso/index.html').read(),re.S).group(1))
def cut(img,box,band=0.30):
    A=Image.open(img).convert('RGB');x0,y0,x1,y1=box;w=x1-x0;h=y1-y0
    R=np.asarray(A.crop((x0,y0,x1,y0+int(.76*h)))).copy();rh=R.shape[0]
    AL=np.asarray(remove(Image.fromarray(R),session=S,only_mask=True)).astype(float)/255
    AL[:int(.55*rh),:int(band*w)]=0;AL[:int(.03*rh)]=0
    m=AL>0.3;lab,n=nd.label(m);sz=nd.sum(m,lab,range(1,n+1));mk=lab==(sz.argmax()+1)
    ys,xs=np.nonzero(mk);top=ys.min();H=ys.max()-top
    rows=[np.nonzero(mk[r])[0] for r in range(top,top+int(.45*H))]
    q=[r for r in rows[len(rows)//4:len(rows)//2+1] if len(r)]
    hw=np.median([r.max()-r.min() for r in q]);hx=np.mean([(r.max()+r.min())/2 for r in rows[:len(rows)//2] if len(r)])
    CW,CH=160,142;Wc=hw/0.36;Hc=Wc*CH/CW;tp=top-0.06*Hc;lf=hx-Wc/2
    al=np.where(nd.binary_dilation(mk,iterations=2),np.clip((AL-0.08)/0.35,0,1),0)
    im=Image.fromarray(np.dstack([R,(al*255).astype(np.uint8)]),'RGBA')
    out=Image.new('RGBA',(int(Wc),int(Hc)),(0,0,0,0));out.paste(im,(int(-lf),int(-tp)),im);return out.resize((CW,CH),Image.LANCZOS)
JOBS=[('Gary Trent Jr.','/mnt/user-data/uploads/c28b7fa6-image.png',[685,1637,1064,1946]),('Caris LeVert','/mnt/user-data/uploads/c28b7fa6-image.png',[1301,1637,1680,1946])]
M=Image.open(sys.argv[1]).convert('RGBA');CW,CH=160,142;o=Image.new('RGBA',(len(JOBS)*170,150),(40,110,60,255))
for j,(nm,img,box) in enumerate(JOBS):
    t=cut(img,box);i=F.index(nm);p=((i%23)*CW,(i//23)*CH)
    M.paste(Image.new('RGBA',(CW,CH),(0,0,0,0)),p);M.alpha_composite(t,p);o.alpha_composite(t,(j*170+5,4))
M.save(sys.argv[2]);o.save('man.png')
