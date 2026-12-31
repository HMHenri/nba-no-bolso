# Basquete no bolso — Documentação técnica

Versão do app: **2026.12.21.11** · Atualizado em 16/12/2026

Este documento explica como o Basquete no bolso funciona e como montar tudo do zero, à mão ou com outra IA, **sem depender do Claude**. O histórico de versões fica em [`CHANGELOG.md`](../CHANGELOG.md).

---

## 1. Visão geral

App pessoal (PWA) em português do Brasil para acompanhar a NBA: jogos e placar ao vivo, tabela com elencos, líderes, recordes, vídeos e um jogo de palpites entre amigos (Basketball Friends). Tudo no horário de Brasília.

| Peça | Onde fica | Para quê |
|---|---|---|
| Site | GitHub Pages: https://hmhenri.github.io/nba-no-bolso/ | O app em si: um único `index.html` com HTML, CSS e JavaScript |
| Código | GitHub: `HMHenri/nba-no-bolso` (branch `main`) | Versões, histórico e arquivos estáticos |
| Login e dados dos usuários | Firebase (projeto `nba-no-bolso`, plano gratuito Spark) | Login Google (Authentication) e banco Firestore |
| Estatísticas da NBA | `data/nba.json` no repositório, atualizado pela GitHub Action | Jogos da temporada, cestinhas, classificação, líderes, agenda e elencos |
| Placar ao vivo | ESPN (API pública), direto do navegador de quem usa | Placar a cada 30 s com jogo rolando |
| Imagens | `img/jogadores.webp` (rostos) e logos embutidas no `index.html` | Desenhos dos jogadores e logos dos times |
| Cópia no Claude (opcional) | Artifact do Claude (`9b3df9b6-a86e-4045-991d-79faaf4826a7`) | Versão espelho; tarefas agendadas do Claude escrevem textos em português e vídeos |

```
           ┌─────────────── navegador de quem usa ───────────────┐
           │  index.html (GitHub Pages)                          │
 ESPN ◄────┤  • placar ao vivo / classificação / líderes / elenco │
 (grátis)  │  • lê data/nba.json (mesmo site)                    │
           │  • login Google + Firestore (Firebase)              │
           └──────────────────────────────────────────────────────┘
                 ▲ data/nba.json                     ▲ index.html
 GitHub Action ──┘ (de hora em hora, ESPN)           │
 Tarefa do Claude (opcional) ────────────────────────┘ (textos, vídeos, recordes)
```

**O app funciona sem o Claude.** Sem ele, continuam funcionando: login, Basketball Friends, placar ao vivo, tabela, elencos, líderes, agenda, cestinhas, chance de vitória e as imagens. Deixam de ser atualizados só os textos em português escritos à mão (frases "info" dos jogos), a lista de vídeos e os recordes de carreira dos jogadores em atividade.

---

## 2. Estrutura do repositório

```
index.html                      o app inteiro (HTML + CSS + JS + dados embutidos)
manifest.webmanifest            PWA (nome, ícones, cores)
sw.js                           service worker (busca sempre a versão nova; cópia só sem internet)
icons/                          ícones do app (192, 512, maskable 512, apple-touch 180, favicon 48)
img/jogadores.webp              rostos desenhados dos jogadores (grade 23×22, 80 px por rosto)
data/nba.json                   estatísticas gravadas pela GitHub Action
scripts/nba-dados.mjs           coleta na ESPN (funções puras, sem dependências)
scripts/atualizar-dados.mjs     roda a coleta e grava data/nba.json só se algo mudou
.github/workflows/atualizar-dados.yml   agenda da coleta (de hora em hora) e botão manual
.github/workflows/versao.yml            cria etiqueta e Release quando APP_VER muda
firestore.rules                 cópia das regras de segurança do Firestore
assets/                         grades de imagens em PNG (referência para editar)
tools/                          scripts Python que recortaram logos e rostos das imagens
docs/DOCUMENTACAO-TECNICA.md    este documento
CHANGELOG.md                    versões e mudanças
README.md                       resumo
```

---

## 3. Como montar tudo do zero

### 3.1 GitHub e site

1. Crie um repositório público (ex.: `nba-no-bolso`) e envie todos os arquivos acima.
2. Em **Settings › Pages**: *Source* = "Deploy from a branch", branch `main`, pasta `/ (root)`. O site fica em `https://<usuário>.github.io/<repositório>/`.
3. Se o endereço mudar, troque a constante `SITE_URL` no `index.html` (usada no convite) e o domínio autorizado no Firebase (passo 3.2.4).

### 3.2 Firebase (login e banco)

1. Em https://console.firebase.google.com crie um projeto (plano gratuito Spark).
2. **Authentication › Sign-in method**: ative **Google**.
3. **Firestore Database**: crie o banco no modo produção (região usada: `southamerica-east1`, São Paulo).
4. **Authentication › Settings › Authorized domains**: adicione o domínio do site (ex.: `hmhenri.github.io`).
5. **Firestore › Regras**: cole o conteúdo de [`firestore.rules`](../firestore.rules) e publique. Troque `hmchenrique23@gmail.com` pelo e-mail do novo super administrador (aparece 3 vezes).
6. **Configurações do projeto › Seus apps › Web**: registre um app web e copie a configuração para a constante `FB_CFG` no `index.html`. Essa configuração é pública por natureza; a proteção está nas regras.
7. No `index.html`, troque `const ADMIN='hmchenrique23@gmail.com'` pelo e-mail do super administrador.

### 3.3 Atualização automática dos dados (GitHub Action)

1. O arquivo `.github/workflows/atualizar-dados.yml` já agenda a coleta de hora em hora (minuto 23, UTC). Não precisa de chave nem de segredo.
2. Em **Settings › Actions › General › Workflow permissions**, deixe **Read and write permissions** (o workflow também pede `contents: write`).
3. Para rodar na hora: aba **Actions › Atualizar dados da NBA › Run workflow**.
4. Na troca de temporada, ajuste `temporadaInicio` e `temporada` (padrões em `scripts/nba-dados.mjs`, ou apague `data/nba.json` para recomeçar).
5. O GitHub desativa agendamentos de repositórios sem atividade por 60 dias; os próprios commits de dados contam como atividade. Se for desativado, reative na aba Actions.

### 3.4 Rodar no computador

Qualquer servidor estático serve. Na pasta do projeto: `python -m http.server 8000` e abra `http://localhost:8000/`. Em `localhost` o app se comporta como o site (Firebase e ESPN). Para coletar dados à mão: `node scripts/atualizar-dados.mjs` (Node 20+).

---

## 4. Como o app funciona por dentro

### 4.1 Uma página, dois lugares

O mesmo `index.html` roda no GitHub Pages e no artifact do Claude. Ele descobre onde está pelo endereço:

- `WEB = github.io | localhost | 127.0.0.1` → usa Firebase (SDK compat 10.14.1 de `gstatic.com`), ESPN e `data/nba.json`.
- Fora disso (artifact do Claude) → usa o banco do Claude (`claude.use('db')`, `claude.use('user')`); a ESPN é bloqueada lá. A troca fica em `useAcct()`.

O artifact guarda uma linha extra no começo e `</body></html>` no fim (envoltório do Claude), retirados na cópia para o GitHub.

### 4.2 Dados embutidos no `index.html`

No último `<script>`, entre comentários marcadores:

| Bloco | Marcadores | Conteúdo |
|---|---|---|
| A | `// DADOS-INICIO` … `// DADOS-FIM` | `META`, `EAST`, `WEST`, `TODAY`, `YDAY`, `G12`, `VIDS`, `LEAD` |
| B | `// JOGOS-INICIO` … `// JOGOS-FIM` | `GAMES`: `['AAAA-MM-DD', 'VIS', pts, 'MAN', pts, 'OT'?]` |
| C | `// CESTINHAS-INICIO` … `// CESTINHAS-FIM` | `CEST[data] = {p?:1, l:[[nome,'TIME','ADV',pts,reb,ast],...]}` |
| D | `// RECORDES-INICIO` … `// RECORDES-FIM` | `RECS`: recordes históricos |
| E | `// SEMANA-INICIO` … `// SEMANA-FIM` | `WEEK`: `['AAAA-MM-DD','HH:MM','VIS','MAN',1?]` (1 = passa da meia-noite em Brasília) |
| F | `// ELENCO-INICIO` … `// ELENCO-FIM` | `ELENCO.txt`: `nome|time|pos|J|PTS|total|REB|AST` por linha |

Siglas dos times (sempre estas): `ATL BOS BKN CHA CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHX POR SAC SAS TOR UTA WAS`. A ESPN usa outras em alguns casos (`GS, NY, SA, NO, UTAH, WSH`), convertidas por `ESPN_AB`.

### 4.3 Ordem de atualização no site

1. Ao abrir: usa os dados embutidos.
2. `ghData()` lê `data/nba.json` e junta: jogos que faltam em `GAMES`, cestinhas completas em `CEST`, e (se a ESPN ainda não respondeu) classificação, líderes, agenda e elencos.
3. `espnSync(true)` busca na ESPN placares da semana, classificação e líderes; repete a cada 5 min (parcial) e 20 min (completa). Na virada do dia monta `TODAY` e `YDAY` sozinho (antes das 10h de Brasília vale a rodada da noite anterior).
4. `livePoll()` atualiza o placar ao vivo a cada 30 s durante os jogos.
   Desde 2026.12.23.2 todo Final passa pelo validador único `finOk()` (ver seção "Ajustes de 2026.12.23.2").
5. `rostLoad()` busca o elenco com números ao abrir um time na Tabela (no máximo a cada 20 min).

### 4.4 `data/nba.json` (gravado pela Action)

```json
{
  "v": 1, "rev": 2, "temporada": "2026-27", "temporadaInicio": "2026-10-20",
  "games": [["2026-10-20","BOS",113,"DET",121], ...],
  "cest": {"2026-12-15": {"l": [["Victor Wembanyama","SAS","CLE",39,12,1], ...], "n": 2}},
  "east": [["BOS",18,8,".692","-","8-2","10-6",112.3,102.8,"W6","7-3"], ...],
  "west": [...],
  "lead": {"Pontos": [["Luka Doncic","LAL",35.9], ...], "Rebotes": [...], ...},
  "week": [["2026-12-16","21:00","WAS","BOS"], ...],
  "elenco": "Luka Doncic|LAL|G|21|35.9|753|6.8|7.9\n...",
  "atualizadoEm": "2026-12-16T18:23:00.000Z", "atualizado": "16/12/2026, 15:23"
}
```

Regras da coleta (`scripts/nba-dados.mjs`):

- Jogos: só temporada regular encerrada. **A final da Copa NBA não conta**; quartas e semifinais contam.
- Busca a partir de 3 dias antes do último jogo guardado; uma vez por dia (09h UTC) relê a temporada inteira para corrigir falhas.
- Cestinhas: top 10 de cada um dos últimos dias, pelo box score de cada jogo (`summary?event=`); guarda 14 dias.
- Só grava se algo além do carimbo de hora mudou (evita commits vazios).

Endpoints da ESPN usados (públicos, sem chave, não oficiais; podem mudar sem aviso):

| Dado | Endereço |
|---|---|
| Placar do dia | `https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=AAAAMMDD` |
| Box score | `https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event=ID` |
| Classificação | `https://site.api.espn.com/apis/v2/sports/basketball/nba/standings` |
| Líderes e elenco | `https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/statistics/byathlete?...&limit=1000` |
| Elenco do time | `https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/{id}/roster` |

### 4.5 Firestore (o que fica no banco)

| Caminho | Quem lê / escreve | Conteúdo |
|---|---|---|
| `allowed/{email}` | administradores; cada pessoa lê o próprio | `by`, `at`, `role` (`user` ou `admin`), `roleBy`, `roleAt` |
| `data/users/{uid}/prefs` | só a própria pessoa | Meu jogador, Meu time, visual e ajuda: `fav, skin, name, num, sex, hair, hcol, theme, help, tour, face, shoe, ball, seed` |
| `players/{uid}` | liberados leem; dono escreve | Basketball Friends: `nick, skin, sex, team, num, groups, by, hair, hcol, since` |
| `picks/{uid}` | liberados leem; dono escreve | Palpites `r.<data>.g.<VIS-MAN> = {w, m, z, zp, t, l}`, `r.<data>.gold`, jogos assistidos `w.<data>.<VIS-MAN>`, primeiras vezes `x.<chave> = hora` |
| `groups/{gid}` | liberados leem; dono administra | `name, owner, created, codes` |

**Perfis de acesso** (painel `#admin`, aba Conta › Administração):

- **Super administrador** (`ADMIN` no código, fixo nas regras): sempre entra, não pode ser removido nem rebaixado.
- **Administrador** (`role: 'admin'`): abre o painel, libera, remove e muda perfis; não remove a si mesmo nem tira o próprio perfil de administrador.
- **Usuário** (`role: 'user'` ou sem `role`): usa o app.
- Quem não está na lista entra só como convidado (dados só no aparelho, sem Basketball Friends).

### 4.6 Imagens

- **Logos dos times**: grade WebP 6×5 em base64 na variável CSS `--logos` (ordem alfabética das siglas, `LOGO_ORD`).
- **Rostos dos jogadores**: arquivo `img/jogadores.webp`, grade `FACE_COLS`×`FACE_ROWS` (23×22), 80 px por rosto, na ordem de `FACE_ORD`. O nome é comparado sem acento e sem pontuação (`fnorm`). Quem não tem desenho aparece com as iniciais.
- Para acrescentar rostos: recorte com `tools/recortar_elencos.py` (cartões detectados por `tools/detectar_cartoes.py`), adicione os nomes no fim de `FACE_ORD`, gere a grade de novo e ajuste `FACE_COLS`, `FACE_ROWS` e o `background-size` das classes `.av.ph` e `.phi`.
- Por que no GitHub e não no Firebase Storage: o Storage exige o plano pago (Blaze) em projetos novos; o GitHub Pages serve arquivos estáticos de graça, com cache e histórico de versões.

### 4.7 Regras do jogo (Basketball Friends)

- Vencedor certo 10; margem certa +5; Ficha de Ouro dobra o jogo; palpite em todos os jogos do dia +5; todos certos num dia com 3+ jogos +20.
- Contra a estatística: acertar o time com menos chance (o % da tela de Jogos, guardado no palpite como `zp`): 40–49% = +5, 25–39% = +10, abaixo de 25% = +15. Palpites antigos sem `zp` seguem a regra antiga (pior campanha, +5).
- Chance de vitória (`winProb`): saldo de pontos = 60% últimos 10 jogos + 40% temporada; mandante +2,5; chance = 1/(1+e^(−diferença/7)), limitada a 3%–97%.
- XP, níveis, itens e emblemas são calculados no próprio app a partir de `GAMES`, `TODAY` e dos palpites.

### 4.8 Visual e comportamento

