// Checks the lists behind the "?" on the achievements card: every unlock in ach.js has a real achievement and a name.
//     node tools/check_unlocks.js
const A = require('../ach.js'), AV = ['bg', 'sh', 'nc', 'nf'];
let bad = 0; const say = m => { bad++; console.log(m); };
for (const [k, m] of Object.entries(A.UNLOCK)) for (const [n, id] of Object.entries(m)) {
  if (id !== 'later' && !A.byId(id)) say(`UNLOCK.${k}.${n}: no achievement "${id}"`);
  if (!AV.includes(k) && !(A.NAMES[k] && A.NAMES[k][1][n])) say(`UNLOCK.${k}.${n}: no name in NAMES`);
  if (!AV.includes(k) && A.NAMES[k] && A.byId(id) && A.byId(id).cat !== A.NAMES[k][0]) say(`UNLOCK.${k}.${n}: ${id} is in ${A.byId(id).cat}, not ${A.NAMES[k][0]}`);
}
for (const [k, [, m]] of Object.entries(A.NAMES)) for (const n in m) if (!require('fs').existsSync(`${__dirname}/../unl/${k}-${n}.webp`)) say(`unl/${k}-${n}.webp is missing: run tools/build_unlock_pics.py ${k}`);
for (const [k, [, m]] of Object.entries(A.NAMES)) for (const n in m) if (!(A.UNLOCK[k] || {})[n]) say(`NAMES.${k}.${n}: nothing unlocks it`);
console.log(bad ? bad + ' problems' : 'ok'); process.exit(bad ? 1 : 0);
