// NBA no bolso - coleta de dados da ESPN (gratuita, sem chave).
// Usado pela GitHub Action (scripts/atualizar-dados.mjs) e pode ser testado no navegador.
// Saída: o objeto gravado em data/nba.json (formato descrito em docs/DOCUMENTACAO-TECNICA.md).

export const TEAMS = 'ATL BOS BKN CHA CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHX POR SAC SAS TOR UTA WAS'.split(' ');
const TSET = new Set(TEAMS);
const AB = { GS: 'GSW', NY: 'NYK', SA: 'SAS', NO: 'NOP', UTAH: 'UTA', UTH: 'UTA', WSH: 'WAS', PHO: 'PHX', BRK: 'BKN', CHO: 'CHA' };
const ab = x => AB[x] || x;
const SB = 'https://site.api.espn.com/apis/site/v2/sports/basketball/nba';
const STATS = 'https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/statistics/byathlete?region=us&lang=en&contentorigin=espn&page=1';
const ET = 'America/New_York', BR = 'America/Sao_Paulo';

const fmtD = (ms, tz) => new Intl.DateTimeFormat('en-CA', { timeZone: tz, year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date(ms));
const fmtT = ms => new Intl.DateTimeFormat('pt-BR', { timeZone: BR, hour: '2-digit', minute: '2-digit', hour12: false }).format(new Date(ms));
const addD = (d, n) => { const x = new Date(d + 'T12:00:00Z'); x.setUTCDate(x.getUTCDate() + n); return x.toISOString().slice(0, 10); };
const r1 = v => Math.round(v * 10) / 10;
const REV = 3; // versão do formato/lógica de data/nba.json (3: horários de início em tips)

const LCAT = [
  ['Pontos', 'offensive.avgPoints', 'offensive', 'avgPoints', 0],
  ['Rebotes', 'general.avgRebounds', 'general', 'avgRebounds', 0],
  ['Assistências', 'offensive.avgAssists', 'offensive', 'avgAssists', 0],
  ['Roubos', 'defensive.avgSteals', 'defensive', 'avgSteals', 0],
  ['Tocos', 'defensive.avgBlocks', 'defensive', 'avgBlocks', 0],
  ['Bolas de 3', 'offensive.threePointFieldGoalsMade', 'offensive', 'threePointFieldGoalsMade', 1],
];

// prev: o data/nba.json anterior (ou null). getJson(url) -> objeto ou null.
export async function coletar(prev, getJson, opts = {}) {
  const now = opts.now || Date.now();
  const seasonStart = opts.seasonStart || (prev && prev.temporadaInicio) || '2026-10-20';
  const out = {
    v: 1,
    rev: REV,
    temporada: opts.season || (prev && prev.temporada) || '2026-27',
    temporadaInicio: seasonStart,
    games: prev && Array.isArray(prev.games) ? prev.games.slice() : [],
    cest: prev && prev.cest ? { ...prev.cest } : {},
    // horário de início de cada jogo da temporada: 'AAAA-MM-DD|VIS-MAN' (data dos EUA) -> milissegundos. Usado na regra "um jogo de cada vez" do Assisti.
    tips: prev && prev.tips ? { ...prev.tips } : {},
    east: prev ? prev.east : null, west: prev ? prev.west : null,
    lead: prev ? prev.lead : null, week: prev ? prev.week : null,
    elenco: prev ? prev.elenco : '',
    fontes: 'ESPN (site.api.espn.com e site.web.api.espn.com), API pública e não oficial',
  };
  const log = opts.log || (() => {});
  const todayET = fmtD(now, ET);

  // 1) Jogos encerrados (temporada regular): busca a partir de 3 dias antes do último jogo guardado.
  const have = new Set(out.games.map(g => g[0] + '|' + g[1] + '|' + g[3]));
  const lastDay = out.games.length ? out.games.map(g => g[0]).sort().pop() : null;
  // Uma vez por dia, na rodada das 08:00 de Brasília (11h UTC), e quando o formato muda, relê a temporada inteira, para corrigir qualquer falha anterior.
  const full = !prev || (prev.rev || 0) < REV || new Date(now).getUTCHours() === 11 || opts.full;
  let from = (lastDay && !full) ? addD(lastDay, -3) : seasonStart;
  if (from < seasonStart) from = seasonStart;
  const days = [];
  for (let d = from; d <= addD(todayET, 7); d = addD(d, 1)) days.push(d);
  const board = {};
  for (const d of days) {
    const j = await getJson(SB + '/scoreboard?dates=' + d.replace(/-/g, ''));
    if (!j) { log('placar falhou: ' + d); continue; }
    board[d] = (j.events || []).map(ev => {
      const c = ev.competitions && ev.competitions[0]; if (!c) return null;
      const H = (c.competitors || []).find(x => x.homeAway === 'home'), A = (c.competitors || []).find(x => x.homeAway === 'away');
      if (!H || !A) return null;
      const a = ab(A.team.abbreviation), h = ab(H.team.abbreviation); if (!TSET.has(a) || !TSET.has(h)) return null;
      const st = ev.status || c.status || {}, ty = st.type || {};
      const n = Math.max((A.linescores || []).length, (H.linescores || []).length, +st.period || 0);
      return {
        id: String(ev.id), ms: Date.parse(ev.date), a, h, as: +A.score || 0, hs: +H.score || 0, n,
        // Validador de jogo finalizado (2026.12.23.2): só conta com fim confirmado pela ESPN (post + completed, sem adiado/cancelado),
        // placar válido (os dois acima de 0 e diferentes) e pelo menos 90 min depois do início.
        post: ty.state === 'post' && ty.completed === true && !/POSTPON|CANCEL|SUSPEND|DELAY|FORFEIT/i.test(ty.name || '')
          && (+A.score || 0) > 0 && (+H.score || 0) > 0 && (+A.score || 0) !== (+H.score || 0)
          && Date.parse(ev.date) + 90 * 60000 <= Date.now(),
        reg: !ev.season || ev.season.type === 2,
        cup: (c.notes || []).some(x => /cup/i.test(x.headline || '') && /championship|(^|\W)final(\W|$)/i.test(x.headline || '')), // só a final da Copa NBA não conta (quartas e semis contam)
      };
    }).filter(Boolean);
  }
  for (const d of Object.keys(board)) for (const ev of board[d]) if (ev.ms) out.tips[d + '|' + ev.a + '-' + ev.h] = ev.ms;
  let added = 0;
  for (const d of Object.keys(board)) {
    for (const ev of board[d]) {
      if (!ev.post || !ev.reg || ev.cup || d > todayET) continue;
      const k = d + '|' + ev.a + '|' + ev.h; if (have.has(k)) continue;
      out.games.push([d, ev.a, ev.as, ev.h, ev.hs].concat(ev.n > 4 ? [ev.n === 5 ? 'OT' : (ev.n - 4) + 'OT'] : []));
      have.add(k); added++;
    }
  }
  out.games.sort((x, y) => x[0] < y[0] ? -1 : x[0] > y[0] ? 1 : 0);
  log('jogos novos: ' + added + ' (total ' + out.games.length + ')');

  // 2) Cestinhas dos últimos dias (top 10 de cada dia, pelo box score de cada jogo).
  const cestDays = Object.keys(board).filter(d => d <= todayET && d >= addD(todayET, -3)).sort();
  for (const d of cestDays) {
    const evs = board[d].filter(ev => ev.post && ev.reg);
    if (!evs.length) continue;
    if (out.cest[d] && !out.cest[d].p && out.cest[d].n === evs.length) continue;
    const L = []; let okN = 0;
    for (const ev of evs) {
      const s = await getJson(SB + '/summary?event=' + ev.id);
      const teams = s && s.boxscore && s.boxscore.players; if (!teams) continue; okN++;
      for (const tm of teams) {
        const t = ab(tm.team && tm.team.abbreviation), o = t === ev.a ? ev.h : ev.a;
        const st = tm.statistics && tm.statistics[0]; if (!st) continue;
        const keys = (st.keys || st.names || []).map(x => String(x).toLowerCase());
        const iP = keys.findIndex(x => x === 'points' || x === 'pts'), iR = keys.findIndex(x => x === 'rebounds' || x === 'reb'), iA = keys.findIndex(x => x === 'assists' || x === 'ast');
        for (const p of st.athletes || []) {
          const v = p.stats || []; if (iP < 0 || !v.length) continue;
          const pts = +v[iP]; if (!isFinite(pts)) continue;
          L.push([p.athlete.displayName, t, o, pts, iR >= 0 ? +v[iR] || 0 : null, iA >= 0 ? +v[iA] || 0 : null]);
        }
      }
    }
    if (L.length) {
      out.cest[d] = { l: L.sort((x, y) => y[3] - x[3]).slice(0, 10), n: okN };
      if (okN < evs.length) out.cest[d].p = 1;
    }
  }
  for (const d of Object.keys(out.cest).sort().slice(0, -14)) delete out.cest[d];

  // 3) Agenda dos próximos 8 dias (horário de Brasília).
  const fut = [];
  for (let i = 0; i <= 7; i++) {
    const d = addD(todayET, i);
    for (const ev of board[d] || []) fut.push({ ms: ev.ms, w: [d, fmtT(ev.ms), ev.a, ev.h].concat(fmtD(ev.ms, BR) !== d ? [1] : []) });
  }
  if (fut.length) out.week = fut.sort((x, y) => x.w[0] < y.w[0] ? -1 : x.w[0] > y.w[0] ? 1 : x.ms - y.ms).map(x => x.w);

  // 4) Classificação.
  const sj = await getJson('https://site.api.espn.com/apis/v2/sports/basketball/nba/standings');
  if (sj) {
    for (const ch of sj.children || []) {
      const east = /east/i.test(ch.name || '');
      const rows = ((ch.standings && ch.standings.entries) || []).map(en => {
        const S = {}; (en.stats || []).forEach(s => { S[s.name] = s; if (s.type) S[s.type] = s; });
        const dv = n => (S[n] && S[n].displayValue) || '';
        const gb = dv('gamesBehind');
        return { seed: +(S.playoffSeed && S.playoffSeed.value) || 99, row: [ab(en.team.abbreviation), +dv('wins') || 0, +dv('losses') || 0, dv('winPercent').replace(/^0(?=\.)/, ''), (!gb || gb === '0' || gb === '0.0') ? '-' : gb, dv('home'), dv('road'), +dv('avgPointsFor') || 0, +dv('avgPointsAgainst') || 0, dv('streak'), dv('lasttengames')] };
      }).filter(x => TSET.has(x.row[0])).sort((x, y) => x.seed - y.seed).map(x => x.row);
      if (rows.length === 15) out[east ? 'east' : 'west'] = rows;
    }
  }

  // 5) Líderes (top 5) e elenco com números da temporada.
  const lead = {};
  for (const [cat, sort, grp, field, tot] of LCAT) {
    const j = await getJson(STATS + '&isqualified=true&limit=5&sort=' + sort + ':desc');
    const gi = j && (j.categories || []).find(c => c.name === grp), fi = gi && gi.names ? gi.names.indexOf(field) : -1;
    if (fi < 0) continue;
    const l = (j.athletes || []).map(x => {
      const cv = (x.categories || []).find(c => c.name === grp), v = cv && cv.values ? +cv.values[fi] : NaN;
      return [x.athlete.displayName, ab(x.athlete.teamShortName || ''), tot ? Math.round(v) : r1(v)];
    }).filter(p => TSET.has(p[1]) && isFinite(p[2]));
    if (l.length >= 3) lead[cat] = l.slice(0, 5);
  }
  if (Object.keys(lead).length) out.lead = lead;

  const ej = await getJson(STATS + '&isqualified=false&limit=1000&sort=offensive.avgPoints:desc');
  if (ej && ej.athletes) {
    const ix = (c, n) => { const x = (ej.categories || []).find(q => q.name === c); return x ? x.names.indexOf(n) : -1; };
    const val = (a, c, n) => { const x = (a.categories || []).find(q => q.name === c), i = ix(c, n); return x && i >= 0 ? +x.values[i] || 0 : 0; };
    const lines = [];
    for (const a of ej.athletes) {
      const t = ab(a.athlete.teamShortName || ''); if (!TSET.has(t)) continue;
      const gp = val(a, 'general', 'gamesPlayed'); if (!gp) continue;
      const nm = String(a.athlete.displayName || '').replace(/[|\n`]/g, ' ');
      lines.push([nm, t, a.athlete.position ? a.athlete.position.abbreviation : '', gp, r1(val(a, 'offensive', 'avgPoints')), val(a, 'offensive', 'points'), r1(val(a, 'general', 'avgRebounds')), r1(val(a, 'offensive', 'avgAssists'))].join('|'));
    }
    if (lines.length > 200) out.elenco = lines.join('\n');
  }

  out.atualizadoEm = new Date(now).toISOString();
  out.atualizado = new Intl.DateTimeFormat('pt-BR', { timeZone: BR, day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' }).format(new Date(now));
  return out;
}

// Compara ignorando os carimbos de hora (para não gravar quando nada mudou).
export function mudou(a, b) {
  const s = o => JSON.stringify({ ...(o || {}), atualizadoEm: 0, atualizado: 0 });
  return s(a) !== s(b);
}
