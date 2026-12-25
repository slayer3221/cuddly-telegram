// Local preview of the built site (public/), served the way GitHub Pages serves it.
//   npm run build && npm run dev   then open http://localhost:8787
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const OUT = path.join(ROOT, process.env.SITE_OUT || 'public');
const PORT = Number(process.env.PORT || 8787);
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.webp': 'image/webp',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.json': 'application/json', '.txt': 'text/plain', '.xml': 'application/xml',
  '.woff2': 'font/woff2', '.pdf': 'application/pdf' };

http.createServer((req, res) => {
  const p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  for (const t of [p, p + '.html', path.join(p, 'index.html')]) {
    const f = path.join(OUT, t);
    if (f.startsWith(OUT) && fs.existsSync(f) && fs.statSync(f).isFile()) {
      res.setHeader('Content-Type', TYPES[path.extname(f)] || 'application/octet-stream');
      return fs.createReadStream(f).pipe(res);
    }
  }
  res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' });
  fs.createReadStream(path.join(OUT, '404.html')).pipe(res);
}).listen(PORT, () => console.log('Preview on http://localhost:' + PORT));
