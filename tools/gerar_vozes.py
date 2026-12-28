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

# 4 vozes, nesta ordem (o app usa o índice 0 a 3). Cada uma tem candidatas em ordem de preferência: vale a primeira que existir no serviço.
# Em 28/12/2026 o edge-tts tinha só 2 vozes pt-BR (Francisca e Antônio); as outras duas são vozes neurais multilíngues, que falam português.
VOZES = [
    {'id': 'francisca', 'opts': [{'voice': 'pt-BR-FranciscaNeural', 'nm': 'Francisca', 'sx': 'f', 'lbl': 'Feminina, animada', 'rate': '+4%', 'pitch': '+0Hz'}]},
    {'id': 'antonio', 'opts': [{'voice': 'pt-BR-AntonioNeural', 'nm': 'Antônio', 'sx': 'm', 'lbl': 'Masculina, empolgado', 'rate': '+4%', 'pitch': '+0Hz'}]},
    {'id': 'thalita', 'opts': [{'voice': 'pt-BR-ThalitaMultilingualNeural', 'nm': 'Thalita', 'sx': 'f', 'lbl': 'Feminina, jovem', 'rate': '+6%', 'pitch': '+0Hz'},
                               {'voice': 'en-US-AvaMultilingualNeural', 'nm': 'Ava', 'sx': 'f', 'lbl': 'Feminina, suave', 'rate': '+4%', 'pitch': '+0Hz'},
                               {'voice': 'pt-BR-FranciscaNeural', 'nm': 'Francisca aguda', 'sx': 'f', 'lbl': 'Feminina, aguda', 'rate': '+10%', 'pitch': '+14Hz'}]},
    {'id': 'grave', 'opts': [{'voice': 'pt-BR-MacerioMultilingualNeural', 'nm': 'Macério', 'sx': 'm', 'lbl': 'Masculina, grave', 'rate': '+0%', 'pitch': '+0Hz'},
                             {'voice': 'en-US-AndrewMultilingualNeural', 'nm': 'Andrew', 'sx': 'm', 'lbl': 'Masculina, grave', 'rate': '+2%', 'pitch': '+0Hz'},
                             {'voice': 'pt-BR-AntonioNeural', 'nm': 'Antônio grave', 'sx': 'm', 'lbl': 'Masculina, grave', 'rate': '-6%', 'pitch': '-16Hz'}]},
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
        o = next((x for x in V['opts'] if not disp or x['voice'] in disp), V['opts'][-1])
        vozes.append({'id': V['id'], 'nm': o['nm'], 'sx': o['sx'], 'lbl': o['lbl'], 'voice': o['voice'], 'rate': o['rate'], 'pitch': o['pitch']})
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
        same = ov and ov.get('voice') == v['voice'] and ov.get('rate') == v['rate'] and ov.get('pitch') == v['pitch'] \
            and (old.get('falas', {}).get(kind) or [None] * 99)[i:i + 1] == [txt]
        if same and os.path.exists(fn) and os.path.getsize(fn) > 500:
            return
        async with sem:
            for t in range(8):
                try:
                    c = edge_tts.Communicate(txt, v['voice'], rate=v['rate'], pitch=v['pitch'])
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
    json.dump(man, open(os.path.join(OUT, 'vozes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'gerados: {feitos} · falhas: {falhas}', ('(rode de novo para completar: ' + ', '.join(falta) + ')') if falta else '')
    # falhas não travam: o app usa a voz do sistema só nas falas que faltarem (lista 'falta' no manifesto)


if __name__ == '__main__':
    asyncio.run(main())
