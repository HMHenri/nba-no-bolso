// NBA no bolso - histórico por temporada dos jogadores atuais (ESPN, grátis, sem chave).
// Roda na GitHub Action "Atualizar histórico dos jogadores" (uma vez por dia) e grava data/historico.json.
// Usado pela tela Comparar: "Comparação da temporada" (Temporada X vs. Temporada Y) e "Pontos totais" (carreira).
//
// Formato de data/historico.json:
// { v:1, temporada:2027, atualizado:'dd/mm/aaaa hh:mm', campos:[...], p:{ <chave do nome>: { id, n, s:[linha, ...] } } }
// Cada linha (temporada regular, totais da temporada, números inteiros):
// [ano, times, jogos, minutos, pontos, rebotes, assistencias, roubos, tocos, erros,
//  cestas, tentativas, cestas3, tentativas3, lances, tentativasLL, duplosDuplos, triplosDuplos]
// ano = ano em que a temporada termina (2027 = 2026-27). times = 'HOU' ou 'HOU/PHI' (trocado no meio da temporada, o último é o atual).
import fs from 'node:fs';

const FILE = 'data/historico.json';
const AB = { GS: 'GSW', NY: 'NYK', SA: 'SAS', NO: 'NOP', UTAH: 'UTA', UTH: 'UTA', WSH: 'WAS', PHO: 'PHX', BRK: 'BKN', CHO: 'CHA', NJ: 'BKN', SEA: 'OKC', NOH: 'NOP', NOK: 'NOP', VAN: 'MEM', CHH: 'CHA' };
const ab = x => AB[x] || x;
const LIST = 'https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/statistics/byathlete?region=us&lang=en&contentorigin=espn&isqualified=false&page=1&limit=1000&sort=offensive.avgPoints:desc';
const ATH = id => 'https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/' + id + '/stats?region=us&lang=en&contentorigin=espn';
export const CAMPOS = ['ano', 'times', 'jogos', 'minutos', 'pontos', 'rebotes', 'assistencias', 'roubos', 'tocos', 'erros', 'cestas', 'tentativas', 'cestas3', 'tentativas3', 'lances', 'tentativasLL', 'duplosDuplos', 'triplosDuplos'];
export const nkey = n => String(n || '').normalize('NFD').replace(/[^a-z0-9]/gi, '').toLowerCase();
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function getJson(url) {
  for (let i = 0; i < 3; i++) {
    try {
      const r = await fetch(url, { headers: { 'user-agent': 'nba-no-bolso (github.com/HMHenri/nba-no-bolso)' } });
      if (r.ok) return await r.json();
      if (r.status === 404 || r.status === 400) return null;
    } catch (e) { /* tenta de novo */ }
    await sleep(1500 * (i + 1));
  }
  return null;
}

// Transforma a resposta de /athletes/<id>/stats nas linhas acima (mesma lógica do histParse no index.html).
export function parseAthlete(j) {
  if (!j || !j.categories) return [];
  const cat = n => j.categories.find(c => c.name === n);
  const av = cat('averages'), to = cat('totals'), mi = cat('miscellaneous');
  if (!av || !to) return [];
  const tid = {}; Object.values(j.teams || {}).forEach(t => { if (t && t.id) tid[t.id] = ab(t.abbreviation || ''); });
  const ix = (c, n) => c && c.names ? c.names.indexOf(n) : -1;
  const num = v => { const x = parseFloat(String(v || '0').replace(',', '')); return isFinite(x) ? x : 0; };
  const pair = v => String(v || '0-0').split('-').map(num);
  const by = {};
  const put = (c, key) => (c.statistics || []).forEach(s => {
    const y = s.season && s.season.year; if (!y) return;
    const b = by[y] = by[y] || { rows: [] };
    let r = b.rows.find(q => q.t === (s.teamId || null)); if (!r) { r = { t: s.teamId || null }; b.rows.push(r); }
    r[key] = s.stats;
  });
  put(av, 'a'); put(to, 'o'); if (mi) put(mi, 'm');
  const out = [];
  Object.keys(by).map(Number).sort((a, b) => a - b).forEach(y => {
    const rows = by[y].rows, teams = rows.filter(r => r.t).map(r => tid[r.t] || '').filter(Boolean);
    const r = rows.find(q => !q.t) || rows[rows.length - 1]; // sem time = soma da temporada (jogador trocado)
    if (!r || !r.a || !r.o) return;
    const A = k => num(r.a[ix(av, k)]), O = k => num(r.o[ix(to, k)]), P = k => pair(r.o[ix(to, k)]), M = k => (r.m && mi ? num(r.m[ix(mi, k)]) : 0);
    const gp = A('gamesPlayed'); if (!gp) return;
    const fg = P('fieldGoalsMade-fieldGoalsAttempted'), t3 = P('threePointFieldGoalsMade-threePointFieldGoalsAttempted'), ft = P('freeThrowsMade-freeThrowsAttempted');
    out.push([y, [...new Set(teams)].join('/'), gp, Math.round(A('avgMinutes') * gp), O('points'), O('totalRebounds'), O('assists'), O('steals'), O('blocks'), O('turnovers'),
      fg[0], fg[1], t3[0], t3[1], ft[0], ft[1], M('doubleDouble'), M('tripleDouble')]);
  });
  return out;
}