- Tema claro/escuro/automático: guardado no aparelho (`nba-theme`, aplicado por um script no `<head>`) e na conta (`prefs.theme`). Com login, a mudança chega aos outros aparelhos na hora (`onSnapshot` do documento de preferências e nova leitura ao voltar para o app; `prefTheme()`).
- Barra superior no visual Automático com Meu time: `topBar()` põe a classe `tbar` no `header.top` com `--tb-bg` (cor do time, `T`), `--tb-bd` (cor secundária, `TRIM`) e `--tb-fg` (branco ou preto pelo contraste, `hexLum`); também troca a `meta theme-color`.
- **Jogador (desde 2026.12.16.5)**: o desenho é feito no canvas em unidades fixas (`drawFig` para frente e costas, `drawPlayer` para o lado, usado nas animações), com `hairDraw(x, vista, camada, estilo, cor)` para os 11 cabelos e `drawFace` para as 10 expressões. As expressões são caminhos SVG (`FACEP`, `FACES_SIDE`), usados no canvas via `Path2D` e nos ícones via `faceSVG`/`headSVG` (avatar do topo `skinIcon`, ranking `bust`). Tênis e bolas são sprites: `img/tenis.webp` (30 linhas de 72 px; colunas frente 64 px, lado 128 px com o bico para a direita, costas 64 px) e `img/bolas.webp` (14 × 80 px), desenhados por `drawShoe`/`drawBall`. Listas `TENIS` e `BOLAS`. Aleatório diário: `dayPick(tipo, n)` percorre os dias desde 01/12/2026 com a semente `SEED` e nunca repete o dia anterior. Reações da prévia: `pvReact(tipo)` + `reactPose(tipo, u, ms)`; com "reduzir movimento" não animam. Recorte das imagens: `tools/recortar_tenis_bolas.py`.
- Tênis de lado: `shoeSide(x, idx, tornozeloX, tornozeloY, ângulo)`; a perna é desenhada só até o tornozelo (12 unidades abaixo do joelho) e o tênis é posicionado com o tornozelo a 30% do calcanhar. Bola: raio 17 (igual à cabeça) na vista de frente; nas animações, `max(aro×0,95; 36×escala)`.
- Comparar, tipo e temporadas (desde 2026.12.16.14):
  - `CMPM` ('temp' ou 'tot', aparelho `nba-cmpm`); `CMP[i].y` = temporada escolhida (ano em que termina, 2027 = 2026-27).
  - `histLoad()` lê `data/historico.json` (caminho relativo, funciona no site e no artifact).
  - `histSeasons(p,k)` junta o arquivo com a temporada atual do elenco ao vivo; `cmpDisp(i,p)` monta o que vai para a carta e a tabela; `CMPT` são as estatísticas de Pontos totais.
  - `histLive(p)` busca `site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/<id>/stats` quando o jogador não está no arquivo (só no site; `rostLoad` guarda o `id` da ESPN); `histParse` usa a mesma lógica de `scripts/historico.mjs`.
  - Emblema `historiador` = chaves `hs_<nome><ano>` em `picks/<id>.x`.
- `data/historico.json` (Action `.github/workflows/historico.yml`, diária às 09:37 UTC e pelo botão Run workflow; `scripts/historico.mjs`):
  - formato `{v, temporada, campos, p:{<nome sem acento/espaço, minúsculo>:{id, n, s:[[ano, times, jogos, minutos, pontos, rebotes, assistencias, roubos, tocos, erros, cestas, tentativas, cestas3, tentativas3, lances, tentativasLL, duplosDuplos, triplosDuplos], ...]}}, atualizado}`;
  - totais da temporada regular; temporada com troca de time usa a linha de soma da ESPN, e `times` = 'HOU/PHI'.
  - No artifact, o arquivo é enviado à mão a cada versão (a tarefa de hora em hora não atualiza esse arquivo).
- Comparar, "Todos os jogadores existentes?" (desde 2026.12.16.15):
  - `CMPA` ('sim'/'nao', aparelho `nba-cmpa`); `ALLM()` = Pontos totais + Sim (classe `#v-comp.all`).
  - `todLoad()` lê `data/todos-jogadores.json`; `allList(k)` junta quem jogou pela franquia `k` com o elenco atual (quem está num elenco hoje vira `cur`); `allPick(i)` resolve a escolha (`CMP[i].h` = id da Basketball-Reference, ou `c_<nome>`); `allDisp(i,it)` monta a carta e a tabela.
  - Lista com busca: `.cmpDD` (`.ddBtn`, `.ddPan` com `.ddQ` fixo no topo e `.ddList` rolável), funções `ddOpen`/`ddFill`/`ddPick`/`ddClose`. A busca compara o nome sem acentos e sem espaços.
  - Emblema `arqueologo` = chaves `ha_<id>` em `picks/<id>.x`.
- `data/todos-jogadores.json` (`scripts/todos-jogadores.mjs`, passo da Action `historico.yml`):
  - formato `{v, ate, fonte, campos, p:{<id Basketball-Reference>:[nome, posição, times (siglas atuais, 'CHI/WAS'), primeira, última, temporadas, jogos, minutos, pontos, rebotes, assistências, roubos, tocos, erros, cestas, tentativas, cestas3, tentativas3, lances, tentativasLL, triplosDuplos, incompletos]}, atualizado}`;
  - `incompletos`: bits 1 minutos, 2 roubos, 4 tocos, 8 erros;
  - siglas antigas → franquia atual no mapa `FRANQ`; times extintos e a ABA ficam de fora.
- Moedas (desde 2026.12.16.16):
  - `COINR` = [id, rótulo, moedas por vez].
  - `coinBF(uid)` conta acertos, margens, zebras, jogos decididos no fim, Meu time, dias cheios e perfeitos, 1º/2º/3º do dia e 1º da semana em cada grupo (`rankRows`, só com 3+ pessoas que palpitaram e rodada ou semana encerrada).
  - `career()` passou a devolver `sb`/`wsb` (bônus de dias seguidos com palpite e assistindo).
  - `coinsEarned()` devolve `{items, total, bonus, lv, ex}`; saldo = `total − CARDS.spent`. Tudo é calculado a partir dos dados salvos, sem gravar moedas, por isso vale para o passado.
  - `coinWatch()` (chamado em `progUI`, espera 5 s) mostra o aviso de moedas novas.
- Assisti, limite de 3 telas simultâneas (desde 2026.12.21.13; substitui "um jogo de cada vez" de 2026.12.17):
  - Cada jogo ocupa do início (`tipOf`) até o fim (`wEnd`): fim real visto ao vivo (`WEND`, aparelho `nba-wend`, gravado por `wEndSeen` quando a ESPN passa de "ao vivo" para "final"; copiado para `picks/<id>.we.<data>.<VIS-MAN>` ao marcar) ou estimativa `WDUR` = 2h15 + `WOT` = 15 min por prorrogação conhecida (`TODAY[].q`).
  - `wValid(d,o)`: em ordem de início, aceita o jogo se houver menos de `WMAX` = 3 aceitos ainda passando no início dele; horário desconhecido não bloqueia. Marcações antigas no mesmo horário (até 3) passam a contar em XP, emblemas e moedas.
  - `wBlock(d,k)` (na hora de marcar): usa o fim real (`wEnd(...,true)`: jogo que já acabou libera a tela; jogo que passou da estimativa e ainda rola segura) e recusa se em algum momento do jogo novo já houver 3 marcados passando. Aviso "📺 Limite de 3 telas simultâneas" (treme) com o horário em que libera.
  - Jogo que já acabou sem fim visto ao vivo: ao marcar, o fim usado na trava é guardado em `WEND`, para a contagem depois dar o mesmo resultado.
  - `wClash(d,k)` marca o botão "⚠️ Mais de 3 telas".
  - Usado em `career()`, `myProg()` e `coinsEarned()`.
  - Horários: `horLoad()` lê `data/horarios.json` (`{v, tips:{'AAAA-MM-DD|VIS-MAN': ms}}`, data dos EUA) para o `TIPS`. A coleta (`scripts/nba-dados.mjs`, `REV` 3) guarda `tips` no `nba.json`, e `scripts/atualizar-dados.mjs` grava o `horarios.json`.
- Dia atual (desde 2026.12.21.2): `slateDate()` vira às 5h de Brasília; `rollDay()` (na abertura, depois do `ghData` e ao voltar para o app) troca `META.dia` para hoje quando os dados estão atrasados, montando `TODAY` pela `WEEK` e `YDAY` pelos `GAMES`.
- Cache (desde 2026.12.21.2):
  - `sw.js?v=APP_VER`: o cache tem o nome da versão; página e JSON são buscados com `cache:'no-cache'`.
  - `nba-ver` no aparelho: troca de versão chama `cacheClear()`.
  - `verCheck()`: ao voltar para o app (no máximo a cada 5 min) lê o `APP_VER` publicado e chama `appRefresh()`.
  - Botão `#appRef` em Conta.
- Topo (desde 2026.12.21.2):
  - `header.top.v2#topHd` com `.tttl`, `.tcur` (`#skinBtn`, `#prog`, `#tstats`, `.fav`), `#subbar` e `#tcurt` (cortina, classe `.cur`, aparelho `nba-curt`). CSS em `<style id="hdr2">`.
  - `progUI()` preenche `#prog` e `#tstats`; `visitMark()`/`visitDays()` contam os dias com chaves `vd_`.
- Cartas no modelo do usuário (desde 2026.12.21.3):
  - `tcard(c,opt)` monta a carta. Coordenadas em % da carta 600×800: bandeira 40,2/4,46/20,1/10,2; foto 21,1/23,1/57,7/38,15; nome 13,5/65,9/73/7,55; números 13,5/81/73/7,6.
  - `img/cartas.webp`: 6 quadros de 600×800 (`background-position` = índice×20%).
  - `img/pecas.webp`: peças; a constante `PEC[r]` = `[sx,sy,l,a,dx,dy]`, peça nº j+2.
  - `img/bustos.webp`: 23×22 células de 160×142, ordem de `FACE_ORD`.
  - `img/bandeiras.webp`: 12 colunas, ordem de `FLAGS`.
  - `cardZoom(key,src)` abre a ampliada (`.tcz`), com inclinação por `--rx/--ry` e reflexo por `--gx/--gy`.
  - Nacionalidade: `HIST[nome].c` (código ISO; `natOf`), vindo de `data/historico.json`.
- Scripts que geram as imagens (precisam das imagens originais): `tools/cartas_molduras.py`, `tools/cartas_pecas.py` (usa `tools/comum_top.npy`), `tools/cartas_bustos.py` e `tools/cartas_bandeiras.py`.
- Mesa da Batalha (desde 2026.12.21.11): `btTableHTML` monta `#btArena`, uma camada fixa sobre a tela inteira, com `.btStage` em 16:9 (`container-type: inline-size`, medidas em `cqw` e %).
  - **Lugares:** `pos` de cada jogador = `b` (você), `r`, `t`, `l`.
  - **Coordenadas (% da imagem `img/mesa.webp`):**
    - marcações do centro em `SL`;
    - placas em `PL`;
    - fichas em `CH`;
    - mãos dos adversários em `.btOHt/.btOHl/.btOHr` (desde 2026.12.21.12): `img/maos_t.webp` (3º, em cima, 280×255 por quadro), `img/maos_r.webp` (2º, direita, 280×251) e `img/maos_l.webp` (4º, esquerda, 280×257), 10 quadros cada = 5 a 14 cartas na mão. A variável `--f` (0–9) escolhe o quadro: `min(14,max(5,cartas))−5`. Ao mudar de quadro entra a classe `.chg` (leve pulso; nada com `prefers-reduced-motion`). As bordas do punho somem num degradê (`mask`). Gerado por `tools/batalha_maos_adv.py` a partir das imagens "Jogador 2/3/4 - Mãos com cada quantidade de cartas". `img/maos_adv.webp` fica só para versões antigas em cache.
    - Sua mão continua com as suas cartas de verdade (precisa tocar nelas) e as mãos de `img/maos.webp` (classes `.bhd*`; antes `.bth*`, que colidia com a linha de título do Top 10 e desenhava uma mão gigante na tela inicial — corrigido em 2026.12.21.12 e o CSS agora vale só dentro de `#btArena`).
    - A placa do 3º jogador fica ao lado das mãos (`PL.t`), não por cima.
    - `btPreload()` carrega mesa, mãos e fichas ao abrir a Batalha.
  - **Fichas:** `.btChips`, sprite `img/fichas.webp` com 14 células de 120×280 alinhadas por baixo; `--n` = cartas − 1.
    - `.btFly` (`img/ficha_topo.webp`) voa até a marcação quando a quantidade cai (`BT.chips`).
    - Carta que acabou de cair: classe `.land` (`BT.land`).
  - **Tela cheia:** `btFull()` (Fullscreen API + `screen.orientation.lock('landscape')`) e `btFullExit()`.
    - Chamada no `btStart`, no primeiro toque de quem usa celular e no botão ⛶.
    - O aviso `.btRot` aparece em retrato até 900 px.
    - Enquanto a mesa está aberta, o `body` recebe a classe `btPlay`.
- Modo Teste (desde 2026.12.21.10; só o super admin, só no site):
  - **Liga e desliga:** a chave `nba-testmode` (`'1'`/`'0'`, fora do prefixo) fica no aparelho. O script no começo do `<head>` define `window.TESTMODE` e troca `Storage.prototype.getItem/setItem/removeItem` do `localStorage` para usar o prefixo `teste:`. `TEST_RESET()` apaga só as chaves `teste:`.
  - **Banco:** `fbStart()` não carrega o SDK do Firebase. Usa `testFirebase()`, um banco falso com `auth`, `firestore().doc/collection`, `set` com merge, `update`, `delete` e `onSnapshot`, guardado em `teste:mockdb`.
    - Usuário falso: `teste-admin` com o e-mail do super admin.
    - Semente: `testSeed()` cria o Testador, o grupo `gteste` e os bots `bot1`…`bot5`.
  - **Interface:**
    - `testUI()` (selo `#testBar`);
    - `testEnter()`/`testExit()` (cartão `.adTest` no `adPanel`, só com `IS_SUPER`);
    - moedas: `n.teste = 1.000.000 + gastos`.
  - **Bots:**
    - `testBotsBF()` (palpites, a cada 60 s);
    - `tbAdd`/`tbClear`/`tbTick`/`tbChoose`/`tbDeck`/`tbSave`: bots da Batalha, conduzidos pelo `btTick` do próprio aparelho.
- Nome do app (desde 2026.12.21.10): **Basquete no bolso**. Identificadores técnicos (`nba-no-bolso`, `nba-*`, Firebase, caminhos) não mudaram.
- Dias com o app aberto (desde 2026.12.21.9):
  - `visitSet()` junta as chaves `vd_AAAAMMDD` (`EXP` e `picks.x`), as datas das horas guardadas em `EXP`/`picks.x`, as horas dos palpites (`picks.r.<dia>.g.*.t`) e os dias com jogos assistidos (`picks.w`, `nba-watch`).
  - `visitStreak()` conta os dias seguidos até hoje; o 📅 do topo mostra esse número.
- Semana (desde 2026.12.21.8): `weekOf(d)` devolve de domingo (`[0]`) a sábado (`[6]`). O índice `[6]` é a chave de "semana fechada" em `coinBF` e `btWeekly`.
  - Batalha: `btWeek(u)` = estatísticas só da semana atual (`btStats(u,H,maxD,minD)`), com `lv`/`nm`/`tot` do acumulado.
  - Topo da Batalha e Top 10 usam `btWeek`.
- Ajustes de 2026.12.21.7:
  - **Bustos:** `img/bustos.webp?v=2`, refeito por `tools/cartas_bustos_rembg.py` (rembg isnet-anime).
    - A máscara ignora os cantos de cima, onde ficam os logos.
    - Os recortes usam o mesmo enquadramento pela cabeça e a mesma grade 23×22 de 160×142.
  - **Meu jogador:**
    - `armG` (ombro ±35/−174, braço de 37), braços com 17 de espessura e punho com raio 9,6;
    - pernas com 19, em ±12,5; tênis de 40 em ±17;
    - cabeça com escala `HS=1.2` (`drawFig`) e 1,2 no `drawPlayer`;
    - cabelos Curto, Moicano, Black power (lado) e Dreads redesenhados em `hairDraw`.
  - **Carta ampliada:** `cardZoom` usa `pointerdown` com `setPointerCapture`, `pointermove` e `rest()` ao soltar; `.tczst{touch-action:none}`.
  - **Setas de Tênis/Bola:** `.arw.arwh` com `data-arw="shoeW|ballW"`; `hwNext()` acha o próximo modelo liberado.
  - **Topo da carta:** `.tct` (escudo, `lpos(k)` sobre `--logos`) e `.tcpo` (posição de `s.pos`) no `tcard`.
