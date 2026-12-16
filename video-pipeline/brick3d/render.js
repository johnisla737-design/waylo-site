// Usage: node render.js <frames.jsonl> <outdir>
// Each line: {"i": frameIndex, "vox": [[x,y,z,r,g,b,drop],...], "cam": {...}}
const fs = require('fs'), path = require('path'), readline = require('readline');
const { chromium } = require('playwright');
const http = require('http');

(async () => {
  const [, , framesFile, outDir, mode] = process.argv;
  fs.mkdirSync(outDir, { recursive: true });
  const root = __dirname;
  const server = http.createServer((req, res) => {
    const p = path.join(root, decodeURIComponent(req.url.split('?')[0]));
    if (!p.startsWith(root) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
    const ext = path.extname(p);
    res.writeHead(200, { 'Content-Type': ext === '.html' ? 'text/html' : ext === '.js' ? 'text/javascript' : 'application/octet-stream' });
    fs.createReadStream(p).pipe(res);
  }).listen(0);
  const port = server.address().port;
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const PW = +(process.env.PW || 832), PHh = +(process.env.PH || 608);
  const page = await browser.newPage({ viewport: mode === 'photo' ? { width: PW, height: PHh } : { width: 1080, height: 800 } });
  page.on('console', m => { if (m.type() === 'error') console.error('page:', m.text()); });
  await page.goto(`http://127.0.0.1:${port}/brick.html${mode === 'photo' ? `?photo&w=${PW}&h=${PHh}` : ''}`);
  await page.waitForFunction('window.ready === true', null, { timeout: 60000 });
  const rl = readline.createInterface({ input: fs.createReadStream(framesFile) });
  let n = 0; const t0 = Date.now();
  for await (const line of rl) {
    if (!line.trim()) continue;
    const f = JSON.parse(line);
    const url = await page.evaluate(([v, c]) => window.renderFrame(v, c), [f.vox, f.cam]);
    fs.writeFileSync(path.join(outDir, `f${String(f.i).padStart(5, '0')}.png`), Buffer.from(url.split(',')[1], 'base64'));
    n++;
    if (n % 50 === 0) console.log(`${n} frames, ${((Date.now() - t0) / n).toFixed(0)} ms/frame`);
  }
  console.log(`done ${n} frames in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
  await browser.close(); server.close();
})();
