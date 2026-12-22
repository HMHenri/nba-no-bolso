from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
import os
if not os.path.exists(F):
    import glob;F=glob.glob('/usr/share/fonts/**/*.ttf',recursive=True)[0]
def font(s):return ImageFont.truetype(F,s)
BG=(233,236,239);L=(29,53,87);R=(214,40,57);G=(43,138,62);B=(25,113,194);O=(232,89,12)
def dash(d,a,b,c,w=6,on=28,off=18):
    (x0,y0),(x1,y1)=a,b;import math;dl=math.hypot(x1-x0,y1-y0);n=int(dl//(on+off))+1
    for i in range(n):
        s=i*(on+off)/dl;e=min(1,(i*(on+off)+on)/dl)
        d.line([(x0+(x1-x0)*s,y0+(y1-y0)*s),(x0+(x1-x0)*e,y0+(y1-y0)*e)],fill=c,width=w)
def lab(d,xy,t,c,s=44,anchor='la'):d.text(xy,t,fill=c,font=font(s),anchor=anchor)
# 1) busto 2048x2048; recorte da carta 8:7 = 2048x1792 (y 128..1920)
W=2048;im=Image.new('RGB',(W,W),BG);d=ImageDraw.Draw(im)
y0,y1=128,1920;h=y1-y0
d.rectangle([0,y0,W-1,y1],outline=L,width=10);lab(d,(20,y0-70),'Área usada na carta (8:7) — fora dela pode cortar',L,46)
dash(d,(W/2,y0),(W/2,y1),B);lab(d,(W/2+14,y0+20),'centro',B,40)
for frac,t,c in((0.08,'topo do cabelo (8%)',G),(0.38,'linha dos olhos (38%)',R),(0.63,'queixo (63%)',O),(0.85,'ombros tocam as laterais (85%)',L)):
    y=y0+h*frac;dash(d,(0,y),(W,y),c);lab(d,(24,y-56),t,c,46)
hw=W*0.40;d.ellipse([W/2-hw/2,y0+h*0.08,W/2+hw/2,y0+h*0.63],outline=G,width=8)
lab(d,(W/2,y0+h*0.70),'cabeça ≈ 40% da largura',G,44,'ma')
d.polygon([(W*0.30,y0+h*0.70),(W*0.70,y0+h*0.70),(W,y0+h*0.86),(W,y1),(0,y1),(0,y0+h*0.86)],outline=L,width=6)
lab(d,(W/2,W-90),'Gabarito do busto · 2048×2048 (1:1) · não desenhe estas linhas',L,40,'ma')
im.save('gabarito-busto.png')
# 2) carta 1536x2048 (3:4), zonas do app
W,H=1536,2048;im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
def box(x,y,w,h,t,c,ell=False):
    r=[W*x,H*y,W*(x+w),H*(y+h)]
    (d.ellipse if ell else d.rectangle)(r,outline=c,width=8);lab(d,((r[0]+r[2])/2,(r[1]+r[3])/2),t,c,36,'mm')
d.rectangle([W*.03,H*.025,W*.97,H*.975],outline=L,width=6);lab(d,(W/2,H*.006),'borda da carta (cantos arredondados 4,6%)',L,30,'ma')
box(.095,.046,.155,.116,'escudo\ndo time',B,True);box(.402,.0446,.201,.102,'bandeira',R);box(.745,.056,.16,.082,'posição',O)
box(.15,.198,.70,.415,'',L);lab(d,(W/2,H*.215),'janela da foto: fundo de quadra, SEM jogador',L,36,'ma')
box(.211,.231,.577,.3815,'área do busto (8:7)',G)
box(.135,.659,.73,.0755,'nome (vazio)',B)
for i,t in enumerate(['PTS','REB','AST']):
    x=.135+i*(.73/3+.0)+.006;d.rectangle([W*x,H*.762,W*(x+.73/3-.04),H*.80],outline=O,width=6);lab(d,(W*(x+.73/6-.02),H*.781),t,O,34,'mm')
box(.135,.81,.73,.076,'valores (vazios)',O)
box(.33,.918,.34,.06,'nome da raridade',R)
lab(d,(W/2,H*.9),'',L)
im.save('gabarito-carta.png')
# 3) personagem 1536x2048
im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
dash(d,(W/2,0),(W/2,H),B);lab(d,(W/2+12,20),'centro do corpo',B,40)
for frac,t,c in((0.05,'topo da cabeça/cabelo (5%)',G),(0.30,'queixo (30%) — cabeça grande, estilo jogo',O),(0.56,'cintura (56%)',L),(0.95,'chão: sola do tênis (95%)',R)):
    y=H*frac;dash(d,(0,y),(W,y),c);lab(d,(20,y-52),t,c,42)
d.rectangle([W*.18,H*.05,W*.82,H*.95],outline=L,width=5);lab(d,(W/2,H*.975),'Gabarito do personagem · 1536×2048 (3:4) · uma vista por imagem',L,40,'ma')
im.save('gabarito-personagem.png')
# 4) caixa estática 2048
W=2048;im=Image.new('RGB',(W,W),BG);d=ImageDraw.Draw(im)
dash(d,(W/2,0),(W/2,W),B);dash(d,(0,W*.82),(W,W*.82),R);lab(d,(20,W*.82-56),'base da caixa (82%)',R,46)
d.rectangle([W*.22,W*.36,W*.78,W*.82],outline=G,width=8);lab(d,(W/2,W*.59),'caixa ≈ 56% da largura',G,46,'mm')
dash(d,(0,W*.12),(W,W*.12),O);lab(d,(20,W*.12-56),'espaço livre para brilho e tampa (acima de 12%)',O,44)
lab(d,(W/2,W-80),'Gabarito da caixa · 2048×2048 (1:1) · sem texto/nome na imagem',L,44,'ma')
im.save('gabarito-caixa.png')
# 5) caixa 12 quadros 4096x3072 (4x3 de 1024)
W,H=4096,3072;im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
for k in range(12):
    cx,cy=(k%4)*1024,(k//4)*1024;dash(d,(cx+16,cy+16),(cx+1008,cy+16),L,5);dash(d,(cx+16,cy+1008),(cx+1008,cy+1008),L,5);dash(d,(cx+16,cy+16),(cx+16,cy+1008),L,5);dash(d,(cx+1008,cy+16),(cx+1008,cy+1008),L,5)
    d.rectangle([cx+1024*.22,cy+1024*.36,cx+1024*.78,cy+1024*.82],outline=G,width=6);dash(d,(cx+40,cy+1024*.82),(cx+984,cy+1024*.82),R,4)
    lab(d,(cx+40,cy+36),str(k+1),L,64)
lab(d,(W/2,H-60),'',L)
im.save('gabarito-caixa-12-quadros.png')
for f in os.listdir('.'):
    if f.endswith('.png'):Image.open(f).save(f,optimize=False)
print(os.listdir('.'))
