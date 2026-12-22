# Planilha histórica da NBA (Basketball-Reference, github.com/sumitrodatta/bball-reference-datasets clonado em bbr/) + dados do app (data/nba.json, data/historico.json, FACE_ORD).
# Uso, na raiz do repositório: git clone --depth 1 https://github.com/sumitrodatta/bball-reference-datasets bbr && python3 tools/planilha_historica.py
import csv,json,re,unicodedata,collections
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter
from openpyxl.comments import Comment
D='bbr/Data/';R='./'
def hk(n):return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',str(n)).lower())
FRANQ={'ATL':'ATL','STL':'ATL','MLH':'ATL','TRI':'ATL','BOS':'BOS','BRK':'BKN','NJN':'BKN','NYN':'BKN','CHO':'CHA','CHA':'CHA','CHH':'CHA','CHI':'CHI','CLE':'CLE','DAL':'DAL','DEN':'DEN','DET':'DET','FTW':'DET','GSW':'GSW','SFW':'GSW','PHW':'GSW','HOU':'HOU','SDR':'HOU','IND':'IND','LAC':'LAC','SDC':'LAC','BUF':'LAC','LAL':'LAL','MNL':'LAL','MEM':'MEM','VAN':'MEM','MIA':'MIA','MIL':'MIL','MIN':'MIN','NOP':'NOP','NOH':'NOP','NOK':'NOP','NYK':'NYK','OKC':'OKC','SEA':'OKC','ORL':'ORL','PHI':'PHI','SYR':'PHI','PHO':'PHX','POR':'POR','SAC':'SAC','KCK':'SAC','KCO':'SAC','CIN':'SAC','ROC':'SAC','SAS':'SAS','TOR':'TOR','UTA':'UTA','NOJ':'UTA','WAS':'WAS','WSB':'WAS','CAP':'WAS','BAL':'WAS','CHZ':'WAS','CHP':'WAS'}
# times por temporada
TN={}
for x in csv.DictReader(open(D+'Team Abbrev.csv')):
    if x['lg'] in('NBA','BAA'):TN[(int(x['season']),x['abbreviation'])]=x['team']
INFO={x['player_id']:x for x in csv.DictReader(open(D+'Player Career Info.csv'))}
rows=[x for x in csv.DictReader(open(D+'Player Totals.csv')) if x['lg'] in('NBA','BAA')]
ULT=max(int(x['season']) for x in rows)
na=lambda v:v in('','NA')
trade=collections.defaultdict(bool)
for x in rows:
    if re.match(r'^\dTM$|^TOT$',x['team']):trade[(x['player_id'],x['season'])]=True
seas=[x for x in rows if not re.match(r'^\dTM$|^TOT$',x['team'])]
# ordem: jogador (pela 1ª temporada e nome), temporada, ordem do arquivo
first={};
for x in seas:
    y=int(x['season']);pid=x['player_id'];first[pid]=min(first.get(pid,9999),y)
idx={id(x):i for i,x in enumerate(seas)}
seas.sort(key=lambda x:(first[x['player_id']],x['player'],x['player_id'],int(x['season']),idx[id(x)]))
# app: elenco atual (ESPN), países (historico.json, ESPN), desenhos (FACE_ORD)
EL={}
for ln in json.load(open(R+'data/nba.json'))['elenco'].split('\n'):
    f=ln.split('|')
    if len(f)>=8:EL[hk(f[0])]={'n':f[0],'t':f[1],'pos':f[2],'gp':int(f[3] or 0),'ppg':float(f[4] or 0),'pts':int(f[5] or 0),'rpg':float(f[6] or 0),'apg':float(f[7] or 0)}
