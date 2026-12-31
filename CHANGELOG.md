# Changelog — Basquete no bolso

Versões no formato `AAAA.MM.DD` (data da publicação). Cada versão tem uma etiqueta no Git (`vAAAA.MM.DD`). Commits automáticos de dados ("Dados automáticos (ESPN)" e "Atualiza dados") não mudam a versão.

## 2026.12.31.2

**🔄 Atualização automática do app mais confiável**
- **Relato do usuário (31/12):** o app não estava mais se atualizando sozinho. A checagem de versão só rodava 8 s depois de abrir e ao voltar para o app, no máximo a cada 5 min. Quem ficava com o app aberto, ou voltava logo, ficava na versão antiga até tocar em Conta › 🔄 Atualizar app.
- **Agora `verCheck` roda:**
  - ao abrir, ao voltar para o app (`visibilitychange`, `focus`, `pageshow`) e ao recuperar a internet (`online`);
  - a cada **3 min** com o app aberto, com intervalo mínimo de 2 min.
- **Mais leve:** baixa só os primeiros 4 KB do site (`Range`) e lê a versão em `<meta name="app-ver">` no topo do `<head>`. Antes baixava a página inteira (~1 MB) a cada checagem.
- **Nunca volta para uma versão mais velha** (`verGt` compara número por número), mesmo se o servidor ainda tiver uma cópia antiga no cache.
- Teste: com uma "versão nova" no servidor de teste, o app avisou e recarregou sozinho, com a checagem pedindo só 4 KB; com uma versão antiga no servidor, continuou na nova.
- **Dados (placar):** conferido que o app continua buscando a ESPN direto do navegador (18 consultas em 15 s ao abrir). A GitHub Action de dados está saudável, mas o GitHub atrasa os agendamentos (rodou de 4 em 4 a 6 em 6 horas em vez de toda hora). O placar ao vivo não depende dela.
- **Regra nova de rotina:** a cada versão, `APP_VER` e `<meta name="app-ver">` mudam juntos.
- Sem `UPREW`. **Progressão:** sem mudança.

## 2026.12.31

**📺 Limite de 3 telas mais justo: o 4º jogo vale a partir de quando uma tela libera**
- **Problema relatado pelo usuário (30/12):** os primeiros jogos já tinham acabado, mas não dava para marcar os outros que ele começou a assistir. A regra antiga olhava só o **início** do jogo novo: se no início dele ainda havia 3 jogos marcados passando, ele era recusado, mesmo que um acabasse 10 minutos depois. Reproduzido com os jogos de 30/12: NOP × DET (21:00), WAS × TOR (21:30) e BOS × CHI (22:00) marcados bloqueavam PHI × PHX (23:00) e NYK × UTA (23:00).
- **Agora:**
  - o 4º jogo pode ser marcado se **uma tela liberar antes de ele acabar** (ele conta a partir dali), em `wBlock`;
  - na contagem de XP, emblemas e moedas, um jogo vale se, em algum momento dele, havia menos de 3 outros passando, em `wValid`;
  - continua recusado o 4º jogo que ficaria o tempo todo junto com outros 3 (por exemplo, 4 jogos no mesmo horário).
  - Teste com os horários reais de 30/12: PHI × PHX, NYK × UTA e HOU × GSW liberados; 4 jogos iguais seguem com 3 valendo.
- Jogos marcados antes e que estavam como "⚠️ Mais de 3 telas" passam a contar quando se encaixam na regra nova. Nada é tirado de ninguém.
- Textos das Regras, da Ajuda e do guia de Jogos atualizados.
- `UPREW` 2026.12.31: 100 moedas (mudança pequena de regra). **Progressão:** níveis e emblemas iguais; pode subir para quem tinha jogos recusados.

## 2026.12.29.6

**🎲 Face Dobra de Fichas sem cantos brancos + 🔐 bateria de 14 ataques de segurança**
- **Dado:** a arte da face 🪙 Dobra de Fichas tinha um contorno branco e cantos brancos. `tools/dado_cantos.py` recorta as 6 faces num retângulo arredondado (raio de 18%), deixa transparente o que fica fora e troca o contorno claro da borda pela cor escura da borda. O original ficou em `assets/dado-original.webp`. Conferi as outras 5 faces (só a 🛡️ tinha 4 pixels claros). A imagem agora é `img/dado.webp?v=2`, para o navegador não usar a antiga. Testado em repouso e girando, em 390 px, paisagem e PC.
- **14 ataques testados** (detalhes e evidências em `docs/CONFORMIDADE-SEGURANCA.md`, seção 7):
  - **Passou:** XSS no nome, grupo e log; IDOR pela URL; #admin; resgate repetido de recompensa (5× em paralelo = 1); força bruta em códigos (19 de 20 bloqueados); NoSQL/caminhos (`../` recusado); `.env`/segredos no histórico do Git (nenhum).
  - **Corrigido:** quantidade de caixas negativa, zero, NaN, Infinity ou texto agora é recusada (antes virava 1 caixa); regra nova no `firestore.rules`: `appCfg`/`somCfg` em `picks` só por administrador (antes qualquer liberado poderia mudar o som ou as cartas ampliadas de todos).
  - **N/A justificado:** prompt injection (o app não usa IA), upload (não existe campo de arquivo), pagamento e preço (sem dinheiro real; a economia é por pessoa, e mudar o próprio documento só engana o próprio placar).
  - **Pendente dono:** publicar o `firestore.rules`, restringir a `apiKey`, ligar os alertas do Dependabot.
- `.gitignore` cobre `.env*`, chaves, service accounts e as cópias do banco e dos dados pessoais. O agente `seguranca` passa a refazer os 14 ataques.
- Sem `UPREW`. **Progressão:** sem mudança.

## 2026.12.29.5

**🎓 Tutorial da Batalha, dado sem frestas, movimento no dado e nas cartas, pílula flutuante nas abas**
- **Cantos do dado:** as faces ficaram com o mesmo canto arredondado da arte (18%) e o fundo na cor da borda, e entrou um núcleo escuro 6% menor dentro do cubo. As quinas não "vazam" mais ao girar (conferido em repouso e inclinado, em 390 px, paisagem e PC). Em telas baixas (paisagem), o dado fica um pouco menor.
- **Dado com movimento ligado por padrão:** chacoalhar o celular e arrastar com o dedo ou o mouse. A opção em Conta › Visual › 🎲 Dado de Poderes troca para "Só o botão Rolar" (`nba-dmov`). No iPhone, a permissão do sensor é pedida no primeiro toque no painel do dado, e o botão "Ativar chacoalhar" continua como reserva.
- **Cartas ampliadas com giroscópio:** a carta inclina com o movimento do celular (a posição de quando abriu é o centro) e continua acompanhando o mouse no PC. No iPhone, a permissão vem do mesmo toque que abre a carta. **#admin › 🃏 Cartas ampliadas** liga ou desliga o efeito para todos (`picks/<admin>.appCfg.tilt`, a mais recente vale). Com "reduzir movimento", a carta fica parada.
- **🎓 Tutorial interativo da Batalha** (17 passos), na Batalha (Guia e Salas, até a primeira vez) e em Conta › Ajuda:
  - partida de treino **100% local** contra os robôs Ana e Beto: sem sala, sem gravação no banco, sem moedas, ranking ou histórico, e não mexe na partida de verdade;
  - ensina baralho e raridades (Diamante, Vintage, emprestadas), sala e multiplicador de robôs, rodadas com atributo e 15 s, fichas de aposta, revelação, última rodada em melhor de 3, o 🎲 Dado de Poderes (rolar de verdade: chacoalhar, arrastar ou botão) e as 6 faces, desempates, fim de jogo (pontos de batalha e moedas calculados como no jogo), falas e reações e o ⏏ Sair;
  - **◀ Voltar, ⏸ Pausar, Pular e rever** quando quiser; conclusão em `nba-tutbt` e primeira vez `a_tutbt`;
  - **📖 Só ler ou 🔊 ler e ouvir:** a narração é pré-gravada pelo pipeline de vozes (Edge, Kokoro, Piper e gTTS) nas 10 vozes, sem a expressão regional, e toca na voz escolhida em Conta › Som, com o volume das falas. Sem chave nem servidor: arquivos `audio/vozes/<voz>/t-tut-NN.mp3`, `sprt-<voz>.mp3` e `vozes-tut.json`, gerados de `TUT_BT` no `index.html`. Sem gravação, fica só o texto (nunca mistura com a voz do aparelho).
- **Barra de abas com pílula flutuante:** a pílula da aba ativa desliza com elástico (0,4 s) até a aba nova, acompanhando a posição e o tamanho, a rolagem da faixa, o giro da tela e o redimensionamento. O ícone da aba escolhida dá um "pulo" curto. Mesmas cores de antes (laranja sobre o tom claro do laranja). Com "reduzir movimento", troca na hora. O ↑ Voltar ao topo continua acima da barra.
- **Testes:**
  - tutorial completo em 390 px e PC, e em paisagem, sem gravar nada (histórico `bh` igual);
  - pílula certinha depois de trocar rápido entre 7 abas e de usar o Voltar;
  - dado com e sem movimento; carta ampliada com o efeito ligado e desligado pelo admin;
  - partida e revanche com 2 contas; 0 erros.
- Sem `UPREW` (nada muda em regras nem economia). **Progressão:** só a primeira vez `a_tutbt` nova.

## 2026.12.29.4

**✨ Movimento e micro-interações no app inteiro (fora da mesa da Batalha)**
- **Retorno de toque em menos de 400 ms:** todo botão, aba, carta, cartão de jogo e item da barra de abas "afunda" no toque (`.mxTap` no `pointerdown` + `:active`), mesmo quando a tela é redesenhada logo depois. Medido: marcado em 30 ms.
- **Só no computador (mouse):**
  - hover curto com elevação e sombra em botões, abas, cartões, cartas do álbum e linhas da Tabela;
  - **botão magnético** nos botões principais (até 6 px);
  - **brilho que segue o ponteiro** (spotlight) nos cartões de jogo, loja de Cartas, Privacidade, #admin, Cestinhas, Líderes e Guia;
  - **anel de cursor** sutil na cor do app. O cursor do sistema continua; o anel some em campos, códigos copiáveis, no dado e na mesa.
- **Entrada ao rolar** (scroll reveal) dos cartões que estão abaixo da dobra ao abrir a tela, com os títulos entrando por máscara. Se o observador falhar, tudo aparece em 1,8 s (teste: 0 elementos invisíveis depois de rolar a Guia inteira).
- **↑ Voltar ao topo** em Tabela, Cartas, Rodadas, Recordes, Guia, Líderes, Comparar e Lances, depois de 700 px de rolagem. Fica acima da barra de abas do celular e da barra do Modo Teste no PC, e sobe com rolagem suave.
- **Princípios de UX:**
  - efeito elástico na abertura do menu do jogador, das confirmações, das janelas e dos avisos, e no botão escolhido dos filtros;
  - máscara no título de cada seção da Conta;
  - fundo escurecido e desfocado atrás de menus, perfis, regras e confirmações;
  - lei de Fitts: alvos de toque com pelo menos 44 px no celular. As setas das roletas, os rostos e as setas de tênis e bola ganharam área de toque maior por fora, sem mudar o desenho. Na auditoria de 390 px, nenhum botão das telas ficou abaixo de 40 px.
- **Desempenho e acessibilidade:** só `transform`/`translate`/`scale`/`opacity` (`clip-path` só em títulos). Nada disso entra na mesa da Batalha (`#btArena`, `#btDado`). Com "reduzir movimento", não há cursor, magnético, brilho, entrada ao rolar nem elástico; o toque responde por opacidade. Rolagem suave só em âncoras internas e no voltar ao topo, sem mexer no deslizar entre telas.
- **Agente novo** `.claude/agents/motion.md` (adaptado de `motion-director` e `ui-ux-tester` de VoltAgent/awesome-claude-code-subagents, licença MIT). `design-ux`, `jogos` e `tech-lead` passam a apontar para ele.
- Testado em 390 px (toque), 844 × 390 (partida e revanche com 2 contas) e 1280 px (hover, magnético, brilho, cursor e voltar ao topo), com e sem "reduzir movimento": 0 erros.
- Sem `UPREW` (polimento visual). **Progressão:** sem mudança.

## 2026.12.29.3

**🔒 Segurança e conformidade: 40 requisitos auditados, Privacidade em Conta, baixar e apagar os seus dados**
- **Auditoria** feita pelo agente `seguranca` (40 itens + 8 achados extras). Quadro completo em `docs/CONFORMIDADE-SEGURANCA.md`: o que está atendido, parcial, não aplicável e o que depende do dono.
- **Conta › 🔒 Privacidade** (nova seção, com primeira vez `c_priv`):
  - Política de privacidade (quem cuida, o que é guardado, para quê e onde, bases, operadores, cookies, prazos, segurança, direitos e aviso de incidentes), Termos de uso (gratuito, moedas virtuais sem valor, sem anúncios, convivência, sem vínculo com a NBA), Licenças e créditos e Uso de inteligência artificial;
  - "Suas escolhas": Falas +18, notificações e política lida, com data (`nba-cons`; botão "✅ Li e entendi");
  - **📦 Baixar meus dados:** um JSON com conta, `prefs`, `cartas`, `players`, `picks` e as chaves `nba-*` do aparelho (primeira vez `a_meusdados`). Dentro do Claude, mostra o texto para copiar;
  - **🗑️ Apagar meus dados** (site): digitar APAGAR e tocar duas vezes. Apaga os 4 registros da nuvem e as chaves do aparelho e sai da conta. As gravações automáticas ficam bloqueadas durante a exclusão (`window.__WIPE`); testado: nada é recriado.
- **Limites contra cliques repetidos** (`rlOk`) em Chamar, revanche, criar e entrar em sala, código de convite, criar grupo e liberar e-mail (aviso "⏳ Calma").
- **Mais proteções:**
  - `esc()` nos textos da ESPN na Tabela e no relógio ao vivo;
  - CSP com `form-action 'self'` e `upgrade-insecure-requests`;
  - `http://` vira `https://`;
  - só o super administrador cria, promove ou remove administradores (no app e nas regras).
- **#admin › 💾 Baixar cópia do banco** (backup manual: jogadores, palpites, Batalha, grupos e liberados; tem e-mails, guardar só no PC).
- **`firestore.rules` revisado (precisa ser publicado no console pelo dono):** administrador comum só mexe em usuários comuns; apelido com no máximo 40 caracteres e nome de grupo com no máximo 60; o código de convite acrescentado tem de ser em nome de quem grava.
- **`.github/dependabot.yml`:** avisa todo mês quando sai versão nova das actions.
- `seguranca.md` passa a conferir os 40 pontos, o rate limit, a Privacidade (dado novo entra na política, no exportar e no apagar) e os privilégios de admin.
- **Testes:** apelido, nome de grupo e log com `<img onerror>` em Basketball Friends, Amigos, #admin e Batalha (nada executou); limite de cliques; exportar; apagar sem recriação; partida e revanche com 2 contas sem erros.
- Sem `UPREW` (nada muda em regras nem economia). **Progressão:** só 2 primeiras vezes novas (`c_priv`, `a_meusdados`); o teto do Explorador continua fixo.

## 2026.12.29.2

**🔞 Falas +18 dosadas, espaçamentos padronizados e auditoria de segurança**
- **Falas +18:** antes, com o modo ligado, quase toda fala vinha do banco +18. Agora cada momento sorteia (pela semente da sala) qual banco fala:
  - chance média de ~30%: vitória de rodada 20%, empate 20%, derrota 25% (45% se foi bloqueio), vitória sobre adversário único 30%, última rodada 30%;
  - picos mais altos: carta mais fraca 50%, derrota da partida 45%, vitória da partida 50%;
  - nunca mais de 2 falas +18 seguidas (com 1 seguida, a chance cai para 60%);
  - cada banco tem a própria ordem sem repetição; concordância `{m|f}`, mesma voz nos apelidos e o desligado por padrão continuam iguais. Quem deixa desligado nunca baixa nem ouve `falas18.json`.
  - Teste com 2 contas: 11 falas na partida de quem ligou, 4 delas +18, no máximo 2 seguidas; 0 +18 para quem deixou desligado.
- **Espaçamento:** escala de tokens globais (`--sp-1` 4 a `--sp-6` 32 px, `--lh-txt` 1,45, `--gap-btn` 8 px) no fim do último `<style>`:
  - título → texto 8 px, texto → botão 12 px, botões empilhados 8 px, linha de botões → nota 12 px, lista/cartão → nota 12 px;
  - #admin: os cartões Modo Teste, Configurações de som, Apelidos e Logs estavam sem respiro interno e colados uns nos outros (agora 16 px dentro e entre eles); Conta › Administração com o texto e o botão "Abrir painel administrativo" separados;
  - loja de Cartas, Meu jogador, Basketball Friends, Comparar e notas de Cestinhas/Líderes/Recordes ajustados.
  - Auditoria automática (procura textos e botões colados e cartões sem respiro) em todas as telas e sub-abas em 390 px e 1280 px: sobraram só as listas que têm o respiro nas linhas, de propósito. Mesa da Batalha conferida em 844 × 390 e 1280 × 800.
- **Segurança:**
  - links externos com `rel="noopener noreferrer"`;
  - links que vêm de dados (vídeos e "Ver na ESPN") só entram se forem `https://` (`safeUrl`);
  - logs de diagnóstico passam por `dlogSafe()` antes de gravar e subir (e-mail vira `[e-mail]`, código de convite vira `…`, texto longo é cortado);
  - no site, política de segurança `object-src 'none'; base-uri 'self'`.
  - Revisado sem mudança: `esc()` em apelidos, grupos, códigos e avisos; códigos do endereço validados; `firestore.rules` (cada um grava só o próprio documento, inclusive `bt`/`bh`/`dl`); nada de e-mail, token ou data de nascimento no aparelho, nos logs ou no repositório.
- **Agentes novos** em `.claude/agents/`: `seguranca.md` (AppSec/Web/Firebase) e `jogos.md` (game feel, HUD, áudio, estado multiplayer e equilíbrio), com estrutura adaptada de VoltAgent/awesome-claude-code-subagents (MIT). `design-ux.md` ganhou a escala de espaçamento, `qa.md` a regra do `bt` gravado inteiro e `tech-lead.md` os dois agentes novos.
- Sem `UPREW` (ajuste visual, de som e de segurança, sem mudar regras nem economia). **Progressão:** sem mudança.

