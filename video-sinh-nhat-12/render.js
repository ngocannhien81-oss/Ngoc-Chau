// Dựng video: node render.js [--fps 30] [--preview]
// Ra file: video-sinh-nhat-12-tuoi.mp4
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const { spawn, execFileSync } = require('child_process');

const DIR = __dirname;
const args = process.argv.slice(2);
const FPS = Number(args[args.indexOf('--fps') + 1]) || 30;
const PREVIEW = args.includes('--preview'); // chỉ chụp vài khung hình để xem thử

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png' };
const server = http.createServer((req, res) => {
  const f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (!f.startsWith(DIR) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(f).toLowerCase()] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
});

function findPhotos() {
  const map = {};
  const dir = path.join(DIR, 'anh');
  if (!fs.existsSync(dir)) return map;
  for (const f of fs.readdirSync(dir)) {
    const m = f.match(/^(20\d\d)\.(jpe?g|png)$/i);
    if (m) map[m[1]] = 'anh/' + f;
  }
  return map;
}

(async () => {
  await new Promise(r => server.listen(0, r));
  const port = server.address().port;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.addInitScript(() => { window.RENDER_MODE = true; });
  await page.goto(`http://localhost:${port}/scene.html`);
  await page.evaluate(() => window.ready);
  const photos = findPhotos();
  console.log('Ảnh tìm thấy:', Object.keys(photos).join(', ') || '(chưa có – dùng khung trang trí)');
  await page.evaluate(m => loadPhotos(m), photos);
  const total = await page.evaluate(() => window.TOTAL);

  const grab = async t => {
    const b64 = await page.evaluate(t => { drawFrame(t); return document.getElementById('c').toDataURL('image/jpeg', 0.93).split(',')[1]; }, t);
    return Buffer.from(b64, 'base64');
  };

  if (PREVIEW) {
    fs.mkdirSync(path.join(DIR, 'xem-thu'), { recursive: true });
    const n = await page.evaluate(() => CONFIG.nam.length);
    for (const t of [2, 5, ...Array.from({ length: n }, (_, i) => 6 + i * 4.5 + 2.2), total - 6, total - 1.2]) {
      fs.writeFileSync(path.join(DIR, 'xem-thu', `khung-${String(t).replace('.', '_')}s.jpg`), await grab(t));
    }
    console.log('Đã lưu ảnh xem thử trong thư mục xem-thu/');
  } else {
    const music = path.join(DIR, 'nhac-nen.wav');
    if (!fs.existsSync(music)) execFileSync('python3', [path.join(DIR, 'nhac.py'), String(total)], { stdio: 'inherit' });
    const out = path.join(DIR, 'video-sinh-nhat-12-tuoi.mp4');
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
      '-i', music, '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
      '-c:a', 'aac', '-b:a', '192k', '-shortest', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const n = Math.round(total * FPS);
    for (let i = 0; i < n; i++) {
      const buf = await grab(i / FPS);
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % (FPS * 5) === 0) console.log(`  ${Math.round(i / n * 100)}%`);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
    console.log('Xong:', out);
  }
  await browser.close();
  server.close();
})();
