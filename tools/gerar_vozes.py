#!/usr/bin/env python3
"""Gera as falas da Batalha de Cartas com 10 vozes neurais gratuitas em pt-BR (edge-tts): 5 femininas e 5 masculinas.

Roda no GitHub Actions (workflow "Gerar vozes da Batalha") ou no PC:
    pip install edge-tts
    python tools/gerar_vozes.py

Lê o banco de falas BT_FALAS direto do index.html (fonte única), grava um MP3 leve
(24 kHz, mono) por fala e por voz em audio/vozes/<voz>/<tipo>-NN.mp3 e o manifesto
audio/vozes/vozes.json, que o app usa para saber qual arquivo toca cada frase.
Arquivos que já existem com o mesmo texto não são gerados de novo.
"""
import asyncio, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'audio', 'vozes')

# 10 vozes, nesta ordem (o app usa o índice 0 a 9). SÓ vozes pt-BR (28/12/2026: as multilíngues Ava/Andrew às vezes liam em inglês).
# O serviço gratuito tem 2 vozes pt-BR (Francisca e Antônio); as outras duas são as mesmas vozes com tom e ritmo bem diferentes.
VOZES = [
    {'id': 'francisca', 'opts': [{'voice': 'pt-BR-FranciscaNeural', 'nm': 'Francisca', 'sx': 'f', 'lbl': 'Feminina, animada', 'rate': '+4%', 'pitch': '+0Hz'}]},
    {'id': 'antonio', 'opts': [{'voice': 'pt-BR-AntonioNeural', 'nm': 'Antônio', 'sx': 'm', 'lbl': 'Masculina, empolgado', 'rate': '+4%', 'pitch': '+0Hz'}]},
    {'id': 'thalita', 'opts': [{'voice': 'pt-BR-ThalitaNeural', 'nm': 'Thalita', 'sx': 'f', 'lbl': 'Feminina, jovem', 'rate': '+6%', 'pitch': '+0Hz'},
                               {'voice': 'pt-BR-FranciscaNeural', 'nm': 'Bia', 'sx': 'f', 'lbl': 'Feminina, aguda e rápida', 'rate': '+12%', 'pitch': '+22Hz'}]},
    {'id': 'grave', 'opts': [{'voice': 'pt-BR-MacerioNeural', 'nm': 'Macério', 'sx': 'm', 'lbl': 'Masculina, grave', 'rate': '+0%', 'pitch': '+0Hz'},
                             {'voice': 'pt-BR-AntonioNeural', 'nm': 'Tião', 'sx': 'm', 'lbl': 'Masculina, grave e calma', 'rate': '-8%', 'pitch': '-22Hz'}]},
    # 28/12/2026 (2026.12.28.6): mais 6 vozes, cada uma com personalidade e um jeito regional de falar. O serviço gratuito só tem 2 vozes
    # neurais pt-BR, então o "sotaque" vem do ritmo, do tom e de uma expressão típica antes de cada fala ('pre', que o app também mostra no balão).
    {'id': 'cida', 'opts': [{'voice': 'pt-BR-FranciscaNeural', 'nm': 'Cida', 'sx': 'f', 'lbl': 'Feminina, mineira tranquila', 'rate': '-12%', 'pitch': '-10Hz', 'pre': 'Uai!'}]},
    {'id': 'bento', 'opts': [{'voice': 'pt-BR-AntonioNeural', 'nm': 'Bento', 'sx': 'm', 'lbl': 'Masculino, gaúcho firme', 'rate': '+0%', 'pitch': '-10Hz', 'pre': 'Bah, tchê!'}]},
    {'id': 'iara', 'opts': [{'voice': 'pt-BR-FranciscaNeural', 'nm': 'Iara', 'sx': 'f', 'lbl': 'Feminina, nordestina arretada', 'rate': '+8%', 'pitch': '+12Hz', 'pre': 'Oxe!'}]},
    {'id': 'ze', 'opts': [{'voice': 'pt-BR-AntonioNeural', 'nm': 'Zé', 'sx': 'm', 'lbl': 'Masculino, baiano sem pressa', 'rate': '-16%', 'pitch': '-4Hz', 'pre': 'Ô, meu rei!'}]},
    {'id': 'luana', 'opts': [{'voice': 'pt-BR-FranciscaNeural', 'nm': 'Luana', 'sx': 'f', 'lbl': 'Feminina, carioca debochada', 'rate': '+16%', 'pitch': '+5Hz', 'pre': 'Caraca!'}]},
    {'id': 'rafa', 'opts': [{'voice': 'pt-BR-AntonioNeural', 'nm': 'Rafa', 'sx': 'm', 'lbl': 'Masculino, paulista narrador', 'rate': '+14%', 'pitch': '+10Hz', 'pre': 'Mano!'}]},
]


def falas():
    s = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = re.search(r'const BT_FALAS=(\{.*?\});\n', s)
    if not m:
        sys.exit('BT_FALAS não encontrado no index.html')
    return json.loads(m.group(1))


