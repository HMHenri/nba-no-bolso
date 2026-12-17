// Roda na GitHub Action (Node 20+): lê data/nba.json, busca dados novos na ESPN e grava só se algo mudou.
// Uso local: node scripts/atualizar-dados.mjs
import fs from 'node:fs';
import { coletar, mudou } from './nba-dados.mjs';

const FILE = 'data/nba.json';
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

let prev = null;
try { prev = JSON.parse(fs.readFileSync(FILE, 'utf8')); } catch (e) { console.log('Sem arquivo anterior; montando do zero.'); }

const out = await coletar(prev, getJson, { log: m => console.log(m) });
if (!out.games.length || !out.east || !out.west) {
  console.error('Dados incompletos (ESPN fora do ar?). Nada gravado.');
  process.exit(prev ? 0 : 1);
}
if (prev && !mudou(prev, out)) {
  console.log('Nada mudou desde a última coleta.');
} else {
  fs.mkdirSync('data', { recursive: true });
  fs.writeFileSync(FILE, JSON.stringify(out));
  console.log('Gravado ' + FILE + ' (' + out.games.length + ' jogos, ' + Object.keys(out.cest).length + ' dias de cestinhas).');
}
// Horários de início num arquivo à parte (lido pelo site e pelo link do Claude, caminho relativo data/horarios.json).
const HFILE = 'data/horarios.json', hor = JSON.stringify({ v: 1, tips: out.tips || {} });
let hPrev = ''; try { hPrev = fs.readFileSync(HFILE, 'utf8'); } catch (e) { }
if (hPrev !== hor && Object.keys(out.tips || {}).length) { fs.writeFileSync(HFILE, hor); console.log('Gravado ' + HFILE + ' (' + Object.keys(out.tips).length + ' horários).'); }