- Batalha de Cartas (desde 2026.12.21.5, aba `#batalha`, código entre `// ===== Batalha de Cartas` e `function helpScreen`):
  - **Estado:** cada jogador grava só o próprio `picks/<id>.bt`:
    - `rid` (sala), `j` (entrada), `ts` (sinal de vida a cada 30 s), `v` (versão local);
    - `rd` (pronto), `dk` (baralho congelado: key, nm, k, r, p, b, a, bor);
    - `mv` (carta jogada em cada passo, `-1` = ainda não), `au` (jogadas por tempo, `"passo:jogador:carta"`), `gone` (saiu da partida);
    - `ab` (sala que a pessoa abandonou) e `cd` (horário até quando não pode entrar em outra batalha), desde 2026.12.21.12;
    - `room` (só no anfitrião): `pub`, `st` (lobby/play), `seats`, `seed`, `t`, `dk` (cópia dos baralhos), `out` (quem saiu → passo a partir do qual não joga mais), `res` (`{o, s}` ordem e pontos; `end:'host'` quando o anfitrião saiu).
    - Gravado inteiro a cada mudança (`btSave`), então a mesclagem do Firestore não deixa restos.
  - **Partida:** `btSim` recalcula a partida igual em todos os aparelhos a partir da semente (mulberry32), dos baralhos e das jogadas.
    - Quem não jogar em 15 s recebe uma carta sorteada por `btHash` (a mesma em todos os aparelhos). O próprio aparelho joga por ele, e os outros gravam em `au` depois de mais 5 s.
    - Desempates em pilha, só entre os empatados; depois de 6 empates seguidos, decide a semente.
  - **Tempo real:** o `onSnapshot` de `picks` do Basketball Friends chama `btData()`. `btTick` roda a cada 0,5 s com a tela aberta.
  - **Resultado:** `picks/<id>.bh.<sala>` = `{d, p, n, s}` (+ `ab:1` em abandono); o anfitrião grava também `all`. A função `btHist` junta tudo.
  - **Saída e abandono (desde 2026.12.21.12):**
    - `btLeave` no meio da partida abre `btAskLeave` (diálogo `.btCf` com as consequências); fora da partida sai direto.
    - `btAbandon(rid)`: grava na hora `bh.<sala> = {p: último, s: 0, ab: 1}`, marca `BT.rec` (não passa por `btRecord`: sem XP, `a_btjogo`, emblemas nem prêmio), grava `bt = {gone:1, ab, cd}`, tira `#batalha=SALA` do endereço (`btHashClear`), sai da tela cheia e libera a rotação.
    - Anfitrião que sai: grava `room.res` com a ordem dos pontos até ali (quem saiu por último) e `end:'host'` → a partida acaba para todos e cada um grava o próprio resultado.
    - Jogador que sai: o anfitrião, no `btTick`, grava `room.out[u] = passo atual`; `btSim` (parâmetro `out`) tira a pessoa dos passos seguintes e, se sobrar 1 jogador ativo, termina com ele em 1º. Quem saiu fica no fim da ordem.
    - `btStats`/`btWeekly`: entrada com `ab` conta derrota e 0 pontos de batalha.
    - Espera: `btCdMs()` = 3 min (10 s no Modo Teste); `btCdChk()` bloqueia `btNew`/`btJoin`; aviso com contagem (`#btCd`) na tela inicial.
    - Correção: antes o relógio jogava a carta por tempo com `btPlay`, que gravava `gone:0` e devolvia a pessoa para a partida. Agora `btTick` e `btPlay` ignoram quem saiu e `btJoin` recusa a sala abandonada.
    - Modo Teste: botão "🤖🚪 Robô sai" na mesa (`tbLeave`).
    - Pontos de batalha: `btPts`; níveis: `BT_LV`; prêmio semanal: `btWeekly`, linha `batalha` do `COINR`; emblema `duelista`.
  - **Baralho:** `CARDS.deck = {n, k}`, salvo com as cartas. Distribuição em `BT_Q(n)`; `btSnap` completa as vagas e pega emprestadas.
  - **Mãos:** `BT_HAND=true`, desde 2026.12.21.6.
    - Imagem: `img/maos.webp`, gerada por `tools/batalha_maos.py` a partir das duas imagens do usuário. Cópias na pasta do PC, em `imagens\Batalha`.
    - Camadas `.bthL/.bthR` ficam atrás do leque (z 0) e `.bthLf/.bthRf` (polegares) ficam na frente (z 2).
    - Largura de cada mão = 42% da mesa. A posição é calculada em `btTableHTML` (`hw`, `hb`, `hx`, `hxr`) para o polegar cair na carta da ponta do leque.
- Rotinas permanentes e agentes: `docs/ROTINAS.md` e `.claude/agents/*.md`.
- Tênis e bolas nas caixas (desde 2026.12.21.4):
  - Constantes: `COS_R` (raridade por id; o que não está na lista é Comum), `COS_START` (liberados: `aj1`, `wilson`), `COS_P` = 15%.
  - Funções: `cosList()`, `cosOwned(kind,id)`, `cosCount(kind)`, `cosDraw(r)`, `cosComp()` (compensação), `tcos()` (carta de tênis ou bola), `cosHTML()`.
  - Salvo em `CARDS.f` com chave `t_<id>`/`b_<id>`; `cardsDone()` conta só as chaves `c_`.
  - `shoeIdx`/`ballIdx` usam só os modelos liberados; `lookTry()` foi desligado.
- Setas do Meu jogador: botões `.arw` (`data-arw` = `wheel`, `hwheel`, `faces`, `sw`), com `arwStep`/`arwSync`.
- Tabela: `conf='A'` mostra os 30 times; a costa vai na posição 11 de cada linha.
- Ranking: em Temporada, `rankHTML` usa o dia mais recente (`ds[0]`), não o dia escolhido no filtro de Dia.
- Versão das imagens (desde 2026.12.21): `IMGV` (`{tenis:2, jogadores:2}`) acrescenta `?v=N` em `img/tenis.webp` e `img/jogadores.webp` (no CSS `--faces` e `.tth` também). Suba o número sempre que trocar a imagem.
- Tênis: na vista de lado o bico aponta para a direita (`tools/espelhar_tenis.py` confere e corrige). Rostos dos elencos: `tools/recentralizar_rostos.py` (precisa das imagens originais de elenco).
- Tarefa agendada do Claude "Atualizar Basquete no bolso" desligada em 21/12/2026; o `index.html` do repositório é mantido nas versões, e os dados ao vivo do site vêm da ESPN e do `data/*.json` (GitHub Actions).
- Missões, "A fazer": `MISGO` (missão → [tela ou @bf/@me, seletor a destacar, dica]) e `misGo(k)` (classe `.cdflash`).
- Cartas (`#v-cartas`, rota `#cartas`):
  - Constantes: `RAR` [id, nome, partes, cor], `BOXES` (preço, nº de partes, chances, mínimo garantido), `MIS` (missões), `DUPC`/`DONEC` (moedas por repetida e por carta completa), `COIN_LV`=50, `COIN_EXP`=10.
  - `cardPool()` ordena os jogadores de `rostGet()` pela média de pontos e define a raridade.
  - `openBox(tipo)` sorteia com `rollR()`/`drawFrag()`, atualiza `CARDS` {f: chave → {n partes, r raridade, k time, nm nome, s estatísticas}, spent, bonus, daily, mc missões resgatadas, opened} e chama `boxAnim(B,out,tipo)`.
    - Desde 2026.12.21.12: vitrine com a arte individual de cada caixa (`img/caixas.webp`: Comum, Rara, Lendária em quadrados de 360 px; classes `.bx-rara`/`.bx-lendaria`; a diária usa a Comum e, depois de aberta, mostra o último quadro da abertura com `.open`).
    - Abertura: `.boxan` com `img/caixa-comum|rara|lendaria.webp` (12 quadros de 300×381 lado a lado); `--f` (0–11) avança por `setTimeout` + `requestAnimationFrame` com o tempo de cada quadro em `T` (~1,4 s); `boxSprite(tipo)` pré-carrega e decodifica (`img.decode`) ao abrir a aba Cartas. Com `prefers-reduced-motion` vai direto ao quadro 12 e ao resultado.
    - Gerados por `tools/caixas_frames.py` (alinha a 2ª linha da grade, que fica 30 px mais baixa, e casa o corpo da caixa quadro a quadro) e `tools/caixas_arte.py`. `img/caixa.webp` (caixa antiga com laço) fica só para versões antigas em cache.
  - Saldo = `coinsEarned().total − CARDS.spent`.
  - Missões: `todayMis()` (sorteio por dia com `SEED`), `dayAct(ação)` registra ações do dia (`nba-dayact`), `misClaim()`.
  - Nuvem: `cardsInit()` lê e grava `data/users/<id>/cartas` (junta pegando o maior de cada contador). Emblema `cartas` = `cardsDone()`.
- Comparar (`#v-comp`, rota `#comp`): `CMP=[{k,n},{k,n}]`, `cmpInit()`, `cmpUI()`, `cmpCard()`, lista `CMPS` [campo, rótulo, unidade, menos-é-melhor]. Os dados vêm de `rostGet()`: no site, `rostLoad()` da ESPN guarda também `mpg, spg, bpg, tov, fg, tp, ft, tpm, dd, td`; o bloco `ELENCO` só tem `gp, ppg, pts, rpg, apg`, e as linhas sem dado nos dois jogadores são escondidas. Jogadores comparados ficam como `cp_<nome>` (emblema `olheiro`). Cada carta fica num `.pcw`; o vencedor (mais estatísticas ganhas) recebe a classe `king` e a coroa `.pcrown`. As cartas ficam sobre `img/quadra.webp`, com largura `clamp(116px,36vw,172px)`. **Regra: texto sobre cor de time sempre usa `fgOn(cor)` (branco em cor escura, preto em cor clara).**
- Guia: índice `.gidx` com `data-g` apontando para cada `section.gsec`; a rolagem desconta a altura do topo. Pergunta inicial: em `tourMaybe()`, sem `nba-basic` abre um passo `ask` (Sim → `tourWelcome()`, Não → `#guia`).
- Barra de abas no celular: abaixo de 1000 px vira faixa com rolagem horizontal (`nav.tabs .in` em flex), e `route()` centraliza a aba aberta.
- Emblemas com níveis: `BDG` = [id, ícone, nome, descrição, limites]; o nível é quantos limites o valor alcançou (até 8), nomes em `TIERN`; `BTH(id)` devolve os limites; `badges()` calcula também `emblemas` (soma dos níveis dos outros). Emblemas de dias seguidos vão até 365.
- Coleção de tênis e bolas: `lookTry()` grava `ts_<id>`/`bs_<id>` em `EXP` (localStorage `nba-exp`) e `expSync()` envia para `picks/<id>.x`; os emblemas `colecao` (3/10/30) e `bolas` (3/7/14) contam essas chaves. **Regra do projeto: todo recurso novo (tela, campo, opção) entra no guia de cada tela (`GUIDE`), no "📖 O que tem em cada tela" da Ajuda, nas primeiras vezes (`EXPF`) e, quando fizer sentido, em Níveis e Emblemas.**
- Topo: `progUI()` (nível, dias seguidos, jogos assistidos; usa `career()` no Basketball Friends e, sem ele, as primeiras vezes e os jogos assistidos do aparelho), `subbarUI()` (temporada fixa + esteira `.tk/.tkt` com `tkItems(time, dia)`; dia = `wsel`, o escolhido na faixa da semana, ou hoje; `favGames()` junta `GAMES`, `TODAY` e `WEEK`; velocidade 42 px/s pela variável `--tkd`; só refaz quando o texto muda; mudança do mesmo dia fica em `tkPend` e entra no evento `animationiteration`, sem reiniciar; troca de dia/time aplica na hora via `tkApply`; pausa só pela classe `.pause`, e o hover pausa apenas em `@media (hover:hover) and (pointer:fine)`). O `#stamp` da ESPN fica no rodapé `.foot`.
- Primeiras vezes: catálogo `EXPF` (41 itens, chaves `v_` telas, `m_` abas do menu, `c_` seções da Conta, `a_` opções, `j_` Meu jogador, `b_` Basketball Friends, `g_tour` guia). `expHit(chave)` grava em `EXP` (localStorage `nba-exp`) e mostra o aviso; `expSync()` junta com `picks/<id>.x` (Basketball Friends). `expBackfill()` marca sem aviso o que já estava configurado ou usado (preferências, jogos assistidos, grupo, palpites, convites) e `expFlush()` mostra um aviso só com o total; roda ao abrir, quando as preferências chegam e em `bfRender()`. `career()` soma 5 XP por item (20 no `g_tour`); `badges()` tem `explorador`, `estilista` e `aluno`.
- Guia: motor `tourRun(passos,opções)` (destaque com sombra, cartão com Voltar/Próximo/Pular, Esc fecha), `tourWelcome()` no primeiro acesso (`tourMaybe()` espera a tela de entrada e as preferências), `GUIDE[tela]` com as dicas por tela e `helpScreen()` chamado em `route()` e `bfTab()` quando `HELP` está ligado. Preferências `prefs.help` e `prefs.tour` (e `nba-help`, `nba-tour` no aparelho). Seção Conta › 🧭 Ajuda (`helpUI()`).
- Tabela: opções `☝️ Um por vez`, `📂 Abrir todos` e `📁 Recolher todos` (`stSetMode`, `stMode`, travadas por `stBusy` durante 450 ms).
- Meu time: os blocos do time ganham uma linha laranja que corre em volta (40% do contorno, `@property --snk` + `conic-gradient` + máscara). Com "reduzir movimento" o contorno fica parado.
- Alertas (`toast(html, cor, {shake, ms})`): o aviso "Limite de 3 telas simultâneas" treme e fica 3,6 s.
- Logos giram como moeda ao abrir e ao rolar (`coinSpin`).

