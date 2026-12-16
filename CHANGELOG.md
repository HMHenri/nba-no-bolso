# Changelog — NBA no bolso

Versões no formato `AAAA.MM.DD` (data da publicação). Cada versão tem uma etiqueta no Git (`vAAAA.MM.DD`). Commits automáticos de dados ("Dados automáticos (ESPN)" e "Atualiza dados") não mudam a versão.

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
