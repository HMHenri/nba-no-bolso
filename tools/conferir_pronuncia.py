#!/usr/bin/env python3
"""Confere a pronúncia das vozes gravadas (2026.12.28.12): transcreve algumas falas de cada voz com o Whisper (faster-whisper,
modelo aberto, roda no GitHub Actions) e grava audio/vozes/pronuncia.txt com o texto esperado, o que foi ouvido e alertas
(acento lido pelo nome, sigla soletrada em português). Não muda nenhum áudio."""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'audio', 'vozes')
RUIM = re.compile(r'circunflex|\bgrave\b|agudo|\btil\b|ene ?b[eê] ?a|enebea|\bm[eê] v[eê] p[eê]\b|\bk ?k ?k|\bc[aá] c[aá] c[aá]', re.I)


def pcm(fn):
    """Áudio em float32 16 kHz decodificado pelo ffmpeg (o decodificador do faster-whisper quebra com algumas versões do PyAV)."""
    import subprocess, numpy as np
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', fn, '-f', 's16le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def main():
    from faster_whisper import WhisperModel
    m = WhisperModel('small', device='cpu', compute_type='int8')
    man = json.load(open(os.path.join(OUT, 'vozes.json'), encoding='utf-8'))
    F = man['falas']
    alvo = []  # (tipo, índice) com sigla, acento no começo, ou a 1ª fala (com a expressão regional da voz)
    for kind, L in F.items():
        for i, t in enumerate(L):
            if re.search(r'\bNBA\b|\bMVP\b|^É ', t):
                alvo.append(('', kind, i, t))
    pri = [x for x in alvo if re.search(r'NBA|MVP', x[3])] + [x for x in alvo if not re.search(r'NBA|MVP', x[3])]
    alvo = pri[:4] + [('', 'win', 0, F['win'][0])]
    # risada (2026.12.28.13)
    for kind, L in F.items():
        i = next((k for k, t in enumerate(L) if re.search(r'haha|kkk', t, re.I)), None)
        if i is not None:
            alvo.append(('', kind, i, L[i])); break
    try:
        F18 = json.load(open(os.path.join(OUT, 'vozes18.json'), encoding='utf-8'))['falas']
        alvo.append(('x-', 'win', 0, F18['win'][0]))
        i = next((k for k, t in enumerate(F18['win']) if re.search(r'\bcu\b|cuzão', t)), None)
        if i is not None:
            alvo.append(('x-', 'win', i, F18['win'][i]))
    except Exception:
        pass
    nm = sorted((man.get('nomes') or {}).items())[:1]
    # falas mais novas (2026.12.28.17): a última de cada tipo, nas duas listas, numa voz de cada motor
    novas = [('', k, len(L) - 1, L[-1]) for k, L in F.items() if L]
    try:
        novas += [('x-', k, len(L) - 1, L[-1]) for k, L in F18.items() if L]
    except Exception:
        pass
    eng_vistos = set()
    linhas, alertas = [], 0
    for v in man['vozes']:
        linhas.append(f"\n## {v['nm']} ({v['eng']}) — expressão: {v.get('pre') or '-'}")
        for sl, nome in nm:
            fn = os.path.join(OUT, v['id'], f'n-{sl}.mp3')
            if os.path.exists(fn):
                segs, _ = m.transcribe(pcm(fn), language='pt', beam_size=5)
                linhas.append(f"  [apelido {sl}] esperado: {nome}\n      ouvido:   {' '.join(x.text.strip() for x in segs)}")
        extra = []
        if v['eng'] not in eng_vistos:
            eng_vistos.add(v['eng']); extra = [x for x in novas if x not in alvo]
        for px, kind, i, t in alvo + extra:
            fn = os.path.join(OUT, v['id'], f'{px}{kind}-{i + 1:02d}.mp3')
            if not os.path.exists(fn):
                linhas.append(f'  [{px}{kind}-{i + 1:02d}] sem arquivo'); continue
            segs, _ = m.transcribe(pcm(fn), language='pt', beam_size=5)
            ouv = ' '.join(s.text.strip() for s in segs)
            ruim = bool(RUIM.search(ouv))
            alertas += ruim
            linhas.append(f"  [{px}{kind}-{i + 1:02d}] {'⚠️ ' if ruim else ''}esperado: {(v.get('pre') or '') + ' ' + t if v.get('pre') else t}\n      ouvido:   {ouv}")
    txt = f'Conferência de pronúncia (Whisper small) · alertas: {alertas}\n' + '\n'.join(linhas) + '\n'
    open(os.path.join(OUT, 'pronuncia.txt'), 'w', encoding='utf-8').write(txt)
    print(txt)


if __name__ == '__main__':
    main()
