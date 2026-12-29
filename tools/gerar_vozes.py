#!/usr/bin/env python3
"""Gera as falas da Batalha de Cartas com 10 vozes gratuitas em pt-BR: 5 femininas e 5 masculinas, de timbres diferentes.

Roda no GitHub Actions (workflow "Gerar vozes da Batalha") ou no PC:
    pip install edge-tts gTTS piper-tts kokoro soundfile numpy   (+ torch CPU, espeak-ng e ffmpeg)
    python tools/gerar_vozes.py

Desde 2026.12.28.7 cada voz vem de um MOTOR diferente (antes eram só 2 vozes do edge-tts com tom e ritmo mudados, e soavam parecidas):
  - edge   : vozes neurais da Microsoft (edge-tts): Francisca e Antônio;
  - gtts   : voz do Google Tradutor em português do Brasil (feminina);
  - kokoro : modelo aberto Kokoro-82M (Apache 2.0), roda no próprio computador; vozes pt-BR pf_dora, pm_alex e pm_santa,
             e misturas da pf_dora com outras vozes femininas para timbres novos (a pronúncia continua a do português do Brasil);
  - piper  : modelos abertos Piper (rhasspy/piper-voices, MIT) pt_BR, masculinos.
Tudo é pré-gravado em MP3 (24 kHz, mono, volume igualado); o app não chama nenhuma API em tempo real.

Lê o banco de falas BT_FALAS direto do index.html (fonte única), grava audio/vozes/<voz>/<tipo>-NN.mp3, o manifesto
audio/vozes/vozes.json e o arquivo único de cada voz (spr-<voz>.mp3, usado no link do Claude).
Só gera de novo o que mudou (texto falado ou configuração da voz). Se um motor falhar por inteiro, a voz mantém os arquivos antigos.

Desde 2026.12.28.12:
  - norm_tts(): normalização fonética antes de qualquer motor (siglas do basquete faladas em português, letras acentuadas
    sozinhas que o espeak-ng soletrava, como "Ô" -> "ó circunflexo", "à" -> "a grave"). O balão do app continua com o texto original.
  - Falas +18 (opcionais): fonte única em data/falas18.json, gravadas à parte em audio/vozes/<voz>/x-<tipo>-NN.mp3,
    manifesto audio/vozes/vozes18.json e arquivo único spr18-<voz>.mp3. O app só baixa isso quem ligou "Falas +18" em Conta › Som.
"""
import asyncio, json, os, re, sys, subprocess, tempfile, wave, hashlib, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'audio', 'vozes')
CACHE = os.path.join(tempfile.gettempdir(), 'vozes-modelos')

