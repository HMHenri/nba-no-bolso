# NBA no bolso

App pessoal para acompanhar a NBA em português, no horário de Brasília: jogos do dia e da semana, placares, lances em vídeo, rodadas, classificação, líderes, recordes, Copa NBA e um guia para iniciantes. Inclui o **Basketball Friends**, um jogo de palpites entre amigos.

- Site: https://hmhenri.github.io/nba-no-bolso/
- Login com Google (Firebase Authentication); progresso salvo no Cloud Firestore (projeto `nba-no-bolso`).
- Os dados ficam nos blocos marcados em `index.html` (`// DADOS-INICIO` … `// SEMANA-FIM`) e são atualizados automaticamente várias vezes por dia.
- O mesmo `index.html` também roda como artifact do Claude; lá ele usa o banco do Claude em vez do Firebase.