- **Falas +18 misturadas (2026.12.29.2):** `btLine(c,kind,pos,pico)` devolve `{ix, x18}`. `btX18(chave,kind,pico)` decide pela semente da sala com `X18P` (chance por tipo de fala; +20% no pico) e `X18S` (seguidas: com 2, a próxima é normal; com 1, chance × 0,6). `btFalas(kind,x)` escolhe o banco; cada banco tem a própria ordem sem repetição (`btPerm(semente:tipo[:x])`). `btSay` aceita `o.x18`; chamadas sem ele (prévias) usam `X18P` ao acaso.
- **Escala de espaçamento (2026.12.29.2):** tokens `--sp-1`…`--sp-6` (4/8/12/16/24/32 px), `--lh-txt`, `--lh-tit`, `--gap-btn` no fim do último `<style>`, com as regras de respiro entre título, texto, botões, cartões e notas, e o #admin (`#adRoot>.card`). Valores novos só pela escala.
- **Segurança (2026.12.29.2):** `safeUrl(u)` (só `https://` sem aspas/`<>`) nos `href` vindos de dados; `dlogSafe(v)` mascara e-mail e código de convite e corta textos longos antes de gravar os logs; `pwaInit()` insere a meta CSP `object-src 'none'; base-uri 'self'` no site; todo `target="_blank"` com `rel="noopener noreferrer"`. Checklist completo no agente `.claude/agents/seguranca.md`.
- **Privacidade e direitos (2026.12.29.3):** `privUI()` (Conta › 🔒 Privacidade, `data-csec="priv"`, `#ctPriv`), `CONS`/`consSet()` (`nba-cons`: `x18`, `ntf`, `priv`, `privv`), `privExport()` → `dlJSON()` (no artifact mostra o texto com `dlogShow`, porque o visualizador não deixa baixar), `privWipe()` (APAGAR + 2 toques, `FB.fs.doc(p).delete()` nos 4 documentos, limpa `nba-*`, `signOut`, recarrega). Durante a exclusão, `window.__WIPE` faz o adaptador do site e o `bfW` ignorarem gravações.
- **Rate limit (2026.12.29.3):** `rlOk(chave, ms, máximo por minuto)` no começo de `btCall`, `btRev`, `btNew`, `btJoin`, `joinCode`, `createGroup` e `adAdd`; registra `limite` no `dlog`.
- **Backup manual (2026.12.29.3):** `adBackup()`/`adBkUI()` no #admin (`#adBk`) baixam players, picks, groups e `ADL`.
- **Conformidade:** quadro dos 40 requisitos, resposta a incidentes e pendências do dono em `docs/CONFORMIDADE-SEGURANCA.md`. Regras revisadas em `firestore.rules` (publicar no console).
- **Movimento e micro-interações (2026.12.29.4):**
  - Tokens no fim do último `<style>`: `--ease-spring`, `--ease-out`, `--mx-1/2/3`, `--spotC`, `--scrim`.
  - No script, o bloco `MX`:
    - `mxOut(el)` exclui a mesa;
    - `.mxTap` no `pointerdown`;
    - magnético, spotlight (`.mxSpot`, `--mxx/--mxy`) e `#mxCur` só com `(hover:hover) and (pointer:fine)` e sem `RM`;
    - `mxReveal()` (IntersectionObserver `MXIO`, `.rv`/`.rvIn`), chamado pelo `route()`;
    - `#mxTop` com `mxTopUI()` (`--mxTopB` acima da barra de abas e do `#testBar`);
    - rolagem suave em `a[href^="#"]` que apontam para ids que não são telas.
  - Alvos `pointer:coarse` ≥ 44 px; setas das roletas e rostos com área de toque por `::after`.
  - Padrão e checklist no agente `.claude/agents/motion.md`.
- **Licenças das referências de desenvolvimento:** agentes `seguranca`, `jogos` e `motion` adaptados de VoltAgent/awesome-claude-code-subagents (MIT, © 2025 VoltAgent). Princípios públicos usados: lei de Fitts e limite de 400 ms (Doherty). Nenhum código de terceiros foi copiado para o `index.html`.
- **2026.12.29.5:**
  - **Dado:** `.btDdK` (núcleo do cubo) + faces com raio de 18% e fundo `#2a2320`. `DMOV`/`dmovSet()` (`nba-dmov`, Conta › Visual `#dmvSeg`) liga os handlers de arrastar e chacoalhar no `btDdOpen`; no iOS, `requestPermission` no primeiro `pointerdown` do painel.
  - **Config do app pelo admin:** `appCfg()` lê `picks/<u>.appCfg` com `by:'admin'` (a mais recente vale); padrão `APP_DEF={tilt:1}`; `adCfgUI()` no #admin.
  - **Carta ampliada:** `cardZoom` usa `TILT` (admin + RM); `deviceorientation` relativo à posição de quando abriu; classe `.notilt`.
  - **Tutorial:** `TUT_BT` ([título, texto, ação]), `tutOpen/tutGo/tutRender/tutClick/tutClose`, partida local `tutDeal/tutBotPlay/tutResolve/tutPow` (sem `btSave`, sem `bh`), dado `tutRoll/tutDiceIn`, narração `tutMan/tutSay/tutStop` (vozes-tut.json; arquivo individual no site, sprite no artifact), entradas `tutCardHTML()` e `[data-tutbt]`. O gerador `tools/gerar_vozes.py` ganhou o conjunto `tutorial` (`nopre`, `t-`, `sprt-`).
  - **Barra de abas:** `navPill()` (pílula `.navPill` absoluta dentro de `nav.tabs .in`, chamada no `route()`, no resize, no orientationchange e no `#navTog`), animação `navPop` no svg da aba ativa.
- **2026.12.29.6:** `img/dado.webp?v=2` limpo por `tools/dado_cantos.py` (original em `assets/dado-original.webp`); `openMany` recusa quantidade inválida; `firestore.rules`: `appCfg`/`somCfg` só por admin; bateria de 14 ataques em `docs/CONFORMIDADE-SEGURANCA.md` §7 (teste `t11.py`).
- **2026.12.31 (limite de 3 telas):** `wBlock(d,k)` testa o início do jogo novo e cada início/fim dos outros dentro do intervalo dele; só bloqueia se em todos esses pontos houver 3 ou mais. `wValid(d,o)` aceita um jogo se menos de 3 dos já aceitos (que começaram antes) terminam depois dele.
- **2026.12.31.2 (atualização automática):** `<meta name="app-ver">` no topo do `<head>` (sempre igual a `APP_VER`); `verCheck(force)` baixa `./?v=` com `Range: bytes=0-4095`, a cada 3 min com o app visível e em focus, visibilitychange, pageshow e online; `verGt` impede voltar para uma versão mais velha; depois `appRefresh(false)`.
---

## 5. Tarefas do Claude (opcionais)

Enquanto o Claude estiver em uso, duas tarefas agendadas complementam o app:

- **Atualizar Basquete no bolso** (de hora em hora, 14h40–2h40 de Brasília): escreve textos em português, vídeos oficiais e recordes no artifact e copia o `index.html` para o GitHub.
- **Conferir logos e astros** (dia 1 de cada mês): avisa se algum time trocou de logo ou se há jogador sem desenho.

Se o Claude deixar de ser usado, basta desativar essas tarefas. A GitHub Action continua mantendo os dados.

---

## 6. Versões e publicação

- A versão aparece em Conta (constante `APP_VER`, formato `AAAA.MM.DD`, com `.2`, `.3`… quando sai mais de uma no mesmo dia). Quando ela muda, o workflow `.github/workflows/versao.yml` cria sozinho a etiqueta (*tag*) `vAAAA.MM.DD` e uma *Release* no GitHub com as notas daquela versão tiradas do `CHANGELOG.md`.
- Toda mudança de código: atualizar `APP_VER`, `CHANGELOG.md`, este documento e fazer o commit com mensagem em português.
- Commits automáticos: "Dados automáticos (ESPN): …" (GitHub Action) e "Atualiza dados: …" (tarefa do Claude). Eles não mudam a versão.

## 7. Problemas comuns

| Sintoma | O que fazer |
|---|---|
| "Permita pop-ups" ao entrar | Liberar pop-ups para o site; o login é por janela |
| Login não funciona num endereço novo | Adicionar o domínio em Firebase › Authentication › Authorized domains |
| Dados parados | Aba Actions: ver se "Atualizar dados da NBA" está rodando; rodar à mão |
| ESPN mudou o formato | Ajustar `scripts/nba-dados.mjs` e as funções `espnDay`, `espnStandings`, `espnLeaders`, `rostLoad` no `index.html` |
| Rosto errado num jogador | Conferir a ordem de `FACE_ORD` contra a grade `img/jogadores.webp` |

### Carta Diamante 💎 (desde 2026.12.21.14)
- `RAR[4]` = Diamante (8 partes, cor `#5ee0ff`); `DONEC[4]` = 600 moedas ao completar; `DUPC[4]` = 150 por parte repetida.
- Cada jogador tem duas cartas: a da temporada (`c_<nome>`, raridade 0–3 pela média de pontos) e a Diamante (`d_<nome>`, r = 4) com os **totais da carreira**.
  - `diaPool()`: os mesmos jogadores de `cardPool()` com chave `d_`; `diaS(nome, jogadorDoElenco)` soma `data/historico.json` (temporadas < `CUR_Y`: jogos, pontos, rebotes, assistências) + a temporada atual do elenco ao vivo (`pts`, `rpg×gp`, `apg×gp`). Sem histórico carregado, usa a cópia guardada na carta (`CARDS.f[d_...].s`).
  - Os campos `s.ppg/rpg/apg` da Diamante guardam os totais (nomes mantidos para reaproveitar `tcard`, `btCard`, `btMini`); `tcard` mostra números inteiros e recalcula ao vivo (`diaLive`), menos na Batalha (`fix:1`, valor congelado da partida).
- Imagens: `img/cartas.webp?v=2` agora tem 7 quadros de 600×800 (Comum, Rara, Épica, Lendária, Verso, Bloqueada, **Diamante**); `tcbX(r)` dá a posição (r 0–3 → r×100/6 %, Diamante → 100%; Verso 66,667%; Bloqueada 83,333%). Moldura gerada por `tools/cartas_diamante.py` a partir de `assets/carta-diamante.jpg` (imagem do usuário).
  - Peças com cadeado: `PEC[4]` = grade 2×4 (7 peças de 300×184; a última linha deixa o selo "DIAMANTE" à mostra), tile em `img/pecas.webp?v=2` (y = 1000; `PEC_H` = 1184).
  - Brilho: `.tc.tr4::after` (faixa que passa, parada com `prefers-reduced-motion`); no álbum, contorno azul (`.rc.r4`); selo 💎 e texto escuro sobre o azul (`fgOn`).
- Caixas (`BOXES[*].odds`, 5 valores, soma 100): diária e comum 65/25/8/1,6/0,4 · rara 50/33/13/3/1 · lendária 35/35/21/7/2. `rollR` percorre `odds.length`. Partes Diamante vão para uma Diamante já começada 85% das vezes (`drawFrag`); tênis e bolas não saem como Diamante.
  - Tabela de chances em Cartas › Regras (`.cdOdds`).
- Álbum: filtro Diamante; "Todas" + Diamante lista as 500 bloqueadas; "Todas" sem filtro continua só com as da temporada. `cardsDone`/`btOwn`/álbum aceitam chaves `c_` e `d_` (Colecionador de cartas conta as Diamante).
- Batalha: `BT_Q` com pesos `[1,2,3,4,4]` → `[D,L,E,R,C]` (14 = 1/2/3/4/4; Diamante a partir de 8 cartas, no máximo 1); `btQr(n,r)=BT_Q(n)[4-r]`. Sem Diamante completa, entra uma emprestada 🔁 de `diaBorrow()` (totais de carreira entre 50% e 90% da liga). Na hora de Jogar, o anfitrião recalcula os valores pela chave (Diamante = `diaS`), fixa `r` pela chave e corta Diamante a mais. Na mesa: `.btcd.btDia` (contorno azul) e selo 💎.
- Primeira vez `a_diamante`; Modo Teste: botão "🧪 Ganhar uma carta Diamante completa" (`testDia`) e bots com Diamante (`tbDeck`).

### Ajustes de 2026.12.22
- **Batalha, escolha com mouse:** `pointerdown` guarda a carta (`BT.pd`) e o `pointerup` resolve a escolha pelo elemento sob o ponteiro (`btPick`), mesmo que a mesa tenha sido redesenhada entre apertar e soltar (antes o `click` se perdia). `btRender` não redesenha por conta do relógio enquanto o botão está apertado (até 0,9 s). `resize`/`fullscreenchange` passam por `btResize` (espera 160 ms e só redesenha se o tamanho mudou de fato, comparando com `BT.wh`). Clique depois de um `pointerup` resolvido é ignorado (`BT.pu`).
- **Sua mão maior:** `cw` = 9,4% da largura da mesa (60 a 140 px), leque em até 44% da largura; as mãos acompanham. Adversários sem mudança. Contorno amarelo ao passar o mouse.
- **Cartas › Regras e extrato abertos:** `cdPaint` só troca o HTML da aba quando ele mudou e reabre os `<details>` que estavam abertos (pela classe), mantendo a rolagem (a atualização a cada 5 s fechava tudo).
- **Coroas do ranking:** `bust(pl,lv,crown)` aceita 1 (ouro), 2 (prata), 3 (bronze) (`CRW`, `crownSVG`); no ranking a coroa segue a posição do período mostrado (`o.rank` 1–3 com pontos). A coroa do seu próprio jogador (topo e Meu jogador) continua sendo a de quem venceu o último dia fechado num grupo (`isKing`).
- **Avatar do menu:** `skinIcon` com `clipPath` circular (o botão deixa transbordar para a bolinha de aviso). **Cabelo atrás da roupa:** `hairBack()` desenha a parte de trás do cabelo antes da camisa e `headSVG(...,noB=1)` não repete; vale para o ícone do menu e os avatares dos rankings (`bust`).
- **Cartas por jogador na sala:** `room.n` (5–14, padrão = baralho de quem criou; salas antigas = 14, `btRoomN`). O anfitrião escolhe em `.btRn` (`data-btf="rn"`); `btSnap(n)`; no lobby, o `btTick` ajusta o baralho de quem já está pronto quando `n` muda (uma vez por sala e quantidade, `BT.rsn`), e os robôs do Modo Teste também. `btStart` exige todos com `n` cartas e corta em `n`. Assinatura do lobby inclui `n` e o tamanho dos baralhos.
- **Filtro de tênis e bolas:** com Mostrar = 👟 Tênis e bolas, o álbum troca os filtros gerais por `cdCzFil()`: tipo (`cdCzK` t/b), raridade Comum–Lendária com liberados/total (`cdCzR`) e situação (`cdCzS` lib/falta).
- Primeiras vezes novas: `a_btqtd`, `a_cosfil`.

### Ajustes de 2026.12.22.2
- **Centro da mesa (`SL`):** 1 em cima + 3 embaixo. `t` [46,8; 27,8; 6,4; 11,6], `l` [37,2; 44,7], `b` (você) [46,7; 44,7] sobre a bola, `r` [56,2; 44,7] (largura 6,6, altura 13,9). `.btMid` desceu para `top:59,6%` (cobre o rótulo da imagem). `img/mesa.webp?v=2`: a marcação tracejada de baixo foi apagada com `tools/mesa_slot.py` (copia o piso das mesmas linhas 150 px à direita e refaz a linha central).
- **Sua mão:** `cw` = 11,6% da largura da mesa (64 a 170 px), leque em até 50% da largura, `bottom` = 7,5% da altura da mesa (antes 0,6%).
- **Mão do jogador de cima:** `.btOHt` com `rotate(180deg)` (pulsos para a borda, cartas para o centro) e `top:2,4%`; a máscara gira junto.
- **Suas fichas:** `CH.b` = [91,2; 79] (canto de baixo à direita, acima do botão Jogar).

### Ajustes de 2026.12.22.3
- **Mão na Batalha:** `H` só tem cartas quando é sua vez num lance de que você participa (`myTurn&&inHand`, inclusive desempate, em que `handOf` devolve o baralho inteiro) ou quando ainda restam cartas nas rodadas normais (`cnt>0`). Antes, `inHand&&!D.rev` mostrava o baralho inteiro depois da última carta e depois da jogada no desempate.
- **Transição:** `BT.hm`/`BT.hT`/`BT.hDir` (por sala, `BT.hk`) marcam quando a mão passa de vazia para cheia (`.btH2.hIn`) ou o contrário (`.btH2.hOut`, desenhada com as mãos do último desenho guardadas em `BT.hLast`). Animações de 0,55 s com `translateY(calc(var(--cw)*3))`; redesenhos no meio usam `animation-delay` negativo. Com `prefers-reduced-motion`, `.hOut` fica `display:none` e `.hIn` sem animação.
- **Peças da Diamante:** `PEC_D` ganhou o 7º valor (altura na carta, 200 em 800); `pecCss` usa `p[6]` para a altura e estica a peça de 184 do `img/pecas.webp`. As 7 peças cobrem as 4 linhas da carta inteira (antes sobravam 64 de 800 embaixo).

