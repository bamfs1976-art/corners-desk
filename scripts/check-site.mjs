// node scripts/check-site.mjs
//
// The site's rules, checked on every change:
// 1. Every page carries the 18+ framing and a BeGambleAware link.
// 2. No bookmaker links, affiliate links, bet slips or sign-in forms.
// 3. Every script is local (no third-party code).
// 4. The data files parse and agree with each other.
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import vm from 'node:vm';
import assert from 'node:assert/strict';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const pages = readdirSync(root).filter((f) => f.endsWith('.html'));
assert.ok(pages.length >= 3, 'expected at least three pages');

const BOOKIES = /bet365|williamhill|paddypower|betfair|skybet|ladbrokes|coral|betfred|unibet|888sport|betway|betvictor|boylesports|sportingbet|bwin|stake\.com/i;
for (const p of pages) {
  const html = readFileSync(join(root, p), 'utf8');
  assert.ok(/18\+ only/.test(html), `${p}: no "18+ only" line`);
  assert.ok(/begambleaware\.org/.test(html), `${p}: no BeGambleAware link`);
  assert.ok(/research, not betting advice/.test(html), `${p}: no research framing`);
  const hrefs = [...html.matchAll(/href="([^"]+)"/g)].map((m) => m[1]);
  for (const h of hrefs) {
    assert.ok(!BOOKIES.test(h), `${p}: bookmaker link ${h}`);
    assert.ok(!/[?&](aff|affiliate|btag|ref|clickid)=/i.test(h), `${p}: affiliate-style link ${h}`);
  }
  assert.ok(!/<form\b/i.test(html), `${p}: has a form (no accounts or slips on this site)`);
  assert.ok(!/type="password"/i.test(html), `${p}: has a password field`);
  for (const m of html.matchAll(/<script[^>]*src="([^"]+)"/g)) {
    assert.ok(!/^(https?:)?\/\//.test(m[1]), `${p}: third-party script ${m[1]}`);
    assert.ok(existsSync(join(root, m[1])), `${p}: script ${m[1]} is missing`);
  }
  assert.ok(/name="viewport"/.test(html), `${p}: no mobile viewport`);
  assert.ok(/rel="manifest"/.test(html) && /rel="apple-touch-icon"/.test(html), `${p}: no app icons`);
}

for (const f of ['favicon.ico', 'favicon.svg', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png',
  'maskable-512.png', 'site.webmanifest', 'assets/logo.svg', 'assets/logo-dark.svg']) {
  assert.ok(existsSync(join(root, f)), `missing ${f}`);
}
JSON.parse(readFileSync(join(root, 'site.webmanifest'), 'utf8'));

const ctx = {};
vm.createContext(ctx);
vm.runInContext(readFileSync(join(root, 'data', 'corners.js'), 'utf8') + ';this.D=CORNERS;', ctx);
const D = ctx.D;
let played = 0, upcoming = 0;
for (const code of ['PL', 'LL', 'SA']) {
  const L = D.leagues[code];
  assert.ok(L, `data/corners.js has no ${code}`);
  assert.ok(L.played.length >= 30, `${code}: only ${L.played.length} played matches with corners`);
  for (const r of L.played) {
    assert.ok(/^\d{4}-\d{2}-\d{2}$/.test(r[0]) && L.clubs[r[1]] && L.clubs[r[2]], `${code}: bad played row ${JSON.stringify(r)}`);
    assert.ok(Number.isInteger(r[3]) && Number.isInteger(r[4]) && r[3] >= 0 && r[4] >= 0 && r[3] + r[4] < 40,
      `${code}: implausible corners ${JSON.stringify(r)}`);
  }
  for (const f of L.upcoming) assert.ok(L.clubs[f.h] && L.clubs[f.a], `${code}: fixture ${f.id} has an unknown club`);
  played += L.played.length; upcoming += L.upcoming.length;
}
let priced = 0;
if (existsSync(join(root, 'data', 'odds.js'))) {
  vm.runInContext(readFileSync(join(root, 'data', 'odds.js'), 'utf8') + ';this.O=ODDS;', ctx);
  for (const [fid, lines] of Object.entries(ctx.O.fixtures)) {
    for (const [line, q] of Object.entries(lines)) {
      assert.ok(Number(line) % 1 === 0.5, `odds ${fid}: line ${line} is not a .5 line`);
      assert.ok(q.over > 1 && q.under > 1, `odds ${fid} ${line}: prices must be above 1`);
      const book = 1 / q.over + 1 / q.under;
      assert.ok(book > 0.98 && book < 1.25, `odds ${fid} ${line}: overround ${book.toFixed(3)} is implausible`);
    }
    priced++;
  }
}
console.log(`check-site OK: ${pages.length} pages carry the 18+ framing with no bookmaker, affiliate ` +
  `or third-party code; ${played} played matches and ${upcoming} upcoming fixtures; ${priced} with market prices`);