// ===== Nacionalidade (bandeira das cartas): cidadania da ESPN, senão o país de nascimento =====
const ATHI = id => 'https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/' + id + '?region=us&lang=en&contentorigin=espn';
const US_ST = new Set('AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC'.split(' '));
const CA_PR = new Set('ON BC QC PQ AB MB NS SK NB NL PE NT YT NU'.split(' '));
const AU_ST = new Set('VIC NSW QLD WA WAS SA TAS ACT NT'.split(' '));
// casos que a ESPN deixa sem dado ou ambíguos (chave = nome sem acento/espaço)
const NAT_FIX = { kyrieirving: 'us', buddyhield: 'bs', matasbuzelis: 'us', joshgiddey: 'au', dysondaniels: 'au', tyreseproctor: 'au', dominickbarlow: 'us', karlomatkovic: 'hr', nikolajovic: 'rs', oliviermaxenceprosper: 'ca', nikolatopic: 'rs', joshgreen: 'au', bensaraf: 'il', bogoljubmarkovic: 'rs', roccozikarsky: 'au', johnnyfurphy: 'au', duopreath: 'ss' };
export const PAIS = {
  'usa': 'us', 'united states': 'us', 'united states of america': 'us', 'canada': 'ca', 'france': 'fr', 'australia': 'au', 'serbia': 'rs', 'slovenia': 'si', 'greece': 'gr', 'germany': 'de',
  'spain': 'es', 'croatia': 'hr', 'lithuania': 'lt', 'latvia': 'lv', 'italy': 'it', 'turkey': 'tr', 'türkiye': 'tr', 'nigeria': 'ng', 'cameroon': 'cm', 'south sudan': 'ss', 'sudan': 'sd',
  'senegal': 'sn', 'democratic republic of the congo': 'cd', 'dr congo': 'cd', 'congo': 'cg', 'democratic republic of congo': 'cd', 'bosnia & herzegovina': 'ba', 'republic of the congo': 'cg', 'brazil': 'br', 'argentina': 'ar', 'dominican republic': 'do',
  'puerto rico': 'pr', 'mexico': 'mx', 'bahamas': 'bs', 'the bahamas': 'bs', 'jamaica': 'jm', 'japan': 'jp', 'china': 'cn', 'israel': 'il', 'georgia': 'ge', 'montenegro': 'me',
  'bosnia and herzegovina': 'ba', 'bosnia': 'ba', 'ukraine': 'ua', 'russia': 'ru', 'czech republic': 'cz', 'czechia': 'cz', 'poland': 'pl', 'finland': 'fi', 'sweden': 'se', 'norway': 'no',
  'denmark': 'dk', 'netherlands': 'nl', 'the netherlands': 'nl', 'belgium': 'be', 'switzerland': 'ch', 'austria': 'at', 'united kingdom': 'gb', 'great britain': 'gb', 'england': 'gb-eng',
  'scotland': 'gb-sct', 'new zealand': 'nz', 'philippines': 'ph', 'venezuela': 've', 'saint lucia': 'lc', 'st. lucia': 'lc', 'haiti': 'ht', 'egypt': 'eg', 'mali': 'ml', 'guinea': 'gn',
  'cape verde': 'cv', 'cabo verde': 'cv', 'angola': 'ao', 'gabon': 'ga', "cote d'ivoire": 'ci', 'ivory coast': 'ci', 'ghana': 'gh', 'kenya': 'ke', 'uganda': 'ug', 'tanzania': 'tz', 'tunisia': 'tn',
  'morocco': 'ma', 'algeria': 'dz', 'uruguay': 'uy', 'colombia': 'co', 'panama': 'pa', 'u.s. virgin islands': 'vi', 'us virgin islands': 'vi', 'virgin islands': 'vi', 'portugal': 'pt', 'estonia': 'ee',
  'iceland': 'is', 'ireland': 'ie', 'north macedonia': 'mk', 'macedonia': 'mk', 'bulgaria': 'bg', 'romania': 'ro', 'belarus': 'by', 'kazakhstan': 'kz', 'hungary': 'hu', 'slovakia': 'sk', 'taiwan': 'tw',
  'south korea': 'kr', 'korea': 'kr', 'india': 'in', 'lebanon': 'lb', 'iran': 'ir', 'cuba': 'cu', 'trinidad and tobago': 'tt', 'barbados': 'bb', 'saint vincent and the grenadines': 'vc',
  'guinea-bissau': 'gw', 'burkina faso': 'bf', 'chad': 'td', 'central african republic': 'cf', 'niger': 'ne', 'mozambique': 'mz', 'zimbabwe': 'zw', 'south africa': 'za', 'eswatini': 'sz',
  'eritrea': 'er', 'ethiopia': 'et', 'gambia': 'gm', 'sierra leone': 'sl', 'liberia': 'lr', 'benin': 'bj', 'togo': 'tg', 'madagascar': 'mg', 'costa rica': 'cr', 'guatemala': 'gt', 'honduras': 'hn',
  'el salvador': 'sv', 'nicaragua': 'ni', 'bolivia': 'bo', 'chile': 'cl', 'peru': 'pe', 'ecuador': 'ec', 'paraguay': 'py', 'yugoslavia': 'rs', 'west germany': 'de', 'soviet union': 'ru', 'ussr': 'ru'
};
export function natOf(a) {
  if (!a) return '';
  const c = String(a.citizenship || '').trim().toLowerCase();
  if (c && PAIS[c]) return PAIS[c];
  const bp = String(a.displayBirthPlace || '').split(',').map(x => x.trim()).filter(Boolean);
  if (!bp.length) return '';
  const last = bp[bp.length - 1];
  if (US_ST.has(last.toUpperCase()) && last.length === 2) return 'us';
  if (CA_PR.has(last.toUpperCase()) && last.length === 2) return 'ca';
  if (AU_ST.has(last.toUpperCase())) return 'au';
  return PAIS[last.toLowerCase()] || '';
}

