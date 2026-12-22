# Imagens do app (logos e astros)

- As duas imagens ficam embutidas no `index.html` em base64 (WebP 112 px por item, grade 6×5):
  - `--logos`: logos dos 30 times, em ordem alfabética das siglas (`LOGO_ORD`).
  - Desenhos dos jogadores: NÃO ficam no index.html. Ficam no arquivo `img/jogadores.webp` (grade 23×22, 80 px por rosto, 496 rostos, na ordem de `FACE_ORD`), também guardado no artifact do Claude com o mesmo caminho. Ordem: 30 astros por franquia, 26 lendas e recordistas, 43 destaques atuais e 397 dos elencos dos 30 times.
- `assets/*-sprite.png`: as mesmas grades em 128 px, como referência.
- `tools/recortar_jogadores_extra.py`: recorta as 3 imagens extras (lendas e recordistas; astros e futuro; astros e promessas).
- `tools/recortar_logos.py` e `tools/recortar_astros.py`: recortam as grades a partir das imagens enviadas pelo usuário
  ("Logos dos times da NBA" e "Times e astros da NBA", 1752×2336, grade 5×6 de cartões).
- Para trocar uma logo ou um astro: recortar a imagem nova, gerar a grade 6×5, converter para WebP (112 px, qualidade ~74),
  colocar o base64 na variável CSS correspondente e, se o nome mudar, atualizar `FACE_ORD`.

- `tools/detectar_cartoes.py` e `tools/recortar_elencos.py`: acham os cartões nas imagens de elenco ("<TIME> - Elenco - NBA no bolso") e recortam os rostos; os nomes são digitados na ordem dos cartões. Jogador que já tem desenho é pulado.
- Para acrescentar rostos: adicionar no fim de `FACE_ORD`, aumentar a grade e atualizar `FACE_COLS`/`FACE_ROWS` e o `background-size` das classes `.av.ph` e `.phi`.

- `tools/caixas_frames.py`: recorta os 12 quadros de cada caixa ("Caixa comum/rara/lendária frame a frame", pasta `imagens\Caixas`) → `img/caixa-comum|rara|lendaria.webp`.
- `tools/caixas_arte.py`: arte individual de cada caixa, sem o nome → `img/caixas.webp`.
- `tools/batalha_maos_adv.py`: mãos dos adversários com 5 a 14 cartas ("Jogador 2/3/4 - Mãos com cada quantidade de cartas", pasta `imagens\Batalha`) → `img/maos_t|r|l.webp`.

- `jogadores_json.py` — gera `data/jogadores.json` (cadastro dos 5.169 jogadores) a partir da planilha histórica.
- `plugar_imagens.py` — pluga as imagens 32 bits (`busto_<ID>.png`) em `img/32bits/<ID>.webp` e marca no cadastro.
- `cartas_vintage.py` — moldura e peça da carta Vintage.