## 2026.12.29

**🔎 Causa real do "a partida acabou sozinha" (achada pelos logs) + partidas anuladas + compensação + apelidos Souza e Donatelo**
- **O que os logs mostraram:**
  - Na sala GP6WQ5, assim que a partida começou, o aparelho do convidado gravou "fim da partida 17 × 11", que era o placar da partida anterior (BB5WS6). Ele saiu de uma partida que já parecia terminada, e o outro jogador venceu com 0 × 0.
  - Na sala 57MTVG, a partida acabou na hora no aparelho da Souza, e o anfitrião ficou na mesa.
  - Nas salas novas, ainda em espera, o status já mostrava `resultado: normal`.
- **Causa:** a sala fica dentro de `picks/<id>.bt`, e o site grava com "mesclar" (`set` com `merge`). Ao criar uma sala nova (revanche, chamar ou criar) sem sair da anterior, o banco juntava a sala nova com a velha. O resultado (`room.res`), a lista de quem saiu (`room.out`) e a raridade (`room.rar`) da partida passada continuavam na sala nova, e a partida nova nascia "terminada" no aparelho de quem lia do banco. Reproduzido aqui antes da correção.
- **Correção:**
  1. No site, a gravação do `bt` agora **troca o campo inteiro** (update de verdade do Firestore).
  2. A sala é sempre gravada com todos os campos (o que falta vai como vazio/nulo) e o Jogar zera resultado e saídas.
  3. Resultado e saídas levam o **código da sala**: o que vier de outra sala é ignorado, inclusive nas salas já gravadas antes desta versão (log `resultado_antigo_ignorado`).
  4. O banco de teste passou a se comportar como o Firestore (update troca o campo), para os testes pegarem esse tipo de erro.
- Testado com 2 contas: partida, revanche direto da sala terminada (a sala nova sai limpa) e revanche até o fim com o mesmo resultado nos dois aparelhos. Também testado um resultado antigo injetado no meio de uma partida: os dois aparelhos ignoram.
- **Partidas anuladas:** 57MTVG, 8P34H8 e GP6WQ5 (todas afetadas pelo erro) deixam de contar vitória, derrota, pontos e moedas para quem jogou. Cada aparelho anula o próprio resultado uma vez e avisa.
- **Compensação para a conta prejudicada** (pedido do usuário): 1.000 moedas + 5 caixas diárias extras, só para ela (recompensa de atualização com `u`, o começo do id da conta). Fica somada aos 500 + 3 da 2026.12.28.21, que valem para todos.
- **Apelidos com voz:** "Souza" e "Donatelo" entraram em `data/apelidos.json` e serão gravados nas 10 vozes, para o nome ser falado na mesma voz da frase.
- Logs: as falas (voz) não ocupam mais o espaço dos logs enviados ao banco e não se repetem.
- **Progressão:** os níveis não mudam. As 3 partidas anuladas saem do rank e do Top 10 de quem jogou.

## 2026.12.28.21

**🚨 Batalha: só sai quem toca em ⏏ Sair, nada de sala nova por cima da antiga, logs no banco e missão do "Assisti" em todos os aparelhos**
- **Relato do usuário:** a partida começou na conta dele, no aparelho da amiga apareceu como encerrada pelo anfitrião, ela ganhou os pontos e ele ficou na sala.
  - Os logs do aparelho dele e do dela não estavam acessíveis (ficavam só em cada aparelho). Por isso eles agora sobem para o banco.
  - Pontos que permitiam esse resultado e foram fechados nesta versão:
    1. o Voltar durante a partida abria a confirmação de saída;
    2. a .20 tirava da partida, sozinho, quem ficava 2 rodadas sem jogar;
    3. a jogada automática feita por outro aparelho valia mais que a jogada da própria pessoa;
    4. dava para criar ou entrar em outra sala estando numa partida ou numa sala com amigos.
- **Regras novas (pedido do usuário):**
  - Quem deu Pronto entra na partida (a largada espera todos na mesa e leva quem estiver em outra tela).
  - **Só sai quem toca em ⏏ Sair** e confirma. O Voltar, o menu e o deslizar não tiram ninguém da mesa, só mostram um aviso.
  - O ⏏ Sair ignora o toque nos primeiros 3 s depois do início, para um toque duplo no Jogar não sair da partida.
  - **Nenhuma saída automática:** quem não joga a tempo tem a carta jogada pelo tempo e continua na partida. Quem não jogou nenhuma carta com a própria mão fica atrás de quem jogou na ordem final.
  - A **jogada da própria pessoa sempre vale**. A automática, feita por outro aparelho, só entra se ela não jogou, e agora 15 s depois do fim do tempo (antes eram 5 s).
  - **Nova sala só depois de sair da antiga:** em partida ou numa sala com amigos, criar sala, revanche, entrar por código ou aceitar convite pedem ⏏ Sair antes. "Chamar para jogar" com a sua sala aberta chama o amigo para ela.
- **Logs no banco:** cada aparelho manda os últimos 60 eventos para `picks/<id>.dl`. O #admin mostra os de todos, na ordem do tempo e com o apelido, com "📋 Copiar logs de todos".
  - Eventos novos: status da sala em cada aparelho (início, resultado e quem encerrou), pergunta de saída, confirmou ou continuou, Voltar na partida, sala nova bloqueada, toque de Sair ignorado e "Assisti" marcado.
- **Missão "Marque um jogo como assistido":** as missões do dia ficavam só no aparelho em que a ação foi feita. Agora vão para a conta (`CARDS.da`) e contam em todos os aparelhos. As cartas da conta também são relidas quando o app volta a aparecer na tela.
- Testado com 2 contas reais: partida inteira com o mesmo resultado nos dois aparelhos, Voltar da convidada no meio sem sair, tentativa de criar outra sala bloqueada, convidada que fecha o app no meio sem ninguém ser tirado, e os logs da convidada aparecendo no #admin do anfitrião.
- **Recompensa de atualização:** 500 moedas + 3 caixas diárias extras (compensação grande pelo erro da Batalha).
- **Progressão:** sem mudança. Nenhuma partida antiga é recalculada.

## 2026.12.28.20

**🐞 Batalha: convites que somem na hora, largada só com todos na mesa, nada de vitória fantasma, logs de diagnóstico e nome na mesma voz**
- **Convites:**
  - O aviso ⚔️ Bora jogar? / 🔁 Revanche! chega em qualquer tela. No teste com 2 contas, chegou em 0,2 s com o amigo na Tabela.
  - O anfitrião pode **cancelar** um convite pelo ✕ ao lado de "📨 aguardando".
  - O aviso some na hora na tela do amigo quando o convite é cancelado, quando o anfitrião sai da sala, quando a partida começa sem ele ou quando o convite expira (10 min sem sinal do anfitrião).
  - Aceitar uma sala que já fechou mostra "⌛ Esse convite não vale mais".
- **Largada:** a partida só começa quando todos os jogadores de verdade estão com a **tela da Batalha aberta**. Cada um grava "estou na mesa" a cada 15 s, com a hora de chegada medida no aparelho de quem lê. Na sala, quem está fora aparece com 📵, e o Jogar avisa quem falta.
- **Partida fantasma:** quem nunca jogou uma carta e teve 2 rodadas seguidas jogadas pelo tempo (ou 3 seguidas depois de já ter jogado) **sai da partida e nunca vence**. A regra é calculada igual em todos os aparelhos e não vale para robôs. No teste, o convidado fechou o app logo no começo, tinha mais pontos, ficou em último, e quem estava jogando venceu.
- **🧾 Logs de diagnóstico:** guardam os últimos 200 eventos no aparelho.
  - Convite enviado, exibido (com a tela), aceito, recusado, cancelado, expirado e sumido (com o motivo).
  - Entrar e sair da sala, pronto, "na mesa", largada bloqueada (quem estava fora), partida começou, fora da partida e abandono.
  - Fim da partida (ordem, pontos, motivo, ausentes), voz e erros do banco.
  - Ficam em #admin › 🧾 Logs de diagnóstico (ver, copiar, apagar) e em Conta › Ajuda › 📋 Copiar logs de diagnóstico. Não guardam e-mails, senhas nem tokens, só ids encurtados.
- **🗣️ Nome na mesma voz:** o apelido só é falado com o clipe gravado na **mesma voz** da frase (mesmo motor, timbre e equalização; os clipes de `data/apelidos.json` já saem para as 10 vozes). Sem clipe, toca só a frase, e não se mistura mais a voz do aparelho. O log `[voz]` mostra o apelido que faltou, e #admin mostra quais faltam.
- Guia, Regras da Batalha e Conta › Ajuda atualizados.
- **Recompensa de atualização:** 250 moedas + 1 caixa diária extra, como compensação pelos bugs de sincronia e pelas vitórias fantasmas.
- **Progressão:** sem mudança. Os níveis e emblemas são iguais, e nenhuma partida antiga é recalculada (as encerradas usam o resultado gravado).

## 2026.12.28.19

**↩️ Voltar com histórico de verdade, 👤 perfil completo dos amigos e 🗣️ nomes falados na Batalha**
- **Voltar:** o Voltar do celular, do navegador e o ‹ Voltar do perfil levam para a tela anterior, e não mais para Jogos.
  - Entram no histórico: as telas, as partes de Cartas e da Batalha (Regras, Loja e Missões, Cartas / Guia, Salas, Cartas, Últimas, Tabela), o menu do jogador (abas e seções da Conta), o perfil de um amigo e a carta ampliada.
  - O ✕ do menu fecha tudo de uma vez.
  - Quem abre o app direto numa tela (link ou atalho) volta para Jogos. Fora isso, só cai em Jogos quando não há tela anterior.
  - **Batalha:** no meio de uma partida, o Voltar pede a mesma confirmação do ⏏ Sair, com as mesmas regras de abandono. Em "Continuar jogando", você fica na mesa; em "Sair mesmo assim", a saída é gravada e o app vai para a tela que você pediu.
- **Perfil completo:** tocar num amigo em Conta › 👥 Amigos abre uma tela com:
  - o boneco dele (Meu time, cabelo, rosto, tênis e bola do dia, 👑 se venceu o último dia no grupo), status online e voz;
  - nível com barra de XP, 🔥 dias seguidos com palpite e 📺 jogos assistidos;
  - os emblemas conquistados, com o nível;
  - Basketball Friends na temporada, em cada grupo em comum (posição, pontos e % de acertos);
  - Batalha (rank, vitórias e derrotas, semana, recordes de rodada e de partida);
  - cartas completas, 💎, 🏆, tênis e bolas;
  - o botão ⚔️ Chamar para jogar.
  - Quando falta algum dado, aparece um aviso no lugar.
  - Para isso, cada app passa a gravar no próprio `players/<id>` o tênis e a bola de hoje e as contagens de cartas.
  - Novo item em Primeiras vezes: "Ver o perfil completo de um amigo" (+5 XP; o topo do Explorador continua fixo).
- **Nomes que não eram falados, diagnóstico:**
  1. Só os robôs e o Testador tinham o apelido gravado. O apelido "Henrique" entrou em `data/apelidos.json`, e o #admin mostra a lista 🗣️ "Apelidos com voz gravada", com os que faltam, um botão para copiar e o link para editar no GitHub.
  2. A chave do apelido é igual no app e no gerador (sem emoji, acento e "Robô"). Isso foi conferido.
  3. As falas com o nome eram sorteadas pouco (30% e 35%) e agora saem em 55% e 50%.
  4. A emenda do apelido com a frase funcionava.
  5. A **reserva pela voz do aparelho ficava muda** quando não existia voz pt-BR do mesmo gênero, o que é o caso das vozes masculinas no Chrome do PC e do Android. Agora ela usa outra voz pt-BR e só tenta o mesmo gênero primeiro. No iPhone, a voz do aparelho é liberada no primeiro toque.
  - O console mostra `[voz]` com o tipo da fala, o apelido, a chave, a fonte (mp3 gravado / voz do aparelho / sem voz) e o sexo.
- Guia, Conta › Ajuda, CHANGELOG e documentação atualizados.
- **Recompensa de atualização:** não tem (navegação, tela nova e correção, sem mudança de regra ou de economia).
- **Progressão:** os níveis não mudam. Os emblemas de cartas e de tênis e bolas dos amigos passam a aparecer certos no perfil deles. +1 primeira vez.

## 2026.12.28.18

**🏆 Cartas Vintage com os totais da carreira inteira**
- As cartas Vintage (`v_`) agora mostram os **totais da carreira** (pontos, rebotes e assistências), como a 💎 Diamante. Os números vêm de `data/jogadores.json` (reserva: `todos-jogadores.json`), com separador de milhar (ex.: Kareem Abdul-Jabbar **38.387 · 17.440 · 5.660**).
  - Quem começou antes de 1950-51 tem **\*** nos rebotes, porque a NBA ainda não contava. A carta ampliada explica.
  - A carta ampliada mostra também o período e o número de jogos.
- Números grandes cabem na carta: a fonte diminui um pouco quando o valor tem 5 dígitos ou mais (vale também para a Diamante). Conferido no álbum (390 px), na carta ampliada, na mesa da Batalha em paisagem e no PC.
- O Comparar já mostrava os totais com separador de milhar e não mudou.
- **Equilíbrio na Batalha (critério adotado):**
  - **Sala Só Vintage:** todas as cartas jogam com os totais da carreira, as suas e as emprestadas, e os robôs também.
  - **Sala com todas as raridades:** a Vintage continua na vaga de Lendária, mas joga com a **média por jogo da carreira**. Assim ela não vence sempre as cartas da temporada. Na mesa, a carta mostra a média, e o 🏆 avisa qual valor está valendo.
  - A Diamante continua como antes: no máximo 1 por baralho, com os totais.
  - "⚡ Montar com as mais fortes", a força 💪 e a ordem do Meu baralho seguem o valor que vale na sala. O álbum ordena as Vintage pelos totais que aparecem na carta.
  - Os recordes de rodada usam pontos da partida, então não mudam.
- Cartas › Regras, Guia, Batalha › Regras e a nota de força foram atualizados.
- **Recompensa de atualização:** 250 moedas + 1 caixa diária extra (mudança média de regra em cartas que muita gente já tem).
- **Progressão:** sem mudança. Nada já conquistado muda: as cartas Vintage completas continuam completas e o emblema 🏆 Velha Guarda conta igual.

## 2026.12.28.17

**🔁 Convites e revanche que chegam de verdade, mãos que não atrapalham as cartas, nomes falados e piadinhas**
- **Convite / Revanche (bug crítico):** a causa era o "sinal de vida" da sala, que só era enviado com a tela da Batalha aberta. Quem criava a sala e ia ao WhatsApp chamar o amigo (ou trocava de tela) parecia "fora" em 2 minutos. Aí o convite sumia e quem aceitava não entrava na sala. Um relógio de celular adiantado causava o mesmo problema.
  - O sinal de vida da sala e o aviso de convite agora funcionam em qualquer tela do app, e de novo na hora em que você volta ao app.
  - A sala espera até 10 minutos por quem saiu para chamar o amigo. Quem entrou vê "⏳ Esperando … voltar para o app".
  - O aviso ⚔️ Bora jogar? / 🔁 Revanche! aparece em qualquer tela e volta depois de recarregar. Ele só some quando a sala fecha ou começa sem você (ou depois de 45 s sem sinal).
  - Ao **Aceitar**, você entra na sala na hora, fica pronto sozinho e a sala se atualiza para todos.
  - Recusar continua valendo depois de entrar em outra sala.
  - A revanche traz os robôs da casa da partida anterior; revanche só contra robôs também funciona.
  - Testado com 2 contas ao mesmo tempo: chamar amigo, revanche, recarregar no meio do convite, relógio 4 min adiantado e anfitrião 2,5 min fora da tela.
- **Mãos na mesa:**
  - O polegar fica na borda da carta (não cobre mais PTS/REB/AST), com a base esfumada e translúcido.
  - As mãos estão um pouco transparentes.
  - Com 1 ou 2 cartas, as mãos não se cruzam (separação mínima) e ficam sem polegar.
  - Conferido em paisagem e no PC, junto com o busto.
- **Nomes falados:** quando o apelido ainda não tem gravação, a voz pt-BR do aparelho, do mesmo gênero da voz da fala, diz o nome, e a frase gravada vem 15 ms depois. Se o navegador bloquear, aparece um aviso uma vez e toca só a frase.
  - Como gravar os apelidos reais: veja `data/apelidos.json` (campo `_leia`).
- **Piadinhas:** 22 falas leves novas nas falas normais e 13 nas Falas +18 (palavrão liberado, zero preconceito). Elas entram no fim das listas, então as gravações antigas continuam valendo, e o workflow grava e confere com o Whisper.
- Contraste: o título "📱 Vire o celular na horizontal" estava escuro sobre o fundo escuro e ficou branco.
- Guia, Regras da Batalha e Conta › Ajuda foram atualizados.
- **Recompensa de atualização:** não tem (correção de erro e falas novas, sem mudança de regra ou de economia).
- **Progressão:** sem mudança (níveis, emblemas e moedas iguais).

## 2026.12.28.16

**🤖 Robôs na Batalha normal e 🪙 moedas em cada partida, com multiplicador pela mesa**
- **Robôs fora do Modo Teste:** na sala, o anfitrião toca em 🤖 Adicionar bot para completar a mesa até 4 (Robô Ana, Robô Beto e Robô Caio) e em "Tirar os bots" para tirá-los.
  - Os robôs usam a raridade e o tamanho de baralho da sala (o baralho é montado na hora do Jogar), apostam, rolam o 🎲 dado e falam com voz e apelido próprios, com seu/sua.
  - Eles ficam guardados dentro da sala do anfitrião, e o aparelho do anfitrião joga por eles. Não é preciso mudar as regras do Firestore.
  - Pessoas têm prioridade: se a sala lotar, o último robô sai.
  - Na sala, cada lugar mostra 👤 Amigo / 👤 Você / 🤖 Robô.
  - No Modo Teste continuam os robôs de teste, com "🤖🚪 Robô sai".
