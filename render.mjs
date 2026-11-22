import { chromium } from 'playwright';
import { createServer } from 'vite';
import fs from 'node:fs';

const webRoot = new URL('./web/', import.meta.url).pathname;
const vite = await createServer({
  configFile: false,
  root: webRoot,
  server: { host: '127.0.0.1', port: 4173, strictPort: true },
  optimizeDeps: { include: ['three'] }
});

await vite.listen();
const mode = process.argv[2] || 'frames';
const spec = process.argv[3] || '0-299';
const browser = await chromium.launch({
  headless: true,
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
});

try {
  const page = await browser.newPage({
    viewport: { width: 1080, height: 1920 },
    deviceScaleFactor: 1
  });
  page.on('console', msg => { if (msg.type() === 'error') console.error('PAGE:', msg.text()); });
  page.on('pageerror', err => console.error('PAGE ERROR:', err));
  await page.goto('http://127.0.0.1:4173', { waitUntil: 'networkidle' });
  await page.waitForFunction(() => window.ready);
  fs.mkdirSync('frames', { recursive: true });

  const save = async f => {
    await page.evaluate(f => window.renderFrame(f), f);
    await page.screenshot({
      path: `frames/f${String(f).padStart(5, '0')}.jpg`,
      type: 'jpeg',
      quality: 94
    });
  };

  if (mode === 'stills') {
    for (const f of spec.split(',').map(Number)) await save(f);
  } else {
    const [a, b] = spec.split('-').map(Number);
    for (let f = a; f <= b; f++) await save(f);
  }
} finally {
  await browser.close();
  await vite.close();
}