async def main():
    import edge_tts
    F = falas()
    try:
        LV = await edge_tts.list_voices()
        disp = {v['ShortName'] for v in LV}
        print('vozes pt e multilíngues disponíveis:', sorted((v['ShortName'], v.get('Gender')) for v in LV if v['ShortName'].startswith('pt-') or 'Multilingual' in v['ShortName']))
    except Exception as e:  # sem a lista, tenta as vozes principais
        print('aviso: não deu para listar as vozes:', e)
        disp = set()
    old = {}
    try:
        old = json.load(open(os.path.join(OUT, 'vozes.json'), encoding='utf-8'))
    except Exception:
        pass
    vozes = []
    for V in VOZES:
        o = next((x for x in V['opts'] if x['voice'].startswith('pt-BR-') and (not disp or x['voice'] in disp)), V['opts'][-1])
        assert o['voice'].startswith('pt-BR-'), 'só vozes pt-BR'
        vozes.append({'id': V['id'], 'nm': o['nm'], 'sx': o['sx'], 'lbl': o['lbl'], 'voice': o['voice'], 'rate': o['rate'], 'pitch': o['pitch'], 'pre': o.get('pre', '')})
    print('vozes:', [(v['id'], v['voice'], v['rate'], v['pitch']) for v in vozes])

    sem = asyncio.Semaphore(2)
    feitos = falhas = 0
    falta = []

    async def uma(v, kind, i, txt):
        nonlocal feitos, falhas
        d = os.path.join(OUT, v['id'])
        os.makedirs(d, exist_ok=True)
        fn = os.path.join(d, f'{kind}-{i + 1:02d}.mp3')
        ov = next((x for x in old.get('vozes', []) if x.get('id') == v['id']), None)
        same = ov and ov.get('voice') == v['voice'] and ov.get('rate') == v['rate'] and ov.get('pitch') == v['pitch'] and (ov.get('pre') or '') == v['pre'] \
            and (old.get('falas', {}).get(kind) or [None] * 99)[i:i + 1] == [txt]
        if same and os.path.exists(fn) and os.path.getsize(fn) > 500:
            return
        async with sem:
            for t in range(8):
                try:
                    c = edge_tts.Communicate((v['pre'] + ' ' + txt) if v['pre'] else txt, v['voice'], rate=v['rate'], pitch=v['pitch'])
                    await c.save(fn)
                    if os.path.getsize(fn) > 500:
                        feitos += 1
                        return
                except Exception as e:
                    print('  tentativa', t + 1, v['id'], kind, i + 1, e)
                await asyncio.sleep(2 * (t + 1))
            falhas += 1
            falta.append(f"{v['id']}/{kind}-{i + 1:02d}")
            try:
                os.remove(fn)
            except OSError:
                pass

    await asyncio.gather(*[uma(v, k, i, t) for v in vozes for k, L in F.items() for i, t in enumerate(L)])
    man = {'v': 1, 'vozes': vozes, 'falas': F, 'falta': sorted(falta)}
    if old.get('spr') and not feitos:
        man['spr'] = old['spr']  # nada mudou: mantém os arquivos únicos de cada voz
    json.dump(man, open(os.path.join(OUT, 'vozes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'gerados: {feitos} · falhas: {falhas}', ('(rode de novo para completar: ' + ', '.join(falta) + ')') if falta else '')
    # falhas não travam: o app usa a voz do sistema só nas falas que faltarem (lista 'falta' no manifesto)
    return feitos


def sprites():
    """Junta as falas de cada voz num arquivo só (audio/vozes/spr-<voz>.mp3), com o início e a duração de cada fala no manifesto.
    Usado onde não dá para servir centenas de arquivos (o link do Claude). Precisa do ffmpeg."""
    import subprocess, wave, tempfile
    man = json.load(open(os.path.join(OUT, 'vozes.json'), encoding='utf-8'))
    SR, GAP = 24000, 0.25
    man['spr'] = {}
    for v in man['vozes']:
        pcm, pos, mp = b'', 0.0, {}
        for kind, L in man['falas'].items():
            for i in range(len(L)):
                f = f"{kind}-{i + 1:02d}"
                fn = os.path.join(OUT, v['id'], f + '.mp3')
                if not os.path.exists(fn):
                    continue
                raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', fn, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
                d = len(raw) / 2 / SR
                mp[f] = [round(pos, 3), round(d, 3)]
                pcm += raw + b'\x00\x00' * int(GAP * SR)
                pos += d + GAP
        out = os.path.join(OUT, f"spr-{v['id']}.mp3")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ac', '1', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '40k', out], input=pcm, check=True)
        man['spr'][v['id']] = {'f': f"audio/vozes/spr-{v['id']}.mp3", 'm': mp}
    json.dump(man, open(os.path.join(OUT, 'vozes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('sprites:', {k: len(x['m']) for k, x in man['spr'].items()})


if __name__ == '__main__':
    novos = 0 if '--sprites' in sys.argv else asyncio.run(main())
    faltam = not all(os.path.exists(os.path.join(OUT, f'spr-{v}.mp3')) for v in ('francisca', 'antonio', 'thalita', 'grave'))
    if '--sprites' in sys.argv or novos or faltam:
        sprites()
