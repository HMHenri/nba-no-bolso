// NBA no bolso - todos os jogadores que já atuaram na NBA (desde 1946-47), com os totais da carreira e os times.
// Fonte: dados da Basketball-Reference organizados em CSV no repositório público
// github.com/sumitrodatta/bball-reference-datasets (arquivo Data/Player Totals.csv).
// Roda na GitHub Action "Atualizar histórico dos jogadores" e grava data/todos-jogadores.json.
// Usado na tela Comparar › Pontos totais › "Todos os jogadores existentes? Sim".
//
// Formato: { v:1, ate:<última temporada no arquivo>, fonte, campos:[...], p:{ <id da Basketball-Reference>: [ ... ] } }
// Cada jogador: [nome, posição, times (siglas atuais, na ordem em que jogou, ex. 'CHI/WAS'), primeira temporada, última temporada,
//   temporadas, jogos, minutos, pontos, rebotes, assistências, roubos, tocos, erros, cestas, tentativas, cestas3, tentativas3,
//   lances, tentativasLL, triplosDuplos, incompletos]
// incompletos (bits): 1 minutos, 2 roubos, 4 tocos, 8 erros — a NBA não registrava esses números nos primeiros anos.
// Temporada = ano em que termina (1985 = 1984-85). Só ligas NBA e BAA (a ABA fica de fora). Times que não existem mais ficam de fora da lista de times.
import fs from 'node:fs';

const URL = 'https://raw.githubusercontent.com/sumitrodatta/bball-reference-datasets/master/Data/Player%20Totals.csv';
const FILE = 'data/todos-jogadores.json';
// sigla antiga na Basketball-Reference -> franquia atual
export const FRANQ = {
  ATL: 'ATL', STL: 'ATL', MLH: 'ATL', TRI: 'ATL', BOS: 'BOS', BRK: 'BKN', NJN: 'BKN', NYN: 'BKN', CHO: 'CHA', CHA: 'CHA', CHH: 'CHA',
  CHI: 'CHI', CLE: 'CLE', DAL: 'DAL', DEN: 'DEN', DET: 'DET', FTW: 'DET', GSW: 'GSW', SFW: 'GSW', PHW: 'GSW', HOU: 'HOU', SDR: 'HOU',
  IND: 'IND', LAC: 'LAC', SDC: 'LAC', BUF: 'LAC', LAL: 'LAL', MNL: 'LAL', MEM: 'MEM', VAN: 'MEM', MIA: 'MIA', MIL: 'MIL', MIN: 'MIN',
  NOP: 'NOP', NOH: 'NOP', NOK: 'NOP', NYK: 'NYK', OKC: 'OKC', SEA: 'OKC', ORL: 'ORL', PHI: 'PHI', SYR: 'PHI', PHO: 'PHX', POR: 'POR',
  SAC: 'SAC', KCK: 'SAC', KCO: 'SAC', CIN: 'SAC', ROC: 'SAC', SAS: 'SAS', TOR: 'TOR', UTA: 'UTA', NOJ: 'UTA',
  WAS: 'WAS', WSB: 'WAS', CAP: 'WAS', BAL: 'WAS', CHZ: 'WAS', CHP: 'WAS'
};
export const CAMPOS = ['nome', 'posicao', 'times', 'primeira', 'ultima', 'temporadas', 'jogos', 'minutos', 'pontos', 'rebotes', 'assistencias', 'roubos', 'tocos', 'erros', 'cestas', 'tentativas', 'cestas3', 'tentativas3', 'lances', 'tentativasLL', 'triplosDuplos', 'incompletos'];

function parseCSV(txt) {
  const rows = []; let row = [], f = '', q = false;
  for (let i = 0; i < txt.length; i++) {
    const c = txt[i];
    if (q) { if (c === '"') { if (txt[i + 1] === '"') { f += '"'; i++; } else q = false; } else f += c; continue; }
    if (c === '"') q = true; else if (c === ',') { row.push(f); f = ''; } else if (c === '\n') { row.push(f); rows.push(row); row = []; f = ''; } else if (c !== '\r') f += c;
  }
  if (f || row.length) { row.push(f); rows.push(row); }
  const h = rows.shift();
  return rows.filter(r => r.length === h.length).map(r => Object.fromEntries(h.map((k, i) => [k, r[i]])));
}