- **🪙 Moedas por partida (novo):** cada partida dá moedas iguais aos seus pontos de batalha × o multiplicador da mesa:
  - **100%** só com amigos;
  - **75%** com você + 2 amigos + robô;
  - **50%** com você + 1 amigo + robôs;
  - **25%** só você + robôs.
  - Arredonda para inteiro, com mínimo de 1 moeda; quem sai no meio não ganha.
  - O selo 🪙 aparece na sala antes do Jogar, no resultado ("+N moedas") e no aviso final.
  - No extrato de Cartas › Regras há a linha nova "🪙 Batalha de Cartas: moedas de cada partida".
  - O histórico (`bh`) guarda humanos (`hu`), robôs (`bo`), multiplicador (`mx`) e moedas (`mc`). As partidas de antes desta versão não geram moedas retroativas (a recompensa de atualização compensa).
- **Anti-farm:**
  - Os pontos de batalha que contam para o rank, o Top 10 e o prêmio semanal do top 3 também levam o multiplicador.
  - Vitória só contra robôs não conta para o emblema ⚔️ Duelista (precisa de pelo menos 1 amigo na mesa).
  - Os robôs não entram no Top 10, no prêmio semanal nem nos recordes.
  - Nada do que já foi ganho muda: as partidas antigas contam 100%.
- Regras da Batalha, Guia, Conta › Ajuda e primeira vez nova "Jogar uma Batalha com robôs" (Explorador; o topo do emblema continua em 68).
- **Recompensa de atualização:** 250 moedas + 1 caixa diária extra (mudança média de economia: fonte nova de moedas e regra nova na Batalha).
- **Progressão:** níveis e emblemas sem mudança de faixa. O Duelista passa a contar só as vitórias com amigos daqui para a frente.

## 2026.12.28.15

**Busto reativo na mesa da Batalha, fim de jogo com 3,5 s e vozes com seu/sua e sem pausas longas**
- **Busto de Você:** no canto de baixo à esquerda da mesa, seu jogador personalizado aparece numa moldura redonda (cabeça e tronco, nas cores do Meu time) e reage a cada rodada com as reações do Meu jogador:
  - venceu a rodada: animado (confiante se a aposta deu certo; surpreso se levou Bloqueio do dado e mesmo assim venceu);
  - perdeu: triste (cansado se jogou a carta mais fraca; bravo se levou Bloqueio);
  - sua vez de jogar: determinado.
  - Depois da animação, o rosto fica até o próximo lance. Embaixo do círculo ficam os pontos e as fichas, e o 🔥 quando você está em chamas.
- **Mão:** a mão e as cartas foram mais para a direita, e a mão ampliada não passa dos 15% da esquerda. Conferido com 6 e 14 cartas no computador e no celular deitado, sem cobrir o busto, os pontos nem as fichas.
- **Fim de jogo:** a vitória e a derrota agora têm 3,5 s. A jogada ficou um pouco mais lenta; a comemoração e as mãos na cintura duram mais, com respiração e a cabeça balançando na derrota. Toque e "reduzir movimento" continuam valendo.
- **Seu/sua nas vozes:** falas que citam outro jogador usam o sexo dele (Meu jogador de cada um; robôs incluídos): {parceiro|parceira}, {Vacilão|Vacilona}, "o cara/a craque" e, nas +18, cuzão/cuzona, otário/otária, filho/filha, seu/sua, esse/essa, sortudo/sortuda. Cada uma tem uma gravação feminina própria (`-f`). Vale quando a fala é para um só adversário (vencedor ou perdedor único, vice ou campeão no fim); quando são vários, fica no masculino.
- **Sem pausas longas:** o gerador corta o silêncio do começo e do fim das falas e encurta pausas internas maiores que 0,22 s (depois de "Uai!", de vírgula ou de reticências) para 0,12 s. As falas que já existiam foram cortadas sem gravar de novo. A emenda do apelido com a frase caiu de 50 para 15 ms. Reticências no meio da frase viram vírgula.
- Guia e Ajuda sem mudança de tela; progressão sem mudança e sem recompensa de atualização.

## 2026.12.28.14

**Fim de jogo do Meu time em tela cheia, no estilo das referências (Acertando.gif e Errando.gif)**
- **Vitória (~2,5 s):** a cena é uma quadra escura com plateia em silhueta nas laterais. O jogador entra correndo e quicando a bola, sobe na bandeja e a bola cai na rede, que balança. A quadra acende com um holofote, cai confete nas cores do time (com gravidade, resistência do ar e papel girando) e ele comemora dançando enquanto a plateia pula. No alto fica o placar (sigla do Meu time, placar e adversário) e a faixa "MVP" com o cestinha do Meu time no jogo, tirado da lista de cestinhas do dia (ou dos destaques de ontem).
- **Derrota (~2 s):** a tela fica levemente dessaturada e a plateia fica parada nas laterais. Na bandeja, a bola bate no aro (o aro treme), quica para fora e rola pela quadra. O jogador para com as mãos na cintura e a cabeça baixa. Na tela, só "FIM DE JOGO" e "Não deu hoje", sem ícones nem balões.
- **Formato e som** (escolhas do usuário): tela cheia (no computador, a cena fica numa coluna central e a plateia preenche os lados); torcida mais som da rede (vitória) ou do aro e dos quiques (derrota); um toque ou Esc pula. O aviso de vitória/derrota no topo saiu, porque o placar já aparece na cena.
- "Ver a cesta" e "Ver o erro" em Meu jogador mostram a mesma cena (Prévia, com placar de exemplo). Com "reduzir movimento", aparece só o aviso com o placar.
- Guia (Jogos) e Conta › Ajuda atualizados.
- **Progressão:** sem mudança.

## 2026.12.28.13

**Dado com inércia de verdade, vozes com risada, ênfase e apelido, e recordes e gráfico da semana na Batalha**
- **🎲 Física do dado:** antes, ao soltar o arrasto (ou parar de chacoalhar), o dado parava e de repente voltava a girar sozinho: era uma animação nova, com voltas extras, por cima do movimento. Agora ele ganha velocidade com o seu movimento, segue girando no mesmo sentido e freia em ritmo constante até assentar na face sorteada, sem nunca acelerar de novo (o eixo que gira menos chega junto, pelo caminho mais curto). Solto parado, ele só se acomoda na face. Depois de assentar, a entrada fica travada: nenhum sensor, clique ou relógio mexe mais nele. As batidas do som saem cada vez que ele vira de face, então ficam mais espaçadas conforme desacelera, até o quique final. Conferido medindo a velocidade a cada 50 ms (arrasto rápido, arrasto parado, botão e eventos depois de assentar).
- **😂 Risadas:** "kkkk" era soletrado ("cá cá cá") e "haha" saía mudo (o h não soa em português). Agora toda risada é falada como "rá rá rá", com o r forte, que soa como risada nos 4 motores. Entraram 4 falas novas com risada nas normais e 4 nas +18.
- **Ênfase nas Falas +18:** os palavrões têm a vogal forte esticada no áudio ("cúu", "caraaalho", "pôôrra", "mêeerda", "cuzããão"…), com as grafias conferidas no espeak-ng para virarem vogal longa e não letra soletrada. O texto do balão não muda.
- **🗣️ Falas com o apelido:** às vezes alguém da mesa cita quem venceu a rodada ("Ana, levou essa!") ou zoa quem jogou a carta mais fraca da rodada ("Caio mandou logo a mais fraca!"). São 20 falas normais e 16 +18, sem repetição na partida. Para não misturar timbres, o apelido também é gravado em cada uma das 10 vozes (lista em `data/apelidos.json`: os robôs do Modo Teste e quem você colocar lá). O app toca o apelido e emenda a frase na mesma voz. Apelido sem gravação: o balão mostra o nome e a voz fala só a frase, sem atraso.
- **🏆 Recordes de pontuação** (Batalha › Tabela): maior pontuação numa rodada e numa partida, da mesa toda (com quem e quando) e os seus. O recorde de partida usa todo o histórico salvo. A maior rodada é guardada a partir desta versão (o histórico antigo não tinha esse dado); até lá aparece um aviso.
- **📊 Sua semana, dia a dia** (Batalha › Tabela): gráfico de domingo a sábado com vitórias (1º lugar), outras posições e os pontos de batalha de cada dia, nas cores do gráfico de Rodadas, com o dia de hoje destacado.
- Guia, Conta › Ajuda e Regras atualizados.
- **Progressão:** sem mudança. Os recordes não viraram emblema para não criar meta que só um jogador alcança. Sem recompensa de atualização (não muda regra nem economia).

## 2026.12.28.12

**Pronúncia das vozes corrigida e 🔞 Falas +18 / Trash talk (opcional)**
- **Pronúncia:** o gerador de vozes ganhou uma etapa de normalização fonética antes de qualquer motor (edge, Google, Kokoro e Piper). Causa conferida no espeak-ng, que o Kokoro e o Piper usam: uma letra acentuada sozinha era lida pelo nome do acento ("Ô, meu rei!" saía "ó circunflexo, meu rei", "à" saía "a grave") e as siglas eram soletradas em português ("NBA" = "ene-bê-á"). Agora "NBA" vira "éni bi êi", "MVP" "eme vê pê", PTS/REB/AST viram as palavras, e "Ô" vira "Ôh". Emojis e símbolos saem do texto falado. O balão continua com o texto original. A voz do aparelho (reserva) usa as mesmas trocas. Só as falas afetadas são regravadas (todas do Zé, por causa do "Ô, meu rei!", e as que têm sigla ou começam com "É"). O workflow confere a pronúncia com o Whisper e grava o relatório em `audio/vozes/pronuncia.txt`. A 1ª conferência mostrou que a voz do Google (Cida) lia "acento agudo" em "éni": para ela as siglas vão sem acento ("eni bi ei"). Resultado final: 0 alertas nas 10 vozes, 334 falas regravadas e 680 falas +18 gravadas.
- **🔞 Falas +18 / Trash talk:** nova opção em Conta › Som, **desligada por padrão**. São 68 frases de palavrão e zoeira esportiva, sem nenhum xingamento homofóbico, racista, machista ou de ódio. Quem liga ouve essas frases no lugar das normais, sem repetição na partida. Quem deixa desligado continua com as falas normais e nunca baixa os textos nem os áudios +18 (ficam em arquivos separados: `data/falas18.json`, `vozes18.json` e `spr18-*.mp3`).
- **Maioridade:** o login do Google não informa a data de nascimento. Para ligar pela primeira vez, a pessoa informa a data e marca "Confirmo que tenho 18 anos ou mais". A idade é conferida só no aparelho e a data é apagada na hora: não vai para a conta, para o Firestore, para o GitHub nem para lugar nenhum. Fica salva só a confirmação (`ad18`) e a escolha (`x18`). "Voltar ao padrão do app" desliga as Falas +18 e mantém a confirmação.
- Guia (Conta), Conta › Ajuda e Regras da Batalha atualizados.
- **Progressão:** sem mudança e sem recompensa de atualização (não muda regra nem economia). Também não entrou como primeira vez no Explorador, para não dar XP a quem liga conteúdo adulto.

## 2026.12.28.11

**🎲 Dado de Poderes e desempate na rodada final da Batalha**
- **Dado de Poderes:** na última rodada e em cada morte súbita, cada jogador rola um dado de 6 faces antes de escolher a carta (com as imagens enviadas): 🔄 Troca de Garrafão (troca o atributo disputado pelo melhor da carta; na última rodada, o mais fraco vira o mais forte), 🛡️ Bloqueio (corta pela metade o atributo do adversário com mais pontos; no empate, o próximo da mesa), ➕ +2 Pontos, 🏀 Enterrada (+4 e imune a Bloqueio), 🪙 Dobra de Fichas (fichas valem 2× no desempate e no prêmio: vencer a última rodada dá 2 + o dobro das fichas apostadas) e 🔥 Bola de 3 (×1,5, arredondado para cima). Ordem: Troca → Bloqueio → bônus → comparação. A face sai da semente da sala, igual em todos os aparelhos e para os robôs.
- **Como rolar:** no celular, chacoalhe (com vibração; no iPhone toque antes em 📳 Ativar chacoalhar); no computador, arraste o dado com o mouse — ele gira com o movimento — e solte; ou toque em Rolar dado. Se não rolar, ele rola sozinho. Som de dado chacoalhando acompanhando o movimento e som de queda com quiques (segue Conta › Som). Essas rodadas têm 9 s a mais e a carta só sai depois de rolar.
- **Na mesa:** o poder aparece na placa de cada jogador (o seu logo depois de rolar; o dos outros, inclusive robôs, na revelação, com o dado girando) e um quadro mostra o poder, o alvo do Bloqueio e os valores finais de cada um. O resultado da partida resume os dados e o motivo de cada desempate.
- **Desempate:** na última rodada e na morte súbita vale 1º o valor final com o poder, 2º as fichas apostadas (Dobra 2×), 3º as fichas que sobraram, 4º a soma dos outros atributos da carta e 5º morte súbita com o dado rolado de novo sozinho. No placar final, empate em pontos desempata por fichas apostadas na partida, fichas que sobraram e força do baralho; só depois vêm as rodadas de morte súbita.
- Guia, Regras, Conta › Ajuda e Explorador (nova conquista "Rolar o Dado de Poderes") atualizados.
- **Progressão:** nada do que já foi ganho muda. Recompensa de atualização de 100 moedas (mudança pequena de regra) e uma conquista nova no Explorador (o topo do emblema continua em 68).

## 2026.12.28.10

**Batalha não trava mais em "Esperando os baralhos se ajustarem"**
- **Causa:** o anfitrião só conseguia começar quando todos os baralhos tinham exatamente o tamanho escolhido. Numa sala só de Lendárias com 14 cartas isso nunca acontecia (só existem 11 Lendárias na liga), e um baralho com uma carta a menos (por exemplo, de um aparelho ainda com o app antigo) também prendia a sala para sempre.
- **Agora:** numa sala de uma raridade só, o número de cartas por jogador vai no máximo até quantas cartas dessa raridade existem (Lendária: até 11), e a sala avisa isso. Ao tocar em Jogar, cada baralho é conferido pela raridade da sala e a partida começa com o tamanho que todos conseguiram montar (mínimo 5), com um aviso se for menor que o escolhido. Se alguém ainda não tiver um baralho válido, o aviso diz quem é e pede para tocar em Pronto de novo ou atualizar o app.
- Progressão e economia sem mudança.

## 2026.12.28.9

**Raridade da sala travada de verdade e placa do jogador na mesa sem sobreposição**
- **Sala de uma raridade só:** no "Meu baralho" dentro da sala, o filtro de raridade fica travado na raridade da sala (🔒), a lista mostra só cartas dela, a contagem vira "🔒 Só Épica 3/5" e escolher carta de outra raridade é recusado. "⚡ Montar com as mais fortes" usa só cartas dessa raridade (e avisa quantas vêm emprestadas 🔁). Se você já estava pronto, o baralho da partida é refeito na hora.
- **Robôs do Modo Teste:** entravam com cartas de várias raridades; agora montam o baralho só com a raridade da sala e refazem quando o anfitrião troca. O começo da partida também confere: todos (pessoas e robôs) precisam estar com a raridade certa, e nenhuma carta de outra raridade entra.
- **Placa do jogador na mesa (PC e celular):** o avatar ficava maior que o espaço dele e cobria o começo do "0 pts", e o círculo laranja do nível ficava em cima do rosto. Agora o avatar tem o tamanho exato do espaço, o texto começa depois dele com folga e o nível fica no canto de baixo, fora do rosto. Conferido nas posições de você, do topo e das laterais, em 1280 px e no celular deitado.
- Progressão e economia sem mudança.

## 2026.12.28.8

**Som no computador, avatares, mesa na Web, falas sem repetição, raridade da sala, em chamas, alerta dos 7 s, mesa por rank, topo, Cartas em 3 partes, menus e deslizar entre telas**
- **Som no PC:** "Som da torcida: Desligado" (Meu jogador) calava o app inteiro, inclusive beat, cartas e falas da Batalha — era a causa de não sair som no computador. Agora ele cala só a torcida (o resto segue Conta › Som). O áudio também é desbloqueado no 1º clique ou tecla e, se o navegador ainda estiver suspenso, os sons esperam ele voltar em vez de sumir.
- **Avatar em Conta › Amigos:** um estilo da lista esticava o avatar e jogava o nome para o lado; corrigido. Auditoria dos avatares (topo, Amigos, perfil, Basketball Friends, sala e tabela da Batalha): tamanho e recorte certos em 390 px e 1280 px.
- **Batalha no computador:** o botão de tela cheia ⛶ ficava em cima do 🔊; foi para o lado. A mão ampliada vai até 1,45x em telas largas (2x no celular) e não cobre mais as placas dos adversários; o aviso "Revelando as cartas…" fica acima das cartas em destaque.
- **Falas:** +72 frases novas (34 de vitória, 34 de derrota e 32 de empate, última rodada, campeão e vice) e cada partida embaralha a ordem pela semente da sala: a mesma frase não se repete na partida e todos ouvem a mesma. Vozes com timbres mais distantes: além de motores diferentes, cada voz agora tem formantes e equalização próprios (Bia mais jovem, Iara e Zé mais graves, Luana mais brilhante, Rafa de narrador, Tião bem grave, Bento encorpado, Cida mais quente) e o Antônio ficou mais grave (tom médio de 193 para 176 Hz), para não soar feminino. Conferido no áudio: femininas de 190 a 254 Hz e masculinas de 115 a 176 Hz; 1.960 falas gravadas, nenhuma faltando.
- **Raridade da sala:** ao criar a sala, escolha Todas as raridades ou só uma (Comum, Rara, Épica, Lendária, 💎 Diamante ou 🏆 Vintage); o anfitrião pode trocar na sala. Cada um joga com as suas completas dessa raridade e, se faltar, emprestadas da mesma raridade. Continua valendo ter pelo menos 5 cartas completas.
- **🔥 Em chamas:** 2 rodadas vencidas seguidas acendem fogo nas cartas da sua mão e na carta jogada, e a placa mostra 🔥 com a sequência.
- **Alerta dos 7 segundos:** na sua vez, aos 7 s toca um alerta e depois um tique por segundo (mais agudo nos 3 finais), no volume de efeitos de Conta › Som.
- **Mesa por rank:** Calouro tem a mesa de sempre; Reserva madeira escura; Rotação azul; Sexto Homem verde; Titular prata; Capitão vermelha; All-Star roxa com estrelas; All-NBA dourada com luzes; MVP dourada com holofote; Hall da Fama preta e ouro com brilhos.
- **Topo:** entraram 🔥 dias seguidos (palpites ou jogos assistidos) e ⚔️ batalhas ganhas.
- **Cartas em 3 partes:** 📜 Regras, 🛒 Loja e Missões e 🃏 Cartas, com a barra presa no alto ao rolar.
- **Menus:** topo e barra de baixo com cantos arredondados; a barra de baixo pode ser ocultada e mostrada pela alça ⌄/⌃ (fica guardado no aparelho). No celular, deslizar o dedo para o lado troca de tela (não vale sobre as páginas de cartas, listas que rolam de lado, campos e a mesa).
- Guia, dicas e Ajuda atualizados. Primeiras vezes novas: raridade da sala, partes de Cartas, ocultar o menu e deslizar entre telas (+5 XP cada).

