/* Renders the link preview image (1200x630, what LinkedIn, Slack and others show next to a link) from the report's
   own cover, so its date and headline always match the site. The file name is GEO_SHARE_IMAGE in cuts_ops.py; give a
   new edition a new name there first (social networks cache the image by its address). Run with the report served locally:
     PW=<path to the playwright package> node _d-build/share_card.cjs http://localhost:8772/index.html */
const { chromium } = require(process.env.PW || 'playwright');
const path = require('path');
const fs = require('fs');
const name = /^GEO_SHARE_IMAGE = '([^']+)'/m.exec(fs.readFileSync(path.join(__dirname, 'cuts_ops.py'), 'utf8'))[1];
(async () => {
  const url = process.argv[2] || 'http://localhost:8772/index.html';
  const b = await chromium.launch();
  const p = await (await b.newContext({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 })).newPage();
  // A local render must not count as a visit in the production Analytics property.
  await p.route(/googletagmanager\.com|google-analytics\.com/, (r) => r.abort());
  await p.goto(url, { waitUntil: 'networkidle' });
  await p.addStyleTag({ content: `
    .d-topbar, #sidebar, .hero-tension, .d-mod-apply, .d-mod-news a, .d-cover-copy .d-btn, .d-cover-copy .d-actions,
    .d-cover-copy .d-contents, .scroll-hint { display: none !important; }
    html, body { overflow: hidden !important; }
    .section--hero, .d-cover, .d-cover-mods, .d-mod-news { height: 630px !important; min-height: 0 !important; max-height: 630px !important; }
    .d-cover-copy { height: 630px !important; padding-top: 56px !important; box-sizing: border-box !important; }
    .d-cover-copy::after { content: 'state-of-ai.dvc.ai'; position: absolute; left: 40px; top: 566px; font: 500 20px/1 'Stabil Grotesk', system-ui, sans-serif; color: #1D253E; }
  ` });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(800);
  const out = path.join(__dirname, '..', name);
  await p.screenshot({ path: out, clip: { x: 0, y: 0, width: 1200, height: 630 } });
  console.log('wrote', out);
  await b.close();
})();