L=sorted([v for v in EL.values() if v['gp']>=1],key=lambda v:(-(v['gp']>=3),-v['ppg']));n=len(L);import math
RN=['Comum','Rara','Épica','Lendária']
for i,v in enumerate(L):v['r']=0 if v['gp']<3 else 3 if i<math.ceil(n*.02) else 2 if i<math.ceil(n*.10) else 1 if i<math.ceil(n*.30) else 0
HIST=json.load(open(R+'data/historico.json'))['p']
CTRY={k:v.get('c','') for k,v in HIST.items()}
idx_html=open(R+'index.html').read()
PAISN=dict(re.findall(r"'?([a-z-]+)'?:'([^']+)'",re.search(r"const PAISN=\{(.*?)\};",idx_html).group(1)))
FACE=[a or b for a,b in re.findall(r"'((?:[^'\\]|\\.)*)'|\"([^\"]*)\"",re.search(r"const FACE_ORD=\[(.*?)\];",idx_html,re.S).group(1))]
FACE=[f.replace("\\'","'") for f in FACE];FACEK={hk(f):f for f in FACE}
# carreira
C=collections.OrderedDict()
for x in seas:
    pid=x['player_id'];c=C.setdefault(pid,{'n':x['player'],'ys':set(),'tm':[],'fr':[],'pos':'','inc':set()})
    c['ys'].add(int(x['season']));c['pos']=x['pos'] if x['pos'] not in('','NA') else c['pos']
    if x['team'] not in c['tm']:c['tm'].append(x['team'])
    fr=FRANQ.get(x['team']);
    if fr and fr not in c['fr']:c['fr'].append(fr)
    for k,lb in(('mp','minutos'),('trb','rebotes'),('ast','assistências'),('stl','roubos'),('blk','tocos'),('tov','erros')):
        if na(x[k]):c['inc'].add(lb)
# homônimos: nome -> ids
byname=collections.defaultdict(list)
for pid,c in C.items():byname[hk(c['n'])].append(pid)
SUF=re.compile(r'(jr|sr|ii|iii|iv)$')
byname2=collections.defaultdict(list)
for pid,c in C.items():byname2[SUF.sub('',hk(c['n']))].append(pid)
def pick(k,prefer_active):
    ids=byname.get(k,[]) or byname2.get(SUF.sub('',k),[]);
    if not ids:return None
    if prefer_active:
        a=[i for i in ids if ULT in C[i]['ys']]
        if a:return a[0]
    return max(ids,key=lambda i:len(C[i]['ys']))
act_el={};
for k,v in EL.items():
    pid=pick(k,True)
    if pid:act_el[pid]=v
face_of={};
for k,f in FACEK.items():
    pid=pick(k,True)
    if pid:face_of[pid]=f
ctry_of={};
for k,c in CTRY.items():
    pid=pick(k,True)
    if pid and c:ctry_of[pid]=c
miss=[v['n'] for k,v in EL.items() if v['gp']>=1 and not pick(k,True)];print('sem par',miss);print('jogadores',len(C),'linhas',len(seas),'elenco casado',len(act_el),'/',len([v for v in EL.values() if v['gp']>=1]),'desenhos',len(face_of),'/',len(FACE),'países',len(ctry_of))
# ---------- planilha ----------
wb=Workbook();F='Arial'
H=Font(name=F,bold=True,color='FFFFFF');HF=PatternFill('solid',fgColor='1D3557');YF=PatternFill('solid',fgColor='FFF3BF');BF=Font(name=F,size=10)
def head(ws,cols,widths,fill_cols=()):
    for i,(c,w) in enumerate(zip(cols,widths),1):
        cell=ws.cell(1,i,c);cell.font=H if c not in fill_cols else Font(name=F,bold=True,color='000000');cell.fill=HF if c not in fill_cols else PatternFill('solid',fgColor='FFD43B');cell.alignment=Alignment(wrap_text=True,vertical='center')
        ws.column_dimensions[get_column_letter(i)].width=w
    ws.row_dimensions[1].height=42;ws.freeze_panes='C2'