# 10 vozes, nesta ordem (o app usa o índice 0 a 9; os ids ficam iguais para não perder a escolha de ninguém).
# 'pre' = expressão típica falada antes da frase (jeito regional). 'tempo' = ritmo final (ffmpeg atempo).
VOZES = [
    {'id': 'francisca', 'nm': 'Francisca', 'sx': 'f', 'lbl': 'Feminina, animada', 'eng': 'edge', 'voice': 'pt-BR-FranciscaNeural', 'rate': '+4%', 'pitch': '+0Hz'},
    {'id': 'antonio', 'nm': 'Antônio', 'sx': 'm', 'lbl': 'Masculino, empolgado', 'eng': 'edge', 'voice': 'pt-BR-AntonioNeural', 'rate': '+2%', 'pitch': '-14Hz', 'color': 'asetrate=24000*0.9,aresample=24000,atempo=1.1111,bass=g=3:f=140'},  # mais grave (2026.12.28.8: tom médio ~193 Hz ainda podia soar feminino; formantes 10% mais baixos e mais grave)
    {'id': 'thalita', 'nm': 'Bia', 'sx': 'f', 'lbl': 'Feminina, jovem e rápida', 'eng': 'kokoro', 'mix': [['pf_dora', 1]], 'speed': 1.08, 'color': 'asetrate=24000*1.07,aresample=24000,atempo=0.9346,treble=g=3'},
    {'id': 'grave', 'nm': 'Tião', 'sx': 'm', 'lbl': 'Masculino, grave e calmo', 'eng': 'piper', 'model': ['pt_BR-edresson-low', 'pt_BR-cadu-medium', 'pt_BR-jeff-medium', 'pt_BR-faber-medium'], 'tempo': 0.95, 'color': 'asetrate=24000*0.92,aresample=24000,atempo=1.087,bass=g=5:f=120'},
    {'id': 'cida', 'nm': 'Cida', 'sx': 'f', 'lbl': 'Feminina, mineira tranquila', 'eng': 'gtts', 'tempo': 0.96, 'pre': 'Uai!', 'color': 'asetrate=24000*0.97,aresample=24000,atempo=1.031,lowpass=f=7000,bass=g=3'},
    {'id': 'bento', 'nm': 'Bento', 'sx': 'm', 'lbl': 'Masculino, gaúcho firme', 'eng': 'piper', 'model': ['pt_BR-faber-medium', 'pt_BR-jeff-medium', 'pt_BR-cadu-medium', 'pt_BR-edresson-low'], 'tempo': 1.0, 'pre': 'Bah, tchê!', 'color': 'equalizer=f=220:t=q:w=1:g=4,treble=g=-2'},
    {'id': 'iara', 'nm': 'Iara', 'sx': 'f', 'lbl': 'Feminina, nordestina arretada', 'eng': 'kokoro', 'mix': [['pf_dora', 0.3], ['if_sara', 0.7]], 'speed': 1.06, 'pre': 'Oxe!', 'color': 'asetrate=24000*0.95,aresample=24000,atempo=1.0526,bass=g=4:f=180'},
    {'id': 'ze', 'nm': 'Zé', 'sx': 'm', 'lbl': 'Masculino, baiano sem pressa', 'eng': 'kokoro', 'mix': [['pm_santa', 1]], 'speed': 0.9, 'pre': 'Ô, meu rei!', 'color': 'asetrate=24000*0.95,aresample=24000,atempo=1.0526,bass=g=3'},
    {'id': 'luana', 'nm': 'Luana', 'sx': 'f', 'lbl': 'Feminina, carioca debochada', 'eng': 'kokoro', 'mix': [['pf_dora', 0.35], ['af_bella', 0.65]], 'speed': 1.1, 'pre': 'Caraca!', 'color': 'treble=g=5,equalizer=f=2500:t=q:w=1.2:g=3'},
    {'id': 'rafa', 'nm': 'Rafa', 'sx': 'm', 'lbl': 'Masculino, paulista narrador', 'eng': 'kokoro', 'mix': [['pm_alex', 1]], 'speed': 1.1, 'pre': 'Mano!', 'color': 'asetrate=24000*1.04,aresample=24000,atempo=0.9615,equalizer=f=3200:t=q:w=1:g=4'},
]
SR = 24000


# Siglas e termos do basquete que os motores leem letra por letra em português ("NBA" -> "ene-bê-a"): grafia que soa como
# se fala no Brasil. Conferido no espeak-ng (usado pelo Kokoro e pelo Piper) e no relatório de pronúncia do workflow.
TTS_MAP = [
    (r'\bNBA\b', 'éni bi êi'), (r'\bWNBA\b', 'dábliu éni bi êi'), (r'\bMVP\b', 'eme vê pê'), (r'\b3PT\b', 'três pontos'),
    (r'\bPTS\b', 'pontos'), (r'\bREB\b', 'rebotes'), (r'\bAST\b', 'assistências'), (r'\bdunks?\b', 'dânk'),
    (r'\bAll[- ]Star\b', 'ól istár'), (r'\bplayoffs?\b', 'plêiófs'), (r'\btrash talk\b', 'tréch tók'), (r'\bOK\b', 'oquêi'),
]
# ajustes por motor: o Google (gTTS) lê o nome do acento em palavras inventadas com acento ("éni" -> "acento agudo"),
# conferido no relatório do Whisper de 28/12/2026; para ele, as siglas vão sem acento
TTS_ENG = {'gtts': [(r'\bNBA\b', 'eni bi ei'), (r'\bWNBA\b', 'dabliu eni bi ei'), (r'\bMVP\b', 'eme ve pe')]}
# letra acentuada sozinha: o espeak-ng lê o nome do acento ("ô" -> "ó circunflexo", "à" -> "a grave")
TTS_LETRA = {'Ô': 'Ôh', 'ô': 'ôh', 'Ê': 'Êh', 'ê': 'êh', 'Ã': 'Ãh', 'ã': 'ãh', 'Â': 'Âh', 'â': 'âh', 'À': 'a', 'à': 'a',
             'É': 'é', 'Á': 'á', 'Í': 'í', 'Ó': 'ó', 'Ú': 'ú'}