## 2026.12.28.7

**Mão ampliada sem cortes, tela cheia preenchida, foco no centro, toque sem "Pesquisar no Google", vozes de timbres diferentes e visual padronizado**
- **Mão ampliada cabe inteira:** a escala da mão na sua vez agora é medida no próprio leque (até 14 cartas) e fica entre 1x e 2x, o maior possível sem nenhuma carta sair da mesa pelos lados, por cima ou por baixo (a mão também sobe um pouco quando precisa). A aposta e o botão Jogar foram para o alto da mesa, para não cobrir as cartas.
- **Tela cheia:** a mesa continua em 16:9, para a quadra e os 4 lugares não distorcerem, e as sobras da tela são preenchidas com a própria mesa desfocada (sem faixas pretas). Ao entrar ou sair da tela cheia a mesa é redesenhada no tamanho novo.
- **Foco no centro:** quando todos jogam, a mão desce e fica transparente e as cartas reveladas ganham zoom de 1,42x, sem cortes.
- **Toque em texto:** a interface não seleciona mais palavras ao tocar (o que abria "Pesquisar no Google" no celular). Continuam selecionáveis os campos de texto, o código da sala, o código de convite e a lista de e-mails do #admin.
- **10 vozes com timbres diferentes de verdade:** cada voz vem agora de um motor gratuito diferente, pré-gravado no GitHub Actions: Francisca e Antônio (Microsoft/edge-tts; o Antônio ficou um pouco mais grave), Cida (voz do Google em português do Brasil), Bia, Iara e Luana (Kokoro, modelo aberto: a voz pt-BR Dora e misturas dela com outros timbres femininos), Zé e Rafa (Kokoro, vozes masculinas pt-BR) e Tião e Bento (Piper, modelos abertos pt-BR Cadu e Faber). Volume igualado entre todas. Conferido por análise do áudio: as 5 femininas têm tom médio de 184 a 250 Hz e as masculinas Tião, Bento, Zé e Rafa de 139 a 145 Hz; o Antônio é a voz masculina da Microsoft com entonação animada. Os endereços dos arquivos levam a assinatura de cada voz, então o celular não usa uma gravação antiga guardada. A sua escolha de voz continua a mesma (mesmos ids).
- **Prévia sem atraso e sem gênero trocado:** a prévia para o que estiver tocando, usa uma frase fixa de cada voz (pré-carregada ao abrir Conta › Som) e espera a gravação certa. A voz reserva do aparelho só é usada se for do mesmo gênero; sem ela, aparece só o texto (antes, um aparelho com só uma voz feminina fazia as vozes masculinas saírem femininas).
- **Visual padronizado (revisão do agente de design):** segmentos e abas com o mesmo respiro, altura de 40 px, raio e fonte; opção escolhida sempre na cor do app (no Escuro algumas ficavam brancas ou quase invisíveis); Leste/Oeste com texto preto no Escuro (contraste); anel de foco sem cortes nas faixas que rolam; sombras leves nos cartões; botões com hover e estado desabilitado; alvos de toque de pelo menos 40 px; filtros do Álbum alinhados; menu lateral com a aba atual destacada.
- Guia e Ajuda atualizados. Progressão e economia sem mudança.

## 2026.12.28.6

**Correções nas Cartas, páginas de 14, Batalha em sub-telas, Amigos, 10 vozes e mesa animada**
- **Contagem de cartas certa (fonte única):** o contador comparava cartas guardadas com a raridade da época em que foram ganhas contra o catálogo de hoje (a raridade muda com a média de pontos). Por isso apareciam Comuns 354/353 e Épicas 41/40, e as Raras travavam em 99/101 mesmo com tudo completo. Agora o numerador e o denominador saem da mesma lista (o catálogo de hoje): a carta guardada acompanha a raridade atual do jogador; quem já estava completa continua completa (nada se perde); quem baixou de raridade e já tem as partes completa na hora, com as moedas de carta completa. Jogador que saiu da liga não conta no total, e o catálogo não tem mais chave duplicada.
- **Cartas não passam mais por cima do topo e da barra de abas** ao rolar (inclusive a Diamante com brilho). Só a carta ampliada fica acima de tudo.
- **Tênis e bolas nunca usam retrato de jogador:** o desenho de cada carta é separado pelo tipo do item (jogador, tênis, bola) pela chave da carta, mesmo que um registro antigo esteja incompleto. Fotos: 503 dos 505 jogadores do catálogo têm imagem; Quadir Copeland (HOU) e Tyreke Key (TOR) chegaram depois do cadastro e ainda aparecem com as iniciais até a imagem deles ser feita.
- **Páginas de 14 cartas** no Álbum (Cartas) e no baralho (Batalha), com **Ordem** (mais fortes primeiro por padrão, mais fracas, raridade, nome, time), setas ‹ › e deslizar para o lado no celular. A ordem fica guardada no aparelho.
- **Batalha em sub-telas:** 📜 Guia, 🏟️ Salas, 🃏 Cartas, 🕘 Últimas (3 últimas + revanche) e 🏆 Tabela (sua semana e Top 10).
- **Conta › 👥 Amigos:** quem está nos seus grupos, com 🟢 online agora (sinal leve a cada minuto com o app aberto) ou quando foi visto. Tocar num amigo: **Ver perfil** (nível, Meu time, sequência, jogos assistidos, rank da Batalha, voz) ou **Chamar para jogar** (cria a sala privada e o convite chega no app dele, com Aceitar/Recusar).
- **10 vozes na Batalha (5 femininas e 5 masculinas, pt-BR):** além de Francisca, Antônio, Bia e Tião, chegaram **Cida** (mineira tranquila, "Uai!"), **Bento** (gaúcho, "Bah, tchê!"), **Iara** (nordestina, "Oxe!"), **Zé** (baiano, "Ô, meu rei!"), **Luana** (carioca, "Caraca!") e **Rafa** (paulista narrador, "Mano!"). O serviço gratuito só tem 2 vozes neurais pt-BR, então o jeito regional vem do ritmo, do tom e da expressão típica antes de cada fala (aparece no balão também). Prévia em Conta › Som. A sincronia continua pela fala calculada da sala (mesma fala e voz para todos).
- **Mesa mais real:** na sua vez a mão e as cartas sobem e crescem 100% (como trazer a mão para perto dos olhos) e abaixam depois de jogar; na revelação as cartas do centro ganham zoom; as fichas pulam quando você aposta e quando as apostas aparecem. Com "reduzir movimento", nada disso se mexe.
- Guia, dicas da tela e Ajuda atualizados. Novas primeiras vezes: Conta › Amigos, Chamar um amigo para jogar e sub-telas da Batalha (+5 XP cada).

## 2026.12.28.5

**Correções de voz e revanche, nova aba Conta › 🔊 Som e efeitos de datas comemorativas**
- **Vozes só em português (pt-BR):** a 3ª e a 4ª voz (Ava e Andrew, multilíngues) às vezes liam frases em inglês. Agora as 4 vozes são gravadas só com vozes pt-BR: **Francisca**, **Antônio**, **Bia** (Francisca mais aguda e rápida) e **Tião** (Antônio mais grave e calmo). O gerador recusa qualquer voz que não seja `pt-BR-*`, o app ignora arquivos gravados com outra voz e a voz reserva do aparelho só fala se for uma voz em português. Sem voz em português no aparelho, aparece só o balão (nunca em inglês). Os arquivos de áudio têm a marca da geração no endereço, para o celular não usar uma gravação antiga guardada.
- **Mesma fala para todos na sala:** quem fala, a frase e a voz agora saem da semente da sala + número da rodada, então todos os aparelhos tocam a mesma fala, com a mesma voz e na mesma ordem (antes cada aparelho sorteava a sua). Não precisa gravar nada no Firestore para isso.
- **Revanche:** o convite (Aceitar/Recusar) não fecha mais sozinho (a limpeza do aviso de sair da partida apagava o convite); ele só some quando você responde ou quando a sala deixa de existir por 8 s. A presença na sala agora conta a hora em que o sinal chegou no seu aparelho, então relógios diferentes entre celulares não deixam mais ninguém de fora da lista nem da partida. Ao aceitar, o app abre a sala direto (`#batalha=SALA`) e já deixa você pronto. Quando o anfitrião começa, todos da mesa vão juntos para a Batalha, mesmo quem estava em outra tela.
- **Conta › 🔊 Som (nova):** volume geral com −/+ e botão de silenciar tudo; volume do beat, dos efeitos de carta, das falas e da torcida, cada um com ▶️ para testar; "Silenciar só a Batalha neste aparelho"; a escolha da voz do seu jogador com prévia (saiu de Meu jogador, que agora tem um atalho). Vale na hora, inclusive no meio da Batalha. Fica no aparelho (`nba-snd`) e na conta (`prefs.snd`); sem ajuste vale o padrão do #admin.
- **Efeitos de datas comemorativas:** neve no Natal (1 a 25/12), confetes e brilhos no Ano Novo (26/12 a 3/1), confetes no Carnaval, ovinhos na Páscoa, corações no Dia dos Namorados (12/6), bandeirinhas e milho na Festa Junina, verde e amarelo no 7 de Setembro e abóboras e morcegos no Halloween (25 a 31/10). Meio transparentes, não pegam toques, somem durante a Batalha, com "reduzir movimento" e com o app em segundo plano. Liga e desliga em **Conta › Visual** (salvo no aparelho e na conta).
- Guia, dicas da tela e Ajuda atualizados. Progressão e economia sem mudança.

## 2026.12.28.4

**4 vozes naturais na Batalha + escolha da voz pelo jogador**
- As falas de resenha agora usam **4 vozes neurais gratuitas** (Microsoft, via edge-tts), pré-gravadas em MP3 leves (24 kHz, mono) em `audio/vozes/`: **Francisca** (feminina, pt-BR), **Antônio** (masculina, pt-BR), **Ava** (feminina) e **Andrew** (masculina, grave). Ava e Andrew são vozes neurais multilíngues falando português, porque o serviço gratuito só tem 2 vozes pt-BR. São 124 falas × 4 vozes, sem API em tempo real: sem limite de uso, sem atraso e sem CORS.
- Os arquivos são gerados pelo workflow **Gerar vozes da Batalha** (`tools/gerar_vozes.py`), que roda sozinho quando o banco de falas muda. Ele só regrava as falas novas, e o que falhar fica listado no manifesto.
- No link do Claude (que não tem os 496 arquivos) o app usa um arquivo único por voz (`spr-<voz>.mp3`) com o trecho de cada fala. Sem rede ou sem arquivo, fala a voz do sistema (reserva).
- **Meu jogador › Voz do seu jogador na Batalha:** 4 opções com ▶️ para ouvir antes. Fica salva no aparelho, na conta (`prefs.voz`) e em `players/<id>.voz`, então os outros na sala ouvem a sua voz. Também tem a opção "Silenciar a Batalha neste aparelho".
- **Sem vozes repetidas automáticas:** quem escolheu fica com a sua; quem não escolheu (e os robôs do Modo Teste) recebe uma voz que ninguém na mesa está usando.
- Nova primeira vez "Escolher a voz do seu jogador na Batalha" (+5 XP). O nível máximo do Explorador ficou fixo em 68, para ninguém perder o nível.
- Regras da Batalha, dicas da tela e Ajuda atualizadas. Progressão: só a primeira vez nova.

## 2026.12.28.3

**Batalha com som: beat hip-hop, efeitos de carta, falas com voz e volumes no #admin**
- **Beat hip-hop de fundo** durante a partida: boom bap a 90 bpm gerado no próprio aparelho (Web Audio), sem arquivo de áudio. É montado uma vez (4 compassos) e toca em loop suave. Começa depois do primeiro toque na tela e para ao sair da mesa, trocar de tela, minimizar o app ou silenciar.
- **Efeitos de carta:** zunido + estalo ao lançar a carta na mesa (a sua e as dos adversários quando caem) e um som curto de carta folheando ao deslizar o dedo ou passar o mouse, com intervalo mínimo de 90 ms.
- **Falas de resenha** (6 tipos, 20 a 22 frases cada: venceu a rodada, perdeu, empate, última rodada, venceu e perdeu a partida). Aparecem num balão perto da placa de quem fala e saem com a voz do aparelho (pt-BR), com tom e velocidade diferentes para cada lugar da mesa. Todas passam por **uma fila única**, com pausa curta entre elas, então uma fala nunca corta a outra (no máximo 3 esperando).
- **🔊 na mesa:** silencia a Batalha neste aparelho (guardado no aparelho). "Som da torcida: Desligado" no Meu jogador desliga tudo.
- **Painel #admin › 🔊 Configurações de som:** volume geral, beat, efeitos de carta, falas e torcida, com ▶️ Testar e "Salvar como padrão do app" (grava em `picks/<admin>.somCfg`, que todos os aparelhos leem; vale o mais recente).
- Regras da Batalha, dicas da tela e Ajuda atualizadas. Progressão e economia sem mudança.

## 2026.12.28.2

**Batalha: apostas com fichas, últimas 3 batalhas e revanche**
- **Fichas de aposta** (separadas das cartas): cada jogador começa a partida com 5 fichas. Em cada rodada, junto com a carta, aposta de 0 a 3 (até o que tiver). Venceu a rodada (inclusive empatado no maior valor): pontos da rodada + fichas apostadas (ex.: 1 + 2 = 3; na última, 2 + X) e fica com as fichas. Perdeu: as fichas apostadas saem do estoque. No desempate do total não há aposta; quem joga por tempo (carta aleatória) aposta 0. A aposta fica escondida até a revelação.
- As fichas na mesa e na placa de cada jogador agora mostram as fichas de aposta (antes mostravam as cartas na mão; as cartas continuam visíveis nas mãos). Na revelação aparece 🪙 +X pts (verde) ou −X (vermelho) em cada carta; fichas perdidas voam para o centro.
- **Últimas 3 batalhas** na tela Batalha: participantes, colocação, pontos e data.
- **Revanche** no fim da partida e em cada uma das últimas 3: cria uma sala privada nova e chama as mesmas pessoas. Cada uma recebe um aviso no app, em qualquer tela, com Aceitar ou Recusar; quem aceita entra já pronto. A sala mostra quem entrou, recusou ou ainda não respondeu. No Modo Teste os robôs respondem (a maioria aceita) e também apostam.
- **Emblemas novos:** 🪙 Apostador certeiro (rodadas vencidas com aposta: 1/5/15/30/60/100) e 🔁 Revanche vencida (1/3/5/10/20/40).
- Recompensa de atualização: 100 moedas.
- Regras da Batalha, dicas da tela e Ajuda atualizadas.
- Progressão: níveis iguais; 2 emblemas novos (fora do teto do Colecionador de emblemas).

## 2026.12.28

**Garantia mínima por tipo de caixa + recompensa retroativa**
- Toda caixa da loja entrega no mínimo partes do próprio tipo (cartas de jogadores, nunca tênis ou bola), na abertura de uma caixa, em Várias… e em Abrir todas:
  - Comum: 2 Comuns · Rara: 2 Raras · Lendária: 1 Lendária · Vintage: todas as 4 Vintage · Diamante: 1 Diamante.
  - As outras partes seguem as chances de antes; a Caixa Diamante continua sem Comuns e Raras. As garantidas saem em posição aleatória na caixa.
  - Lendária e Diamante garantem 1 (e não 2) para continuarem raras.
  - Conferido em 300 caixas de cada tipo: nenhuma abaixo da garantia e nenhuma Comum/Rara/tênis/bola na Caixa Diamante.
- **Recompensa retroativa:** o app não guardava quantas caixas de cada tipo cada conta abriu. Por isso quem já jogava recebe, uma vez por conta, **em moedas, tudo o que tinha gasto em caixas da loja**, com aviso na tela. O valor fica fixado na conta (`CARDS.rwc`) e entra uma vez no extrato ("Recompensas de atualização"), sem contar duas vezes.
- Daqui em diante o app conta as caixas abertas por tipo (`CARDS.ob`).
- Cartas › Regras (novo parágrafo e garantia abaixo da tabela de chances), texto das caixas na loja, dicas da tela e Ajuda atualizados.
- Progressão: níveis e emblemas sem mudança.

## 2026.12.27

**4 caixas diárias por dia + abrir e comprar caixas em lote**
- **4 caixas diárias grátis por dia** (antes 1), cada uma com 6 partes e pelo menos 1 Rara ou melhor. **Não acumulam:** renovam à meia-noite de Brasília. O cartão mostra quantas restam hoje (ex.: 4/4). As caixas extras de prêmios e recompensas continuam guardadas.
- **Abrir todas:** abre de uma vez as diárias que restam e as extras, sem repetir a animação, com um resumo: partes, cartas novas, completas (com as cartas), tênis e bolas, repetidas e moedas.
- **Loja › Várias…:** compra e abre várias caixas do mesmo tipo. Quantidade com − / + ou digitada, botão **Máx.** (o que o saldo paga) e custo total + saldo depois antes de confirmar. No máximo 50 por vez.
- Funciona em 390 px e na Web; com "reduzir movimento", o resumo aparece sem animação.
- **Missão** "Abra uma caixa diária": vale com a primeira do dia. **Emblemas:** 🎁 Caixa diária passa a dizer o que sempre contou (dias com caixa diária aberta, metas iguais); 📦 Abridor de caixas conta cada caixa do lote e ganhou o nível 1.000.
- **Recompensa de atualização** para quem já jogava: 250 moedas + 3 caixas extras (o que a regra nova dá a mais num dia). Uma vez por conta.
- Versões antigas abertas em outro aparelho continuam compatíveis (a diária aberta lá conta como 1 das 4).
- Cartas › Regras, dicas da tela e Ajuda atualizadas.
- Progressão: níveis iguais; Abridor de caixas com 8º nível (1.000), sem tirar nada já ganho. Economia: até 24 partes grátis por dia (antes 6).