lei=wb.active;lei.title='Leia-me'
# Temporadas
ts=wb.create_sheet('Temporadas')
TC=['ID (Basketball-Reference)','Jogador','Temporada','Ano final','Liga','Time (sigla da época)','Time naquela temporada','Franquia atual','Trocado na temporada','Idade','Posição','J','Titular','Minutos','PTS','REB','AST','Roubos','Tocos','PTS/J','REB/J','AST/J','PTS acumulados na carreira','REB acumulados','AST acumulados','* Não registrado']
head(ts,TC,[16,24,10,8,6,10,26,10,10,7,8,6,7,9,8,8,8,8,8,8,8,8,12,10,10,22])
r=2;N=len(seas)
for x in seas:
    y=int(x['season']);inc=[lb for k,lb in(('mp','min'),('trb','reb'),('ast','ast'),('stl','rou'),('blk','toc')) if na(x[k])]
    val=lambda k:('*' if na(x[k]) else int(float(x[k])))
    fr=FRANQ.get(x['team'],'')
    ts.append([x['player_id'],x['player'],f"{y-1}-{str(y)[2:]}",y,x['lg'],x['team'],TN.get((y,x['team']),''),fr or '(extinta)','Sim' if trade[(x['player_id'],x['season'])] else '',
               int(x['age']) if not na(x['age']) else '',x['pos'] if not na(x['pos']) else '',val('g'),val('gs'),val('mp'),val('pts'),val('trb'),val('ast'),val('stl'),val('blk'),
               f'=IF(AND(ISNUMBER(O{r}),L{r}>0),ROUND(O{r}/L{r},1),"*")',f'=IF(AND(ISNUMBER(P{r}),L{r}>0),ROUND(P{r}/L{r},1),"*")',f'=IF(AND(ISNUMBER(Q{r}),L{r}>0),ROUND(Q{r}/L{r},1),"*")',
               f'=IF($A{r}=$A{r-1},W{r-1},0)+N(O{r})' if r>2 else f'=N(O{r})',f'=IF($A{r}=$A{r-1},X{r-1},0)+N(P{r})' if r>2 else f'=N(P{r})',f'=IF($A{r}=$A{r-1},Y{r-1},0)+N(Q{r})' if r>2 else f'=N(Q{r})',
               ', '.join(inc)])
    r+=1
last=r-1
for row in ts.iter_rows(min_row=2,max_row=last):
    for c in row:c.font=BF
for col in 'TUV':
    for i in range(2,last+1):ts[f'{col}{i}'].number_format='0.0'
for col in 'NOPQWXY':
    for i in range(2,last+1):ts[f'{col}{i}'].number_format='#,##0'
ts.auto_filter.ref=f'A1:{get_column_letter(len(TC))}{last}'
# Carreira
cs=wb.create_sheet('Carreira',1)
CC=['ID (Basketball-Reference)','Jogador','Nome no app (com acento)','País (código da bandeira)','País','Fonte do país','Posição','Nascimento','Altura (cm)','Hall da Fama','Primeira temporada','Última temporada','Temporadas','Situação','Times na época (siglas)','Franquias atuais','J','PTS','REB','AST','PTS/J','REB/J','AST/J','* Não registrado em alguma temporada','No elenco atual (ESPN)','Time atual (ESPN)','Carta da temporada (raridade)','Carta 💎 Diamante','Desenho no app (img/jogadores.webp)','Busto 32 bits pronto?','Carta 32 bits pronta?','Observações']
FILL=('Busto 32 bits pronto?','Carta 32 bits pronta?','Observações')
head(cs,CC,[16,24,22,10,16,12,8,11,8,7,9,9,8,11,22,18,7,9,9,9,7,7,7,22,10,9,13,12,12,12,12,30],FILL)
order=sorted(C.keys(),key=lambda p:(-max(C[p]['ys']),C[p]['n']))
rr=2
for pid in order:
    c=C[pid];inf=INFO.get(pid,{});ys=c['ys'];el=act_el.get(pid);ct=ctry_of.get(pid,'')
    ht=inf.get('ht_in_in','');ht=round(float(ht)*2.54) if ht not in('','NA') else ''
    rg=f'Temporadas!$A$2:$A${last}'
    cs.append([pid,c['n'],face_of.get(pid) or (el['n'] if el else ''),ct,PAISN.get(ct,'') if ct else '','ESPN' if ct else '',c['pos'],inf.get('birth_date','') if inf.get('birth_date','') not in('NA',) else '',ht,
               'Sim' if inf.get('hof')=='TRUE' else '',f"{min(ys)-1}-{str(min(ys))[2:]}",f"{max(ys)-1}-{str(max(ys))[2:]}",len(ys),'Em atividade' if ULT in ys else 'Fora da liga',
               '/'.join(c['tm']),'/'.join(c['fr']),
               f'=SUMIFS(Temporadas!$L$2:$L${last},{rg},$A{rr})',f'=SUMIFS(Temporadas!$O$2:$O${last},{rg},$A{rr})',f'=SUMIFS(Temporadas!$P$2:$P${last},{rg},$A{rr})',f'=SUMIFS(Temporadas!$Q$2:$Q${last},{rg},$A{rr})',
               f'=IF(Q{rr}>0,ROUND(R{rr}/Q{rr},1),0)',f'=IF(Q{rr}>0,ROUND(S{rr}/Q{rr},1),0)',f'=IF(Q{rr}>0,ROUND(T{rr}/Q{rr},1),0)',
               ', '.join(sorted(c['inc'])),'Sim' if el else '',el['t'] if el else '',(RN[el['r']] if el and el['gp']>=1 else ''),'Sim' if el and el['gp']>=1 else '',
               'Sim' if pid in face_of else '','','',''])
    rr+=1
