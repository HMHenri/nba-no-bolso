# Imagens do app (logos e astros)

- As duas imagens ficam embutidas no `index.html` em base64 (WebP 112 px por item, grade 6×5):
  - `--logos`: logos dos 30 times, em ordem alfabética das siglas (`LOGO_ORD`).
  - `--faces`: desenhos dos 30 astros, na ordem da imagem enviada (`FACE_ORD`).
- `assets/*-sprite.png`: as mesmas grades em 128 px, como referência.
- `tools/recortar_logos.py` e `tools/recortar_astros.py`: recortam as grades a partir das imagens enviadas pelo usuário
  ("Logos dos times da NBA" e "Times e astros da NBA", 1752×2336, grade 5×6 de cartões).
- Para trocar uma logo ou um astro: recortar a imagem nova, gerar a grade 6×5, converter para WebP (112 px, qualidade ~74),
  colocar o base64 na variável CSS correspondente e, se o nome mudar, atualizar `FACE_ORD`.