## 2026.12.23.5

**Imagens novas dos jogadores no app inteiro (regra global)**
- Os bustos 32 bits agora aparecem em todas as telas com retrato de jogador: Comparar, Cartas (álbum e ampliada), Batalha, Líderes, Cestinhas, Recordes, Tabela › Elenco e os Destaques dos resultados de ontem (antes com iniciais).
- **Fonte única:** um só ponto do código decide o retrato de cada jogador (imagem 32 bits → desenho antigo → iniciais). Imagem nova plugada vale em todas as telas, atuais e futuras, sem trocar tela por tela.
- **Homônimos:** o time decide; nos Recordes, quem está em atividade ou aposentado; depois quem jogou mais (ex.: Patrick Ewing dos Knicks é o pai).
- Enquadramento: rosto centralizado nos círculos (Líderes, Cestinhas, Recordes, Elenco, Destaques) e no cartão do Comparar. Conferido em 390 px e na Web. Iniciais só para quem ainda não tem imagem.
- O cadastro de jogadores passa a carregar logo ao abrir o app (antes só nas Cartas e na Batalha).
- Progressão (níveis, emblemas, moedas e caixas): sem mudança. Sem recompensa de atualização (mudança visual).

## 2026.12.23.4

**Profundidade só no jogador da carta ampliada**
- Ao tocar numa carta para ampliar e inclinar (dedo no celular, mouse no computador), o jogador fica numa camada à frente: ele anda a favor da inclinação, com sombra, enquanto a moldura e o fundo ficam atrás. Também acompanha o balanço automático da carta parada.
- **Lendária, Diamante e Vintage completas:** mais profundidade, jogador maior e a cabeça sai da moldura.
- Usa as imagens que já existem (os bustos já são recortados com fundo transparente); só move uma camada, leve no celular. O álbum não muda. Com "reduzir movimento", o jogador fica parado.
- GUIDE e Ajuda atualizados.
- Progressão (níveis, emblemas, moedas e caixas): sem mudança. Sem recompensa de atualização (mudança visual).

## 2026.12.23.3

**Bustos 32 bits dos 5.169 jogadores nas cartas**
- **Todas as cartas com imagem nova:** as 501 da temporada, as 501 Diamante e as 4.668 Vintage mostram o busto em pixel art do próprio jogador (antes, as da temporada usavam o desenho antigo e quase todas as Vintage só as iniciais).
- **Homônimos** (ex.: Patrick Ewing pai e filho) têm cada um a sua imagem, ligada pelo ID do cadastro.
- **Peso:** `img/32bits/<ID>.webp`, 256×256, cerca de 7 KB cada (35 MB no total); o aparelho só baixa as cartas que aparecem na tela.
- Líderes, Cestinhas, elencos e Recordes continuam com os desenhos anteriores.
- Progressão (níveis, emblemas, moedas e caixas): sem mudança. Sem recompensa de atualização (mudança visual, não de regra).

## 2026.12.23.2

**Correção crítica: jogo marcado como Final sem ter acontecido**
- **O bug:** Bulls × Heat de hoje (23/12, 21:30) aparecia como Final 122 × 128 — o placar do Bulls × Heat de 21/12. Ao abrir o site, o placar ao vivo (`livePoll`) pedia à ESPN a rodada da data embutida no app (21/12); enquanto a resposta chegava, o app virava para a rodada de hoje e o placar de 21/12 era aplicado ao jogo de hoje com os mesmos times (a busca era só por visitante + mandante).
- **Validador único de jogo finalizado:** um jogo só vira Final (placar, pontos do Palpite do Dia, moedas, caixas e comemoração) se valerem as 4 condições: a data do jogo é exatamente a da rodada exibida; já passou o início (+90 min); a ESPN confirma o fim (encerrado e `completed`, nunca adiado ou cancelado); o placar é válido (os dois acima de 0 e diferentes). Senão o jogo continua agendado e fica um alerta no console. Vale para o placar ao vivo, a sincronização da ESPN, o `data/nba.json`, a virada de dia e a coleta automática (`scripts/nba-dados.mjs`).
- **Placar ao vivo** descarta respostas de outra data e de jogo com horário diferente (mais de 6 h); jogo adiado ou cancelado aparece como "Adiado".
- **Limpeza:** ao mostrar os jogos, qualquer Final não confirmado é desfeito; fins de jogo guardados para o limite de 3 telas que sejam impossíveis (antes de 90 min do início) são descartados. Pontos, moedas e caixas são recalculados a partir dos jogos, então nada indevido fica.
- **Resultados de ontem:** depois da virada de dia feita pelo histórico guardado, a ESPN volta a montar os jogos de hoje e os resultados de ontem (antes ficava "0 jogos").
- Progressão (níveis, emblemas, moedas e caixas): sem mudança de regra. Sem recompensa de atualização (é correção, não mudança de regra).

## 2026.12.23

**Batalha, prêmios em caixas, economia, missões, emblemas e horários**
- **Batalha:** o avatar do jogador fica do tamanho do círculo (o desenho não sai mais para fora), mais espaço entre o avatar e o texto, Regras como primeiro bloco e mais espaço entre os blocos (celular e Web). O resultado da partida passa a guardar os desempates vencidos.
- **Caixas grátis por prêmios** (aparecem no botão da caixa diária, contam o que já foi feito, sem repetir):
  - vitória do Meu time = 1 caixa (do time que era o seu na hora; no passado, nos dias em que você abriu o app);
  - pódio da semana no Basketball Friends = 3/2/1 caixas, só no grupo marcado como "Considerar esse grupo para prêmios" (novo, no cartão do grupo; padrão: o primeiro grupo);
  - pódio da semana na Batalha = 3/2/1 caixas;
  - semana com mais de 65% de acertos, com pelo menos 15 palpites decididos = 1 caixa.
- **Moedas novas:** 40 por semana com o app aberto em 5 dias ou mais; 100 a cada 25 cartas completas.
- **Missões:** 5 por dia (caixa diária + 4 sorteadas); novas: jogar uma Batalha, abrir Líderes, Rodadas e Recordes, todas com "A fazer ›".
- **20 emblemas novos:** Rank da Batalha, Batalhador, Pódio da Batalha, Líder da Batalha, Rei do desempate, Coleção Comum/Rara/Épica/Lendária, Estilo Comum/Raro/Épico/Lendário (tênis e bolas), Abridor de caixas, Caixa diária, Sempre na caixa, Missionário, Pódio da semana, Mira certeira e Festa do Meu time. Cada nível vale 50 moedas; o teto do Colecionador de emblemas não muda.
- **Níveis do jogador:** 3 níveis novos acima do Hall da Fama: Lenda (10.000 XP), Ícone (13.000) e GOAT (17.000), com título e 100 moedas cada.
- **Recompensa de atualização:** 250 moedas + 1 caixa diária extra (uma vez por conta).
- **Horários das GitHub Actions:** dados às 08:00 de Brasília (releitura completa da temporada) e de hora em hora das 14:23 às 03:23; histórico às 08:37.
- Regras, GUIDE e Ajuda atualizados.
- Revisão de progressão: emblemas cobrem Batalha, coleção por raridade, caixas, missões e prêmios; níveis ganham 3 degraus; nada já conquistado foi tirado.

## 2026.12.22.10

**Caixa diária maior + recompensa de atualização**
- **Caixa diária:** de 3 para **6 partes por dia**, com pelo menos 1 Rara ou melhor. Chances por parte: Comum 65→60%, Rara 25→27%, Épica 8→10%, Lendária 1,6→2,6%, Diamante 0,4% (igual), Vintage 0% (igual).
- **Partes vão mais para as cartas começadas:** nas cartas da temporada, 35% → 60% (Diamante e Vintage seguem em 85%). Vale para todas as caixas.
- **Estimativa só com a caixa diária** (simulação, média de 16 temporadas): antes cerca de 6 cartas completas por mês e 58 por temporada (180 dias); agora cerca de 32 por mês e 225 por temporada (cerca de 160 Comuns, 50 Raras, 12 Épicas e 1 Lendária). Diamante continua perto de 0 só com a diária.
- **Caixa comum da loja:** de 3 para 4 partes (100 moedas), para continuar valendo a pena.
- **Recompensa de atualização:** quem já joga recebe uma vez por conta **500 moedas + 3 caixas diárias extras**, com janela de aviso. As moedas entram na linha "🎉 Recompensas de atualização" do extrato (sem contar duas vezes, mesmo em outro aparelho); as caixas extras aparecem no botão da caixa diária depois da de hoje.
- **Rotina permanente:** toda mudança de regras/economia ganha uma entrada em `UPREW` (ver `docs/ROTINAS.md`).
- Regras, GUIDE e Ajuda atualizados.
- Revisão de progressão: níveis e emblemas iguais; o Colecionador de cartas (até 500) continua uma meta longa, mesmo com a diária maior.

## 2026.12.22.9

**Caixas: Vintage com menos de 150 jogos por último**
- Nas caixas (Vintage e Diamante), carta Vintage nova só sai de quem tem 150+ jogos na carreira (2.105 jogadores). Os 2.563 com menos de 150 jogos só começam a sair depois que todas essas estiverem completas.
- Cartas já começadas continuam recebendo partes normalmente, inclusive as de quem tem menos de 150 jogos.
- No álbum, todos os 4.668 continuam aparecendo (filtro Vintage).
- Regras e Ajuda atualizadas.
- Revisão de progressão: sem mudança.

## 2026.12.22.8

**Vintage com todos os aposentados**
- A pedido do usuário, a carta 🏆 Vintage passa a incluir **todos** os 4.668 jogadores aposentados do cadastro (antes, só quem tinha 300+ jogos: 1.528). Cartas Vintage já ganhas continuam iguais (mesma chave).
- Homônimo antigo de alguém do elenco atual (ex. Brandon Williams de 1998-2003) agora também entra; o nome igual só tira quem jogou nas duas últimas temporadas.
- Total de cartas de jogadores: 501 da temporada + 501 Diamante + 4.668 Vintage = 5.670.
- Regras e Ajuda atualizadas.
- Revisão de progressão: níveis e emblemas continuam equilibrados (Velha Guarda vai até 20 e o Colecionador de cartas até 500, metas que continuam fazendo sentido com mais cartas).

## 2026.12.22.7

**Cadastro de todos os jogadores da história e auditoria das cartas**
- **`data/jogadores.json`** (417 KB, ~137 KB comprimido; fora do `index.html`): os 5.169 jogadores da planilha histórica, com ID único da Basketball-Reference (separa os 37 nomes com homônimos), nome no app, país, posição, franquias, temporadas, totais da carreira, situação (501 no elenco atual, 4.668 fora da liga) e imagem 32 bits (pronta ou pendente). Carregado só ao abrir Cartas ou Batalha.
- **Imagens 32 bits plugáveis:** quando `img/32bits/<ID>.webp` existe e o cadastro marca pronta, a carta usa essa imagem no lugar do desenho atual. `tools/plugar_imagens.py` lê `busto_<ID>.png` (ou o nome do jogador, se não tiver homônimo), tira o fundo magenta/verde do guia, gera o webp 256×256 e marca no cadastro. Hoje: 0 de 5.169 prontas.
- **Vintage** passa a sair do cadastro (antes, do arquivo do Comparar): continuam 1.528 cartas; a bandeira também vem do cadastro quando houver país.
- **Auditoria:** nenhum ID repetido; 1 duplicata unida (Ronald Holland II = hollaro01); Tobias Harris e Kevin Porter Jr. ficam como ativos (não Vintage); totais anteriores da Diamante conferem 100% com a Basketball-Reference (436 de 436).
- **Emblema 🃏 Colecionador de cartas:** ganha o 8º nível (Lenda) com 500 cartas completas, porque agora são 2.530 cartas de jogadores; o teto do Colecionador de emblemas continua o mesmo.
- Cartas › Regras explica a base de jogadores.
- Planilha atualizada com a aba Auditoria e as colunas "ID no app" e "Imagem 32 bits no app".
- Revisão de progressão: só o Colecionador de cartas ganhou um nível no topo; nada foi tirado.

## 2026.12.22.6

**Cartas: Vintage 🏆 e duas caixas novas**
- **Cartas Vintage:** nova categoria só de **jogadores aposentados** (fora da NBA nesta temporada) com pelo menos 300 jogos, da base histórica desde 1946-47 (`data/todos-jogadores.json`): 1.528 jogadores. Mostram a média por jogo da carreira (PTS, REB, AST), o primeiro time e a posição. Moldura e peças com cadeado das imagens do usuário (`imagens/Cartas`: Vintage e exemplo com 8 de 8 bloqueado).
  - 8 partes para completar; carta completa = 450 moedas; parte repetida = 110.
- **Caixa Vintage:** 500 moedas, 4 partes, 100% Vintage (sem tênis e bolas).
- **Caixa Diamante:** 1.200 moedas, 6 partes, só Épica 45%, Lendária 30%, Diamante 10% e Vintage 15% (sem Comum, Rara, tênis e bolas); garante 1 Lendária ou melhor.
- Arte e abertura em 12 quadros das duas caixas (`imagens/Caixas`). As caixas antigas não mudaram.
- **Cartas › Regras:** tabela de chances com as 6 caixas e a coluna 🏆 (cada linha soma 100%), partes e moedas da Vintage.
- **Álbum:** filtro Vintage em Raridade (com "Todas" mostra as 1.528), contagem no topo e carta ampliada com os anos da carreira.
- **Batalha:** a Vintage entra nas vagas de **Lendária** (mesmo limite; não há Vintage emprestada) e mostra 🏆 na carta.
- **Emblema novo 🏆 Velha Guarda:** cartas Vintage completas (1, 2, 3, 5, 10 e 20), 50 moedas por nível. Primeira vez nova: ganhar uma parte Vintage. O nível máximo do Explorador e do Colecionador de emblemas continua o de antes.
- **Modo Teste:** as duas caixas aparecem na loja (moedas infinitas) e há "🧪 Ganhar uma carta Vintage completa".
- GUIDE, Ajuda, regras e rótulos atualizados.
- Revisão de progressão: os níveis do jogador não mudam; entram o emblema Velha Guarda e a moeda da Vintage; as caixas antigas ficam iguais.

## 2026.12.22.5

**Emblema novo: 💎 Lapidador**
- Conta as cartas Diamante completas no álbum (totais da carreira). Níveis: 1 (Bronze), 2 (Prata), 3 (Ouro), 5 (Platina), 10 (Diamante) e 20 (Rubi).
- Cada nível vale 50 moedas, como os outros emblemas, e soma no 🎖️ Colecionador de emblemas. Conta também as Diamante que você já completou antes desta versão.
- O nível máximo do Colecionador de emblemas continua o mesmo de antes, para ninguém perder o que já tinha.
- Ajuda (Cartas e Emblemas) atualizada.
- Revisão de progressão: os níveis do jogador (XP) não mudam; os emblemas ganham o Lapidador, com até 300 moedas no total.

## 2026.12.22.4

**Batalha: ordem da mão e escolha da carta**
- **Ordem pelo atributo da rodada:** a mão continua do menor para o maior valor do atributo sorteado (PTS, REB ou AST), olhando só esse número; em valores iguais desempata pela força e depois pela ordem do baralho. Na última rodada (3 atributos), a ordem é pela força. Agora, quando o atributo muda, as cartas **deslizam** para o novo lugar, para dar para ver a reorganização.
- **Passar o mouse ou deslizar o dedo:** a carta embaixo do cursor ou do dedo sobe um pouco e ganha contorno.
- **1º toque ou clique:** a carta sobe e cresce (22%) para ler os números com folga.
- **2º toque ou clique na mesma carta:** joga a carta. Tocar em outra troca a escolha (a anterior volta ao tamanho normal). O botão Jogar e o clique duplo continuam valendo.
- **Sem jogar sem querer:** soltar o dedo depois de deslizar só escolhe a carta, nunca joga; o 2º toque só vale um instante (0,3 s) depois da escolha.
- Com "reduzir movimento", as cartas mudam de lugar e de tamanho sem animação.
- Regras e Ajuda da Batalha atualizadas.
- Revisão de progressão: níveis e emblemas continuam equilibrados (mudou só a forma de escolher a carta).

## 2026.12.22.3

**Batalha e cartas Diamante**
- **Sua mão depois da última carta:** assim que você joga sua última carta, suas mãos saem da mesa deslizando para baixo e ficam escondidas enquanto os outros jogam, na revelação e nos pontos. Antes, elas voltavam com o baralho inteiro enquanto você esperava.
- **Desempate:** se você está no desempate, suas mãos voltam deslizando com as cartas para escolher e saem de novo depois que você joga. Se não está (ou a partida acabou), elas continuam escondidas e nunca ficam por cima do Resultado.
- Com "reduzir movimento" ligado no aparelho, as mãos somem e aparecem sem animação.
- **Cartas Diamante bloqueadas:** as peças com cadeado não cobriam a faixa de baixo da carta (onde fica "DIAMANTE"). Agora cobrem a carta inteira, no álbum e na carta ampliada, como nas outras raridades.
- Regras da Batalha atualizadas.
- Revisão de progressão: níveis e emblemas continuam equilibrados (foram só correções visuais).

## 2026.12.22.2

**Batalha: mesa reorganizada**
- **Sua mão mais alta e maior:** o leque e as mãos saíram da borda de baixo e subiram para o meio da sua área; as cartas ficaram maiores de novo (cerca de 23% sobre a versão anterior), no celular e no computador.
- **Centro da mesa:** agora fica 1 carta em cima (a do jogador de cima) e 3 numa fileira embaixo (esquerda, a sua no meio, direita), com espaço entre elas. A marcação tracejada de baixo foi tirada da imagem da mesa.
- **Mão do jogador de cima:** estava de ponta-cabeça; agora fica virada para o centro.
- **Suas fichas:** foram para o canto de baixo à direita da mesa, sem cobrir o leque, o botão Sair nem o Jogar.
- Ajuda e regras da Batalha atualizadas.
- Revisão de progressão: níveis e emblemas continuam equilibrados (só mudou a arrumação da mesa).

## 2026.12.22

