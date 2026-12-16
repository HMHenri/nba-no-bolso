from PIL import Image
import numpy as np
from names import N,ORDER
def runs(v,minlen):
    out=[];s=None
    for i,x in enumerate(list(v)+[False]):
        if x and s is None:s=i
        if not x and s is not None:
            if i-s>=minlen:out.append((s,i))
            s=None
    return out
def cards(img):
    im=Image.open(f'/mnt/user-data/uploads/{img}-image.png').convert('RGB');A=np.asarray(im).astype(int);H,W=A.shape[:2]
    bg=np.median(A[1100:1300,5:40].reshape(-1,3),axis=0)
    from scipy import ndimage as ndi
    m0=np.abs(A-bg).sum(axis=2)>22
    m=ndi.binary_opening(m0,structure=np.ones((7,7)))
    rowf=m[:,40:W-40].mean(axis=1)
    bands=[b for b in runs(rowf>0.15,150) if b[0]>int(0.09*H)]
    out=[]
    for (y0,y1) in bands:
        h=y1-y0;seg=m[y0+int(h*.45):y0+int(h*.9)]
        colf=seg.mean(axis=0)
        r=runs(colf>0.5,20);cs=[]
        for a in r:
            if cs and a[0]-cs[-1][1]<14: cs[-1]=(cs[-1][0],a[1])
            else: cs.append(a)
        cs=[c for c in cs if c[1]-c[0]>=150]
        out.append((y0,y1,cs))
    # filter by width
    allw=[c[1]-c[0] for b in out for c in b[2]]
    if not allw:return im,[]
    mw=np.median(allw)
    res=[]
    for (y0,y1,cs) in out:
        for (x0,x1) in cs:
            if 0.75*mw<=x1-x0<=1.3*mw: res.append([x0,y0,x1,y1])
    return im,res
if __name__=='__main__':
    for img in ORDER:
        im,b=cards(img);n=len(N[img].split('|'))
        print(img,len(b),n,'OK' if len(b)==n else 'MISMATCH',[(b0[2]-b0[0],b0[3]-b0[1]) for b0 in b[:1]])