### Ajustes de 2026.12.22.4
- **Ordem da mão:** `sort` por `btVal(carta, attr)` crescente; empate → `btStr` → índice do baralho. Na rodada `all`, só `btStr`.
- **Reordenação animada (FLIP):** antes de trocar o HTML, `btRender` guarda a posição x de cada `.btFanH .btHc` por `data-i`; depois aplica `translate` com a diferença (classe `.flip` sem transição) e solta com transição de 0,42 s. Desligado com `prefers-reduced-motion`.
- **Destaque e escolha:** `translate` (propriedade separada do `transform`, que guarda o leque) sobe a carta em `:hover` (só `hover:hover` e `pointer:fine`) e em `.hov` (dedo deslizando: `pointermove` + `elementFromPoint`, `btHov`). `.btH2 .btHc.sel{scale:1.22}` e subida de 30% de `cw`. `.btFanH{touch-action:none}` para o navegador não cancelar o deslize.
- **Toques:** `pointerup` depois de deslizar (> 14 px) só escolhe (`BT.sel`, `BT.selT`); toque parado chama `btPick`, que só joga se a carta já estava escolhida há mais de 0,3 s. `btRender` não redesenha (sem `force`) enquanto o dedo desliza (`BT.pd.mv`).

### Ajustes de 2026.12.22.5
- **Emblema `lapidador`** (`BDG`, depois de `cartas`): 💎 Lapidador, metas `[1,2,3,5,10,20]`, valor `diaDone()` = chaves `d_` completas em `CARDS.f` (só para o próprio jogador, como `cartas`). As moedas vêm sozinhas da linha "Nível de emblema" (50 por nível).
- **Colecionador de emblemas:** a última meta (`tot`) soma os níveis de todos os emblemas **menos** o Lapidador, para o teto ficar igual ao de antes.

### Ajustes de 2026.12.22.6 — Vintage e caixas novas
- **Raridade 5 = Vintage** em `RAR` (8 partes, cor `#c8a165`); `DONEC[5]=450`, `DUPC[5]=110`. Chave `v_<id da Basketball-Reference>`.
- **`vinPool()`**: monta do `TODOS` (`data/todos-jogadores.json`, carregado por `todLoad`/`vinLoad` ao abrir Cartas) os aposentados (`ultima < CUR_Y`), com `jogos >= VIN_MIN` (300) e fora dos elencos atuais; `p` = média por jogo (`pontos/jogos` etc.), `y0/y1` = primeira e última temporada, `k` = primeiro time de `times` que exista em `T`.
- **Caixas** em `BOXES`: `vintage` (500, 4 partes, odds `[0,0,0,0,0,100]`, `vin`, `noCos`) e `diamante` (1.200, 6 partes, `[0,0,45,30,10,15]`, `min:3`, `floor:2`, `noCos`). `odds` = [Comum, Rara, Épica, Lendária, Diamante, Vintage]. `openBox` sorteia Vintage em `vinPool()`; sem pool carregado, a Caixa Vintage fica "Carregando…". `drawFrag` usa a preferência de 85% pelas começadas também na Vintage.
- **Arte:** `img/carta-vintage.webp` (moldura 600×800, `.tr5 .tcb`), `img/peca-vintage.webp` (peça 300×200 esticada em `.tr5 .tcx`; posições = `PEC_D`), `img/caixas.webp?v=2` com 5 caixas (`500%`), `img/caixa-vintage.webp` e `img/caixa-diamante.webp` (12 quadros). Scripts: `tools/cartas_vintage.py`, `tools/caixas_arte.py` e `tools/caixas_frames.py` (agora aceitam os nomes, ex. `vintage,diamante`).
- **Batalha:** `btSlot(r)` põe a Vintage (5) nas vagas de Lendária (3) em `btSnap`, montagem automática, troca de tamanho, limite ao escolher e contagem; `btPool` inclui `vinPool()`; na largada o anfitrião mantém `r:5` (`isVin`).
- **Emblema** `velhaguarda` (`vinDone()`, `[1,2,3,5,10,20]`), fora do teto do Colecionador de emblemas. `EXPF` ganhou `a_vintage`; a última meta do Explorador é `EXPF.length-1`.
- Modo Teste: `testVin()` (botão `data-tvin`).

### Ajustes de 2026.12.22.7 — cadastro de jogadores e imagens 32 bits
- **`data/jogadores.json`** = `{v, fonte, img:'img/32bits/{id}.webp', iv, campos, p:{id:[nome, pais, posicao, franquias, primeira, ultima, jogos, pontos, rebotes, assistencias, situacao, imagem]}}`. Gerado por `tools/jogadores_json.py <planilha.xlsx> data/nba.json img/32bits data/jogadores.json` (aba Carreira da planilha; situação 'a' = no elenco do `nba.json`, com homônimo antigo descartado pela última temporada; duplicata conhecida em `MESMO`).
- **App:** `jogLoad()` (ao abrir Cartas/Batalha, via `vinLoad`), `JOGN` (nome → id, preferindo o ativo), `jogId(nome, key)` (`v_<id>` direto), `jogImg(id)` (URL com `?v=iv` só se imagem = 1), `jogPais(id)`. Em `tcard`, a foto usa `.tcp.tcp32` com a imagem 32 bits quando existir; senão, os bustos atuais; senão, as iniciais.
- **`vinPool()`** usa o cadastro (situação ≠ 'a', última < `CUR_Y`, jogos ≥ `VIN_MIN`, nome fora dos elencos ao vivo); se o cadastro não carregar, volta ao `data/todos-jogadores.json`. A chave `v_<id>` não mudou (cartas já ganhas continuam).
- **Plugar imagens:** `python3 tools/plugar_imagens.py <pasta> img/32bits data/jogadores.json` → aceita `busto_<ID>.png`, `<ID>.png` ou `<Nome>.png` (sem homônimo); fundo `#FF00FF`/`#00FF00` vira transparente; 256×256 (vizinho mais próximo quando o lado é múltiplo de 256); marca imagem = 1 e sobe `iv`. Depois: commit de `img/32bits/` + `data/jogadores.json` e enviar os mesmos arquivos ao artifact (`publish_files`).
- **Desde 2026.12.23.3:** as 5.169 imagens estão em `img/32bits/` (35 MB) e `imagem` = 1 em todo o cadastro. Originais 2048×2048 na pasta do PC `imagens\Jogadores` (`<Nome> - <ID>.png`); para trocar uma, renomeie para `<ID>.png` e rode o script só com ela.
- **Colecionador de cartas:** metas `[1,5,15,30,60,100,200,500]`; no teto do Colecionador de emblemas ele conta como 7 níveis.

### Ajustes de 2026.12.22.8
- `VIN_MIN=1`: todos os aposentados do cadastro viram Vintage (4.668). Em `vinPool()`, nome igual a alguém dos elencos ao vivo só exclui quem tem última temporada ≥ `CUR_Y-2` (homônimos antigos ficam).

### Ajustes de 2026.12.22.9
- `VIN_PRI=150`: em `drawFrag`, para a raridade 5, quando não cai na preferência pelas cartas começadas, a lista fica só com quem tem `gp >= VIN_PRI` (se houver alguma ainda não completa). Os demais só entram quando essa lista acaba.

### Ajustes de 2026.12.22.10 — caixa diária e recompensas de atualização
- `BOXES.diaria` = 6 partes, `odds [60,27,10,2.6,0.4]`, `min:1`; `BOXES.comum.n` = 4. Em `drawFrag`, a preferência pelas cartas começadas nas raridades 0–3 subiu de 0,35 para 0,6.
- **`UPREW`** (lista de recompensas por versão: `{id, c: moedas, x: caixas diárias extras, t: texto}`). `upRewCheck()` roda 1,8 s depois de `cardsInit` (já com os dados da conta juntados): para cada id ainda sem registro, grava `CARDS.rw[id]` = 1 (quem já jogava: caixas abertas, cartas, 8+ primeiras vezes ou Basketball Friends) ou 0 (conta nova), soma `x` em `CARDS.xg` e mostra a janela `.upRew` (`upRewShow`). `cardsMerge` junta `rw` (maior valor por id) e `xg`/`xu` (máximo), então outro aparelho não recebe de novo.
- `coinsEarned`: linha `atualiz` = soma de `c` dos ids com `rw[id] === 1`; `nba-coinseen` é ajustado para o aviso genérico de moedas não repetir o valor.
- Caixas extras: `xdLeft() = xg - xu`; `boxOk('diaria')` aceita se a de hoje já foi aberta e há extra; `openBox('diaria')` usa a de hoje primeiro, depois soma em `xu`.

### Ajustes de 2026.12.23 — prêmios em caixas, emblemas, missões e horários
- **`bust()`**: o `<span class="bav">` recebe largura/altura iguais a `sz` (antes ficava em 40 px e o SVG maior vazava). `.btTop` com gap 16 px; Regras (`btRulesHTML`) antes do cartão do jogador; blocos da Batalha com 22 px (26 px no computador).
- **Caixas grátis:** `xdLeft() = xg + boxEarned().total − xu`. `boxEarned()` (memorizado em `bfMemo.bxE`) soma `CARDS.fw` (vitórias do Meu time registradas), `CARDS.bw` (`{sábado: 'gid:posição'}`, pódio do grupo de prêmios, fixo por semana), `btPodWeeks()` (pódio semanal da Batalha) e `precWeeks()` (semanas fechadas com 15+ palpites decididos e mais de 65% de acertos). `boxSync()` (2,6 s depois de `cardsInit`) faz os registros e avisa caixas novas (`nba-boxseen`). Grupo de prêmios: `players/<uid>.pg` (`prizeGroup()`), caixa de seleção `.bfPg` no cartão do grupo. `cardsMerge` junta `fw`, `bw`, `dd`.
- **Batalha:** resultado ganha `tw` (desempates vencidos, passos `kind:'tie'` com vencedor único); `btHist` lê `tw`.
- **Missões:** `todayMis()` = `m_caixa` + 4 sorteadas pela semente; novas `m_batalha` (`dayAct('btjogo')` no `btRecord`), `m_lideres`, `m_rodadas`, `m_recordes` (o roteador chama `dayAct(<tela>)`).
- **Moedas:** `semcheia` (semanas fechadas com 5+ dias em `visitSet()`, 40) e `marco` (`cardsDone()/25`, 100).
- **Emblemas** `NEWB` (20) em `badgesNew(uid)`; ficam fora do teto do Colecionador de emblemas. `LVL` ganhou Lenda/Ícone/GOAT.
- **Actions:** `atualizar-dados.yml` com `0 11 * * *` e `23 17-23,0-6 * * *`; `historico.yml` `37 11 * * *`; `nba-dados.mjs` relê a temporada inteira às 11h UTC.

### Ajustes de 2026.12.23.2 — validador de jogo finalizado
- **Causa do bug Bulls × Heat:** `livePoll()` buscava `scoreboard?dates=META.dia` com a data embutida (21/12); `ghData()` → `rollDay()` virava a rodada para 23/12 antes da resposta, e o placar de 21/12 entrava no jogo de hoje (`TODAY.find` só por `a`/`h`).
- **`finOk({d,dia,ms,st,done,nm,as,hs})`** (perto de `fmtD`): `d === dia` (dia do jogo nos EUA, `evDay(ms)=fmtD(ms-4h,ETZ)`, contra a rodada exibida); `Date.now() >= ms + FIN_MIN` (90 min); se `st` vier, `st==='post'`, `done!==false` e nome sem POSTPON/CANCEL/SUSPEND/DELAY/FORFEIT; `as>0`, `hs>0`, `as!==hs`. Alerta: `finAlert()` → `console.warn('[placar] …')`.
- Auxiliares: `finTip(d,g)` (TIPS ou horário do card), `finG(g)` (Final de um card de `TODAY`), `gameOk(x,s)` (linha de `GAMES`: placar válido, data ≤ rodada; na data da rodada exige início + 90 min), `finFix()` (chamado no início de `today()`: desfaz Final inválido em `TODAY`, tira de `GAMES`/`GRES` resultados inválidos de ontem/hoje e apaga `WEND` impossíveis).
- **Onde vale:** `espnDay` expõe `done` (`completed`); `espnSync` (push em `GAMES`, montagem de `TODAY` e `YDAY`); `livePoll` (guarda `qd`, descarta se `META.dia` mudou, se `evDay` ≠ rodada ou se o horário difere do card em mais de 6 h); `ghData` e `rollDay` usam `gameOk`; `status()`, `favResult()`, `roundGames` e o fim de jogo do "Assisti?" usam `finG`; `wEnd()` só aceita fim guardado > início + 90 min.
- **Adiado:** `g.pp=1` quando a ESPN diz adiado/cancelado/suspenso; `status()` mostra "Adiado" e `started()` fica falso.
- **Virada de dia:** `rollDay()` marca `META.rolled=1`; `espnSync` remonta `TODAY`/`YDAY` também nesse caso (antes os resultados de ontem ficavam vazios).
- **`scripts/nba-dados.mjs`:** `post` só com `state==='post' && completed===true`, sem adiado/cancelado, placar > 0 e diferente e início + 90 min.

### Ajustes de 2026.12.23.4 — profundidade do jogador na carta ampliada
- `cardZoom()` embrulha o `.tcp` da carta ampliada numa janela `.tcw` (mesma posição da janela da foto, `clip-path` com a base cortada na borda da janela). Só na carta ampliada; álbum sem mudança.
- O `tilt` grava `--px`/`--py` (-1 a 1, posição do dedo/mouse) junto com `--rx`/`--ry`; `rest` zera. `@property --px/--py` (`<number>`) deixa a volta e o balanço (`tczsway` também anima `--px/--py`) suaves.
- `.tcw .tcp`: `transform: translate(px·--d %, 2,5% + py·2%) scale(--s)`, origem embaixo, `drop-shadow`, `will-change:transform`. Padrão `--d:5; --s:1.06`; Lendária/Diamante/Vintage completas (`.tr3/.tr4/.tr5.tdone`) `--d:7; --s:1.24` e `clip-path: inset(-45% -4% 0 -4%)` (a cabeça passa da borda de cima).
- Não dá para usar `translateZ`: a face da carta tem `overflow:hidden` (cantos arredondados), o que achata o 3D; por isso a profundidade é paralaxe em 2D.
- "Reduzir movimento" (`.tcz.rm` e a media query): jogador parado.

### Ajustes de 2026.12.23.5 — retrato do jogador com fonte única
- `pId(nome,{t,key,id,pref})`: chave `v_<id>` ou `id` direto; senão `JOGM[fnorm(nome)]` (todos os IDs do nome, montado no `jogLoad`); homônimos: time em `franquias` (campo 3), depois situação `pref` (`'a'` padrão, `'r'` nos Recordes de aposentados e nas Vintage), depois mais jogos (campo 6). `jogId(nm,key,t)` agora chama `pId`.
- `pFoto(nome,o)` → `{u, id}` (32 bits via `jogImg`) | `{sp, id}` (índice em `FACE_IX`, desenho antigo) | `null` (iniciais).
- `face(n,t,pref)` e `faceI(n,t,pref)` usam `pFoto`: classe `.p32` com `background-image` (círculo: `background-size:170% auto; background-position:50% 22%`; Comparar `150%`/`30%`); `faceI` ganhou iniciais (`.phi.p0`). `tcard` usa `pFoto` (Cartas, carta ampliada e Batalha). `pl()` (Destaques de ontem) usa `face`.
- `jogLoad()` roda 0,7 s depois de abrir; ao terminar, `pRefresh()` redesenha Líderes, Cestinhas, Destaques, Recordes, Elenco aberto e Comparar (Cartas e Batalha já eram redesenhadas).
- Auditoria de nomes (23/12): elenco 501, líderes 24, cestinhas 61, recordes 41 e desenhos antigos 496 — todos com ID no cadastro.
- Regra em `docs/ROTINAS.md` (imagens, item 5) e em `.claude/agents/front-end.md`.

