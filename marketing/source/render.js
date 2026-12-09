const { chromium } = require('playwright');
const path = require('path');
const jobs = {
  certificate: [1080, 1350],
  sodbox: [1600, 1000],
  billboard: [1600, 900],
  hunt: [1080, 1350],
  landing: [1440, 900],
  degrees: [1600, 1000],
  summons: [1080, 1350],
  ooo: [1440, 900],
  wallet: [1080, 1350],
  wrapped: [1600, 1000],
  acorns: [1080, 1350],
  tour: [1080, 1350],
  squirrel: [1080, 1350],
  proclamation: [1080, 1350],
  'mascot-sheet': [1920, 1200],
  'mascot-voice': [1920, 1040],
};
(async () => {
  const names = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(jobs);
  const browser = await chromium.launch();
  for (const n of names) {
    const [w, h] = jobs[n];
    const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2 });
    await page.goto('file://' + path.join(__dirname, n + '.html'));
    await page.waitForTimeout(400);
    await page.screenshot({ path: path.join(__dirname, '..', 'mockups', n + '.png') });
    await page.close();
    console.log('rendered', n);
  }
  await browser.close();
})();
