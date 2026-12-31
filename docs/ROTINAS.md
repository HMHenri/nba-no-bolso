# Rotinas permanentes do Basquete no bolso

Etapa 5 do "Plano de Alterações" (21/12/2026). Vale para toda mudança, sem precisar pedir de novo.

## 1. Checklist da Ajuda (a cada recurso novo)

- [ ] Guia da tela (`GUIDE.v_<tela>`), com seletores que existem na tela.
- [ ] Conta › 🧭 Ajuda › "📖 O que tem em cada tela".
- [ ] Primeiras vezes (`EXPF`): abrir a tela e as opções principais.
- [ ] Níveis e Emblemas, quando fizer sentido (`BDG`).
- [ ] Moedas, quando a ação valer moedas (`COINR` + `coinsEarned`).
- [ ] Guia de boas-vindas (texto das telas), se for tela nova.

## 1b. Revisão de progressão (regra do dono, 22/12/2026 — toda alteração relevante)

Depois de qualquer alteração, correção relevante ou recurso/conteúdo novo (telas, cartas, cosméticos, modos de jogo, regras):

- [ ] **Níveis (`LVL`)**: o novo volume de XP ou de atividades pede mais níveis acima de Hall da Fama (7.500 XP) ou faixas recalibradas? Fontes de XP hoje: palpites (pontos + 5 por dia), sequências, jogos assistidos (3 cada), convites (25) e primeiras vezes (`EXPF`). Cartas e Batalha dão moedas, não XP.
- [ ] **Emblemas (`BDG` / `TIERN`)**: vale um emblema novo para incentivar a novidade, ou ajustar metas e níveis dos atuais (ex.: tênis, bolas, cartas, Batalha, regras de assistir)?
- [ ] **Reflexos**: se mudar nível ou emblema, atualizar moedas (`COIN_LV` = 50 por nível de emblema, `COINR`), `GUIDE`, Conta › Ajuda, `EXPF` e `CHANGELOG.md`, sem tirar nada já conquistado (dados salvos nunca se perdem).
- [ ] **Comunicação**: no fim de cada entrega, dizer em uma ou duas frases se a progressão mudou (e o quê) ou se continua equilibrada.

## 2. Itens novos (tênis, bolas, cartas)

- Tênis e bolas novos entram sozinhos no sorteio das caixas ao serem colocados em `TENIS`/`BOLAS`. Começam como Comuns; para outra raridade, acrescentar em `COS_R`.
- Limites dos emblemas Colecionador de tênis e Dono da bola: o último nível é o total de modelos. Conferir `BDG` quando o total mudar.
- Cartas de jogadores: raridade recalculada sozinha pela média de pontos (`cardPool`). Jogador novo entra pelo elenco da ESPN/Action.
- Batalha: a distribuição do baralho (`BT_Q`) não depende do número de cartas existentes.

## 3. Entrega de cada versão

1. `APP_VER` novo (`AAAA.MM.DD`, `.2`, `.3`…).
2. Mesmo script de trocas no `index.html` do repositório e no artifact (diferença 0).
3. `node --check` e teste no Playwright (390 px, sem erros no console).
4. `CHANGELOG.md`, `docs/DOCUMENTACAO-TECNICA.md`, commit em português, push.
5. Cópia na pasta do PC (`...\Projetos\NBA no Bolso`).
6. Documento do projeto no Claude.

## 4. Agentes por responsabilidade

Definições em `.claude/agents/` (no PC, em `codigo-fonte\agentes-claude\`, porque a ponte não grava pastas com ponto):

| Agente | Quando usar |
|---|---|
| `tech-lead` | Começo de pedido grande: dividir em etapas; fim: conferir este checklist. |
| `front-end` | Implementar no `index.html` com trocas verificadas. |
| `design-ux` | Conferir fidelidade às imagens da pasta `imagens`, contraste e celular. |
| `dados-firestore` | Onde os dados ficam, regras, Actions, risco de perda de dados. |
| `qa` | Depois de cada mudança: testes, capturas, regressões. |

## 5. Economia

- Trocas pontuais de texto (scripts com `rep` e conferência), nunca reescrever blocos inteiros.
- Ler só os trechos necessários do `index.html` (grep + sed), não o arquivo todo.
- Imagens que faltarem: prompt para o Gemini, nada desenhado à mão.
- Memória: até 10 GB de RAM do PC liberados pelo dono para testes. Hoje os testes rodam na nuvem do Claude; o PC só recebe as cópias.

## Imagens 32 bits dos jogadores (desde 22/12/2026)
1. Coloque as imagens de um lote numa pasta (nome `busto_<ID>.png`, com o ID da coluna "ID no app" da planilha).
2. `python3 tools/plugar_imagens.py <pasta> img/32bits data/jogadores.json` (diz quantas plugou e quais não achou).
3. Teste uma carta no álbum e uma tela de lista (Líderes ou Elenco) em 390 px e Web, suba `APP_VER`, CHANGELOG, commit de `img/32bits/` e `data/jogadores.json`, envie os mesmos arquivos ao artifact e copie para o PC.
5. **Regra global (23/12/2026):** o retrato do jogador vem de uma fonte só, `pFoto(nome,{t,key,id,pref})` no `index.html` (32 bits → desenho antigo → iniciais). Toda tela, atual ou nova, que mostrar jogador usa `face()`, `faceI()` ou `tcard()` (que chamam `pFoto`); nunca ler `img/32bits`, `img/jogadores.webp` ou `img/bustos.webp` direto. Assim, plugar uma imagem nova vale no app inteiro sem mexer tela por tela.
4. Se a planilha mudar (país, nomes), gere de novo: `python3 tools/jogadores_json.py <planilha> data/nba.json img/32bits data/jogadores.json`.

## Recompensa de atualização (regra permanente, desde 22/12/2026)
Toda versão que mude regras, economia ou rebalanceie algo que afete quem já joga:
1. Acrescente uma entrada em `UPREW` no `index.html`: `{id:'<APP_VER>', c:<moedas>, x:<caixas diárias extras>, t:'<o que mudou, curto>'}`. Referência: mudança grande = 500 moedas + 3 caixas; média = 250 + 1; pequena = 100.
2. Não mude nem apague entradas antigas (o id é o que garante que cada conta receba uma vez só).
3. Atualize Cartas › Regras (a lista sai sozinha de `UPREW`), CHANGELOG e a doc do projeto, e diga na entrega qual recompensa entrou.

- **Recompensa variável (28/12/2026):** quando a recompensa depende do histórico da conta, use `dyn` no `UPREW` e grave o valor uma vez em `CARDS.rwc[id]` na hora de receber (nunca recalcular depois). Para caixas por tipo, use `CARDS.ob`.

- **Versão (desde 2026.12.31.2):** ao subir `APP_VER`, mude também `<meta name="app-ver" content="…">` no topo do `index.html` (a atualização automática lê esse meta).
