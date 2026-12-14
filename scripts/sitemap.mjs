// Generuje public/sitemap.xml ze wszystkich indeksowalnych stron *.html w public/.
// lastmod = data ostatniej zmiany treści pliku w git (albo dziś, jeśli plik ma niezatwierdzone zmiany).
// Uruchom: node scripts/sitemap.mjs   (część „npm run build”)
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const SITE = 'https://kalkulatorodprawy.pl';
const PUB = join(dirname(fileURLToPath(import.meta.url)), '..', 'public');
const today = new Date().toISOString().slice(0, 10);
const git = (...a) => { try { return execFileSync('git', a, { cwd: PUB, encoding: 'utf8' }).trim(); } catch { return ''; } };

const urls = readdirSync(PUB).filter((f) => f.endsWith('.html')).sort((a, b) => (a === 'index.html' ? -1 : b === 'index.html' ? 1 : a.localeCompare(b)))
  .filter((f) => !/<meta name="robots" content="[^"]*noindex/.test(readFileSync(join(PUB, f), 'utf8')))
  .map((f) => {
    const dirty = git('status', '--porcelain', '--', f) !== '';
    const lastmod = (!dirty && git('log', '-1', '--format=%cs', '--', f)) || today;
    const loc = f === 'index.html' ? `${SITE}/` : `${SITE}/${f}`;
    const prio = f === 'index.html' ? '1.0' : /kontakt|polityka/.test(f) ? '0.3' : '0.8';
    return `  <url>\n    <loc>${loc}</loc>\n    <lastmod>${lastmod}</lastmod>\n    <priority>${prio}</priority>\n  </url>`;
  });
writeFileSync(join(PUB, 'sitemap.xml'), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.join('\n')}\n</urlset>\n`);
console.log(`sitemap.xml: ${urls.length} URL`);