export function montar(csv) {
  const R = parseCSV(csv).filter(x => x.lg === 'NBA' || x.lg === 'BAA');
  const P = {}; let ate = 0;
  const na = v => v === '' || v === 'NA';
  const n = v => na(v) ? 0 : Math.round(+v) || 0;
  R.sort((a, b) => +a.season - +b.season);
  for (const x of R) {
    const y = +x.season; if (y > ate) ate = y;
    const p = P[x.player_id] = P[x.player_id] || { n: x.player, pos: '', t: [], ys: new Set(), s: new Array(15).fill(0), inc: 0 };
    p.ys.add(y); if (x.pos) p.pos = x.pos; p.n = x.player;
    if (/^\dTM$|^TOT$/.test(x.team)) continue; // linha de soma de quem foi trocado: os times já vêm separados
    const fr = FRANQ[x.team]; if (fr && !p.t.includes(fr)) p.t.push(fr);
    const v = [x.g, x.mp, x.pts, x.trb, x.ast, x.stl, x.blk, x.tov, x.fg, x.fga, x.x3p, x.x3pa, x.ft, x.fta, x.trp_dbl];
    v.forEach((q, i) => p.s[i] += n(q));
    if (na(x.mp)) p.inc |= 1; if (na(x.stl)) p.inc |= 2; if (na(x.blk)) p.inc |= 4; if (na(x.tov)) p.inc |= 8;
  }
  const out = {};
  for (const [id, p] of Object.entries(P)) {
    if (!p.t.length || !p.s[0]) continue;
    const ys = [...p.ys];
    out[id] = [p.n, p.pos.split('-')[0], p.t.join('/'), Math.min(...ys), Math.max(...ys), ys.length, ...p.s, p.inc];
  }
  return { v: 1, ate, fonte: 'Basketball-Reference (github.com/sumitrodatta/bball-reference-datasets)', campos: CAMPOS, p: out };
}

async function main() {
  const local = process.argv[2];
  let csv = '';
  if (local) csv = fs.readFileSync(local, 'utf8');
  else {
    for (let i = 0; i < 3 && !csv; i++) {
      try { const r = await fetch(URL); if (r.ok) csv = await r.text(); } catch (e) { }
      if (!csv) await new Promise(r => setTimeout(r, 3000 * (i + 1)));
    }
  }
  if (csv.length < 1e6) { console.error('Arquivo da Basketball-Reference não veio. Nada gravado.'); process.exit(fs.existsSync(FILE) ? 0 : 1); }
  const out = montar(csv), qt = Object.keys(out.p).length;
  if (qt < 4000) { console.error('Poucos jogadores (' + qt + '). Nada gravado.'); process.exit(fs.existsSync(FILE) ? 0 : 1); }
  let prev = null; try { prev = JSON.parse(fs.readFileSync(FILE, 'utf8')); } catch (e) { }
  const sem = o => JSON.stringify([o.v, o.ate, o.p]);
  if (prev && sem(prev) === sem(out)) { console.log('Nada mudou.'); return; }
  out.atualizado = new Intl.DateTimeFormat('pt-BR', { timeZone: 'America/Sao_Paulo', day: '2-digit', month: '2-digit', year: 'numeric' }).format(new Date());
  fs.mkdirSync('data', { recursive: true });
  fs.writeFileSync(FILE, JSON.stringify(out));
  console.log('Gravado ' + FILE + ': ' + qt + ' jogadores, até ' + out.ate + ' (' + Math.round(fs.statSync(FILE).size / 1024) + ' KB).');
}

if (process.argv[1] && process.argv[1].endsWith('todos-jogadores.mjs')) main();
