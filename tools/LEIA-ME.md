# Imagens do app (logos e astros)

- As duas imagens ficam embutidas no `index.html` em base64 (WebP 112 px por item, grade 6×5):
  - `--logos`: logos dos 30 times, em ordem alfabética das siglas (`LOGO_ORD`).
  - `--faces`: desenhos de 99 jogadores, grade 10×10 (96 px), na ordem de `FACE_ORD`: os 30 astros por franquia, depois as 26 lendas e recordistas, depois os 43 jogadores atuais das duas imagens de destaques.
- `assets/*-sprite.png`: as mesmas grades em 128 px, como referência.
- `tools/recortar_jogadores_extra.py`: recorta as 3 imagens extras (lendas e recordistas; astros e futuro; astros e promessas).
- `tools/recortar_logos.py` e `tools/recortar_astros.py`: recortam as grades a partir das imagens enviadas pelo usuário
  ("Logos dos times da NBA" e "Times e astros da NBA", 1752×2336, grade 5×6 de cartões).
- Para trocar uma logo ou um astro: recortar a imagem nova, gerar a grade 6×5, converter para WebP (112 px, qualidade ~74),
  colocar o base64 na variável CSS correspondente e, se o nome mudar, atualizar `FACE_ORD`.
