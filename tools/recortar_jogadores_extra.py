from PIL import Image,ImageDraw
import numpy as np
k=1752/1659
def cards(img):
    L=[]
    if img=='920c75d0':
        for y in [356,717,1077,1438]:
            for x in [78,386,694,1002,1310]:L.append((x,y,272,'leg'))
        for x in [78,334,590,846,1102,1357]:L.append((x,1798,227,'leg'))
    elif img=='66b761a7':
        for y in [311,685,1058,1432,1806]:
            for x in [92,470,848,1226]:L.append((x,y,342,'cur'))
    else:
        for y in [328,637,946,1255,1564]:
            for x in [72,460,848,1236]:L.append((x,y,352,'cur3'))
        for x in [266,654,1042]:L.append((x,1873,352,'cur3'))
    return L
S=128;faces=[]
for img in ['920c75d0','66b761a7','b94a512e']:
    im=Image.open(f'/mnt/user-data/uploads/{img}-image.png').convert('RGB')
    for (x,y,w,kind) in cards(img):
        X,Y,Wd=x*k,y*k,w*k
        d=ImageDraw.Draw(im)
        if kind=='leg':
            side=0.60*Wd;top=Y-0.05*Wd;cx=X+Wd/2
            for (a,b,sx) in [(0,0.31,0.03),(0.69,1.0,0.97)]:
                c=im.getpixel((int(X+sx*Wd),int(Y+0.42*Wd)))
                d.rectangle((int(X+a*Wd),int(Y+2),int(X+b*Wd),int(Y+0.38*Wd)),fill=c)
            bgc=im.getpixel((int(X+0.5*Wd),int(Y+8)))
        else:
            side=0.56*Wd if kind=='cur' else 0.50*Wd
            top=Y-0.07*Wd;cx=X+Wd/2
            c=im.getpixel((int(X+0.03*Wd),int(Y+0.45*Wd)))
            d.rectangle((int(X+2),int(Y+2),int(X+0.325*Wd),int(Y+0.36*Wd)),fill=c)
            bgc=c
        box=(int(cx-side/2),int(top),int(cx+side/2),int(top+side))
        cr=im.crop(box);A=np.asarray(cr).astype(int)
        # page background (navy) above the card -> card color
        ytop=int(Y-top)+6
        sub=A[:max(ytop,0)]
        m=(sub[...,2]>sub[...,0]+8)&(sub.max(axis=2)<75)
        # also border line rows near card top
        sub[m]=bgc
        A[:max(ytop,0)]=sub
        cr=Image.fromarray(A.astype('uint8'))
        big=cr.resize((S*4,S*4),Image.LANCZOS).convert('RGBA')
        mk=Image.new('L',(S*4,S*4),0);ImageDraw.Draw(mk).ellipse((0,0,S*4-1,S*4-1),fill=255);big.putalpha(mk)
        faces.append(big.resize((S,S),Image.LANCZOS))
print(len(faces))
sheet=Image.new('RGBA',(S*10,S*7),(245,245,247,255))
for i,c in enumerate(faces):sheet.alpha_composite(c,((i%10)*S,(i//10)*S))
sheet.save('new_light.png')
import pickle;pickle.dump([f.tobytes() for f in faces],open('faces.pkl','wb'))
