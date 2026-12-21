# Basquete no bolso

App pessoal para acompanhar a NBA em português, no horário de Brasília: jogos do dia e da semana, placar ao vivo, chance de vitória, lances em vídeo, rodadas, classificação com elencos, líderes, recordes e um guia para iniciantes. Inclui o **Basketball Friends**, um jogo de palpites entre amigos.

- Site: https://hmhenri.github.io/nba-no-bolso/
- Versão atual: veja a aba Conta do app e o [CHANGELOG](CHANGELOG.md).
- Login com Google e dados dos usuários no Firebase (projeto `nba-no-bolso`); regras em [`firestore.rules`](firestore.rules).
- Estatísticas atualizadas de hora em hora pela GitHub Action [`atualizar-dados.yml`](.github/workflows/atualizar-dados.yml), gravadas em [`data/nba.json`](data/nba.json). Placar ao vivo direto da ESPN no navegador.
- Funciona sem o Claude. O mesmo `index.html` também roda como artifact do Claude (opcional).

Como funciona e como montar do zero: **[docs/DOCUMENTACAO-TECNICA.md](docs/DOCUMENTACAO-TECNICA.md)**.