# risadas (2026.12.28.13): "kkkk" o espeak soletra ("cá cá cá") e "haha" sai mudo ("aaa", o h não soa em português);
# "rá rá rá" tem o r forte do português (som de h aspirado), que soa como risada nos 4 motores
TTS_RISO = re.compile(r'(?<![\wÀ-ÿ])(?:k{3,}|(?:h[aá]){2,}h?|(?:h[eé]){2,}h?|(?:rs){2,}|(?:r[aá] ?){3,})(?![\wÀ-ÿ])', re.I)
# ênfase nas falas +18: a vogal forte do palavrão é esticada (o motor alonga a sílaba e cai a entonação de grito)
TTS_ENF = [(r'\bcu\b', 'cúu'), (r'\bcuzão\b', 'cuzããão'), (r'\bcuzões\b', 'cuzõõões'), (r'\bcuzona\b', 'cuzooona'), (r'\bcaralho\b', 'caraaalho'),
           (r'\bporra\b', 'pôôrra'), (r'\bputa\b', 'púuta'), (r'\bmerda\b', 'mêeerda'), (r'\bbosta\b', 'bóosta'),
           (r'\botário\b', 'otáario'), (r'\bfoder\b', 'fodêer'), (r'\bfoda\b', 'fóoda'), (r'\bdesgraça\b', 'desgraaaça')]  # grafias conferidas no espeak-ng: vogal acentuada + cópia = vogal longa

# Kokoro e Google quebram as palavras muito esticadas ("caraaalho" saiu "cara, alho"; "cuzããão" saiu "cuzenanão" no relatório do Whisper de 28/12):
# neles a ênfase é só uma vogal a mais nas palavras curtas
TTS_ENF_LEVE = [(r'\bcu\b', 'cúu'), (r'\bporra\b', 'pôorra'), (r'\bmerda\b', 'mêerda'), (r'\bputa\b', 'púuta'), (r'\bbosta\b', 'bóosta')]
TTS_ENF_ENG = {'kokoro': TTS_ENF_LEVE, 'gtts': TTS_ENF_LEVE, 'piper': TTS_ENF_LEVE}  # Piper também (Tião: "caraaalho" virou "calho")


def norm_tts(t, eng='', enf=False):
    """Texto falado = texto do balão com siglas e letras soltas trocadas, sem emojis nem símbolos que os motores soletram.
    enf=True (falas +18): palavrões com a vogal forte esticada."""
    t = TTS_RISO.sub(lambda m: 'rá rá rá' + (' ' if m.group(0).endswith(' ') else ''), t)
    if enf:
        for a, b in TTS_ENF_ENG.get(eng, TTS_ENF):
            t = re.sub(a, b, t, flags=re.I)
    for a, b in TTS_ENG.get(eng, []) + TTS_MAP:
        t = re.sub(a, b, t, flags=re.I if a.islower() else 0)
    t = re.sub(r'(?<![\wÀ-ÿ])([ÔôÊêÃãÂâÀàÉÁÍÓÚ])(?![\wÀ-ÿ])', lambda m: TTS_LETRA[m.group(1)], t)
    t = re.sub(r'[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]', '', t)  # emojis
    t = re.sub(r'\s*(…|\.\.\.)\s*(?=\S)', ', ', t)
    t = t.replace('…', '.').replace('...', '.').replace('&', ' e ').replace('%', ' por cento').replace('+', ' mais ').replace('#', '')
    return re.sub(r'\s+', ' ', t).strip()