# jogadores do elenco atual (ESPN) que ainda não aparecem na Basketball-Reference
for nm in miss:
    v=EL[hk(nm)];ct=CTRY.get(hk(nm),'')
    cs.append(['ESPN: '+nm,nm,face_of.get(nm,'') or nm,ct,PAISN.get(ct,'') if ct else '','ESPN' if ct else '',v['pos'],'','','',f"{ULT-1}-{str(ULT)[2:]}",f"{ULT-1}-{str(ULT)[2:]}",1,'Em atividade','',v['t'],v['gp'],v['pts'],round(v['rpg']*v['gp']),round(v['apg']*v['gp']),
               f'=IF(Q{rr}>0,ROUND(R{rr}/Q{rr},1),0)',f'=IF(Q{rr}>0,ROUND(S{rr}/Q{rr},1),0)',f'=IF(Q{rr}>0,ROUND(T{rr}/Q{rr},1),0)','','Sim',v['t'],RN[v['r']],'Sim','Sim' if hk(nm) in FACEK else '','','',''])
    cs[f'A{rr}'].comment=Comment('Ainda não está na Basketball-Reference (nome diferente ou estreia recente). Números só da temporada atual, da ESPN (elenco do app em data/nba.json).','Claude');rr+=1
clast=rr-1
for row in cs.iter_rows(min_row=2,max_row=clast):
    for c in row:c.font=BF
for i in range(2,clast+1):
    for col in 'QRST':cs[f'{col}{i}'].number_format='#,##0'
    for col in 'UVW':cs[f'{col}{i}'].number_format='0.0'
    for col in ('AD','AE','AF'):cs[f'{col}{i}'].fill=YF
dv=DataValidation(type='list',formula1='"Sim,Não,Em andamento"',allow_blank=True);cs.add_data_validation(dv);dv.add(f'AD2:AE{clast}')
cs.auto_filter.ref=f'A1:{get_column_letter(len(CC))}{clast}'
# exemplo de preenchimento na 1ª linha com desenho
for i in range(2,clast+1):
    if cs[f'AC{i}'].value=='Sim':cs[f'AD{i}']='Em andamento';cs[f'AF{i}']='Exemplo: lote 1 enviado em 22/12';break
# Times
tm=wb.create_sheet('Times')
agg=collections.OrderedDict()
for (y,ab),nm in sorted(TN.items(),key=lambda t:(t[0][1],t[0][0])):
    a=agg.setdefault((ab,nm),[y,y]);a[0]=min(a[0],y);a[1]=max(a[1],y)
head(tm,['Sigla (Basketball-Reference)','Nome do time','Primeira temporada','Última temporada','Franquia atual (sigla do app)','Observação'],[14,32,12,12,14,30])
for (ab,nm),(a,b) in sorted(agg.items(),key=lambda t:(FRANQ.get(t[0][0],'zzz'),t[1][0])):
    fr=FRANQ.get(ab,'')
    tm.append([ab,nm,f"{a-1}-{str(a)[2:]}",f"{b-1}-{str(b)[2:]}",fr or '(extinta)','Sigla do app diferente da Basketball-Reference' if fr and fr!=ab else ('Time que não existe mais' if not fr else '')])
for row in tm.iter_rows(min_row=2):
    for c in row:c.font=BF
