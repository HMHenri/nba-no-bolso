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

async function main() {
  let prev = null; try { prev = JSON.parse(fs.readFileSync(FILE, 'utf8')); } catch (e) { }
  const L = await getJson(LIST);
  const ath = (L && L.athletes || []).map(a => a.athlete).filter(a => a && a.id && a.displayName);
  if (ath.length < 200) { console.error('Lista de jogadores incompleta (' + ath.length + '). Nada gravado.'); process.exit(prev ? 0 : 1); }
  const p = {}; let ok = 0, falhou = 0, i = 0;
  const work = async () => {
    while (i < ath.length) {
      const a = ath[i++]; const j = await getJson(ATH(a.id)); const s = parseAthlete(j);
      const k = nkey(a.displayName);
      if (s.length) { p[k] = { id: String(a.id), n: a.displayName, s }; ok++; }
      else { falhou++; if (prev && prev.p && prev.p[k]) p[k] = prev.p[k]; }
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