### Ajustes de 2026.12.27 — 4 caixas diárias e caixas em lote
- `DAILY_N=4`; `CARDS.dn={d,n}` guarda quantas diárias foram abertas no dia (`todayBR`, meia-noite de Brasília). `dUsed()` (compatível: `CARDS.daily===hoje` sem `dn` conta 1) e `dLeft()`. `CARDS.daily` e `CARDS.dd` (dias com diária) continuam. Sincronização: `dn` do mesmo dia fica com o maior `n`; dia mais novo vence.
- `boxOk('diaria')` = `dLeft()>0 || xdLeft()>0`. `boxRoll(t)` sorteia e cobra UMA caixa (diária do dia → extra `xu` → moedas); `openBox(t)` = uma com animação; `openMany(t,n)` abre `n` (até `BOX_LOT=50`) e mostra `boxSummary()` (agrupado por carta: completas com `cardHTML`, partes por raridade, repetidas, moedas). `boxMax(t)`: diária = restantes + extras; loja = `floor(coins()/preço)`.
- `boxBuy(t)`: janela `.bxbuy` com −/+, campo numérico (1 a Máx.), botão Máx., custo total e saldo depois; Enter confirma, Esc fecha. Na interface: `[data-boxall]` (Abrir todas) e `[data-buyn]` (Várias…).
- Missão `m_caixa`: `dUsed()>0`. Emblemas: `diarias` = dias (rótulo novo), `caixas` + nível 1000. `UPREW` 2026.12.27: 250 moedas + 3 caixas.

### Ajustes de 2026.12.28 — garantia por tipo de caixa e recompensa retroativa
- `BOXES[t].gt=[raridade, quantidade]`: comum `[0,2]`, rara `[1,2]`, lendária `[3,1]`, vintage `[5,4]`, diamante `[4,1]`; a diária não tem `gt` (segue `min:1`). Em `boxRoll`, as primeiras `gt[1]` partes saem obrigatoriamente da raridade `gt[0]` (carta de jogador; o sorteio de tênis/bola é pulado nelas); as outras seguem `odds`/`min`/`floor`. Depois o resultado é embaralhado. `gtTxt(t)` e `RARPL` montam os textos.
- `CARDS.ob[tipo]` conta as caixas abertas por tipo (junta com o maior valor entre aparelhos).
- `UPREW` ganhou `dyn:'gasto'` (2026.12.28): na hora de receber, o valor = `CARDS.spent` é gravado em `CARDS.rwc[id]` (junta com o maior valor); `coinsEarned().atualiz` usa `rwc` para entradas `dyn`. Conta nova (sem histórico) fica com `rw=0` e não recebe.

### Ajustes de 2026.12.28.2 — apostas, últimas batalhas e revanche
- `BT_CH=5`, `BT_BMAX=3`. `picks/<id>.bt.be[passo]` = fichas apostadas (junto com `mv`). `btSim` recebe `G.be`, guarda `stock` por jogador e, em cada passo (menos `tie`), `st.bet`, `st.gain` (pontos ganhos = 1 ou 2 + aposta) e `st.lost` (fichas perdidas); jogada por `au` aposta 0. O placar soma `st.gain`. `btPlay` grava `be` com `BT.bet` (zerado a cada passo, `BT.betK`).
- Mesa: `.btBetBar` (0–3, mostra o que ganha/perde), `.btBet` na revelação, `.btChips`/placas = estoque (`stk(u)`).
- `bh` ganhou `bw` (rodadas vencidas com aposta), `rv` (revanche), `t` (hora) e `k` (cartas). `btLast()`/`btLastHTML()`: últimas 3 (participantes de `btHist`).
- Revanche: `btRev(rid)` cria sala privada com `room.rv` e `room.inv` (convidados) e fica pronto. `btInvs()`/`btInvCheck()` (chamado em `btData`, a cada atualização do Firestore) mostram o aviso `.btInvD`; Aceitar → `btJoin` + pronto automático (`BT.autoRd`); Recusar → `bt.dec = rid`. Robôs: `tbTick` responde a `room.inv` (85% aceitam) e aposta.
- Emblemas `btaposta` (soma de `bw`) e `btrevanche` (`rv` com 1º lugar). `UPREW` 2026.12.28.2: 100 moedas.

### Ajustes de 2026.12.28.3 — som da Batalha
- Motor junto da torcida: `SND_DEF={g:1,beat:.35,sfx:.8,voz:1,torc:1}`, `sndCfg()` (o `picks/*.somCfg` com `by:'admin'` mais recente; `SNDA` = prévia do admin), `sndV(k)` (0 sem `som`; `btMute`/`nba-btmute` zera beat, efeitos e falas). A torcida (`cheer`) multiplica por `sndV('torc')`.
- Beat: `beatBuild()` renderiza 4 compassos (90 bpm, 22 kHz mono, bumbo/caixa/chimbal com swing/baixo/acordes Am7–Fmaj7–Cmaj7–G7) em `OfflineAudioContext`; `beatOn/beatOff/beatVol`, `btAudio(on)` chamado em `btRender` e `btTick` (liga só com a mesa aberta, `body.btPlay`). Para em `hashchange` fora de #batalha e em `visibilitychange`.
- Efeitos: `sfx('throw')` (em `btPlay` e quando a carta de um adversário cai) e `sfx('flick')` (em `btHov` e `mouseover` das cartas, 90 ms de intervalo).
- Falas: `BT_FALAS` (win, lose, tie, last, gwin, glose), `btSay(u,tipo)` → fila `SAYQ` (máx. 3) → `sayNext()` (balão `.btSay` perto de `.btPlate[data-u]` + `SpeechSynthesisUtterance` pt-BR, perfil `BT_VZ` por lugar; espera o fim da fala + 320 ms; 6 s de segurança). Gatilhos: `btSayRound` (depois da revelação: um vencedor 80%, um perdedor 50–75%; empate 60%; começo da última rodada 75%) e `btSayEnd` (vencedor e um perdedor).
- #admin: `adSnd()` (sliders, Testar, Salvar → `writePick({somCfg})`).

### Ajustes de 2026.12.28.4 — 4 vozes e escolha da voz
- `audio/vozes/<voz>/<tipo>-NN.mp3` (francisca, antonio, thalita = Ava, grave = Andrew) + `spr-<voz>.mp3` (arquivo único por voz) + `vozes.json` (`vozes[]` com nome/sexo/rótulo/voz do serviço, `falas` = cópia de `BT_FALAS`, `falta` = falas que falharam, `spr[voz].m[tipo-NN]=[início,duração]`).
- Gerador `tools/gerar_vozes.py` (edge-tts; lê `BT_FALAS` do index.html; `--sprites` só refaz os arquivos únicos). Workflow `.github/workflows/vozes.yml` ("Gerar vozes da Batalha"): roda pelo botão e quando `index.html` ou o gerador mudam; commita só se algo mudou. Em 28/12/2026 o serviço gratuito tinha 2 vozes pt-BR (Francisca e Antônio) e as multilíngues Ava/Andrew; se uma faltar, o gerador cai para variações de tom.
- App: `VOZ_DEF`, `vozMan()` (manifesto), `vozFile`, `vozBuf` (fetch + decodeAudioData com cache), `btVozMap(seats)` (escolhidas primeiro; sem escolha recebe voz livre), `btVozU`, `btVoice(u,vi)` (reserva SpeechSynthesis com tom por voz, `BT_VZ`). `sayNext` toca o MP3 da fala pela Web Audio (volume `sndV('voz')`); se o arquivo não existe, usa o trecho do arquivo único (`VOZ.noLine`); sem nada, fala a voz do sistema.
- Preferência `pvoz` (−1 = não escolheu): `nba-voz`, `prefs.voz` (savePrefs/prefsInit), `players/<id>.voz` (bfSync). UI `#vozL` (`vozUI`, `vozPrev`), `#btMuteCk`. EXPF `j_voz`; teto do Explorador fixo em 68.

### Ajustes de 2026.12.28.5 — vozes pt-BR, falas sincronizadas, revanche, Conta › Som e efeitos sazonais
- **Vozes:** `tools/gerar_vozes.py` só aceita `pt-BR-*` (assert). Ids mantidos para não quebrar escolhas salvas: `francisca`, `antonio`, `thalita` = **Bia** (Francisca +12% / +22 Hz) e `grave` = **Tião** (Antônio −8% / −22 Hz). `vozFile` e o trecho do sprite recusam manifesto com voz não pt-BR; URLs levam `?v=<vozes.json.v>`. Reserva `speechSynthesis`: só fala se `btVoice()` achar voz `lang` pt*; senão balão por 1,2 s.
- **Falas sincronizadas:** `btSayRound`/`btSayEnd` usam `btHash(room.seed+':'+passo+':'+x)` para decidir se fala, quem fala e a frase (`btSay(u,kind,{h})`). A voz vem de `btVozMap(seats)` (depende de `players.voz`), igual em todos. Resultado idêntico ao evento `{speakerId,lineId,voiceId}` proposto, sem escrita extra no Firestore.
- **Presença por chegada:** `btRcv()` (em `btData`) guarda `BT.rcv[u]` = hora local em que `bt.v` de cada um mudou; `btAlive(u,now)` = eu, ou chegada < `BT_LIVE`, ou `ts` < `BT_LIVE`. Usado em assentos do lobby, anfitrião sumido, salas públicas e convites.
- **Convite de revanche:** `btTick` limpa só `.btCf:not(.btInvD)` e chama `btInvCheck()`; o convite some após 8 s ausente da lista (`dataset.miss`). Aceitar → `BT.dec[rid]=1` e `location.hash='#batalha='+rid` (o `route()` chama `btOpen(rid)` → `btJoin`). `BT.autoRd` só marca pronto quando o assento já aparece.
- **Começo para todos:** `btGoPlay()` (em `btData`) lembra `BT.pst[rid]`; na troca `lobby→play` da sala do anfitrião (um único documento), quem está em `seats` e não está na Batalha vai para `#batalha` com aviso. As escritas continuam uma por jogador (`picks/<uid>.bt`), sem corrida de sobrescrita.
- **Conta › 🔊 Som:** `section.ctS[data-sec=som]` + `#ctSnd`, `sndUI()`, `sndSet(k,v)`. `USND` (`nba-snd`, `prefs.snd`) = `{g,beat,sfx,voz,torc,m}` por cima de `sndCfg()` (padrão do admin); `m` zera o geral. Seletor de voz (`#vozL`, `vozUI`) e `#btMuteCk` moveram para cá; Meu jogador tem `#sndLink`. EXPF `c_som`.
- **Efeitos sazonais:** `FXON` (`nba-fx`, `prefs.fx`), `fxKind()` por data de Brasília (Páscoa por `fxEaster`; `window.fxForce` força um tema para teste), canvas `.fxSeason` (fixo, `pointer-events:none`, opacidade .55, z-index 4, ~30 fps, 18–46 partículas). Escondido com `body.btPlay`, `prefers-reduced-motion`, `document.hidden` ou desligado (`#fxCk` em Conta › Visual). Não confundir com `fxOn` (fogos de vitória antigos).

### Ajustes de 2026.12.28.6 — fonte única das cartas, paginação, sub-telas, Amigos, 10 vozes e animações da mesa
- **Cartas:** `cardDone(c)` = `c.dn===1 || c.n>=needOf(c.r)`. `cardSync()` (em `cardsUI`, `boxRoll`, `btOwn`; uma vez por catálogo, `CSYNC`) põe em cada `CARDS.f[key]` da temporada a raridade de hoje (`cardPool`); completa → `dn=1`; virou completa por baixar de raridade → `dn=1` + `DONEC`. `cardsMerge` preserva `dn`. `cardN(c)` = partes exibidas. Contadores do topo = catálogo (`byR` com `cardDone` dos itens do pool; `dP` no total); `cardsDone()` (emblemas, moedas) continua contando tudo o que já foi completado. `cardPool` sem chave repetida.
- **Sobreposição:** `.top` z 40 e `nav.tabs` z 41; `isolation:isolate` em `.cdAlb`, `.btGrid`, `.bsBody`, `.cdHead`, `.cdShop`, `.cdDaily`, `.btDeck`. A carta ampliada (`.tcz`, z 9995) continua acima. Não usar a classe `top` em outros elementos (é o cabeçalho).
- **Cosméticos:** `tcard`/`cardHTML` decidem por `c.kind` ou chave `t_`/`b_` → `tcos`/`cosHTML`, completando `kind/id/nm` por `cosList()`. Resultado da caixa passa a chave.
- **Paginação:** `PG={alb,btd}` (`p`, `o`), `PG_N=14`, `PG_ORD`, `pgSort`, `pgPage`, `pgBar` (`.pgBar.pgT` em cima com a Ordem), `pgGo`; cliques `[data-pgv]`, ordem `[data-pgo]` (`nba-pgord`), deslizar em `[data-pgw]` (touchstart/touchend, |dx|>55).
- **Batalha:** `BT.tab` ('guia', 'salas', 'cartas', 'ultimas', 'tabela') em `btHomeHTML`; `.btTabs [data-btt]`; `misGo` da missão abre Salas. Convite mostra "Bora jogar?" quando `room.rv` está vazio; a sala mostra "Chamados".
- **Amigos:** `players/<id>.on` (hora) por `presBeat()` a cada 60 s com o app visível; `presScan()` guarda a hora de chegada local; `frOn(u)` = < 3 min. `frList()` = membros dos meus grupos. `frUI`, `frSheet`, `frProfile`, `btCall(u)` (sala privada com `room.inv=[u]`, `rv:''`). Diálogos `.btCf.frD` ficam fora da limpeza do `btTick`. EXPF `c_amigos`, `a_chamar`, `a_bttab`.
- **Vozes:** `VOZ_DEF` com 10 (`pre` nas 6 novas); `vozPre(v)`, `vozTxt(it)` no balão, na prévia e na voz reserva; `btVozMap`/`btVozU` usam `VOZ_DEF.length`; `BT_VZ` com 10. Gerador: 6 vozes novas (`cida`, `bento`, `iara`, `ze`, `luana`, `rafa`) só com `pt-BR-FranciscaNeural`/`pt-BR-AntonioNeural`, `rate`/`pitch` próprios e `pre` falado antes da frase.
- **Mesa:** `.btH2.zIn` (scale 1→2, chave `BT.zk` por rodada, atraso negativo para sobreviver aos redesenhos) e `.zOut` depois de jogar; `.btSl2.zm` (1→1,35→1 durante `BT_REV`); `.btChips.use` (pulo) ao apostar (`BT.betAt`) e na revelação. Usam a propriedade `scale`/`translate` para não brigar com `transform`. Desligados com `prefers-reduced-motion`.

