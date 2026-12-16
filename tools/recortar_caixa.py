import numpy as np,cv2
from scipy import ndimage as ndi
from PIL import Image
def cut(img,erase=None):
    img=img.copy()
    if erase:
        for (x0,y0,x1,y1) in erase: img[y0:y1,x0:x1]=255
    d=(255-img.min(axis=2)).astype(int)  # quão longe do branco
    near=d<28
    lab,n=ndi.label(near);edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    a=np.where(np.isin(lab,list(edge)),0,255).astype(np.uint8)
    a=cv2.GaussianBlur(a,(3,3),0)
    rgba=np.dstack([img,a]);ys,xs=np.where(a>20)
    return Image.fromarray(rgba[ys.min():ys.max()+1,xs.min():xs.max()+1])
A=np.array(Image.open('/mnt/user-data/uploads/b371a815-image.png').convert('RGB'))
B=np.array(Image.open('/mnt/user-data/uploads/323a4793-image.png').convert('RGB'));H,W=B.shape[:2];print(A.shape,B.shape)
frames=[cut(A)]
for q,(x,y) in enumerate([(0,0),(W//2,0),(0,H//2),(W//2,H//2)]):
    Q=B[y+8:y+H//2-8,x+8:x+W//2-8]
    frames.append(cut(Q,erase=[(0,0,90,90)]))
S=300;out=Image.new('RGBA',(S*5,S),(0,0,0,0))
for i,f in enumerate(frames):
    f.thumbnail((S-6,S-6),Image.LANCZOS);out.paste(f,(i*S+(S-f.width)//2,S-f.height-3),f)
out.save('img/caixa.webp','WEBP',quality=86,method=6)
prev=Image.new('RGB',out.size,(40,30,25));prev.paste(out,(0,0),out);prev.save('box/prev.png')
import os;print(os.path.getsize('img/caixa.webp'))
