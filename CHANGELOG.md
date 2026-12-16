# Changelog — NBA no bolso

Versões no formato `AAAA.MM.DD` (data da publicação). Cada versão tem uma etiqueta no Git (`vAAAA.MM.DD`). Commits automáticos de dados ("Dados automáticos (ESPN)" e "Atualiza dados") não mudam a versão.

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
