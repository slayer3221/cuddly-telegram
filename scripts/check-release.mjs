// Release gate: run before merging.  npm run build && npm run check-release
// Fails on missing settings or links to pages the site no longer has.
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const c = JSON.parse(fs.readFileSync(path.join(root, 'site.config.json'), 'utf8'));
const r = JSON.parse(fs.readFileSync(path.join(root, 'redirects.json'), 'utf8'));
const problems = [];

for (const k of ['tracked', 'categories', 'checked']) if (!(c.opportunityExchange || {})[k]) problems.push('Missing setting: opportunityExchange.' + k);
for (const [k, label] of [['siteUrl', 'Production site URL'], ['beehiivUrl', 'beehiiv address'], ['capitalAtlasUrl', 'Capital Atlas post'], ['editorialContact', 'Editorial contact']]) {
  if (!c[k]) problems.push('Missing setting: ' + label);
}

const pub = path.join(root, 'public');
if (!fs.existsSync(pub)) problems.push('Run npm run build first');
else {
  const pages = new Set(fs.readdirSync(pub).filter((f) => f.endsWith('.html')).map((f) => f === 'index.html' ? '/' : '/' + f.slice(0, -5)));
  const prefixes = Object.keys(r.prefix || {});
  for (const k of Object.keys(r.exact || {})) if (!pages.has(k)) problems.push('Short link page missing: ' + k);
  if (!fs.existsSync(path.join(pub, '404.html'))) problems.push('Missing 404 page');
  for (const f of fs.readdirSync(pub).filter((f) => f.endsWith('.html'))) {
    const h = fs.readFileSync(path.join(pub, f), 'utf8');
    for (const [, href] of h.matchAll(/href="(\/[^"#?]*)/g)) {
      if (href.startsWith('/assets/')) {
        if (!fs.existsSync(path.join(pub, href))) problems.push(`${f}: missing file ${href}`);
      } else if (!pages.has(href) && !prefixes.some((k) => href.startsWith(k))) problems.push(`${f}: link to a page that doesn't exist: ${href}`);
    }
    if (/substack\.com/i.test(h)) problems.push(`${f}: still links to Substack`);
    if (/\{\{[^}]*\}\}/.test(h)) problems.push(`${f}: unfilled placeholder ${h.match(/\{\{[^}]*\}\}/)[0]}`);
    const text = h.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ');
    if (/&lt;\/?[a-z]+[ &]/i.test(h)) problems.push(`${f}: escaped HTML tag showing as text`);
    for (const w of ['Substack', 'Executive Exchange', 'automatically considered']) if (text.includes(w)) problems.push(`${f}: still says "${w}"`);
  }
}

if (problems.length) {
  console.log('Problems:\n  - ' + [...new Set(problems)].join('\n  - '));
  process.exit(1);
}
console.log('Release check passed.');