async function main() {
  let prev = null; try { prev = JSON.parse(fs.readFileSync(FILE, 'utf8')); } catch (e) { }
  const L = await getJson(LIST);
  const ath = (L && L.athletes || []).map(a => a.athlete).filter(a => a && a.id && a.displayName);
  if (ath.length < 200) { console.error('Lista de jogadores incompleta (' + ath.length + '). Nada gravado.'); process.exit(prev ? 0 : 1); }
  const p = {}; let ok = 0, falhou = 0, i = 0;
  const work = async () => {
    while (i < ath.length) {
      const a = ath[i++]; const j = await getJson(ATH(a.id)); const s = parseAthlete(j);
      const k = nkey(a.displayName), old = prev && prev.p && prev.p[k];
      // nacionalidade: busca uma vez (fica guardada); tenta de novo para quem ainda não tem
      let c = NAT_FIX[k] || (old && old.c);
      if (!c) { const bio = await getJson(ATHI(a.id)); c = natOf(bio && (bio.athlete || bio)); }
      if (s.length) { p[k] = { id: String(a.id), n: a.displayName, s }; if (c) p[k].c = c; ok++; }
      else { falhou++; if (old) p[k] = old; }
      await sleep(120);
    }
  };
  await Promise.all(Array.from({ length: 6 }, work));
  console.log('Jogadores com histórico: ' + ok + ' · sem resposta: ' + falhou);
  if (ok < ath.length * 0.7) { console.error('Muitas falhas na ESPN. Nada gravado.'); process.exit(prev ? 0 : 1); }
  const anos = Object.values(p).flatMap(x => x.s.map(r => r[0]));
  const out = { v: 1, temporada: Math.max(...anos), campos: CAMPOS, p };
  const sem = o => JSON.stringify([o.v, o.temporada, o.campos, o.p]);
  if (prev && sem(prev) === sem(out)) { console.log('Nada mudou.'); return; }
  const now = new Date();
  out.atualizadoEm = now.toISOString();
  out.atualizado = new Intl.DateTimeFormat('pt-BR', { timeZone: 'America/Sao_Paulo', day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' }).format(now);
  fs.mkdirSync('data', { recursive: true });
  fs.writeFileSync(FILE, JSON.stringify(out));
  console.log('Gravado ' + FILE + ' (' + Math.round(fs.statSync(FILE).size / 1024) + ' KB).');
}

if (process.argv[1] && process.argv[1].endsWith('historico.mjs')) main();
