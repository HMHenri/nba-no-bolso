# Gera img/maos.webp a partir das duas imagens do usuário (21/12/2026):
#   maos.jpg         = só as mãos (4 poses, fundo marrom-escuro)
#   cartas_maos.jpg  = as mesmas mãos segurando cartas (mesma posição)
# Usa a pose de cima à direita (duas mãos segurando o leque).
# Sprite 1200×370: [mão esquerda | polegar esquerdo | mão direita | polegar direito].
# Os polegares são as partes da mão que aparecem por cima das cartas na imagem com cartas.
# Uso: python3 batalha_maos.py maos.jpg cartas_maos.jpg saida.webp
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

src, ref, out = sys.argv[1:4]
A = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
B = np.asarray(Image.open(ref).convert('RGB')).astype(np.float32)
bg = np.array([30, 19, 15])
d = np.sqrt(((A - bg) ** 2).sum(2))
fg = nd.binary_fill_holes(nd.binary_opening(d > 22, iterations=1))
lab, n = nd.label(fg)
sz = nd.sum(fg, lab, range(1, n + 1))
keep = np.isin(lab, 1 + np.where(sz > 20000)[0])
y0, y1, x0, x1 = 260, 710, 1385, 2115
H = keep[y0:y1, x0:x1]
crop = A[y0:y1, x0:x1]
dc = d[y0:y1, x0:x1]
V = H & (np.sqrt(((A - B) ** 2).sum(2))[y0:y1, x0:x1] < 30)
alpha = np.where(nd.binary_erosion(H, iterations=2), 1.0,
                 np.where(nd.binary_dilation(H, iterations=2), np.clip((dc - 10) / 18, 0, 1), 0.0))
yy, xx = np.mgrid[0:H.shape[0], 0:H.shape[1]]
mid = 365
front = nd.binary_opening(V, iterations=2) & (yy < 240) & (((xx < mid) & (xx >= 165)) | ((xx >= mid) & (xx <= mid + 200)))
lab, n = nd.label(front)
sz = nd.sum(front, lab, range(1, n + 1))
front = np.isin(lab, 1 + np.where(sz > 800)[0])
fa = nd.gaussian_filter(front.astype(np.float32), 2.2) * alpha
rgba = lambda a: np.dstack([crop, a * 255]).clip(0, 255).astype(np.uint8)
back, fr = rgba(alpha), rgba(fa)
W = 300
frames = [Image.fromarray(x).resize((W, round(x.shape[0] * W / x.shape[1])), Image.LANCZOS)
          for x in (back[:, :mid], fr[:, :mid], back[:, mid:], fr[:, mid:])]
sp = Image.new('RGBA', (W * 4, frames[0].height))
for i, f in enumerate(frames):
    sp.paste(f, (i * W, 0))
sp.save(out, quality=88, method=6)
print(out, sp.size)
