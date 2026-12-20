#!/usr/bin/env node
// Screenshot the 54 generated cases (1180 wide, JPEG < 300KB each),
// rebuild docs/cases/overview.jpg (12-case montage, labelled 60),
// and optionally run the 1180/768/390 overflow spot-check.
//
//   node scripts/shoot_cases.mjs            shoot all 54 + overview
//   node scripts/shoot_cases.mjs --only a,b shoot some + overview
//   node scripts/shoot_cases.mjs --check    10 cases x 3 widths:
//                                           overflow measure ->
//                                           /tmp/case-check.json,
//                                           shots -> evidence/cases-v2/
// Uses playwright-core from tests/ with the sandbox Chromium.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const require = createRequire(path.join(ROOT, 'tests', 'package.json'));
const { chromium } = require('playwright-core');
const EXE = fs.existsSync('/opt/hatch/bin/hatch-chromium-sandbox')
  ? '/opt/hatch/bin/hatch-chromium-sandbox' : undefined;

const NEW_CASES = `report-macos admin-fluent app-material monitor-terminal
shop-neumorphism game-cyberpunk landing-liquid-glass blog-retro-newspaper
portfolio-bauhaus report-swiss landing-memphis app-y2k music-vaporwave
app-claymorphism shop-skeuomorphism admin-flat-design landing-art-deco
blog-wabi-sabi game-pixel-art blog-hand-drawn chat-chatgpt docs-claude
chat-gemini workbench-workbuddy search-perplexity chat-grok editor-cursor
collab-feishu feed-xiaohongshu dashboard-macos workbench-fluent
shop-material dashboard-terminal app-neumorphism landing-cyberpunk
app-liquid-glass magazine-retro-newspaper landing-bauhaus portfolio-swiss
shop-memphis landing-y2k landing-vaporwave shop-claymorphism
app-skeuomorphism dashboard-flat-design shop-art-deco shop-wabi-sabi
landing-pixel-art landing-hand-drawn workbench-chatgpt report-claude
landing-gemini dashboard-workbuddy report-perplexity
chat-deepseek chat-kimi chat-doubao chat-qwen chat-copilot editor-windsurf editor-trae landing-lovable editor-v0 search-huggingface feed-midjourney editor-runway music-suno chat-wechat feed-douyin feed-bilibili docs-zhihu feed-weibo feed-instagram feed-x feed-youtube music-spotify collab-discord chat-telegram feed-reddit feed-pinterest workbench-dingtalk collab-wecom collab-slack editor-figma editor-canva workbench-github dashboard-vercel admin-supabase admin-airtable workbench-trello shop-taobao shop-jd shop-pinduoduo shop-amazon admin-shopify feed-netflix app-ios admin-ant-design admin-carbon workbench-atlassian admin-polaris workbench-raycast website-arc docs-obsidian`.split(/\s+/);

const OVERVIEW_PICKS = ['workbench-linear', 'website-glass', 'app-muse',
  'dashboard-stripe', 'report-notion', 'landing-brutalist',
  'feed-xiaohongshu', 'chat-chatgpt', 'shop-neumorphism',
  'landing-cyberpunk', 'blog-retro-newspaper', 'editor-cursor'];
const CHECK_PICKS = ['report-macos', 'shop-neumorphism', 'chat-chatgpt',
  'feed-xiaohongshu', 'editor-cursor', 'monitor-terminal',
  'blog-retro-newspaper', 'landing-cyberpunk', 'app-claymorphism',
  'collab-feishu'];
const WIDTHS = [[1180, 800], [768, 900], [390, 844]];

const args = process.argv.slice(2);
const onlyArg = args.find((a) => a.startsWith('--only'));
const only = onlyArg ? onlyArg.split('=')[1]?.split(',') ||
  args[args.indexOf(onlyArg) + 1]?.split(',') : null;
const doCheck = args.includes('--check');

async function shootJpeg(page, file, quality = 72) {
  let buf = await page.screenshot({ type: 'jpeg', quality });
  while (buf.length > 300_000 && quality > 40) {
    quality -= 12;
    buf = await page.screenshot({ type: 'jpeg', quality });
  }
  fs.writeFileSync(file, buf);
  return buf.length;
}

async function openCase(browser, slug, width, height) {
  const page = await browser.newPage({ viewport: { width, height } });
  await page.goto('file://' + path.join(ROOT, 'docs/cases', slug + '.html'),
    { waitUntil: 'load' });
  await page.waitForTimeout(450);
  return page;
}