tm.auto_filter.ref=f'A1:F{tm.max_row}';tm.freeze_panes='A2'
# Leia-me
txt=[('Basquete no bolso — planilha histórica da NBA',True),
('Fonte das temporadas: Basketball-Reference, organizada no repositório público github.com/sumitrodatta/bball-reference-datasets (arquivos Player Totals, Player Career Info e Team Abbrev), lida em 21/12/2026. Só NBA e BAA (1946-47 em diante); a ABA fica de fora.',False),
(f'Temporada atual: {ULT-1}-{str(ULT)[2:]} parcial, como estava na fonte nessa data. No app, os números da temporada atual vêm da ESPN ao vivo e podem ser um pouco diferentes.',False),
('Abas',True),
('Carreira: uma linha por jogador (identificador único da Basketball-Reference, que separa homônimos). Totais e médias são fórmulas somando a aba Temporadas. Colunas amarelas são para você marcar o que já foi desenhado em 32 bits.',False),
('Temporadas: uma linha por jogador, temporada e time. Quem foi trocado tem uma linha por time (coluna "Trocado na temporada" = Sim). Acumulados da carreira somam as temporadas até aquela linha.',False),
('Times: siglas da época, nomes e cidades antigos e a franquia atual (sigla usada no app). "(extinta)" = time que não existe mais.',False),
('Regras dos dados',True),
('* = número que a NBA não registrava nos primeiros anos (minutos até 1950-51, rebotes até 1949-50, roubos e tocos até 1972-73). A célula mostra * e entra como zero nas somas.',False),
('País: só preenchido quando a fonte tem o dado (ESPN, para os jogadores dos elencos atuais, os mesmos códigos de bandeira do app). Em branco = a fonte não informa. Nada foi inventado.',False),
('No elenco atual (ESPN) = jogador do elenco que o app usa hoje. Carta da temporada (raridade) segue a regra do app (média de pontos: 2% Lendária, até 10% Épica, até 30% Rara, resto Comum; menos de 3 jogos = Comum). Carta 💎 Diamante = todo jogador com carta da temporada tem também a Diamante com os totais da carreira.',False),
('Desenho no app = já tem rosto em img/jogadores.webp e busto nas cartas (img/bustos.webp, mesma ordem). Nomes com acento vêm do app.',False),
('Como marcar',True),
('Nas colunas amarelas da aba Carreira, escolha Sim, Não ou Em andamento e use Observações livremente. A primeira linha com desenho traz um exemplo de preenchimento; apague quando quiser. Use os filtros do cabeçalho (ex.: Situação = Em atividade, No elenco atual = Sim).',False),
('Resumo (fórmulas)',True)]
lei.column_dimensions['A'].width=46;lei.column_dimensions['B'].width=110
rr=1
for t,b in txt:
    c=lei.cell(rr,1 if b else 2,t);c.font=Font(name=F,bold=b,size=13 if rr==1 else 11);c.alignment=Alignment(wrap_text=True,vertical='top');rr+=1
res=[('Jogadores na base',f'=COUNTA(Carreira!A2:A{clast})'),('Em atividade (temporada atual)',f'=COUNTIF(Carreira!N2:N{clast},"Em atividade")'),('No elenco atual do app (ESPN)',f'=COUNTIF(Carreira!Y2:Y{clast},"Sim")'),
     ('Com carta da temporada e 💎 Diamante',f'=COUNTIF(Carreira!AB2:AB{clast},"Sim")'),('Com país preenchido',f'=COUNTIF(Carreira!D2:D{clast},"?*")'),('Com desenho no app',f'=COUNTIF(Carreira!AC2:AC{clast},"Sim")'),
     ('Bustos 32 bits prontos',f'=COUNTIF(Carreira!AD2:AD{clast},"Sim")'),('Linhas de temporada',f'=COUNTA(Temporadas!A2:A{last})'),('Hall da Fama',f'=COUNTIF(Carreira!J2:J{clast},"Sim")')]
for a,f in res:
    lei.cell(rr,1,a).font=Font(name=F);c=lei.cell(rr,2,f);c.font=Font(name=F,bold=True);c.alignment=Alignment(horizontal='left');rr+=1
wb.save('./Basquete no bolso - jogadores da historia da NBA.xlsx');print('ok',last,clast)
