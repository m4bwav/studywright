// harvestwright: sq-session-budget https://github.com/m4bwav/studyquest/pull/147 tier - 2026-12-03
// Checks a built quest game's session budget (deck 'session') outside the page:
// answers questions one by one and prints how many were answered before the stop card shows,
// across two games on the same day, then on the next day.
// usage: node verify_session.js games/<slug>.html [answers]   -> "budget N: stop after X; second game X2; next day X3"
const fs = require('fs'), vm = require('vm');
const [file, nArg] = process.argv.slice(2);
const page = fs.readFileSync(file, 'utf8');
const deck = JSON.parse(page.match(/const DECK = (.*);\n/)[1].replace(/<\\\//g, '</'));
const start = page.indexOf('const Budget='), end = page.indexOf('\nfunction next(', start);
if (start < 0 || end < 0) { console.log('no session budget in this page'); process.exit(1); }
const mem = {}; let day = '2026-12-03';
const ctx = { DECK: deck, store: { get: k => mem[k] ?? null, set: (k, v) => { mem[k] = JSON.parse(JSON.stringify(v)); } } };
vm.createContext(ctx);
vm.runInContext(page.slice(start, end).replace('const Budget=', 'var Budget=') + '\nBudget.today=()=>T();', Object.assign(ctx, { T: () => day }));
const B = ctx.Budget, cap = +(nArg || 500);
function play(limit) { let n = 0; while (n < limit && !B.over()) { B.add(); n++; } return n; }
const first = play(cap), second = play(cap);
day = '2026-12-04';
const next = play(cap);
console.log(`budget ${B.max || 'off'}: stop after ${first === cap ? 'never (' + cap + ' answered)' : first}; second game ${second}; next day ${next === cap ? 'never' : next}`);