async function main() {
  const browser = await chromium.launch(
    { executablePath: EXE, args: ['--no-sandbox'] });
  try {
    if (doCheck) {
      const outDir = path.join(ROOT, 'evidence', 'cases-v2');
      fs.mkdirSync(outDir, { recursive: true });
      const results = [];
      for (const slug of CHECK_PICKS) {
        for (const [width, height] of WIDTHS) {
          const page = await openCase(browser, slug, width, height);
          const m = await page.evaluate(() => {
            const de = document.documentElement;
            const bad = [];
            document.querySelectorAll('body *').forEach((el) => {
              if (el.closest('.tablewrap,.codepanel,.diff,.toast')) return;
              const r = el.getBoundingClientRect();
              if (r.width && (r.right > de.clientWidth + 1 || r.left < -1)) {
                bad.push(el.tagName.toLowerCase() + '.' +
                  (el.className.baseVal ?? el.className ?? '') +
                  ' right=' + Math.round(r.right));
              }
            });
            const bar = document.querySelector('.bottombar');
            const barVisible = bar
              ? getComputedStyle(bar).display !== 'none' : false;
            return { scrollWidth: de.scrollWidth, clientWidth: de.clientWidth,
              overflow: de.scrollWidth > de.clientWidth,
              offenders: bad.slice(0, 6), bottomBarVisible: barVisible };
          });
          const shot = path.join(outDir, `${slug}-${width}.jpg`);
          const bytes = await shootJpeg(page, shot, 68);
          results.push({ slug, width, height, ...m, shot, bytes });
          console.log(`${slug} @${width}: scroll=${m.scrollWidth}/` +
            `${m.clientWidth} overflow=${m.overflow} ` +
            `offenders=${m.offenders.length} bottomBar=${m.bottomBarVisible}`);
          await page.close();
        }
      }
      fs.writeFileSync('/tmp/case-check.json',
        JSON.stringify(results, null, 2));
      const failed = results.filter((r) => r.overflow || r.offenders.length);
      console.log(`check: ${results.length} views, ${failed.length} failing; ` +
        'evidence in evidence/cases-v2/, data in /tmp/case-check.json');
      if (failed.length) process.exitCode = 1;
      return;
    }

    const targets = only || NEW_CASES;
    const sizes = [];
    for (const slug of targets) {
      const page = await openCase(browser, slug, 1180, 800);
      const file = path.join(ROOT, 'docs/cases', slug + '.jpg');
      const bytes = await shootJpeg(page, file);
      sizes.push(bytes);
      console.log(`${slug}.jpg ${bytes} bytes`);
      await page.close();
    }
    console.log(`shot ${targets.length} cases; jpg min=${Math.min(...sizes)} ` +
      `max=${Math.max(...sizes)}`);

    // overview montage: header + 12 picks, labelled as the 60-case library
    const cells = OVERVIEW_PICKS.map((s) =>
      `<figure><img src="file://${path.join(ROOT, 'docs/cases', s + '.jpg')}">
       <figcaption>${s}</figcaption></figure>`).join('');
    const html = `<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<style>*{box-sizing:border-box}body{margin:0;background:#f5f5f7;
font-family:-apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif;color:#1d1d1f}
header{padding:30px 36px 6px}h1{font-size:38px;margin:0;letter-spacing:-.02em}
p{color:#515154;margin:8px 0 0;font-size:17px}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;padding:24px 36px 36px}
figure{margin:0;background:#fff;border-radius:14px;overflow:hidden;
box-shadow:0 4px 20px rgba(0,0,0,.09)}
img{width:100%;height:172px;object-fit:cover;object-position:top left;display:block}
figcaption{padding:9px 14px;font-size:13.5px;color:#515154;font-weight:600}
</style></head><body>
<header><h1>110 个案例 · 85 种风格</h1>
<p>工作台、店铺、看板、对话、文档、落地页、手机 App——精选 12 个，全部 60 个见案例库。</p></header>
<div class="grid">${cells}</div></body></html>`;
    const tmp = path.join(ROOT, 'docs/cases', '.overview-tmp.html');
    fs.writeFileSync(tmp, html);
    const page = await browser.newPage({ viewport: { width: 1180, height: 900 } });
    await page.goto('file://' + tmp, { waitUntil: 'load' });
    await page.waitForTimeout(600);
    const bytes = await shootJpeg(page,
      path.join(ROOT, 'docs/cases', 'overview.jpg'), 78);
    console.log(`overview.jpg ${bytes} bytes (12 picks, 60-case library)`);
    await page.close();
    fs.unlinkSync(tmp);
  } finally {
    await browser.close();
  }
}

main().catch((e) => { console.error(e); process.exit(1); });