### Ajustes de 2026.12.28.7 — mão ampliada, tela cheia, seleção de texto, motores de voz e design
- **Mão ampliada:** `btZfit()` (logo depois de cada redesenho da mesa) mede os `.btHc` do `.btH2.zIn`, desfaz a escala atual a partir da origem (centro-baixo) e grava `--zs` (1 a 2) e `--zy` (subida em px) para caber em `.btStage` com 6 px de folga e 10% livres em cima; guarda em `BT.zsF/zyF/zsK` para o próximo redesenho já nascer certo. Keyframes `btZIn/btZOut` usam `scale:var(--zs)` e `translate:0 var(--zy)`. `.btBetBar` e `.btGo` no alto (`top:6cqw`).
- **Revelação:** `.btH2.rv` (`btHDown`: desce 42% e opacidade .55, atraso negativo = tempo da revelação). `.btSl2.zm` a 1,42.
- **Tela cheia:** `#btArena::before` = `img/mesa.webp` em cover, desfocado; `.btStage` continua 16:9 (contain). `fullscreenchange` redesenha em 80/320/700 ms.
- **Seleção:** `html{user-select:none;-webkit-touch-callout:none}`; liberado em `input`, `textarea`, `[contenteditable]`, `.btCode`, `.bfcode`, `.selOk`, `#v-admin #adList`.
- **Vozes:** `tools/gerar_vozes.py` com motores `edge`, `gtts`, `kokoro` (KPipeline lang 'p'; mistura de tensores de voz por peso), `piper` (modelos escolhidos pelo catálogo `voices.json` de rhasspy/piper-voices; hoje pt_BR cadu, edresson, faber e jeff, todos masculinos; falha rápida por voz); `loudnorm` no ffmpeg; `sig` por voz no manifesto (`v:2`, campos `eng`, `lang`, `sig`). Se um motor falhar por inteiro, a voz fica com os arquivos antigos. Workflow instala torch CPU, kokoro, piper-tts, gTTS, espeak-ng (timeout 75 min).
- **App:** `vozPrev(i)` chama `sayStop()` e usa `vozPL(i)` (frase fixa); `vozWarm()` pré-carrega as 10 prévias (site) ou o arquivo único da voz escolhida (link do Claude) ao abrir Conta › Som; prévia espera 9 s pela gravação; URLs com `?v=<sig da voz>`; `btVoice` filtra a voz do aparelho por gênero (`vzSex` pelo nome) e devolve nada se não houver do mesmo gênero.
- **Design:** bloco CSS do agente design-ux no fim do último `<style>` (`--txt` como apelido de `--ink`, `--ctlR`, `--elev`, `light-dark()`); exclui `#btArena` e as cartas.

### Ajustes de 2026.12.28.8 — som no PC, avatares, mesa na Web, falas, raridade da sala, chamas, alerta, mesa por rank, topo, Cartas em partes, menus e deslizar
- **Som:** `sndV(k)` só zera quando `!som` para `torc`. `acUnlock()` em pointerdown/touchstart/keydown/click (silêncio curto + `resume`); `visibilitychange` retoma. `sfx`/`beatOn`/`sayNext.go` esperam `resume()` se o contexto estiver suspenso.
- **Avatar:** `.frR>span:not(.bav)` (antes `.frR span` esticava `.bav`); `.bav{flex:0 0 auto!important}`.
- **Mesa no computador:** `.btFs` em `left:max(8.6cqw,70px)`; zoom da mão `min(SW>=900?1.45:2,…)` e `btZfit` com topo a 34% e margem lateral de 12% em telas ≥ 900 px; `.btMid.rv` (z 8, 67%).
- **Falas:** `BT_FALAS` com 34/34/32/32/32/32; `btPerm(seed+tipo)` + `btLine(c,tipo,pos)` (posição = número da rodada; `last`/`gwin`/`glose` = 0); `btSay(...,{ix})`. Gerador: campo `color` (filtros ffmpeg depois de `aresample=24000`) entra na assinatura da voz.
- **Raridade da sala:** `room.rar` (-1 = todas, 0–5), `btRoomR`, `BT_RARN`, `#btRar` (`nba-btrar`), `[data-btf=rr]` do anfitrião; `btSnap(n,rr)`; `bt.rr` gravado no Pronto e no reajuste (`BT.rsn` inclui a raridade); `btStart` exige `rr` igual e libera mais de 1 Diamante em sala só de Diamante.
- **Chamas:** `fireN(u)` (sequência de rodadas vencidas já reveladas) → `.btH2.fire`, `.btSl2.fire`, `.btFireN` na placa.
- **Alerta:** `btTick` chama `sfx('alert'|'tick'|'tickh')` aos 7…1 s da sua vez (`BT.alK`); `.btTimer.hot` a partir de 7 s.
- **Mesa por rank:** `.btStage.rk0…rk9` (rank de `btStats(BF.uid).lv`): `::before` com `--rkc` nas bordas (`mix-blend-mode:color`/`multiply`), aros por `box-shadow inset`, estrelas/brilhos/holofote como camadas extras do `background`.
- **Topo:** `progUI` com 🔥 `p.streak` e ⚔️ `btStats(BF.uid).w`.
- **Cartas:** `CDT` ('regras', 'loja', 'album'; `nba-cdtab`), `cdTab()`, `.cdTabs` sticky em `top:var(--hdH)` (altura do `#topHd` por ResizeObserver), painéis `.cdTabP` com `hidden`; `misGo` abre a parte certa.
- **Menus:** `header.top` e `nav.tabs` arredondados; `#navTog` (criado no JS) alterna `body.navHid` (`nba-navhid`) só abaixo de 1000 px. **Deslizar:** touchstart/touchend no documento, só com ponteiro grosso e < 1000 px, |dx| ≥ 80 px, < 700 ms, ignorando bordas de 22 px, campos, `[data-pgw]`, listas com rolagem lateral, `#btArena`, janelas abertas; segue a ordem de `nav.tabs a[data-v]`. EXPF `a_btrar`, `a_cdtab`, `a_navhid`, `a_swipe`.

### Ajustes de 2026.12.28.9 — trava da raridade da sala e placa da mesa
- `btRk(k)` (raridade real: Diamante 4, Vintage 5, senão `min(3,r)`) e `btLobbyRR()` (raridade da sala em que estou, no lobby). `btDeckHTML`: com `RRL` o filtro `[data-btf=r]` fica `disabled`, a lista filtra por `btRk`, chip "🔒 Só X n/N" e nota `.btRrL`. Ações `tog`/`auto` têm um ramo para sala de uma raridade (cota = tamanho do baralho; `auto` pega as mais fortes da raridade e, se já pronto, refaz `btSnap(n,rr)`).
- Robôs: `tbDeck(n,rr)`; `tbAdd` grava `rr`; reajuste no `btTick` quando muda tamanho ou raridade. `btStart` exige `rr` igual para todos (sem exceção para robôs) e filtra `x.r===RR` no `room.dk`.
- Placa `.btPlate`: `.bav` com 2,6cqw (mín. 20 px) e `svg` 100%; nível `.bav i` no canto inferior esquerdo, fora do rosto; `gap` .9cqw.

### Ajustes de 2026.12.28.10 — começo da Batalha sem trava
- `btRoomN(c)` limita o tamanho ao que existe na raridade da sala (`btRarAvail(rr)`: Lendária = Lendárias do catálogo, Diamante = `diaPool`, Vintage = `vinPool`); o seletor `[data-btf=rn]` só mostra até esse limite, com nota.
- `btStart`: não exige mais `dk.length===RN` nem `rr` igual. Prepara cada baralho (raridade da sala, 1 Diamante fora das salas de Diamante), recusa com o nome de quem tiver < 5 e começa com `N = min(RN, menores baralhos)`; grava `room.n = N`.

### Ajustes de 2026.12.28.11 — Dado de Poderes e desempate
- `BT_DADO` (faces 1–6: Troca, Bloqueio, +2, Enterrada, Dobra, Bola de 3), `BT_DT=9000` (tempo extra das rodadas com dado), `btFace(seed,i,u,r)` = `btHash(seed+':dado:'+i+':'+u[+':'+r])` com mistura fmix32 (ids como bot1/bot2 não saem iguais), `btDz(f)` = ícone do sprite `img/dado.webp` (6 quadros de 192 px na ordem das faces).
- `btPow(P,C,attr,F,sc,S)` devolve `{ev,tr,blk,imm}`: Troca → Bloqueio (alvo = adversário com mais pontos, empate pela distância na mesa; Enterrada imune; metade com piso em 0,1) → +2/+4/×1,5 (teto em 0,1). `btPowWin` compara (melhor de 3 na última rodada).
- `btDecide(st,...)` roda só nos passos `last` e `tie` do `btSim`: grava `st.pw`, `st.eff`, `st.tr`, `st.blk`, `st.imm`, `st.why` (1 soma com poder, 2 fichas apostadas ×2 com Dobra, 3 fichas restantes, 4 outros atributos, 5 morte súbita) e `st.rr` (re-rolagens automáticas, até 3). Ganho da última rodada = 2 + aposta × (Dobra ? 2 : 1).
- Placar final: chaves `[pontos, betT (fichas apostadas, Dobra 2×), stock, soma do baralho]`; grupos idênticos vão para passos `tie`. `fin=[{a,b,by}]` explica cada desempate (by 4 = morte súbita). Rodadas normais não mudaram.
- UI: `btDadoUI()` (chamado no `btTick`) abre `#btDado` fora da mesa (z 9700) quando é sua vez num passo com dado e `BT.dz[key]` está vazio; `btDdOpen` tem cubo 3D (CSS), arrastar com Pointer Events (gira e chacoalha; soltar rola), `devicemotion` (limiar 12 m/s², `requestPermission` no iPhone, `navigator.vibrate`), botão e rolagem automática. `btPlay(idx,force)` recusa a carta antes de rolar (a jogada automática passa `force`). Sons `sfx('dice')` (limite 55 ms) e `sfx('diceLand')`.
- Mesa: `pwChip(u)` na placa, `btPwSum` (quadro da revelação), resumo `.btDadoR` no resultado. EXPF `a_dado`; GUIDE `.btRules` 🎲; UPREW `2026.12.28.11` (100 moedas).

### Ajustes de 2026.12.28.12 — pronúncia e Falas +18
- `tools/gerar_vozes.py`: `norm_tts()` (tabela `TTS_MAP` de siglas e `TTS_LETRA` para letras acentuadas sozinhas) aplicada ao texto falado de todos os motores; o manifesto guarda `h` (hash do texto falado por fala) e só regrava o que mudou (manifestos antigos: compara com o texto cru). Conjuntos `SETS`: padrão (`BT_FALAS` do index → `vozes.json`, `<voz>/<tipo>-NN.mp3`, `spr-<voz>.mp3`) e +18 (`data/falas18.json` → `vozes18.json`, `<voz>/x-<tipo>-NN.mp3`, `spr18-<voz>.mp3`).
- `tools/conferir_pronuncia.py` (passo do workflow, `continue-on-error`): faster-whisper `small` transcreve falas com sigla, com "É" e com a expressão de cada voz e grava `audio/vozes/pronuncia.txt` com alertas (acento lido pelo nome, sigla soletrada). O workflow também roda quando `data/falas18.json` muda.
- App: `x18on()` = `USND.x18 && USND.ad18`; `voz18Load()` só busca `data/falas18.json` e `audio/vozes/vozes18.json` com a opção ligada; `btFalas(kind)` escolhe o banco (o `btLine` usa a semente com `:x`); itens da fila com `x:1` usam `VOZ18.man` em `vozFile`/`sayNext` (arquivo `x-…` ou trecho do `spr18`). `ttsNorm()` na voz do aparelho.
- Conta › Som: `#x18Ck`, `x18AgeUI()` (data em `input[type=date]`), `x18Check()` (idade calculada em memória, campo zerado antes de validar, nada guardado se < 18), `sndFlag(k,v)` grava `ad18`/`x18` em `USND` (aparelho `nba-snd` e conta `prefs.snd`). Reset mantém `ad18`.

### Ajustes de 2026.12.28.13 — física do dado, risadas, ênfase, apelidos, recordes
- `btDdOpen`: estados `idle → drag/shake → spin → done`. Arrasto: velocidade angular por média móvel dos `pointermove` (×e^(−parada/110 ms) ao soltar). Chacoalhar: impulsos somados e amortecimento (τ 700 ms). Ao rolar, `plan()` define a freada de cada eixo: eixo rápido com d ≥ v·700 até a face (`BT_DDS`) e Hermite com v0·T = 2d (velocidade cai em linha reta); eixo lento para a posição equivalente mais próxima no mesmo T. `finish()` trava (`offIn`, `done`). Som `sfx('dice')` a cada troca de quadrante de 90°. `el._st()` devolve o estado (testes).
- `tools/gerar_vozes.py`: `TTS_RISO` (kkkk, haha, hehe, rsrs → "rá rá rá"), `TTS_ENF` (palavrões esticados, só no conjunto +18, `SET['enf']`), `falado()` (linhas com `{n}` gravam só a frase, sem `pre`), apelidos de `data/apelidos.json` → `<voz>/n-<slug>.mp3`, `vozes.json.nomes` e trechos `n-<slug>` no `spr-<voz>.mp3`. `slug()` = `nmSlug()` do app.
- App: tipos `nwin` e `fraca` no `BT_FALAS` e no `falas18.json`. `btSay(u,kind,{alvo})` guarda `it.nm`, `vozTxt` troca `{n}` por `nmClean(btNick(alvo))`, `sayNext` toca `vozNome()` (arquivo ou trecho do sprite, até 1,5 s de espera) e emenda a frase 50 ms depois. `btSayRound`: vencedor único → 30% de chance de outro jogador falar `nwin`. Rodada normal com carta mais fraca única (fora dos vencedores) → 35% de chance de um vencedor falar `fraca`.
- Histórico: `bh.<sala>.r` (maior ganho numa rodada) e `all[].r` (anfitrião); `btHist` passa `r`. `btRecHTML()` (maior `r` e maior `s`, com nome e data, e os seus) e `btWkChartHTML()` (SVG 340×150 de `btWk()`, vitórias `--pos`, outras `--west`, +pontos de batalha) entram na sub-aba Tabela antes do Top 10.

### Ajustes de 2026.12.28.14 — fim de jogo em tela cheia
- `fireworks(r)` e `miss(r)` chamam `fimJogo(r,win)`. O canvas `.fx.fxFim` (z 60) recebe toque (`pointerdown`) e Esc para pular, com fade de 300 ms. O palco tem `SW = min(W, H·0,8)` centralizado; `s` = escala; aro em `gy − 226·s`.
- Cena: parede com painéis, silhuetas da plateia (semente fixa; na vitória pulam e levantam os braços), piso de madeira que acende (`lit`), holofote radial e vinheta. Vitória: `runPose` → `crouch` → `shoot/follow` (bandeja) → `cheer/dance` com `face:'rindo'`; confete (`boom()`, 170 papéis com gravidade, arrasto e giro); `badge()` mostra o placar e `favMVP(d)` (CEST do dia, filtrado pelo time; senão `YDAY.top`). Derrota: `filter: saturate(.55)`, bola com física (gravidade, quique 0,55, atrito) depois do aro, `POSE.hips` + `hd` (cabeça baixa), `titleLose()`.
- Sons novos em `sfx`: `swish` (ruído com filtro descendo de 3,4 para 1,1 kHz), `rim` (parciais 520/1310/2140 Hz e estalo) e `quique`. `favResult` agora devolve `d`.

