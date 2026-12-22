# Pluga as imagens 32 bits dos jogadores no app.
# Uso: python3 tools/plugar_imagens.py <pasta com as imagens> [img/32bits] [data/jogadores.json]
# Aceita: busto_<ID>.png, <ID>.png (ou .jpg/.webp), ID = identificador da planilha (ex. jordami01; só ESPN: espn_<nome>).
#         Se o nome do arquivo não for um ID, tenta pelo nome do jogador (ex. "Michael Jordan.png"), desde que só um jogador tenha esse nome.
# Fundo: transparente, ou magenta #FF00FF / verde #00FF00 do guia 32 bits (vira transparente).
# Saída: img/32bits/<ID>.webp (256x256; reduz por vizinho mais próximo quando o tamanho é múltiplo de 256, para manter o pixel)
#        e data/jogadores.json com imagem = 1 nesses IDs (e "iv" novo, para o navegador buscar as imagens novas).
import sys,os,re,json,unicodedata
import numpy as np
from PIL import Image
src=sys.argv[1];dst=sys.argv[2] if len(sys.argv)>2 else 'img/32bits';jj=sys.argv[3] if len(sys.argv)>3 else 'data/jogadores.json'
os.makedirs(dst,exist_ok=True)
def fnorm(n):
    n=unicodedata.normalize('NFD',str(n or ''));n=''.join(c for c in n if unicodedata.category(c)!='Mn').lower();n=re.sub(r'[^a-z ]','',n);return re.sub(r'\s+',' ',n).strip()
J=json.load(open(jj,encoding='utf-8'));P=J['p']
byname={}
for i,v in P.items():byname.setdefault(fnorm(v[0]),[]).append(i)
ok=[];nada=[];dup=[]
for f in sorted(os.listdir(src)):
    b,ext=os.path.splitext(f)
    if ext.lower() not in ('.png','.jpg','.jpeg','.webp'):continue
    k=re.sub(r'^busto[_-]','',b,flags=re.I).strip()
    i=k.lower() if k.lower() in P else None
    if not i:
        c=byname.get(fnorm(k),[])
        if len(c)==1:i=c[0]
        elif len(c)>1:dup.append((f,c));continue
    if not i:nada.append(f);continue
    im=Image.open(os.path.join(src,f)).convert('RGBA');a=np.array(im)
    rgb=a[...,:3].astype(int)
    for key in ((255,0,255),(0,255,0)):
        d=np.abs(rgb-np.array(key)).max(2);a[...,3]=np.where(d<40,0,a[...,3])
    im=Image.fromarray(a,'RGBA')
    w,h=im.size;s=min(w,h);im=im.crop(((w-s)//2,(h-s)//2,(w-s)//2+s,(h-s)//2+s))
    im=im.resize((256,256),Image.NEAREST if s%256==0 else Image.LANCZOS)
    im.save(os.path.join(dst,i+'.webp'),quality=88,method=6);P[i][11]=1;ok.append(i)
for i in P:
    if not os.path.exists(os.path.join(dst,i+'.webp')):P[i][11]=0
J['iv']=int(J.get('iv',1))+1 if ok else J.get('iv',1)
json.dump(J,open(jj,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('plugadas',len(ok),'| sem jogador',len(nada),nada[:10],'| nome com homônimos (use o ID)',dup[:5])
print('prontas no total',sum(v[11] for v in P.values()),'de',len(P))
