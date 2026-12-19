// Prints a compact per-page score table plus the layout-shift sources and
// LCP element from a directory of Lighthouse report JSONs.
// Usage: node .github/lhci-summary.js <dir-with-lhr-*.json>
const fs = require('fs');
const path = require('path');

const dir = process.argv[2] || '.lighthouseci';
const files = fs
  .readdirSync(dir)
  .filter((f) => (f.startsWith('lhr-') || f.includes('.report.')) && f.endsWith('.json'));

const byUrl = new Map();
for (const f of files) {
  const r = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'));
  const url = r.finalDisplayedUrl.replace(/^https?:\/\/[^/]+/, '') || '/';
  if (!byUrl.has(url)) byUrl.set(url, []);
  byUrl.get(url).push(r);
}

console.log('\n=== Lighthouse summary (median of runs by performance) ===');
console.log('url             P   A  BP  S | FCP    LCP    TBT   CLS');
const rows = [];
for (const [url, runs] of byUrl) {
  runs.sort((a, b) => a.categories.performance.score - b.categories.performance.score);
  const m = runs[Math.floor(runs.length / 2)];
  const a = m.audits;
  const val = (x) => (a[x] && a[x].displayValue ? a[x].displayValue.replace(/\s?s$/, '') : '-');
  const cls = a['cumulative-layout-shift']
    ? Number(a['cumulative-layout-shift'].numericValue || 0).toFixed(3)
    : '-';
  rows.push(
    [
      url.padEnd(15),
      String(Math.round(m.categories.performance.score * 100)).padEnd(3),
      String(Math.round(m.categories.accessibility.score * 100)).padEnd(3),
      String(Math.round(m.categories['best-practices'].score * 100)).padEnd(3),
      String(Math.round(m.categories.seo.score * 100)).padEnd(3),
      '|',
      val('first-contentful-paint').padEnd(6),
      val('largest-contentful-paint').padEnd(6),
      val('total-blocking-time').padEnd(5),
      cls,
    ].join(' ')
  );
}
console.log(rows.sort().join('\n'));

// Layout-shift and LCP details for pages that failed the CLS/LCP gates.
for (const [url, runs] of byUrl) {
  runs.sort((a, b) => a.categories.performance.score - b.categories.performance.score);
  const m = runs[Math.floor(runs.length / 2)];
  const a = m.audits;
  const cls = a['cumulative-layout-shift']
    ? Number(a['cumulative-layout-shift'].numericValue || 0)
    : 0;
  const lcp = a['largest-contentful-paint']
    ? Number(a['largest-contentful-paint'].numericValue || 0)
    : 0;
  if (cls <= 0.1 && lcp <= 2500) continue;

  console.log(`\n--- ${url} (CLS ${cls.toFixed(3)}, LCP ${Math.round(lcp)}ms) ---`);
  const shifts = a['layout-shifts'] && a['layout-shifts'].details && a['layout-shifts'].details.items;
  if (shifts) {
    for (const s of shifts.slice(0, 4)) {
      const sel = s.node && (s.node.selector || s.node.nodeLabel || s.value) || '?';
      console.log(`  shift ${Number(s.score).toFixed(4)} <- ${String(sel).slice(0, 90)}`);
      if (s.subItems && s.subItems.items) {
        for (const c of s.subItems.items.slice(0, 3)) {
          const cause = c.cause || c.extra || '';
          const node = c.node && (c.node.selector || c.node.nodeLabel || '') || '';
          console.log(`      cause: ${String(cause).slice(0, 30)} ${String(node).slice(0, 70)}`);
        }
      }
    }
  }
  const lcpEl = a['largest-contentful-paint-element'];
  if (lcpEl && lcpEl.details && lcpEl.details.items) {
    for (const i of lcpEl.details.items) {
      if (i.node) console.log(`  LCP element: ${i.node.selector || i.node.nodeLabel || '?'}`);
      if (i.phase) {
        console.log(
          '  LCP phases: ' +
            i.items.map((p) => `${p.phase.split(' ')[0]}:${Math.round(p.timing)}ms`).join('  ')
        );
      }
    }
  }
  const bd = a['lcp-breakdown-insight'];
  if (bd && bd.details && bd.details.items) {
    const t = bd.details.items.find((i) => i.items);
    if (t) console.log('  LCP breakdown: ' + t.items.map((i) => `${i.subpart}=${Math.round(i.duration)}ms`).join('  '));
  }
}