### Ajustes de 2026.12.28.15 — busto reativo, fim de jogo 3,5 s, gênero e silêncio nas vozes
- Mesa: placa `.btPlate.pb.btMe` com `.btBust` (canvas `#btBustC`, `drawFig` de frente com escala H/118, recortado no círculo). `btBustEv(c,s,D,myTurn)` decide a reação uma vez por evento (`BT.buK`): rodada revelada (vitória/derrota, aposta, `s.blk`, carta mais fraca) ou sua vez. `btBustDraw()` roda `reactPose(k,u,ms)` por `RDUR[k]` e depois o rosto fixo (`BUF`). É chamado depois de cada render. `#btArena .btH2{left:15cqw}` e `btZfit` com margem esquerda ≥ 15% da mesa. Atenção: a regra `.btPlate canvas{width:2.6cqw!important}` exigiu `.btPlate .btBust canvas{width:100%!important}`.
- `fimJogo`: `endAt = 3200 ms` + fade de 300 ms; `stepWin/stepLose` recebem `t/1,14`; na derrota, respiração (`lift`) e cabeça balançando (`hs`) depois de 1,75 s.
- Vozes: sintaxe `{masculino|feminino}` no `BT_FALAS` e no `falas18.json`. Gerador: `genero()` grava `<tipo>-NN` (m) e `<tipo>-NN-f`, sprites com as duas. App: `gvar()`, `sexOf(u)` (`gen` para você), `it.fe`, sufixo `-f` em `vozFile`/trecho do sprite. `btSayRound`/`btSayEnd` passam `alvo` (adversário único).
- Silêncio: `TRIM_AF` (silenceremove: começo, fim e pausas > 0,22 s → 0,12 s) antes do `loudnorm` em `to_mp3`. `TRIM_REV` no manifesto; quando muda, `trim_file()` corta os MP3 existentes sem gravar de novo. A emenda apelido + frase ficou com 15 ms.

### Ajustes de 2026.12.28.16 — robôs da casa e moedas por partida
- Robôs da casa `rb1–rb3` (`RB_IDS`, `isRB`; `isBotU` inclui `bot1–bot5` no Modo Teste) e `BOTP` (apelido, pele, sexo, cabelo, time e número, usado em `btNick`, `btAv` e `sexOf`). O estado fica em `room.bots[id] = {j, rd, dk, rr, mv, be}` no `bt` do anfitrião; `btB(rb)` = `rbB()` (lê a sala do anfitrião, com o `rid`/`ts` dele). `btCtx` põe os robôs depois das pessoas. `btStart` monta o baralho deles com `tbDeck(RN,RR)` + `prep2`. `rbAdd`/`rbClear` e `rbTick(c)` (chamado no `btTick`; joga em 1,5–6 s com `tbChoose` e aposta como os robôs de teste; tira robô sobrando no lobby).
- Moedas: `btMult(h,b)` (1; 0,75; 0,5; 0,25), `btMultTxt`, `btMesa(S)`, `btPtsM(p,n,mx)`. `btRecord` grava `hu`, `bo`, `mx`, `mc = max(1, round(btPts × mx))`. `btHist` leva `mx` e `hu` (também nos `all[]`). `btStats` soma `btPtsM` e conta `wd` (vitórias com `hu ≥ 2` ou antigas), e `btWins = wd`. `btWeekly`, `btTop10HTML` e `btRecHTML` ignoram robôs. COINR `btjogo` = soma de `mc` do próprio `bh`.
- EXPF `a_btbot`; UPREW `2026.12.28.16` (250 moedas + 1 caixa).

### Ajustes de 2026.12.28.17 — sincronia de convites/revanche, mãos, nomes e piadinhas
- Presença: `btTick` só roda com `#v-batalha` aberta (e `route()` para o intervalo `BT.tk` ao sair). Por isso o heartbeat da sala (`btUp({},true)` a cada `BT_HB`) parava quando o anfitrião trocava de tela ou de app. Com isso, `btCtx` (convidado) e `btInvs` descartavam a sala por `btAlive` (120 s), e o relógio adiantado também derrubava (`btRcv` usa `min(now, ts)` na primeira leitura).
  - Novo `btBeat(force)`: `setInterval` de 5 s, `visibilitychange` e `pageshow`. Faz o heartbeat no lobby (anfitrião ou sentado), chama `btInvCheck()` e chama `btAutoRd()`.
  - `btAliveL` (`BT_INVL` = 10 min) é usado em `btInvs` e no corte de sala do convidado em `btCtx`. As cadeiras de pessoas continuam com `btAlive` (120 s).
  - Aviso `.btWaitH` no `btRoomHTML` quando o anfitrião está sem sinal.
- Convite (`btInvCheck`): `.btInvD` guarda `data-host`. Ele só sai na hora se a sala do anfitrião fechou, mudou de `rid`, saiu do lobby, tirou você do `inv`, se você recusou ou se já entrou. Fora isso, espera 45 s.
  - Aceitar: `btJoin(rid)` direto + `btAutoRd()` + hash `#batalha=RID` + novos renders em 0,4/1,5/4 s. `btAutoRd(c)` também roda no `btTick` e no `btData`.
- `btSave` preserva `dec` (como já fazia com `cd`).
- `btRev`: filtra `isRB` das pessoas e recria os robôs `rb*` da partida (`room.bots`, `tbDeck(n,null)`). Revanche só com robôs não usa `inv`.
- Mãos (`btRender`): `fwH = max(fw, 2,25·cw)` e `thb = fw ≥ 2,25·cw`.
  - Com polegar, `hx` usa `−0,96·cw` (ponta do polegar na borda da 1ª e da última carta) e `bottom + 0,2·cw`.
  - Sem polegar (1–2 cartas), `+0,12·cw` e os polegares não são desenhados.
  - CSS: `.bhdL/.bhdR` com opacidade 0,9; `.bhdLf/.bhdRf` com opacidade 0,62 e `mask-image` radial na ponta do polegar (base esfumada).
- Nomes: `nmP` cai em `vozNomeTTS(it)` quando `vozNome` não acha o clipe.
  - `vozNomeTTS` usa `btVoice(it.u,it.v)` (pt, mesmo gênero) e devolve `{tts(vol)}`. `play()` fala o nome e começa a frase em `currentTime + 0,015`.
  - Com erro `not-allowed`/`audio-busy`, um toast uma vez (`VOZ.nmWarn`). O tempo máximo do nome é `500 + 140·letras` ms (até 2,6 s).
- Falas: 22 novas no `BT_FALAS` e 13 no `data/falas18.json`, sempre no fim das listas (as chaves `<tipo>-NN` antigas não mudam).
- `.btRot b{color:#fff}`.
- Sem UPREW nem EXPF novos.

### Ajustes de 2026.12.28.18 — Vintage com totais da carreira
- `vinPool` guarda `tp/tr/ta`: totais de `JOG.p[id][7..9]` (reserva `TODOS.p[id][8..10]`); `ppg/rpg/apg` continuam sendo as médias.
- `vinTot(c)` lê o catálogo por `c.key` (`btPool`). Sem catálogo, calcula média guardada × `gp`. Devolve `tt:1` e `rx` = `y0 < VIN_REB0` (1951), que marca rebotes incompletos.
- `fmtK` (inteiro pt-BR) e `fmtF` (até 1 casa).
- `tcard`: para `r === 5` (sem `fix`), usa `vinTot`, formata com `fmtK`, põe `<sup>*</sup>` nos rebotes e `.tcsL` (fonte de 7,4cqw) quando algum valor tem ≥ 6 caracteres.
  - Com `fix` (mesa), formata pelo `s.tt`.
  - `cardZoom` passa a `key` e mostra período, jogos e a nota do *.
- Batalha:
  - `btCard(key, bor, tt)`: `tt` só para Vintage na sala Só Vintage → totais + `o.tt = 1`. É usado em `btSnap` (ramo `rr`), `tbDeck(n,rr)`, Meu baralho (`RRL === 5`) e "auto" de sala de uma raridade.
  - `prep2` do `btStart` refaz os valores pelo catálogo com a mesma regra e tira o `tt` fora da Só Vintage (nunca grava `undefined` no Firestore).
  - `btMini` passa `s.tt` e o título do 🏆 diz qual valor vale.
  - Em sala mista, a Vintage segue com a média na vaga de Lendária (`btSlot`).
- Álbum, "Mais fortes": a Vintage soma os totais (`vinTot`); a bloqueada usa `x.p.tp+tr+ta`.
- UPREW `2026.12.28.18` (250 moedas + 1 caixa). Sem EXPF nem emblema novos.

### Ajustes de 2026.12.28.19 — histórico do Voltar, perfil do amigo e nomes falados
- `NAV = {cur, lock, pf, after, mdc}`. O estado de cada entrada é `{nv, v, sh, cs, ct, bt, pf, md, shd}`.
  - `navPush()` é chamado ao abrir o menu (`#skinBtn`), trocar de aba (`#tb*`) ou de seção (`data-csec`), mudar de parte de Cartas (`cdTab`) ou da Batalha (`BT.tab`) e abrir um perfil.
  - `navRep()` roda no fim de `route()`.
  - `navModal(id, fn)` e `navModalClose(id)` cuidam da carta ampliada (`z`).
  - `sheetX()` esconde o menu e faz `history.go(-shd)`.
  - `popstate` chama `navApply(state)` com `NAV.lock`: fecha janelas, abre ou fecha o menu e a seção, a parte de Cartas e da Batalha e o perfil.
  - `btHashClear` preserva `history.state`.
  - Entrada direta: `replaceState('#jogos')` + `pushState(hash)` antes do primeiro `route()`.
- Batalha: `route()` vê `NAV.cur === 'batalha'` + `btBusy()` → faz `pushState('#batalha')`, guarda `NAV.after` e abre `btAskLeave`. "Sair mesmo assim" vai para `NAV.after`.
- Perfil: `frProfile(u, nv)` em tela cheia (`.frPF`, z 90) e `frProfClose`.
  - `frFig(cv,u)` desenha com `drawFig`, trocando por instantes `skin/hair/hcol/pface/fav/jnum/jname/bfLv`. O tênis vai por `P.si` (novo parâmetro do `drawFig`) e a bola por `P.ball.idx`.
  - Os dados vêm de `career`, `badges`, `rankRows(g, META.dia, 's')`, `btStats/btWeek/btHist`, `king(g)` e `players.{cc, ccd, ccv, ct, cb, shoe, ball}`, gravados pelo `bfSync` (cartas só depois de `CDB`; `cardsSave` agenda `bfSync` em 4 s).
  - `badges(u)` usa esses campos para os outros jogadores.
- Nomes:
  - `btVoiceNm(u, vi)`: pt-BR, mesmo gênero → gênero desconhecido → qualquer uma. `vozNomeTTS` passa a usá-la.
  - Log `console.info('[voz]', ...)`.
  - `acUnlock` fala um enunciado vazio, para liberar a voz no iOS.
  - `nwin` 0,55 e `fraca` 0,5.
  - `adNickUI()` no #admin.

### Ajustes de 2026.12.28.20 — sincronia, partida fantasma, logs e mesma voz
- Logs: `DLOG` (localStorage `nba-dlog`, até `DLOG_N` = 200), `dlog(evento, sala, payload)`, `dlogTxt`, `dlogCopy`/`dlogShow` e cliques em `[data-dlog=copy|clear]`.
  - `bfErr` registra `erro_firestore`.
  - #admin › `adLogUI()`; Ajuda: botão Copiar logs.
  - Os ids são cortados em 6 caracteres (`dlU`).
- Convites:
  - `btInvCheck` fecha o aviso também se `!btAliveL(host)` e registra o motivo uma vez (`data-gone`).
  - O aceite confere se a sala está viva (`convite_expirado`).
  - `btInvCancel(u)` tira `u` de `room.inv` (botão `.btInvX [data-bt=invx]`, ouvido em captura).
- Na mesa:
  - `btTick` grava `bt.vw` a cada 15 s no lobby, com a Batalha visível.
  - `btVwRcv()` guarda em `BT.vwr[u]` a hora de chegada.
  - `btOnTable(u)` = < 45 s (você e robôs sempre).
  - `btStart` recusa quem estiver fora (`largada_bloqueada`); o assento mostra `.btOff` 📵.
- Ausência em `btSim`: `DOUT`/`ARUN`/`OWNM`. Depois de cada passo resolvido, para cada humano: `byA` (jogada vinda de `au`) soma; jogada própria zera e marca `OWNM`. Com `ARUN >= (OWNM ? 3 : 2)`, `DOUT[u] = i + 1`. `isOut`/`outsOf` consideram `DOUT`, e `st.dout` lista quem saiu (vai para o log de fim).
- Voz: `nmP` usa só `vozNome` (clipe da mesma voz). Sem clipe, toca só a frase. O log `[voz]` também vai para o `dlog`. `vozNomeTTS`/`btVoiceNm` ficam sem uso.
- UPREW `2026.12.28.20` (250 + 1).

### Ajustes de 2026.12.28.21 — sincronia (só sai pelo ⏏ Sair), logs no banco e missões na conta
- `btSim` passou a ser um invólucro de `btSim0`: na ordem final, entre os não-`out`, quem não tem nenhuma jogada própria (`mv`) vai para trás (`r.semJogar`). A regra `DOUT` da .20 foi retirada (nada de saída automática).
  - `run()`: a jogada própria (`mv`) vale antes de `au`.
  - `BT_GRACE` = 15000.
- `route()` na partida: `pushState('#batalha')` + toast (sem `btAskLeave`).
  - `btAskLeave` ignora toques até 3 s depois de `BT.playAt[rid]` (marcado em `btGoPlay`) e registra pergunta, confirmação e continuação.
  - `btGoPlay` registra `sala_status` (status, resultado/`end`, anfitrião, mesa, fora) a cada mudança.
- `btKeep()` / `btKeepMsg()`: sala viva = partida não terminada comigo na mesa, ou lobby com outro humano. Bloqueia `btNew`, `btCall` (que, como anfitrião em lobby com vaga, só acrescenta o amigo em `room.inv`), `btRev` (fora da própria sala), `btJoin` (outra sala) e `btInvCheck`.
- Logs:
  - `dlogUp()` grava `picks/<id>.dl` (60 eventos, `p` em JSON até 220 caracteres) 3 s depois de um evento que casa com `DLOG_UP`, ou até a cada 20 s.
  - `dlogAll()` junta os de todos.
  - `adLogUI` mostra 120 eventos com apelido; `[data-dlog=all]` copia todos.
- Missões: `dayAct` grava `CARDS.da = {d, a}`; `cardsMerge` junta e atualiza o `DAY` do dia. `visibilitychange` relê `data/users/<id>/cartas`. Log `assisti_marcado`.
- UPREW `2026.12.28.21` (500 + 3).

### Ajustes de 2026.12.29 — sala nova mesclada com a antiga (causa achada pelos logs)
- Firebase: `update` do adaptador = `set(o, {merge: true})` (mescla mapas a fundo). `put` = `update` de verdade (troca o campo de cima).
  - `btSave` grava `{bt}` com `put` quando existe (artifact: `update`).
  - Banco de teste: `update` troca o campo de cima (igual ao Firestore).
- `btSave` normaliza `room`: completa `pub/st/seats/seed/t/dk/n/rar/rv/inv`; `bots/out/res` vazios viram `null`; carimba `res.rid` e `orid` (= `rid`).
  - Quem grava `res`/`out` passa `rid`/`orid`.
  - `btStart` zera `res`, `out` e `orid`.
- `btCtx` usa `btRoomClean(room, rid)`: tira `res` com `rid` diferente (log `resultado_antigo_ignorado`) e zera `out` com `orid` diferente.
- `BT_ANUL` + `btAnul()` (chamado no 1º `btData`): `bh[rid] = null` nas 3 salas afetadas (leitores já pulam `null`).
- `UPREW` aceita `u` (começo do uid). Sem `BF.uid`, espera (`upRewCheck` de novo em 12 s e 40 s); com outra conta, marca 0.
- `dlogUp` não envia `voz`; o log de voz não repete a mesma chave/voz/fonte na sessão.
