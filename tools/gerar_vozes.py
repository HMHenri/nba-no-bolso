#!/usr/bin/env python3
"""Gera as falas da Batalha de Cartas com 4 vozes neurais gratuitas em pt-BR (edge-tts).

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

# 4 vozes, nesta ordem (o app usa o índice 0 a 3). Cada uma tem alternativas caso a voz não exista na lista do serviço.
VOZES = [
    {'id': 'francisca', 'nm': 'Francisca', 'sx': 'f', 'lbl': 'Feminina, animada', 'want': ['pt-BR-FranciscaNeural'], 'rate': '+4%', 'pitch': '+0Hz'},
    {'id': 'antonio', 'nm': 'Antônio', 'sx': 'm', 'lbl': 'Masculina, empolgado', 'want': ['pt-BR-AntonioNeural'], 'rate': '+4%', 'pitch': '+0Hz'},
    {'id': 'thalita', 'nm': 'Thalita', 'sx': 'f', 'lbl': 'Feminina, jovem', 'want': ['pt-BR-ThalitaMultilingualNeural', 'pt-BR-ThalitaNeural'], 'rate': '+6%', 'pitch': '+0Hz',
     'alt': {'voice': 'pt-BR-FranciscaNeural', 'rate': '+10%', 'pitch': '+14Hz', 'lbl': 'Feminina, aguda'}},
    {'id': 'grave', 'nm': 'Macério', 'sx': 'm', 'lbl': 'Masculina, grave', 'want': ['pt-BR-MacerioMultilingualNeural'], 'rate': '+0%', 'pitch': '+0Hz',
     'alt': {'voice': 'pt-BR-AntonioNeural', 'rate': '-6%', 'pitch': '-16Hz', 'nm': 'Antônio grave', 'lbl': 'Masculina, grave'}},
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
        voice = next((w for w in V['want'] if not disp or w in disp), None)
        cfg = {'id': V['id'], 'nm': V['nm'], 'sx': V['sx'], 'lbl': V['lbl'], 'voice': voice, 'rate': V['rate'], 'pitch': V['pitch']}
        if voice is None:
            A = V['alt']
            cfg.update({'voice': A['voice'], 'rate': A['rate'], 'pitch': A['pitch'], 'lbl': A.get('lbl', V['lbl'])})
            if 'nm' in A:
                cfg['nm'] = A['nm']
        vozes.append(cfg)
    print('vozes:', [(v['id'], v['voice'], v['rate'], v['pitch']) for v in vozes])

    sem = asyncio.Semaphore(4)
    feitos = falhas = 0

    async def uma(v, kind, i, txt):
        nonlocal feitos, falhas
        d = os.path.join(OUT, v['id'])
        os.makedirs(d, exist_ok=True)
        fn = os.path.join(d, f'{kind}-{i + 1:02d}.mp3')
        ov = next((x for x in old.get('vozes', []) if x.get('id') == v['id']), None)
        same = ov and ov.get('voice') == v['voice'] and ov.get('rate') == v['rate'] and ov.get('pitch') == v['pitch'] \
            and (old.get('falas', {}).get(kind) or [None] * 99)[i:i + 1] == [txt]
        if same and os.path.exists(fn) and os.path.getsize(fn) > 500:
            return
        async with sem:
            for t in range(4):
                try:
                    c = edge_tts.Communicate(txt, v['voice'], rate=v['rate'], pitch=v['pitch'])
                    await c.save(fn)
                    if os.path.getsize(fn) > 500:
                        feitos += 1
                        return
                except Exception as e:
                    print('  tentativa', t + 1, v['id'], kind, i + 1, e)
                await asyncio.sleep(1.5 * (t + 1))
            falhas += 1

    await asyncio.gather(*[uma(v, k, i, t) for v in vozes for k, L in F.items() for i, t in enumerate(L)])
    man = {'v': 1, 'vozes': vozes, 'falas': F}
    json.dump(man, open(os.path.join(OUT, 'vozes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'gerados: {feitos} · falhas: {falhas}')
    if falhas:
        sys.exit(1)


if __name__ == '__main__':
    asyncio.run(main())
