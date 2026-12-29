#!/usr/bin/env python3
"""Limpa as bordas das 6 faces do Dado de Poderes (img/dado.webp, 6 quadros de 192 px lado a lado).
2026.12.29.6: a face Dobra de Fichas tinha um contorno branco e cantos brancos. Para cada face:
- fora de um retângulo arredondado (raio 18%, recuo de 2 px) o pixel fica transparente (o CSS pinta o fundo na cor da borda);
- na faixa de 10 px junto da borda, pixel claro e sem cor (branco/cinza claro) vira a cor escura da borda.
Uso: python3 tools/dado_cantos.py [entrada] [saída]   (padrão: assets/dado-original.webp → img/dado.webp)"""
import sys
from PIL import Image, ImageDraw
src = sys.argv[1] if len(sys.argv) > 1 else 'assets/dado-original.webp'
dst = sys.argv[2] if len(sys.argv) > 2 else 'img/dado.webp'
im = Image.open(src).convert('RGBA')
W, H = im.size
n = W // H
S = H
R = round(S * 0.18)
DARK = (42, 35, 32, 255)
mask = Image.new('L', (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle((2, 2, S - 3, S - 3), radius=R, fill=255)
inner = Image.new('L', (S, S), 0)
ImageDraw.Draw(inner).rounded_rectangle((12, 12, S - 13, S - 13), radius=max(1, R - 10), fill=255)
out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
fix = [0] * n
for f in range(n):
    t = im.crop((f * S, 0, (f + 1) * S, S))
    px = t.load()
    m, mi = mask.load(), inner.load()
    for y in range(S):
        for x in range(S):
            r, g, b, a = px[x, y]
            if not m[x, y]:
                px[x, y] = (0, 0, 0, 0)
                continue
            if not mi[x, y] and a > 0:
                mx, mn = max(r, g, b), min(r, g, b)
                if mx > 135 and (mx - mn) < 50:  # claro e sem cor = contorno branco
                    px[x, y] = DARK
                    fix[f] += 1
                elif a < 255:
                    px[x, y] = (r, g, b, 255) if a > 0 else DARK
            elif a < 255:  # buraco dentro da face: fecha com a cor da borda
                px[x, y] = DARK
    out.paste(t, (f * S, 0))
out.save(dst, 'WEBP', quality=92, method=6)
print('faces corrigidas (pixels claros na borda):', fix)
