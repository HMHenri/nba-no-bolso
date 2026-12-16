import numpy as np, cv2, json, sys
from scipy import ndimage as ndi
U='/mnt/user-data/uploads/'
SH=['b3ae883e','d7474641','3d8b2953','78db0fad','4c4842bf','b2ef5563','841985be','5e62eab2']
BL=['d3b07f79','fa8084cd','06006911']
def comps(img):
    bg=np.median(img[5:40,5:40].reshape(-1,3),axis=0)
    d=np.abs(img.astype(int)-bg).max(axis=2)
    m=d>45
    m=ndi.binary_closing(m,iterations=4)
    m=ndi.binary_fill_holes(m)
    lab,n=ndi.label(m)
    out=[]
    for i,sl in enumerate(ndi.find_objects(lab)):
        h=sl[0].stop-sl[0].start;w=sl[1].stop-sl[1].start
        if h>110 and w>110 and h<700 and (sl[0].start>250):
            out.append((sl[0].start,sl[0].stop,sl[1].start,sl[1].stop))
    return out,bg
def rows(bx):
    bx=sorted(bx,key=lambda b:(b[0]+b[1])/2);R=[]
    for b in bx:
        c=(b[0]+b[1])/2
        if R and abs(c-R[-1][0])<120:R[-1][1].append(b)
        else:R.append([c,[b]])
    return [sorted(r[1],key=lambda b:b[2]) for r in R]
def cut(img,bg,b,pad=6):
    y0,y1,x0,x1=b;y0=max(0,y0-pad);x0=max(0,x0-pad);y1=min(img.shape[0],y1+pad);x1=min(img.shape[1],x1+pad)
    c=img[y0:y1,x0:x1].copy()
    d=np.abs(c.astype(int)-bg).max(axis=2)
    near=d<60
    lab,n=ndi.label(near)
    edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bgm=np.isin(lab,list(edge))
    a=np.where(bgm,0,255).astype(np.uint8)
    a=cv2.erode(a,np.ones((2,2),np.uint8))
    a=cv2.GaussianBlur(a,(3,3),0)
    lb,nn=ndi.label(a>20)
    if nn>1:
        sz=ndi.sum(np.ones_like(lb),lb,range(1,nn+1));keep=1+int(np.argmax(sz))
        a=np.where(lb==keep,a,0).astype(np.uint8)
    rgba=np.dstack([c,a])
    ys,xs=np.where(a>20)
    return rgba[ys.min():ys.max()+1,xs.min():xs.max()+1]
res={}
for si,f in enumerate(SH):
    img=cv2.imread(U+f+'-image.png')[:,:,::-1]
    bx,bg=comps(img);R=rows(bx)
    print('sheet',si+1,[len(r) for r in R])
    for ri,r in enumerate(R):
        for vi,b in enumerate(r):
            p=cut(img,bg,b)
            cv2.imwrite(f'sh_{si+1}_{ri}_{vi}.png',cv2.cvtColor(p,cv2.COLOR_RGBA2BGRA))
for si,f in enumerate(BL):
    img=cv2.imread(U+f+'-image.png')[:,:,::-1]
    bx,bg=comps(img);R=rows(bx)
    print('ball',si+1,[len(r) for r in R])
    for ri,r in enumerate(R):
        for vi,b in enumerate(r):
            p=cut(img,bg,b)
            cv2.imwrite(f'bl_{si+1}_{ri}_{vi}.png',cv2.cvtColor(p,cv2.COLOR_RGBA2BGRA))