def h10(t):
    return hashlib.sha1(t.encode()).hexdigest()[:10]


def sig(v):
    """Assinatura da configuração: se mudar, a voz é gerada de novo."""
    k = {x: v.get(x) for x in ('eng', 'voice', 'rate', 'pitch', 'mix', 'speed', 'model', 'tempo', 'pre', 'color') if v.get(x) is not None}
    k['rev'] = 2
    return hashlib.sha1(json.dumps(k, sort_keys=True).encode()).hexdigest()[:12]


def falas():
    s = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = re.search(r'const BT_FALAS=(\{.*?\});\n', s)
    if not m:
        sys.exit('BT_FALAS não encontrado no index.html')
    return json.loads(m.group(1))


def falas18():
    """Falas +18 (opcionais), fonte única em data/falas18.json: {"falas": {tipo: [frases]}}."""
    fn = os.path.join(ROOT, 'data', 'falas18.json')
    if not os.path.exists(fn):
        return {}
    j = json.load(open(fn, encoding='utf-8'))
    return {k: L for k, L in (j.get('falas') or {}).items() if isinstance(L, list)}


def tutorial():
    """Narração do 🎓 tutorial da Batalha (2026.12.29.5): fonte única em TUT_BT no index.html ([título, texto, ação] por passo).
    Gravada em todas as vozes, sem a expressão regional ('pre'): audio/vozes/<voz>/t-tut-NN.mp3 e sprt-<voz>.mp3, manifesto vozes-tut.json."""
    s = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = re.search(r'const TUT_BT=(\[.*?\]);\n', s)
    if not m:
        return {}
    return {'tut': [x[1] for x in json.loads(m.group(1))]}


# conjuntos gravados: o padrão (todos ouvem), o +18 (só quem liga em Conta › Som) e a narração do tutorial
SETS = [{'nm': 'padrão', 'px': '', 'man': 'vozes.json', 'spr': 'spr-', 'src': falas, 'nomes': True},
        {'nm': '+18', 'px': 'x-', 'man': 'vozes18.json', 'spr': 'spr18-', 'src': falas18, 'enf': True},
        {'nm': 'tutorial', 'px': 't-', 'man': 'vozes-tut.json', 'spr': 'sprt-', 'src': tutorial, 'nopre': True}]


def slug(nome):
    """Chave do apelido (igual à nmSlug do app): sem emoji, sem "Robô " no começo, sem acento, só letras e números."""
    import unicodedata
    t = re.sub(r'[^\w\s]', '', nome, flags=re.U).strip()
    t = unicodedata.normalize('NFD', t)
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn').lower()
    t = re.sub(r'^rob[oô]\s+', '', t)
    return re.sub(r'[^a-z0-9]', '', t)


def nome_falado(nome):
    t = re.sub(r'[^\w\s-]', '', nome, flags=re.U).strip()
    return re.sub(r'^Rob[oô]\s+', '', t, flags=re.I)


def apelidos():
    """Apelidos com clipe próprio em cada voz (data/apelidos.json): robôs do Modo Teste e os jogadores que o dono listar.
    Nas falas com {n} o app toca o clipe do apelido e, logo depois, a frase; sem clipe, toca só a frase."""
    fn = os.path.join(ROOT, 'data', 'apelidos.json')
    if not os.path.exists(fn):
        return {}
    L = json.load(open(fn, encoding='utf-8')).get('nomes') or []
    return {slug(n): nome_falado(n) for n in L if slug(n)}


GV = re.compile(r'\{([^{}|]*)\|([^{}|]*)\}')