**Correções e novidades (Batalha, Cartas, ranking e avatar)**
- **Batalha no computador:** clicar numa carta da mão às vezes não escolhia nada. Quando a mesa era redesenhada entre apertar e soltar o botão do mouse, o clique se perdia. Agora a escolha funciona com mouse e com toque, mesmo nesse caso, e a mesa só se redesenha quando a janela muda de tamanho de verdade. Ao passar o mouse, a carta ganha contorno amarelo.
- **Cartas › Regras (moedas) fechando sozinha:** a aba Cartas se atualizava a cada 5 segundos e fechava as Regras e o extrato. Agora ela só se redesenha quando algo muda e mantém aberto o que você abriu.
- **Coroa no ranking:** antes a coroa ia para quem venceu o último dia fechado, e por isso aparecia em quem não estava em 1º no ranking mostrado. Agora o ranking tem **coroas de ouro, prata e bronze** para o 1º, 2º e 3º do período escolhido (dia, semana ou temporada).
- **Ícone do jogador no menu:** o desenho não passa mais da borda do círculo.
- **Cabelo comprido:** fica atrás da camisa, no ícone do menu e nos rankings.
- **Batalha, sua mão maior:** suas cartas e suas mãos ficaram cerca de 20% maiores, no celular e no computador; as dos adversários continuam do mesmo tamanho.
- **Batalha, cartas por jogador:** na sala, o anfitrião escolhe com quantas cartas cada um joga (5 a 14), com a mesma distribuição de raridades para todos. Os baralhos de quem já está pronto se ajustam sozinhos.
- **Álbum, filtro de tênis e bolas:** em "👟 Tênis e bolas" há filtros próprios: tênis ou bolas, raridade (com quantos já estão liberados em cada uma) e liberados ou faltando.
- Primeiras vezes novas: escolher a quantidade de cartas da sala e filtrar tênis e bolas. Ajuda, guia das telas e regras da Batalha atualizados.
- Revisão de progressão: níveis e emblemas continuam equilibrados (as novidades não mudam o XP, e o emblema Explorador acompanha as 2 primeiras vezes novas sozinho).

## 2026.12.21.14

**Nova raridade: carta Diamante 💎 (Cartas e Batalha)**
- Cada jogador agora tem duas cartas: a **da temporada** (Comum, Rara, Épica ou Lendária, como antes) e a **Diamante 💎**, acima da Lendária e a mais forte do jogo, com os **totais da carreira** (pontos, rebotes e assistências de todas as temporadas na NBA, com a atual ao vivo).
- Moldura fiel à imagem enviada (carta Diamante), com o brilho passando (parado com "reduzir movimento"), contorno azul no álbum e selo 💎. Ao ampliar: "💎 totais da carreira".
- **8 partes** para completar, **600 moedas** ao completar e **150** por parte repetida. As partes que faltam ficam cobertas por 7 peças com cadeado no estilo da carta.
- **Caixas (chance de cada parte):** diária e comum 65% / 25% / 8% / 1,6% / 0,4% (Diamante) · rara 50 / 33 / 13 / 3 / 1 · lendária 35 / 35 / 21 / 7 / 2. Depois da primeira parte, as próximas partes Diamante tendem a ir para a mesma carta. A tabela de chances está em Cartas › Regras.
- Álbum e escolha de baralho com o filtro Diamante; o Colecionador de cartas conta as Diamante completas.
- **Batalha:** no máximo **1 Diamante por baralho**. Com 14 cartas: 1 Diamante, 2 Lendárias, 3 Épicas, 4 Raras e 4 Comuns; a Diamante entra a partir de 8 cartas (tabela nas regras). Quem não tem uma Diamante completa recebe uma emprestada 🔁 (de um jogador entre os 50% e 90% da liga em pontos na carreira). A Diamante joga com os totais da carreira, sem ajuste, e aparece com brilho azul e 💎. O anfitrião confere os valores e corta Diamante a mais.
- Modo Teste: botão "🧪 Ganhar uma carta Diamante completa" na aba Cartas; os robôs também levam Diamante.
- Primeira vez nova: "Ganhar uma parte de carta Diamante 💎". Ajuda, guia da tela, regras das Cartas e da Batalha atualizados.

## 2026.12.21.13

**Jogos assistidos: limite de 3 telas simultâneas (no lugar de "um jogo de cada vez")**
- Dá para marcar até **3 jogos passando ao mesmo tempo**, inclusive no mesmo horário (três jogos às 21:00 pode), como o limite de 3 telas da NBA.
- Com 3 jogos marcados ainda passando, um 4º não entra, mesmo que comece em outro horário. Ele libera quando um dos 3 acabar. O aviso que treme agora diz "Limite de 3 telas simultâneas" e mostra por volta de que horas libera.
- **Quando um jogo acaba:** vale o fim real visto ao vivo pela ESPN (o jogo que terminou libera a tela na hora e o que foi para a prorrogação segura). Sem esse dado, a conta usa cerca de 2h15 (duração média de um jogo da NBA) mais 15 minutos por prorrogação conhecida.
- Jogos em horários diferentes ao longo do dia continuam liberados, desde que nunca passem de 3 ao mesmo tempo.
- O rótulo "⚠️ Mesmo horário" virou "⚠️ Mais de 3 telas" e só aparece num 4º jogo que já estava marcado.
- **Marcações antigas:** jogos do mesmo horário que antes não contavam (até 3 juntos) passam a contar em XP, nos emblemas Maratonista, Sequência de pipoca, Coruja e Torcedor de sofá e nas moedas de jogos assistidos. Nada salvo foi apagado.
- Ajuda e guia da tela Jogos atualizados.

## 2026.12.21.12

**Batalha: correções de saída, regra de abandono e mãos com cada quantidade de cartas · Cartas: caixas novas animadas**
- **Correção — mão gigante depois da partida:** a classe das mãos (`.bth`) era a mesma da linha de título do Top 10 da semana; por isso uma mão enorme aparecia na tela inicial da Batalha, no celular e no computador. As mãos agora usam `.bhd` e o estilo só vale dentro da mesa.
- **Correção — Sair voltava para a partida:** quando o tempo da rodada acabava, o app jogava uma carta por você e isso marcava que você tinha voltado. Agora, depois de sair, o relógio para de jogar por você, o endereço `#batalha=SALA` é limpo, a tela cheia e a rotação são liberadas e não dá para entrar de novo na mesma sala.
- **Nova regra de saída:**
  - Ao tocar em Sair no meio da partida aparece uma confirmação com as consequências.
  - Um jogador sai: a partida continua com os outros (ele some da mesa com 🚪). Se sobrar só um, ele vence.
  - O anfitrião sai: a partida acaba para todos e vale a ordem dos pontos até ali (aviso no resultado).
  - Quem sai: último lugar, 0 pontos de batalha, sem XP, emblemas, conquistas e prêmios da partida, a derrota conta no ranking e espera de 3 minutos para entrar em outra batalha (10 segundos no Modo Teste, para não travar os testes).
  - Modo Teste: botão "🤖🚪 Robô sai" na mesa para testar a regra.
- **Mãos dos adversários:** um desenho para cada quantidade de cartas, de 5 a 14, das imagens "Jogador 2 (direita), 3 (em cima) e 4 (esquerda) - Mãos com cada quantidade de cartas". O leque diminui conforme as cartas saem. As imagens são pré-carregadas ao abrir a Batalha. A placa do jogador de cima foi para o lado das mãos.
  - Sua mão continua com as suas cartas de verdade (para você escolher), seguras pelas mãos de antes.
- **Caixas:** arte nova de cada caixa (Comum, Rara e Lendária; a diária usa a Comum) na loja e na caixa diária.
  - Ao abrir, cada caixa toca a própria animação de 12 quadros, alinhados para não tremer, com as imagens pré-carregadas ao abrir a aba Cartas. Com "reduzir movimento" ligado no aparelho, vai direto ao resultado.
- Ajuda, guia da tela e regras da Batalha atualizados.

## 2026.12.21.11

**Batalha: mesa nova em tela cheia, mãos dos adversários e fichas**
- **Mesa:** usa a imagem do usuário (`img/mesa.webp`, limpa por `tools/batalha_mesa.py`: sem os rótulos de exemplo nem as fichas soltas). A quadra ocupa a tela inteira em 16:9 e tudo é posicionado em %, igual no celular e no computador.
  - As cartas jogadas caem nas marcações tracejadas do centro e são reveladas de frente, com o atributo destacado.
- **Tela cheia e paisagem:** ao tocar em Jogar, o app pede tela cheia e tenta travar o celular deitado.
  - Onde não dá (iPhone, por exemplo), aparece o aviso "Vire o celular na horizontal".
  - Quem entra como convidado ativa no primeiro toque ou no botão ⛶.
  - Ao sair ou quando aparece o resultado, a tela cheia e a rotação são liberadas.
- **Lugares fixos:** você embaixo, o 2º jogador à direita, o 3º em cima e o 4º à esquerda.
  - As mãos dos adversários vêm da imagem de referência (`img/maos_adv.webp`): de frente em cima e de perfil nas laterais, sempre com as cartas de costas.
- **Fichas de basquete** (`img/fichas.webp`, pilhas de 1 a 14 da imagem do usuário):
  - ficam na frente de cada jogador e mostram exatamente quantas cartas ele tem na mão;
  - a cada carta jogada, uma ficha voa girando para o centro;
  - as pilhas têm brilho passando, como no GIF de referência.
- **Suas mãos:** acompanham o leque e se aproximam conforme as cartas saem. Somem na tela de resultado.
- **Jogar:** toque numa carta para escolher e toque de novo (ou em "🃏 Jogar") para lançar no centro. O botão **Sair** fica no canto superior direito, como pedido.
- **Correção:** no desempate, quando o baralho já tinha acabado, a mão aparecia vazia; agora mostra as cartas de novo.
- Ajuda e regras da Batalha atualizadas.

## 2026.12.21.10

**Novo nome, Modo Teste e bots**
- **O app agora se chama Basquete no bolso.** O nome mudou no topo, no título da página, na tela de entrada, no instalar app, nos convites (WhatsApp, e-mail, painel), no guia de boas-vindas, na Ajuda, no `manifest.webmanifest`, no README, na documentação e no título do link do Claude.
  - Continuam iguais, para nada quebrar: o endereço e o repositório `nba-no-bolso`, o projeto Firebase, as chaves `nba-*` do aparelho e os caminhos do Firestore.
