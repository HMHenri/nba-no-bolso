# Vista de lado dos tênis (img/tenis.webp, colunas 64-192 px de cada linha de 72 px): o bico precisa apontar para a DIREITA.
# Os modelos 4 (Adidas AE 1), 5 (Nike KD 16), 6 (Puma MB.01) e 7 (Nike Zoom Freak 5) vieram com o bico para a esquerda e foram espelhados em 21/12/2026.
# Como achar outros: o ponto mais alto (gola/calcanhar) fica do lado do calcanhar; se ele estiver na metade direita, o tênis está invertido.
import sys
from PIL import Image
import numpy as np
src = sys.argv[1] if len(sys.argv) > 1 else 'img/tenis.webp'
im = Image.open(src).convert('RGBA'); A = np.array(im)
for i in range(im.height // 72):
    a = A[i*72:i*72+72, 64:192, 3] > 40
    ys, xs = np.nonzero(a)
    if not len(xs): continue
    hx = (xs[ys <= ys.min()+6].mean() - xs.min()) / (xs.max() - xs.min())
    print(i, round(hx, 2), 'INVERTIDO' if hx > 0.55 else 'ok')
if '--corrigir' in sys.argv:
    for i in [int(x) for x in sys.argv[sys.argv.index('--corrigir')+1].split(',')]:
        box = (64, i*72, 192, i*72+72); c = im.crop(box).transpose(Image.FLIP_LEFT_RIGHT)
        im.paste(Image.new('RGBA', (128, 72), (0, 0, 0, 0)), box[:2]); im.paste(c, box[:2])
    im.save(src, 'WEBP', quality=95, method=6)