def genero(txt, g):
    """{masculino|feminino}: escolhe pelo sexo de quem a fala cita (o app toca <tipo>-NN-f.mp3 quando é mulher)."""
    return GV.sub(lambda m: m.group(2) if g == 'f' else m.group(1), txt)


def falado(v, txt, enf=False):
    """Texto que o motor fala. Falas com {n} (apelido) gravam só a frase, sem o apelido e sem a expressão regional."""
    if '{n}' in txt:
        return norm_tts(txt.replace('{n}', '').strip(' ,'), v['eng'], enf)
    return norm_tts((v['pre'] + ' ' + txt) if v.get('pre') else txt, v['eng'], enf)


def to_mp3(src, dst, tempo=1.0, color=''):
    """Converte para MP3 24 kHz mono com volume igualado entre os motores (loudnorm), o ritmo final e a 'cor' do timbre de cada voz
    (2026.12.28.8: formantes deslocados com asetrate sem mudar a duração + equalização, para as vozes do mesmo motor ficarem bem diferentes)."""
    af = ['aresample=24000']
    if color:
        af.append(color)
    if tempo and abs(tempo - 1) > 0.001:
        af.append(f'atempo={tempo}')
    af.append(TRIM_AF)
    af.append('loudnorm=I=-16:TP=-1.5:LRA=11')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', ','.join(af), '-ac', '1', '-ar', str(SR), '-c:a', 'libmp3lame', '-b:a', '48k', dst], check=True)


# sem pausas longas (2026.12.28.15): corta o silêncio do começo e do fim e encurta pausas internas maiores que 0,22 s para 0,12 s
# (ex.: depois de "Uai!" ou de uma vírgula). TRIM_REV muda quando o corte muda, e os arquivos antigos são cortados sem gravar de novo.
TRIM_AF = ('silenceremove=start_periods=1:start_duration=0:start_threshold=-45dB:'
           'stop_periods=-1:stop_duration=0.22:stop_threshold=-45dB:stop_silence=0.12')
TRIM_REV = 1


def trim_file(fn):
    tmp = fn + '.tmp.mp3'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', fn, '-af', TRIM_AF, '-ac', '1', '-ar', str(SR), '-c:a', 'libmp3lame', '-b:a', '48k', tmp], check=True)
    if os.path.getsize(tmp) > 500:
        os.replace(tmp, fn)
    else:
        os.remove(tmp)


def write_wav(path, pcm16, sr):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm16)


# ---------------- motores ----------------
class Kokoro:
    def __init__(self):
        from kokoro import KPipeline
        import torch
        self.torch = torch
        self.p = KPipeline(lang_code='p')  # 'p' = português do Brasil
        self.cache = {}

    def voice(self, mix):
        key = json.dumps(mix)
        if key not in self.cache:
            t = None
            for name, w in mix:
                x = self.p.load_voice(name) * float(w)
                t = x if t is None else t + x
            self.cache[key] = t
        return self.cache[key]

    def say(self, text, v, wav):
        import numpy as np
        parts = [a for _, _, a in self.p(text, voice=self.voice(v['mix']), speed=v.get('speed', 1)) if a is not None]
        if not parts:
            raise RuntimeError('kokoro sem áudio')
        a = np.concatenate([p.detach().cpu().numpy() if hasattr(p, 'detach') else np.asarray(p) for p in parts])
        write_wav(wav, (np.clip(a, -1, 1) * 32767).astype('<i2').tobytes(), 24000)