- **🧪 Modo Teste** (só o super administrador hmchenrique23@gmail.com, só no site): botão em #admin › "Entrar no Modo Teste". Outros administradores não veem o botão.
  - **Isolado:**
    - o aparelho passa a usar outra área (`localStorage` com o prefixo `teste:`, por um script no começo do `<head>`);
    - o Firebase de verdade nem é carregado: no lugar dele entra um banco falso local (`testFirebase`), com o mesmo jeito de ler e gravar;
    - nada mexe no Firestore de produção, no saldo, no ranking ou no progresso da conta real.
  - **Recursos:** todas as telas; moedas infinitas (linha "🧪 Modo Teste" no extrato) para abrir caixas e liberar cartas, tênis e bolas.
  - **Aviso:** um selo roxo "🧪 Modo Teste" com os botões **Zerar** (apaga só os dados de teste, pede um segundo toque) e **Sair** (volta para a conta real no #admin).
- **Bots no Modo Teste:**
  - **Basketball Friends:** o "Grupo de Teste 🧪" tem 5 robôs com estilos diferentes (do favorito à zebra).
    - Eles palpitam sozinhos nos jogos dos últimos 21 dias e nos próximos, a cada minuto, com margem, Ficha de Ouro e a chance de vitória guardada.
    - Dá para conferir o ranking de Dia, Semana e Temporada, a barra, as setas, a coroa e os avisos.
  - **Batalha de Cartas:** na sala, o anfitrião tem "🤖 Adicionar bot" (até 4 na mesa) e "Tirar os bots".
    - Os bots entram prontos com um baralho sorteado pela distribuição.
    - Jogam no cronômetro, entre 1,5 e 9,5 s; em 12% das vezes deixam estourar o tempo, para testar a carta automática.
    - Escolhem a melhor carta para o atributo na maioria das vezes, jogam a rodada final e os desempates, e gravam o resultado (Top 10 de teste).
  - Os bots só existem no banco de teste deste aparelho.

## 2026.12.21.9

**📅 Sequência de dias com o app aberto** (bug relatado pelo usuário)
- O 📅 do topo mostrava o total de dias contados desde 21/12, quando a marca diária (`vd_`) foi criada, e por isso aparecia 1.
- Agora mostra os dias seguidos com o app aberto (`visitStreak`). O total aparece no toque/título.
- O histórico de antes de 21/12 também conta (`visitSet`): todo dia com palpite (hora do palpite), jogo assistido ou primeira vez registrada entra como dia com o app aberto. Vale desde 13/12, nada é inventado e nenhum dado é alterado.
- Ajuda atualizada.

## 2026.12.21.8

**Semana de domingo a sábado e pontos só da semana** (pedido do usuário)
- A semana agora começa no domingo e termina no sábado em todo o app (`weekOf`).
  - Vale para o Ranking › Semana do Basketball Friends (o título mostra "semana de 20/12 a 26/12"), para as moedas de 1º da semana no grupo e para o prêmio semanal da Batalha.
  - As moedas de 1º da semana são recalculadas com as semanas novas; o saldo pode mudar um pouco. Nenhum palpite ou partida se perde.
- **Batalha:** pontos de batalha, vitórias, derrotas e o Top 10 mostram só a semana atual e recomeçam do zero quando ela vira.
  - O rank (Calouro … Hall da Fama) continua somando todas as semanas (decisão do usuário) e aparece com o total.
- Regras, guia da tela e Ajuda atualizados.

## 2026.12.21.7

**Nova leva de ajustes (bugs e interface)**
- **Fotos das cartas refeitas:** os 496 bustos (`img/bustos.webp`, `?v=2`) foram recortados de novo das imagens enviadas pelo usuário, com remoção de fundo por IA (rembg, modelo isnet-anime; para os casos difíceis, isnet-general-use).
  - Acabou o halo branco e os ombros cortados, por exemplo no Trey Murphy III.
  - Logos de time e restos de moldura que sobravam ao lado da cabeça foram tirados.
  - Script: `tools/cartas_bustos_rembg.py`.
- **Meu jogador mais fiel às imagens "Frente, lado e costas" e "Esqueleto":**
  - cabeça 20% maior, mais perto da regata;
  - braços e pernas mais grossos, punhos maiores, munhequeiras mais largas;
  - tênis maiores e afastados como na referência, nas 3 vistas.
- **Cabelos mais fiéis ao "Mapa dos cabelos":**
  - Curto vira um domo liso;
  - Moicano ganha crista afinando para cima, varrida para trás de lado e com faixa longa nas costas;
  - no Black power de lado, o volume fica atrás e o rosto aparece;
  - Dreads ganham mais mechas até o queixo.
- **Carta ampliada no celular:** o relevo e o reflexo seguem o dedo.
  - `pointer` com captura, e `touch-action: none` só na carta ampliada, para o álbum continuar rolando.
  - Ao soltar, a carta volta devagar. Quem usa "reduzir movimento" continua sem o efeito.
- **Setas ‹ › em Tênis e Bola** (Meu jogador): pulam para o próximo modelo liberado; ficam apagadas quando não há mais.
- **Topo das cartas:** escudo do time no canto esquerdo e posição (PG, SG, SF, PF, C, G, F) no direito, com a bandeira no meio. Vale para o álbum, a carta ampliada e a Batalha.
- **Batalha:** mais espaço entre os blocos e dentro deles (salas, baralho, Top 10, assentos).
- Ajuda e guia da tela Cartas atualizados.

## 2026.12.21.6

**Batalha de Cartas: mãos segurando o leque**
- As mãos das imagens enviadas pelo usuário seguram o leque de cartas na mesa. É a pose de duas mãos, com punho branco.
  - Gerado por `tools/batalha_maos.py`. A imagem só com as mãos virou a camada de trás; os polegares (as partes que aparecem por cima das cartas na imagem com cartas) viraram a camada da frente.
  - Ficam em `img/maos.webp`, um sprite de 1200×370 com mão esquerda, polegar esquerdo, mão direita e polegar direito.
- As mãos acompanham as pontas do leque e se aproximam quando sobram poucas cartas.
- A mesa foi reorganizada para caber tudo no celular:
  - placar embaixo do selo da rodada;
  - botões Jogar/Sair logo acima da mão;
  - cartas da mão com 70 px no celular.

## 2026.12.21.5

**Etapas 4 e 5 do plano: Batalha de Cartas e rotinas**
- Nova aba **⚔️ Batalha** logo depois de Cartas (`#batalha`). É uma batalha de cartas online com os amigos do Basketball Friends.
  - **Salas:** pública (aparece na lista) ou privada (link `#batalha=CÓDIGO` ou código de 6 letras); 2 a 4 jogadores; cada um marca "Estou pronto" e o anfitrião toca em Jogar.
  - **Baralho:** de 5 a 14 cartas completas. Com 14: 2 Lendárias, 3 Épicas, 4 Raras e 5 Comuns; com menos, a mesma proporção (tabela nas Regras). Vaga vazia é preenchida com outra carta completa da raridade e, se faltar, com uma carta emprestada aleatória 🔁. Filtros de raridade, time e força (PTS + REB + AST) e botão "Montar com as mais fortes". O baralho fica salvo na conta.
  - **Mesa:** sua mão embaixo, em leque; com 2 jogadores o adversário fica em cima, com 3 ou 4 nas laterais; as cartas dos outros aparecem de costas (verso das cartas) e as jogadas vão para o centro.
  - **Rodadas:** primeiro jogador e atributo (PTS, REB ou AST) sorteados, com os valores reais congelados na hora do "Pronto". Cada um tem 15 s para escolher; quem estoura joga uma carta aleatória da mão (decisão do usuário). As cartas são reveladas no sentido horário e o maior valor ganha 1 ponto. A última rodada compara os 3 atributos (melhor de 3) e vale 2. Empate no total vai para rodadas extras só entre os empatados.
  - **Resultado:** do 1º ao 4º lugar. Pontos de batalha = 10 por adversário atrás + 5 por partida. Os ranks usam os nomes dos níveis do jogador (Calouro 0 … Hall da Fama 2.000).
  - **Top 10** com vitórias, derrotas e rank. O top 3 de cada semana (segunda a domingo) ganha 150, 90 e 50 moedas, mais 10 por nível de rank; aparece no extrato de moedas.
  - Novo emblema ⚔️ Duelista (batalhas vencidas), 3 primeiras vezes novas, guia da tela e Ajuda.
  - Funciona no site e no link do Claude, mas as salas de um não aparecem no outro.
- **Etapa 5:**
  - `docs/ROTINAS.md` com o checklist permanente: Ajuda, itens novos, entrega de cada versão e economia;
  - definições dos agentes por responsabilidade em `.claude/agents/` (tech-lead, front-end, design-ux, dados-firestore, qa).

## 2026.12.21.4

**Etapa 3 do plano: tênis e bolas nas caixas**
- Os 30 tênis e as 14 bolas agora saem nas caixas da aba Cartas. Cada parte de caixa tem 15% de chance de ser de um tênis ou bola, com as mesmas raridades, partes e moedas das cartas.
  - **Raridades dos tênis:** Lendária = Kobe 6, Air Jordan 11 e 12; Épica = Air Jordan 3 e 4, Foamposite, Question e LeBron 20; Rara = Curry 11, KD 16, Luka 2, Freak 5, Kyrie 5, T-Mac 1, Way of Wade 10, Harden Vol. 8 e G.T. Hustle 2; o resto é Comum.
  - **Raridades das bolas:** Lendária = Money Ball; Épica = Blackout, Nike Elite e Lakers; Rara = Evolution, Vintage White, South Beach e Wave Phenom; o resto é Comum.
- **Liberados desde o começo:** Air Jordan 1 "Chicago" e a Wilson NBA Official (e "Sem bola"). O resto aparece com 🔒 e as partes (ex.: 2/4) no Meu jogador; tocar num bloqueado avisa onde ganhar. O Aleatório diário sorteia só entre os liberados.
- Modelo novo colocado em `TENIS`/`BOLAS` entra sozinho no sorteio, com raridade Comum até ganhar uma em `COS_R`.
- **Álbum:** nova opção "👟 Tênis e bolas", com cartas no mesmo modelo de moldura. A caixa mostra "Tênis novo!"/"Bola liberada!".
- **Emblemas:** Colecionador de tênis e Dono da bola agora contam os modelos liberados. O uso antigo (`ts_`/`bs_`) deixou de contar e ficou só para a compensação.
- **Compensação** (decisão do usuário): 50 moedas por modelo já usado antes, mais as moedas dos níveis de emblema perdidos. Esta segunda parte diminui sozinha quando os níveis são reconquistados, para não contar duas vezes. A linha "♻️ Compensação" fica no extrato, e há um aviso próprio uma vez (`nba-troca`). A regra da troca está em Cartas › Regras.
- Nova primeira vez: liberar um tênis ou bola. Ajuda atualizada.

## 2026.12.21.3

**Etapa 2 do plano**
- **Cartas iguais aos modelos da pasta `imagens/Cartas`:**
  - Molduras de cada raridade (Comum, Rara, Épica, Lendária), com o jogador de exemplo e a bandeira tirados (`img/cartas.webp`, junto com o verso e a carta bloqueada).
  - Cada jogador entra com a foto recortada (cabeça e ombros, fundo transparente, `img/bustos.webp`), o nome na barra e PTS/REB/AST nas caixas.
  - **Partes que faltam:** cobertas pelas peças com cadeado dos exemplos de bloqueio (`img/pecas.webp`): Comum em 3 faixas de quebra-cabeça, Rara em 4 quadrantes, Épica em 5 (1 em cima à direita + 3 embaixo), Lendária em 6 (3×2). A 1ª parte revela a peça de cima à esquerda, e as seguintes vão na ordem. Carta sem nenhuma parte = modelo "Bloqueada".
  - Ao ganhar uma parte na caixa, a peça brilha e some.
- **2.2 Bandeira do país no topo da carta:** a rotina diária do GitHub (`scripts/historico.mjs`) agora guarda a nacionalidade de cada jogador pela ESPN (cidadania ou país de nascimento, com correções manuais para os casos sem dado). Hoje são 499 jogadores com bandeira. As 119 bandeiras vêm do pacote aberto flag-icons (licença MIT), em `img/bandeiras.webp`.
- **2.3 Carta ampliada:** tocar numa carta do álbum faz ela sair do lugar, girando do verso para a frente, e ocupar a tela.
  - Passar o dedo ou o mouse inclina a carta em 3D, com reflexo de luz e um brilho holográfico mais forte nas raridades mais altas; parada, ela balança de leve.
  - O ✕ no canto (ou Esc) fecha e volta ao mesmo lugar.
  - Com "reduzir movimento", aparece parada.
- **2.1 Setas no Meu jogador:** botões ⌃/⌄ desenhados acima e abaixo de Número, Cabelo, Rosto e Pele. Eles giram a roleta ou escolhem a opção anterior ou a próxima, e ficam apagados no começo e no fim da lista.
- **2.4 Tabela › Todos os times:** os 30 times juntos, pelo aproveitamento (desempate: mais vitórias), com a costa de cada um (L/O) e "JA" contado em relação ao 1º da liga. As mesmas ações de antes funcionam: abrir o time e ver o elenco, Um por vez, Abrir todos.
- Novas primeiras vezes: ampliar uma carta, ver todos os times, usar as setas. Guia da tela e Ajuda atualizados.
- Nada dos dados salvos (jogos assistidos, dias, palpites, cartas, moedas) foi alterado.

## 2026.12.21.2

**Etapa 1 do plano: dia atual, contas iguais, cache automático e topo novo**
- **1.1 Sempre o dia de hoje:**
  - A virada do dia passou das 10h para as 5h de Brasília (os jogos da noite acabam até ~2h30).
  - Se os dados guardados forem de um dia anterior (link do Claude sem atualização, ou ESPN ainda carregando), o app passa sozinho para hoje: jogos de hoje pela agenda e resultados de ontem pelo histórico (`rollDay`).
  - O mesmo acontece ao voltar para o app depois da meia-noite com ele aberto.
  - Nenhuma data escolhida fica guardada entre aberturas.
- **1.2 Dia, Semana e Temporada com a mesma base:** no ranking, Temporada somava só até o dia escolhido no filtro de Dia; agora soma até o dia mais recente. Pontos, acertos, barra de preenchimento e moedas continuam vindo da mesma função (`scoreRound`).
- **1.2 Cache automático:**
  - O service worker (`sw.js?v=APP_VER`) usa um cache com o nome da versão, apaga os antigos e busca página e dados sem o cache do navegador.
  - Ao abrir uma versão nova, o app limpa os caches antigos sozinho, sem sair da conta nem apagar dados, e avisa "✅ App atualizado".
  - Ao voltar para o app, confere se há versão publicada mais nova e se atualiza.
  - Novo botão em Conta: **🔄 Atualizar app / limpar cache**.
- **1.3 Topo novo:**
  - Nome do app centralizado; avatar à esquerda com **Nv + barra com % + título do nível**, sem sobreposição.
  - Linha de ícones: 📅 dias com o app aberto, 📺 jogos assistidos, 🏆 1º lugares nos grupos, 🎯 palpites certos, 🃏 cartas completas.
  - ⭐ Meu time logo abaixo; temporada e esteira de notícias, com a mesma animação e as mesmas regras.
  - Seta **⌃/⌄ de cortina**: recolhida, mostra só o nome e as notícias. A escolha fica guardada no aparelho (`nba-curt`).
- Dias com o app aberto são contados por chaves `vd_AAAAMMDD` (no Basketball Friends vão para a conta).
- Novas primeiras vezes: recolher o topo e atualizar o app. Ajuda atualizada.
- A tarefa de hora em hora do Claude foi desligada a pedido do usuário (falhava por limite de uso). O site se atualiza sozinho pela ESPN e pelo GitHub; o link do Claude fica com os dados de 17/12, mas abre no dia de hoje pela agenda guardada.

## 2026.12.21

**Correções visuais (itens 1.4 e 1.5 do plano)**
- **Rostos centralizados:** os 397 rostos que vieram das imagens de elenco foram recortados de novo a partir das imagens originais, agora centralizados pela cabeça de cada jogador e não pelo topo do cartão. Antes, quem tinha a cabeça mais baixa no cartão (ex.: Bronny James) saía cortado no queixo e fora do centro. Cartões largos com cabelo da mesma cor do fundo também foram tratados. Script: `tools/recentralizar_rostos.py`.
- **Tênis de lado:** 4 dos 30 modelos estavam com o bico para a esquerda na vista de lado: Adidas AE 1, Nike KD 16, Puma MB.01 e Nike Zoom Freak 5. Foram espelhados; as vistas de frente e de costas foram conferidas e estavam certas. Script de conferência: `tools/espelhar_tenis.py`.
- As imagens ganharam versão (`?v=2`, `IMGV`) para os aparelhos baixarem as novas em vez de usar a cópia guardada.

## 2026.12.17

**Assisti: um jogo de cada vez, pelo horário de início**
- Dá para marcar mais de um jogo no mesmo dia, desde que **não comecem no mesmo horário**: 21:00 e 21:30 pode; 21:00 e 21:00 não. Antes, a regra exigia 2h30 de diferença.
- Ao tentar marcar um jogo no mesmo horário de outro já marcado, aparece o aviso "📺 Um jogo de cada vez".
- **O que já estava marcado:** se dois jogos do mesmo horário já estavam marcados, só um conta para XP, emblemas, moedas e o contador do topo. O outro aparece como "⚠️ Mesmo horário"; tocar mostra o motivo e permite desmarcar (`wValid`, `wClash`).
- **Horários de toda a temporada:** a coleta automática (GitHub Action) agora guarda o horário de início de cada jogo em `data/horarios.json` e em `tips` do `data/nba.json` (formato `REV` 3). Antes, dias antigos não tinham horário e a regra não funcionava neles. O link do Claude recebeu o mesmo arquivo.
- Ajuda e guia da tela atualizados.

## 2026.12.16.16

**Moedas 🪙 de tudo o que se faz no app (inclusive o que já foi feito antes)**
- Novas fontes de moedas, calculadas a partir dos dados já salvos. Por isso o passado conta também.

| Fonte | Moedas |
|---|---|
| Palpite certo (vencedor) | 3 |
| Margem certa | 2 |
| Acerto contra a estatística | 5 |
| Acerto em jogo decidido no fim | 2 |
| Vitória do Meu time acertada | 2 |
| Dia com palpite em todos os jogos | 5 |
| Dia perfeito (todos os vencedores, 3+ jogos) | 20 |
| Dia com palpites | 5 |
| Dias seguidos com palpite | 10 no 3º dia, 25 no 7º, 50 a cada 15 |
| 1º / 2º / 3º lugar do dia num grupo (3+ pessoas que palpitaram, dia encerrado) | 30 / 15 / 8 |
| 1º lugar da semana num grupo (semana encerrada) | 100 |
| Dinastia (3 dias seguidos em 1º) | 50 |
| Amigo que entrou pelo seu convite | 50 |
| Entrou num grupo por convite | 20 |
| Jogo assistido | 3 |
| Jogo do Meu time assistido | +2 |
| Jogo depois da meia-noite | +2 |
| Dias seguidos assistindo | 10 no 3º dia, 25 no 7º, 50 a cada 15 |
| Cada nível acima do 1 | 100 |

- Continuam valendo: nível de emblema 50, primeira vez 10, missões, cartas completas e partes repetidas.
- Quem não está no Basketball Friends ganha pelos jogos assistidos no aparelho, níveis e primeiras vezes.
- **Extrato** em Cartas › Regras: tabela com cada fonte, quanto vale, quantas vezes você fez e o total, menos o que foi gasto em caixas.
- **Aviso:** na primeira abertura desta versão aparece "🪙 +N moedas", com as moedas das conquistas que você já tinha. Depois, um aviso a cada nova conquista que dá moedas (`coinWatch`, guarda `nba-coinseen` e `nba-coinv2`).
- Guia da tela e Ajuda atualizados.

## 2026.12.16.15

**Comparar › Pontos totais: "Todos os jogadores existentes?"**
- Com **Pontos totais** escolhido, aparece a pergunta **🏛️ Todos os jogadores existentes?** (Sim / Não), guardada no aparelho (`nba-cmpa`).
- **Sim:** a lista do time traz todos que já jogaram pela franquia desde 1946-47, inclusive quando ela tinha outro nome ou cidade (ex.: Minneapolis Lakers → Lakers, Seattle → Thunder).
  - A lista vai do maior para o menor em pontos na carreira, com os anos e o número de temporadas.
  - No topo da lista fica um campo de busca pelo nome, fixo acima da área de rolagem. Enter escolhe o primeiro resultado, as setas navegam e Esc fecha.
  - Jogadores dos elencos atuais aparecem como "elenco atual" e usam a ESPN com a temporada ao vivo.
  - A carta de uma lenda usa as cores do time escolhido e mostra os totais da carreira.
  - Números que a NBA não registrava nos primeiros anos ganham * (minutos até 1951-52; roubos e tocos até 1973-74). Bolas de 3 não aparecem para quem parou antes de 1979-80.
- **Não:** só o elenco atual do time, como antes.
- **Dados:** novo arquivo `data/todos-jogadores.json` (4.964 jogadores, 548 KB, cerca de 210 KB comprimido), montado por `scripts/todos-jogadores.mjs` a partir dos dados da Basketball-Reference do repositório público `sumitrodatta/bball-reference-datasets` (`Data/Player Totals.csv`, só NBA e BAA). A Action diária "Atualizar histórico dos jogadores" ganhou esse passo. No link do Claude, o arquivo foi enviado junto.
- Novo emblema **🏛️ Arqueólogo**: jogadores fora dos elencos atuais comparados, de 1 a 200 (chaves `ha_<id>`).
- Nova primeira vez: ver todos os jogadores da história.
- Guia da tela e Ajuda atualizados.

## 2026.12.16.14

**Comparar: novos filtros**
- **Tipo de comparação** no topo da tela:
  - 📅 *Comparação da temporada*: médias por jogo de uma temporada;
  - Σ *Pontos totais*: soma de todas as temporadas regulares na NBA, com a temporada atual ao vivo. Mostra pontos, jogos, temporadas, média na carreira, rebotes, assistências, roubos, tocos, bolas de 3, lances livres, minutos, duplos e triplos-duplos e aproveitamentos.
  - A escolha fica guardada no aparelho (`nba-cmpm`).
- **Temporada X vs. Temporada Y:** cada jogador tem o próprio seletor de temporada, com o time daquele ano (por exemplo "2024-25 · DAL → LAL"), para comparar anos diferentes.
  - A carta mostra a temporada e usa as cores do time daquele ano.
  - "% dos pontos do time" só aparece na temporada atual.
- **De onde vem o histórico:** novo arquivo `data/historico.json` (cerca de 500 jogadores e 2.900 temporadas, 212 KB), criado por uma nova GitHub Action diária ("Atualizar histórico dos jogadores", `scripts/historico.mjs`, 06h37 de Brasília) a partir da ESPN, sem o Claude.
  - No site, quem não estiver no arquivo é buscado na hora na ESPN.
  - No link do Claude, o arquivo foi enviado junto; as temporadas passadas não mudam, e a atual vem do elenco.
- Novo emblema **📜 Historiador**: temporadas passadas de jogadores comparadas, de 1 a 200.
- Novas primeiras vezes: comparar outra temporada, usar Pontos totais e ir direto para uma missão.

**Missões diárias: atalho "A fazer"**
- O botão "A fazer ›" leva direto para a tela da missão, destaca onde tocar e mostra uma dica:
  - caixa diária: rola até a caixa;
  - palpites: abre o Basketball Friends;
  - assistir e abrir um jogo: Jogos;
  - comparar: Comparar;
  - elenco: Tabela;
  - Guia: Guia;
  - Lances: Lances;
  - tênis ou bola: Meu jogador.
- Quando a missão está cumprida, o botão vira "Resgatar", como antes.

## 2026.12.16.13

**Nova aba Cartas (entre Jogos e Lances)**
- Caixas de presente com partes das cartas dos jogadores, usando as mesmas cartas do Comparar. A animação da caixa usa as imagens enviadas pelo usuário (`img/caixa.webp`: caixa parada + 4 quadros): treme, a tampa sobe, voa e saem os confetes.
- Todos os jogadores da liga (cerca de 500) têm carta.
- **Raridades**, pela média de pontos na temporada:
  - Lendária: os 2% melhores;
  - Épica: até 10%;
  - Rara: até 30%;
  - Comum: o resto, incluindo quem tem menos de 3 jogos.
  - A raridade fica guardada na 1ª parte recebida.
- **Partes para completar uma carta:** Comum 3, Rara 4, Épica 5, Lendária 6. As partes que faltam ficam cobertas na carta.
- **Caixas:**
  - 🎁 Diária: grátis, 1 por dia, 3 partes.
  - 📦 Comum: 100 moedas, 3 partes.
  - 💎 Rara: 250 moedas, 5 partes, garante 1 Rara ou melhor.
  - 👑 Lendária: 600 moedas, 8 partes, garante 1 Épica ou melhor.
- **Chances por parte:**
  - diária e comum: 65% Comum, 25% Rara, 8% Épica, 2% Lendária;
  - rara: 50/33/13/4;
  - lendária: 35/35/22/8.
  - Cartas já começadas têm mais chance de sair, e 1 em cada 5 sorteios tenta o Meu time.
- **Moedas 🪙:**
  - 50 por nível de emblema;
  - 10 por primeira vez;
  - missões diárias: 15 a 40;
  - carta completa: Comum 20, Rara 50, Épica 120, Lendária 300;
  - parte repetida de carta já completa: 5, 12, 30 ou 75.
  - O saldo é calculado e explicado em "Regras".
- **Missões de hoje:** 3 por dia, que trocam à meia-noite de Brasília. Sempre "abrir a caixa diária", mais 2 sorteadas entre: 3 palpites, assistir um jogo, comparar jogadores, abrir um elenco, abrir um jogo, ler o Guia, abrir Lances e trocar tênis ou bola. Quando cumprida, aparece o botão Resgatar.
- **Álbum** com filtros (Minhas, Em andamento, Completas, Todas; raridade; time), 48 cartas por vez.
- Salvo no aparelho (`nba-cards`, `nba-dayact`) e na conta (`data/users/<id>/cartas`), juntando os dados dos aparelhos.
- Novo emblema **🃏 Colecionador de cartas** (1/5/15/30/60/100/200 cartas completas).
- Novas primeiras vezes: abrir a tela Cartas, abrir uma caixa e resgatar uma missão.
- Ajuda, guias de tela e tutorial atualizados.

## 2026.12.16.12

**Comparar: coroa para o vencedor**
- O jogador que leva vantagem em mais estatísticas ganha uma 👑 coroa dourada sobre a carta, com animação de entrada e brilho dourado em volta.
- Em caso de empate, ninguém ganha coroa.
- Com "reduzir movimento", a coroa aparece sem animação.
- Ajuda e guia da tela citam a coroa.

## 2026.12.16.11

**Comparar: cartas na quadra e contraste**
- As duas cartas ficam sobre um fundo de quadra (`img/quadra.webp`, a imagem enviada pelo usuário), no celular e no computador.
- No computador, as cartas têm o mesmo tamanho do celular (até 172 px de largura) e ficam centralizadas. No celular, diminuem um pouco para caber com o "VS".
- O desenho do jogador se ajusta ao tamanho da carta e não encosta mais no nome. A linha do time mostra só o nome do time; a posição está no selo do canto.
- Contraste automático: em cores escuras (como o preto dos Nets) o texto fica branco, em cores claras fica preto (`fgOn`). Vale para o nome dos jogadores no comparativo (agora numa etiqueta na cor do time), para as porcentagens das barras e para o texto das cartas.

## 2026.12.16.10

**Barra de nível**
- A porcentagem completada aparece dentro da própria barra, no topo.

**Guia refeito**
- Índice de tópicos no começo da tela: tocar num tópico rola a página até a explicação, e cada tópico tem "↑ Voltar aos tópicos".
- 12 tópicos, quase todos com exemplo prático:
  - o jogo em 1 minuto;
  - como se marca ponto;
  - tempo e prorrogação;
  - faltas e lances livres;
  - as 5 posições;
  - como funciona a temporada (Copa NBA, All-Star, play-in, playoffs);
  - como ler a tabela (com o cálculo de jogos atrás);
  - estatísticas e siglas;
  - termos da transmissão;
  - draft, trocas e contratos;
  - horários no Brasil;
  - usando o NBA no bolso.
- Botão "▶️ Ver o tutorial do app" no topo e no fim do Guia.

**Primeiro acesso**
- Quem é novo vê a pergunta "Você sabe o básico do basquete?":
  - **Sim** abre o tutorial do app;
  - **Não** leva para o Guia; o tutorial fica no topo do Guia e aparece na próxima visita.
- A resposta fica no aparelho (`nba-basic`).

**Nova aba Comparar (entre Recordes e Guia)**
- No celular, a barra de abas rola para o lado, e a aba aberta fica sempre visível.
- Filtros em cascata Time → Jogador para cada lado. Por padrão, compara o cestinha do Meu time com o maior cestinha de outro time.
- Cartas colecionáveis nas cores de cada time, com desenho do jogador, posição, logo e PTS/REB/AST.
- Comparativo com números, barras nas cores dos times e a porcentagem de cada um.
  - Estatísticas: pontos, rebotes, assistências, roubos, tocos, bolas de 3, FG%, 3P%, LL%, minutos, erros (menos é melhor), jogos, pontos na temporada, duplos e triplos-duplos e % dos pontos do time.
  - Mostra quem leva vantagem em mais estatísticas.
  - No site, a ESPN agora também traz roubos, tocos, aproveitamentos, minutos, erros e duplos/triplos-duplos. No link do Claude aparecem os números guardados.
- Novo emblema **🔎 Olheiro**: jogadores diferentes comparados (2/10/25/50/100/200).
- Novos itens nas primeiras vezes: abrir a tela Comparar, comparar dois jogadores e usar o índice do Guia.
- Ajuda, guias de tela e tutorial atualizados.

## 2026.12.16.9

**Correções na esteira do Meu time**
- Pausar e continuar com toques seguidos sempre funciona. No celular, o toque deixava a esteira presa em "pausada", porque o efeito de passar o mouse em cima continuava ativo. Agora esse efeito só existe no computador, e aparece um ⏸ enquanto está pausada.
- A esteira não recomeça mais do início a cada atualização de dados. Ela fica girando as mesmas informações. Quando chega algo novo do dia (placar, cestinha, dados da ESPN), a troca acontece no fim da volta. Ao escolher outro dia ou outro time, a troca é na hora.
- Itens repetidos são removidos, e um 🏀 marca o fim de cada volta.

## 2026.12.16.8

**Sub-barra da temporada com esteira do Meu time**
- A temporada e a fase ficam fixas à esquerda.
- Ao lado passa uma esteira contínua, a cerca de 42 pixels por segundo para dar para ler, com o Meu time no dia escolhido em Jogos (por padrão, hoje). Os itens:
  - dia;
  - jogo (em casa ou fora, horário), resultado ou placar ao vivo;
  - chance de vitória;
  - ginásio e TV;
  - resumo do jogo;
  - cestinha do jogo;
  - próximo jogo e último jogo;
  - campanha atual e posição na Costa;
  - sequência e últimos 10;
  - casa e fora;
  - pontos feitos e sofridos;
  - cestinha da temporada.
- Tocar num dia da semana troca a esteira para aquele dia; tocar na esteira pausa e continua. Com "reduzir movimento", a esteira fica parada e dá para arrastar.
- Sem Meu time, a esteira convida a escolher um time e mostra quantos jogos há no dia.
- Ajuda e guias explicam a esteira.

## 2026.12.16.7

**Emblemas com níveis**
- Cada emblema agora sobe de nível conforme você completa, em até 8 níveis: Bronze, Prata, Ouro, Platina, Diamante, Rubi, Esmeralda e Lenda.
- A tela mostra "nível X de N", o progresso até o próximo nível (com barra) e, no título, o total de níveis conquistados.
- Níveis de cada emblema:
  - **Dias seguidos (até 365):** Homem de Ferro 7/30/60/100/180/270/365; Sequência de pipoca 3/7/30/60/100/180/365.
  - **Palpites:** Cesta certa (antes Primeira Cesta) 1/10/50/100/250/500/1000; Buzzer Beater 1/5/15/30/60/100; Caçador de Zebras 3/10/25/50/100/200; Mão Quente 5/10/15/20/30/40; Jogo Perfeito 1/3/10/20/40/80; Rei da Rodada 1/10/30/60/100/200; Dinastia 1/3/5/10/20 (agora conta quantas vezes você fez 3 dias seguidos em 1º); Torcedor Fiel 5/20/50/82/120/164.
  - **Jogos assistidos:** Maratonista 5/25/82/150/250/365/500/1000; Coruja 1/5/15/30/60/100; Torcedor de sofá 5/20/50/82/120/164.
  - **Amigos:** Anfitrião 1/5/15/30/50.
  - **Meu jogador:** Colecionador de tênis 3/10/20/30; Dono da bola 3/7/10/14; Explorador 10/20/30/todos; Estilista 2/5/8/todos.
  - Chegou de convite e Aluno aplicado continuam com um nível só.
- **Novo: 🎖️ Colecionador de emblemas**, que soma os níveis conquistados em todos os outros emblemas: 5/15/30/50/70/90/todos (105).
- Ajuda e guia da Conta explicam os níveis dos emblemas.

## 2026.12.16.6

**Correções**
- Tênis de lado: a perna agora termina no tornozelo, dentro do tênis, e o tênis gira em volta do tornozelo. Antes ele ficava acima do pé, principalmente correndo e pulando.
- Bola maior, do tamanho da cabeça, na prévia, nas reações e nas animações de vitória e derrota. A prévia ganhou espaço para a bola no pulo.

**Tênis e bolas em Ajuda, Níveis e Emblemas**
- Emblemas novos:
  - **👟 Colecionador de tênis**: 3, 10 ou 30 modelos usados;
  - **🏀 Dono da bola**: 3, 7 ou 14 bolas usadas.
  - Conta cada modelo escolhido e também o sorteado pelo aleatório diário de cada dia. Fica no aparelho e na conta (`picks/<id>.x.ts_*` e `bs_*`).
- Níveis: aviso de que cabelos, rostos, tênis e bolas ficam liberados desde o nível 1, e de que usar modelos diferentes vale os emblemas novos.
- Conta › 🧭 Ajuda:
  - mostra a coleção ("N de 30 tênis · N de 14 bolas");
  - ganhou o "📖 O que tem em cada tela": topo, jogos, lances, rodadas, tabela, líderes, recordes, guia, Meu jogador (rosto, tênis, bola, aleatório, aleatório diário e reações), Basketball Friends, Conta e rodapé.
- Primeiras vezes: novo item "Tocar no seu progresso, no topo".

## 2026.12.16.5

**Novo jogador (desenho refeito)**
- Personagem redesenhado no estilo chapado das imagens de referência: cabeça redonda com faixa, regata e short com friso, munhequeiras, nas 3 vistas (frente, costas e lado).
- Os 11 cabelos refeitos nas 3 vistas: careca, raspado, curto, moicano, black power, cacheado, tranças, dreads, comprido, rabo de cavalo e coque.
- **10 expressões de rosto**: feliz, animado, rindo, confiante, determinado, neutro, surpreso, bravo, triste e cansado.
- **30 tênis** (recortados das 8 imagens enviadas, de frente, de lado e de costas, em `img/tenis.webp`) e **14 bolas** (`img/bolas.webp`).

**Meu jogador**
- O jogador aparece **de frente** por padrão, e no cartão do Grupo também. A ordem dos botões passou a ser Frente, Costas e Lado.
- Coluna **Rosto** ao lado da Pele.
- Botão **🎲 Aleatório** ao lado de Masculino/Feminino: sorteia tudo de uma vez.
- Listas de **Tênis** e de **Bola**: arrasta para o lado e o item do meio é o escolhido, como nas roletas de Número e Cabelo. As duas têm **🎲 Aleatório diário**, que troca o modelo todo dia sem repetir o do dia anterior. A bola também tem a opção "Sem bola".
- **Reações**:
  - trocar o número: joinha com uma mão;
  - trocar a cor do cabelo: olha para cima;
  - trocar a pele: joinha com as duas mãos;
  - trocar o rosto, cada expressão com a sua animação: feliz pula, triste abaixa a cabeça, bravo cruza os braços, determinado bate bola, surpreso pula com os braços para cima, animado acena, rindo balança com as mãos na barriga, confiante gira a bola no dedo, cansado põe as mãos na cintura e sua, neutro acena com a cabeça;
  - trocar o tênis: levanta o pé; trocar a bola: joga a bola para cima e pega.
- Com uma bola escolhida, o jogador segura a bola parado e a usa nas reações (acima da cabeça no pulo, presa embaixo do braço quando está bravo, quicando quando está determinado, caindo quando está triste).
- Vitória e derrota usam o cabelo, o tênis e a bola escolhidos: a bola do arremesso e a dos fogos é a escolhida. O rosto fica animado na vitória e triste na derrota.
- Rosto, tênis, bola e a semente do sorteio diário ficam na conta (`prefs.face`, `prefs.shoe`, `prefs.ball`, `prefs.seed`). O rosto também vai para `players/<id>.face` e aparece no avatar do ranking.
- Novos itens das primeiras vezes: escolher a expressão, o tênis, a bola e usar o aleatório. Emblema Estilista: 2, 5 ou 10 itens. O nível Sexto Homem agora dá "Meião alto nas cores do time", já que o tênis está livre para todos.

**Topo e rodapé**
- Abaixo do título aparecem o nível (com a barra até o próximo), os dias seguidos e os jogos assistidos. Tocar ali abre Conta › Níveis.
- Sub-barra fixa da temporada abaixo do topo: "🏀 2026-27", a fase (pré-temporada, fase regular, play-in, playoffs) e a campanha do Meu time (V–D e jogos de 82).
- Rodapé no fim das páginas com a hora da atualização da ESPN e o aviso "Todos os horários são de Brasília".

## 2026.12.16.4

**O que já estava feito conta como feito**
- Ao abrir o app, o que a pessoa já tinha configurado ou usado antes das "primeiras vezes" existirem é marcado automaticamente e soma XP e emblemas: Meu time escolhido, visual diferente de Automático, notificações ativadas, nome, número, tom de pele, sexo, penteado e cor do cabelo diferentes do padrão, som da torcida ajustado, "Abrir todos" na Tabela, jogos marcados como assistidos e, no Basketball Friends, estar num grupo, ter feito palpite e ter amigos que entraram pelo seu convite (com as abas do menu correspondentes).
- Um único aviso resume: "✅ N itens que você já usava foram marcados · +X XP", com o emblema conquistado, se houver. Se o guia de boas-vindas estiver aberto, o aviso aparece depois dele.
- Roda de novo quando as preferências da conta e os dados do Basketball Friends chegam (`expBackfill`), e o resultado vai para a conta como os outros itens.

## 2026.12.16.3

**Primeiras vezes valem XP e emblemas**
- Cada tela, aba do menu, seção da Conta e opção (Meu time, visual, som, abrir um jogo, "Assisti?", elenco na Tabela, filtros, itens do Meu jogador, palpite, grupo, convite…) usada pela primeira vez vale **+5 XP**; 41 itens no total. O guia de boas-vindas vale **+20 XP**.
- Aparece o aviso "🧭 Primeira vez: … +5 XP".
- Três emblemas novos: **🧭 Explorador** (10 / 25 / todos os itens), **🎨 Estilista** (2 / 4 / 7 itens do Meu jogador) e **🎓 Aluno aplicado** (fez o guia).
- Fica guardado no aparelho e, no Basketball Friends, na conta (`picks/<id>.x`), então vale no ranking e em todos os aparelhos. Quem ainda não está no Basketball Friends não perde nada: o XP entra quando ele entrar.

**Guia de boas-vindas**
- No primeiro acesso, um guia de 8 passos destaca o Meu time, as telas, os dias da semana, os jogos, o menu do jogador e a hora da atualização. Dá para voltar, pular ou fechar com Esc.
- No fim, a pessoa escolhe se quer **dicas em cada tela**.

**Dicas em cada tela (Conta › 🧭 Ajuda)**
- Nova seção 🧭 Ajuda na Conta: liga ou desliga as dicas, revê o guia de boas-vindas e mostra a lista "Primeiras vezes" (o que já foi explorado e o que falta).
- Com as dicas ligadas, toda vez que a pessoa abre uma tela (Jogos, Lances, Rodadas, Tabela, Líderes, Recordes, Guia, Conta, Meu jogador e Basketball Friends) aparece um guia rápido dela, com o botão "Desligar as dicas em cada tela".
- A escolha e o "guia já feito" ficam na conta (`prefs.help`, `prefs.tour`) e valem em todos os aparelhos.

## 2026.12.16.2

**Tabela**
- Abaixo de Costa Leste/Oeste: **☝️ Um por vez** (abrir um time fecha o outro), **📂 Abrir todos** e **📁 Recolher todos**. Só uma opção por vez: os botões travam enquanto a tabela é redesenhada. A escolha "Abrir todos" fica guardada no aparelho.

**Barra superior**
- No visual **Automático**, com o Meu time escolhido, a barra do topo fica nas cores do time: fundo na cor principal, contorno na secundária e letras brancas ou pretas conforme o contraste. A cor da barra do celular (app instalado) acompanha. Em Claro ou Escuro, nada muda.

**Visual sincronizado**
- A escolha Automático/Claro/Escuro fica na conta (Firestore `data/users/{uid}/prefs.theme`) e muda ao mesmo tempo em todos os aparelhos em que a pessoa entrou.

## 2026.12.16

**Infraestrutura**
- Atualização automática dos dados pela GitHub Action (`.github/workflows/atualizar-dados.yml`), de hora em hora, gravando `data/nba.json`: jogos da temporada, cestinhas completas, classificação, líderes, agenda e elencos. O app funciona sem o Claude.
- O site lê `data/nba.json` ao abrir (`ghData`).
- Rostos dos jogadores em arquivo separado `img/jogadores.webp` (496 rostos).
- Documentação técnica em `docs/DOCUMENTACAO-TECNICA.md`, regras do Firestore em `firestore.rules` e este changelog. Versão visível na aba Conta.
- Correção: quartas e semifinais da Copa NBA contam na temporada (só a final fica de fora).

**Painel administrativo**
- Perfis **Usuário** e **Administrador**; o super administrador aparece fixo na lista. Administradores abrem o painel e liberam acessos. Regras do Firestore atualizadas.

**Visual**
- Meu time: linha laranja (40% do contorno) correndo em volta dos blocos do time.
- Aviso "Um jogo de cada vez" treme e fica 3 s na tela.
- Logos dos 30 times no lugar das siglas, girando como moeda ao abrir e ao rolar.
- Desenhos dos jogadores em Líderes, Cestinhas, Recordes e nos elencos.

**Tabela e jogos**
- Tocar num time abre o elenco com jogos, pontos por jogo, pontos na temporada, rebotes e assistências (ESPN), ordenável.
- Chance de vitória nos jogos que ainda vão começar.

**Basketball Friends**
- Bônus contra a estatística (+5, +10 ou +15 conforme a chance do time escolhido).
- Coluna de acertos no ranking; nova ordem da aba; zoeira com emojis removida.

**Conta**
- Sub-abas: Conta, Visual, Avisos, Emblemas, Níveis e itens, Instalar app e Administração.
- Correção da reação de vitória/derrota ao tocar em qualquer dia passado e do som "Só na 1ª vez".

## 2026.12.15 e anteriores

- Site próprio no GitHub Pages com login Google (Firebase) e Basketball Friends no Firestore; link do Claude mantido em paralelo.
- Tela de entrada (Google ou convidado), lista de e-mails liberados e painel administrativo com convite por Gmail, e-mail, WhatsApp ou cópia.
- Visual claro, escuro ou automático; bola na lateral; login que continua ao recarregar; app instalável (PWA).
- Placar ao vivo grátis pela ESPN e atualização sozinha de tabela, resultados, jogos do dia, agenda e líderes.
- Avisos dos grupos; menu do jogador com aba Conta; editor do jogador (número, cabelo, pele, sexo, 11 penteados, vistas de frente, costas e lado).
- TV com pipoca para jogos assistidos (XP e emblemas), barra de preenchimento dos palpites.
- Basketball Friends: grupos, convites, palpites, ranking, níveis, itens e emblemas.
- Base: tabela Leste/Oeste, placar por quarto, cestinhas, rodadas, gráfico do Meu time, recordes, vídeos oficiais, guia de siglas, animações de vitória e derrota com som da torcida.
