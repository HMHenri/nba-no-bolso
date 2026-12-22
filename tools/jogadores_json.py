# Cadastro de todos os jogadores da história (planilha "Basquete no bolso - jogadores da historia da NBA.xlsx", aba Carreira) -> data/jogadores.json
# Uso: python3 tools/jogadores_json.py <planilha.xlsx> <data/nba.json> <pasta img/32bits> <saída data/jogadores.json>
# Cada jogador: id -> [nome no app, país (código da bandeira ou ''), posição, franquias atuais ('LAL/CHI'), 1ª temporada, última temporada (ano final),
#                    jogos, pontos, rebotes, assistências, situação ('a' no elenco atual, 'r' fora da liga), imagem 32 bits (1 pronta, 0 pendente)]
# id = identificador da Basketball-Reference (separa homônimos); quem só existe na ESPN vira 'espn_<nome>'.
# Imagem: img/32bits/<id>.webp (gerada por tools/plugar_imagens.py); o app usa a imagem quando o valor é 1.
import sys,json,re,unicodedata,os,openpyxl
xl,nbaj,imgdir,out=sys.argv[1:5]
def fnorm(n):
    n=unicodedata.normalize('NFD',str(n or ''));n=''.join(c for c in n if unicodedata.category(c)!='Mn').lower();n=re.sub(r'[^a-z ]','',n);return re.sub(r'\s+',' ',n).strip()
def sid(i):
    i=str(i)
    if i.startswith('ESPN:'):return 'espn_'+re.sub(r'[^a-z0-9]+','_',fnorm(i[5:])).strip('_')
    return re.sub(r'[^a-z0-9]','',i.lower())
# duplicatas conhecidas: linha só-ESPN que é o mesmo jogador de um ID da Basketball-Reference (nome diferente)
MESMO={'ESPN: Ronald Holland II':'hollaro01'}
wb=openpyxl.load_workbook(xl,read_only=True,data_only=True);ws=wb['Carreira'];it=ws.iter_rows(values_only=True);H=next(it)
ix={h:i for i,h in enumerate(H)}
g=lambda r,c:r[ix[c]]
ros=set()
try:
    N=json.load(open(nbaj));CURY=int(str(N.get('temporada','2026-27'))[:4])+1;ros={fnorm(l.split('|')[0]) for l in N['elenco'].strip().split('\n') if l.strip()}
except Exception as e:print('sem elenco',e)
P={};alias={}
CURY=2027
yr=lambda s:int(str(s)[:4])+1 if s and re.match(r'^\d{4}-',str(s)) else 0
rows=[r for r in it if r[0]]
for r in rows:
    i=g(r,'ID (Basketball-Reference)')
    if i in MESMO:alias[MESMO[i]]=r;continue
for r in rows:
    i=g(r,'ID (Basketball-Reference)')
    if i in MESMO:continue
    app=g(r,'Nome no app (com acento)') or g(r,'Jogador')
    if i in alias:app=g(alias[i],'Nome no app (com acento)') or app
    names={fnorm(app),fnorm(g(r,'Jogador'))}
    recente=yr(g(r,'Última temporada'))>=CURY-1  # homônimo antigo (ex. Brandon Williams de 1998) não vira ativo pelo nome
    st='a' if ((names&ros) and recente) or g(r,'No elenco atual (ESPN)')=='Sim' or (i in alias) else 'r'
    k=sid(i);pais=(g(r,'País (código da bandeira)') or (g(alias[i],'País (código da bandeira)') if i in alias else '') or '').strip().lower();pos=(g(r,'Posição') or '').strip();pos='' if pos=='NA' else pos
    fr=g(r,'Franquias atuais') or '';fr='' if str(fr).startswith('(') else str(fr)
    if st=='a':
        cur=g(r,'Time atual (ESPN)') or (g(alias[i],'Time atual (ESPN)') if i in alias else '')
        if cur and cur not in fr.split('/'):fr=(fr+'/'+cur).strip('/')
    num=lambda c:int(round(float(g(r,c) or 0)))
    img=1 if os.path.exists(os.path.join(imgdir,k+'.webp')) else 0
    P[k]=[app,pais,pos,fr,yr(g(r,'Primeira temporada')),yr(g(r,'Última temporada')),num('J'),num('PTS'),num('REB'),num('AST'),st,img]
o={'v':1,'fonte':'Planilha "Basquete no bolso - jogadores da historia da NBA" (Basketball-Reference + ESPN), aba Carreira','img':'img/32bits/{id}.webp',
   'campos':['nome','pais','posicao','franquias','primeira','ultima','jogos','pontos','rebotes','assistencias','situacao','imagem'],'p':P}
json.dump(o,open(out,'w'),ensure_ascii=False,separators=(',',':'))
n=len(P);a=sum(1 for v in P.values() if v[10]=='a');im=sum(v[11] for v in P.values())
print('jogadores',n,'no elenco',a,'fora da liga',n-a,'com país',sum(1 for v in P.values() if v[1]),'imagens prontas',im,'bytes',os.path.getsize(out))