class Piper:
    HF = 'https://huggingface.co/rhasspy/piper-voices/resolve/main/'

    def __init__(self):
        try:
            from piper_tts import PiperVoice
        except ImportError:
            from piper import PiperVoice
        self.PV = PiperVoice
        self.models, self.used = {}, {}
        # catálogo oficial: quais modelos pt_BR existem e onde estão os arquivos
        self.cat = json.loads(urllib.request.urlopen(self.HF + 'voices.json', timeout=60).read())
        print('    piper pt_BR disponíveis:', sorted(k for k in self.cat if k.startswith('pt_BR')))

    def pick(self, v):
        """Primeiro modelo da lista da voz que existe no catálogo e ainda não foi usado por outra voz."""
        if v['id'] in self.used:
            return self.used[v['id']]
        L = v['model'] if isinstance(v['model'], list) else [v['model']]
        taken = set(self.used.values())
        for name in L:
            if name in self.cat and name not in taken:
                self.used[v['id']] = name
                return name
        raise RuntimeError('nenhum modelo piper disponível para ' + v['id'])

    def model(self, name):
        if name not in self.models:
            os.makedirs(CACHE, exist_ok=True)
            files = [f for f in self.cat[name]['files'] if f.endswith('.onnx') or f.endswith('.onnx.json')]
            for f in files:
                fn = os.path.join(CACHE, os.path.basename(f))
                if not os.path.exists(fn):
                    urllib.request.urlretrieve(self.HF + f, fn)
            self.models[name] = self.PV.load(os.path.join(CACHE, name + '.onnx'))
        return self.models[name]

    def prepare(self, v):
        name = self.pick(v)
        self.model(name)
        print(f"    {v['id']}: modelo {name}")
        return name

    def say(self, text, v, wav):
        m = self.model(self.pick(v))
        with wave.open(wav, 'wb') as w:
            if hasattr(m, 'synthesize_wav'):  # piper-tts 1.3+
                m.synthesize_wav(text, w)
            else:  # piper-tts 1.2
                m.synthesize(text, w)


def gtts_say(text, v, mp3):
    from gtts import gTTS
    gTTS(text, lang='pt', tld='com.br').save(mp3)


async def edge_say(text, v, mp3):
    import edge_tts
    await edge_tts.Communicate(text, v['voice'], rate=v['rate'], pitch=v['pitch']).save(mp3)


def legacy_same(ov, v):
    """Manifestos antigos (sem 'sig'): as vozes do edge com a mesma configuração não são regravadas."""
    return ov and not ov.get('sig') and v['eng'] == 'edge' and ov.get('voice') == v['voice'] and ov.get('rate') == v['rate'] \
        and ov.get('pitch') == v['pitch'] and (ov.get('pre') or '') == (v.get('pre') or '')


motores, erro_motor = {}, {}


