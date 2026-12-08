// Renders game-video.html to an MP4 by seeking every animation frame by frame.
// Usage: node render-video.js            -> ../mockups/waylo-game.mp4 (1080p)
//        node render-video.js 4k         -> ../mockups/waylo-game-4k.mp4 (3840x2160)
//        node render-video.js stills 3 20  -> PNG stills at those seconds (for checking)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');

(async () => {
  const args = process.argv.slice(2);
  const is4k = args[0] === '4k';
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: is4k ? 2 : 1 });
  await page.goto('file://' + path.join(__dirname, 'game-video.html'));
  await page.waitForTimeout(500);

  if (args[0] === 'stills') {
    for (const s of args.slice(1)) {
      await page.evaluate(t => window.seek(t), +s);
      await page.screenshot({ path: path.join(__dirname, `still-${s}.png`) });
      console.log('still', s);
    }
    await browser.close();
    return;
  }

  const fps = 30;
  const duration = await page.evaluate(() => window.DURATION);
  const out = path.join(__dirname, '..', 'mockups', is4k ? 'waylo-game-4k.mp4' : 'waylo-game.mp4');
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', is4k ? '18' : '20', '-preset', 'medium', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = Math.round(duration * fps);
  for (let i = 0; i < total; i++) {
    await page.evaluate(t => window.seek(t), i / fps);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 300 === 0) console.log(`frame ${i}/${total}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('wrote', out);
})();