async def main(SET):
    F = SET['src']()
    if not F:
        print(f"conjunto {SET['nm']}: sem falas")
        return 0
    PX = SET['px']
    old = {}
    try:
        old = json.load(open(os.path.join(OUT, SET['man']), encoding='utf-8'))
    except Exception:
        pass
    print(f"== conjunto {SET['nm']} ==", flush=True)
    NOMES = apelidos()
    GRAV = set()  # falas gravadas nesta rodada (já saem cortadas)
    H = {}  # hash do texto falado de cada fala gravada (decide o que regravar quando a normalização muda)

    def motor(eng):
        if eng in motores or eng in erro_motor:
            return motores.get(eng)
        try:
            motores[eng] = Kokoro() if eng == 'kokoro' else Piper() if eng == 'piper' else True
        except Exception as e:
            erro_motor[eng] = repr(e)
            print('ERRO ao carregar o motor', eng, e)
        return motores.get(eng)

    vozes, feitos, falta = [], 0, []
    sem = asyncio.Semaphore(2)
    for v in VOZES:
        ov = next((x for x in old.get('vozes', []) if x.get('id') == v['id']), None)
        S = sig(v)
        ent = {'id': v['id'], 'nm': v['nm'], 'sx': v['sx'], 'lbl': v['lbl'], 'eng': v['eng'], 'lang': 'pt-BR', 'sig': S, 'pre': v.get('pre', ''),
               'voice': v.get('voice') or ('pt-BR-' + v['eng'] + '-' + ('+'.join(x[0] for x in v.get('mix', [])) or ('piper' if v.get('model') else 'google'))),
               'rate': v.get('rate', ''), 'pitch': v.get('pitch', '')}
        same_cfg = (ov and ov.get('sig') == S) or legacy_same(ov, v)
        d = os.path.join(OUT, v['id'])
        os.makedirs(d, exist_ok=True)
        todo = []
        for kind, L in F.items():
          for i, txt0 in enumerate(L):
            for g in (('m', 'f') if GV.search(txt0) else ('m',)):
                txt = genero(txt0, g)
                key = f"{v['id']}/{PX}{kind}-{i + 1:02d}" + ('-f' if g == 'f' else '')
                fn = os.path.join(OUT, key + '.mp3')
                spoken = norm_tts(txt, v['eng']) if SET.get('nopre') else falado(v, txt, SET.get('enf'))
                H[key] = h10(spoken)
                oh = (old.get('h') or {}).get(key)
                if oh is None and g == 'm' and not GV.search(txt0):  # manifesto antigo (sem hash): o texto falado era o texto cru
                    otxt = (old.get('falas', {}).get(kind) or [None] * 999)[i:i + 1]
                    opre = (ov or {}).get('pre') or ''
                    oh = h10((opre + ' ' + otxt[0]) if opre else otxt[0]) if otxt and otxt[0] is not None else ''
                oh = oh or ''
                if same_cfg and oh == H[key] and os.path.exists(fn) and os.path.getsize(fn) > 500:
                    continue
                todo.append((key, fn, spoken))
        for sl, nome in (NOMES.items() if SET.get('nomes') else []):
            key = f"{v['id']}/n-{sl}"
            fn = os.path.join(OUT, key + '.mp3')
            spoken = norm_tts(nome + ',', v['eng'])
            H[key] = h10(spoken)
            if same_cfg and (old.get('h') or {}).get(key) == H[key] and os.path.exists(fn) and os.path.getsize(fn) > 500:
                continue
            todo.append((key, fn, spoken))
        if not todo:
            vozes.append(ent); continue
        m = motor(v['eng'])
        if v['eng'] in ('kokoro', 'piper') and not m:
            print(f"  {v['id']}: motor {v['eng']} indisponível; mantenho os arquivos antigos")
            vozes.append(ov or ent); continue
        if v['eng'] == 'piper':
            try:
                ent['voice'] = 'pt-BR-piper-' + m.prepare(v)
            except Exception as e:
                print(f"  {v['id']}: piper falhou ao preparar ({e!r}); mantenho os arquivos antigos")
                vozes.append(ov or ent); continue
        if v['eng'] == 'kokoro':
            try:
                m.voice(v['mix'])
            except Exception as e:
                print(f"  {v['id']}: kokoro falhou ao preparar ({e!r}); mantenho os arquivos antigos")
                vozes.append(ov or ent); continue
        print(f"  {v['id']} ({v['eng']}): {len(todo)} falas", flush=True)
        ok_v, fail_v = 0, []

        async def one(key, fn, text):
            nonlocal ok_v
            for t in range(3 if v['eng'] in ('kokoro', 'piper') else 6):
                try:
                    with tempfile.TemporaryDirectory() as td:
                        raw = os.path.join(td, 'a.wav' if v['eng'] in ('kokoro', 'piper') else 'a.mp3')
                        if v['eng'] == 'edge':
                            async with sem:
                                await edge_say(text, v, raw)
                        elif v['eng'] == 'gtts':
                            async with sem:
                                await asyncio.to_thread(gtts_say, text, v, raw)
                        else:
                            m.say(text, v, raw)
                        to_mp3(raw, fn, v.get('tempo', 1.0), v.get('color', ''))
                    if os.path.getsize(fn) > 500:
                        ok_v += 1
                        GRAV.add(key)
                        return
                except Exception as e:
                    print('    tentativa', t + 1, key, repr(e)[:200])
                await asyncio.sleep(0.5 if v['eng'] in ('kokoro', 'piper') else 1.5 * (t + 1))
            fail_v.append(key)

        if v['eng'] in ('kokoro', 'piper'):
            for x in todo:
                await one(*x)
        else:
            await asyncio.gather(*[one(*x) for x in todo])
        if not ok_v and ov:  # o motor não gerou nada: fica a voz antiga inteira
            print(f"  {v['id']}: nada gerado; mantenho a voz antiga")
            for k in list(H):
                if k.startswith(v['id'] + '/') and (old.get('h') or {}).get(k):
                    H[k] = old['h'][k]
            vozes.append(ov); continue
        feitos += ok_v
        falta += fail_v
        vozes.append(ent)
    if old.get('trim') != TRIM_REV:  # corta o silêncio dos arquivos que não foram gravados de novo nesta rodada
        n = 0
        for key in H:
            fn = os.path.join(OUT, key + '.mp3')
            if key not in GRAV and os.path.exists(fn):
                try:
                    trim_file(fn); n += 1
                except Exception as e:
                    print('    corte falhou', key, repr(e)[:120])
        print(f"[{SET['nm']}] silêncio cortado em {n} arquivos", flush=True)
        feitos += n
    man = {'v': 2, 'vozes': vozes, 'falas': F, 'falta': sorted(falta), 'h': H, 'trim': TRIM_REV}
    if SET.get('nomes'):
        man['nomes'] = NOMES
    if old.get('spr') and not feitos:
        man['spr'] = old['spr']
    json.dump(man, open(os.path.join(OUT, SET['man']), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"[{SET['nm']}] gerados: {feitos} · faltando: {len(falta)}", ', '.join(falta[:30]))
    if erro_motor:
        print('motores com erro:', erro_motor)
    return feitos


def sprites(SET):
    """Junta as falas de cada voz num arquivo só (audio/vozes/spr-<voz>.mp3 ou spr18-<voz>.mp3), com início e duração de cada fala no manifesto."""
    fm = os.path.join(OUT, SET['man'])
    if not os.path.exists(fm):
        return
    man = json.load(open(fm, encoding='utf-8'))
    GAP = 0.25
    man['spr'] = {}
    for v in man['vozes']:
        pcm, pos, mp = b'', 0.0, {}
        for kind, L in man['falas'].items():
          for i in range(len(L)):
            for suf in (('', '-f') if GV.search(L[i]) else ('',)):
                f = f"{kind}-{i + 1:02d}{suf}"
                fn = os.path.join(OUT, v['id'], SET['px'] + f + '.mp3')
                if not os.path.exists(fn):
                    continue
                raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', fn, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
                d = len(raw) / 2 / SR
                mp[f] = [round(pos, 3), round(d, 3)]
                pcm += raw + b'\x00\x00' * int(GAP * SR)
                pos += d + GAP
        for sl in (man.get('nomes') or {}):
            f = 'n-' + sl
            fn = os.path.join(OUT, v['id'], f + '.mp3')
            if not os.path.exists(fn):
                continue
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', fn, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
            d = len(raw) / 2 / SR
            mp[f] = [round(pos, 3), round(d, 3)]
            pcm += raw + b'\x00\x00' * int(GAP * SR)
            pos += d + GAP
        out = os.path.join(OUT, f"{SET['spr']}{v['id']}.mp3")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ac', '1', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '40k', out], input=pcm, check=True)
        man['spr'][v['id']] = {'f': f"audio/vozes/{SET['spr']}{v['id']}.mp3", 'm': mp}
    json.dump(man, open(fm, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"sprites {SET['nm']}:", {k: len(x['m']) for k, x in man['spr'].items()})


if __name__ == '__main__':
    for SET in SETS:
        if not SET['src']():
            continue
        novos = 0 if '--sprites' in sys.argv else asyncio.run(main(SET))
        faltam = not all(os.path.exists(os.path.join(OUT, f"{SET['spr']}{v['id']}.mp3")) for v in VOZES)
        if '--sprites' in sys.argv or novos or faltam:
            sprites(SET)
