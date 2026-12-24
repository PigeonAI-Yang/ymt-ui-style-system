#!/usr/bin/env node
// Rendered-pixel contrast guardrail for the 110 cases in docs/cases/.
//
// Why this exists (2026-12-21, Yang): "怎么有的图是白底白字也能过护栏啊?"
// The old checks compared declared colour tokens (text vs surface,
// muted vs bg) at build time. A text node can inherit a colour meant
// for a different ground, sit on a gradient/image/overlay the token
// math never saw, or be dimmed by opacity — and every token check
// still passes while the rendered page shows white on white.
//
// This audit measures the rendered page itself, per text node:
//   screenshot A = page as rendered
//   screenshot B = same page with all text made transparent
//                  (colour only; layout/backgrounds unchanged)
// Pixels that differ A vs B are glyph pixels; each glyph pixel's
// contrast is computed against the background pixel at the same
// coordinates in B. That covers inheritance, gradients, images,
// overlays, backdrop blur, opacity and background-clip:text —
// whatever actually painted. White-on-white produces zero glyph
// pixels and fails as invisible.
//
//   node scripts/check_case_contrast.mjs            all 110 @1180+390
//   node scripts/check_case_contrast.mjs --only a,b some cases
//   node scripts/check_case_contrast.mjs --width 1180
//   node scripts/check_case_contrast.mjs --self-test
//       deliberate-break: inject white-on-white + low-contrast text
//       into a case copy and require the audit to catch both.
//   node scripts/check_case_contrast.mjs --json out.json
//
// Exit 0 = every visible text node >= 4.5:1 (median core-glyph
// ratio, so antialiased edges do not fail good text) and no
// invisible text. Exit 1 = failures listed per case.
// Usage: node scripts/check_case_contrast.mjs [--only a,b]
//        [--width 1180,390] [--jobs 3] [--json out.json] [--self-test]
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const require = createRequire(path.join(ROOT, 'tests', 'package.json'));
const { chromium } = require('playwright-core');
// Browser resolution: explicit CHROME_PATH first, then the Chromium
// that `playwright-core install chromium` downloaded for this exact
// playwright-core version (~/.cache/ms-playwright), then system
// Chrome/Chromium. CI must not rely on the runner's preinstalled
// Chrome: its version drifts ahead of the pinned playwright-core
// and the launch/CDP handshake breaks (PR #23, 2026-12-23: self-test
// failed in 3s on ubuntu-latest while passing locally).
function playwrightChromium() {
  const cache = path.join(process.env.HOME || '', '.cache',
    'ms-playwright');
  try {
    for (const dir of fs.readdirSync(cache).sort().reverse()) {
      if (!dir.startsWith('chromium')) continue;
      for (const rel of ['chrome-linux/chrome',
        'chrome-linux/headless_shell']) {
        const p = path.join(cache, dir, rel);
        if (fs.existsSync(p)) return p;
      }
    }
  } catch { /* no playwright browser cache */ }
  return null;
}
const EXE = [process.env.CHROME_PATH,
  playwrightChromium(),
  '/opt/hatch/bin/hatch-chromium-sandbox',
  '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable',
  '/usr/bin/chromium', '/usr/bin/chromium-browser',
].find((p) => p && fs.existsSync(p));

const FLAGSHIPS = ['workbench-linear', 'website-glass', 'app-muse',
  'dashboard-stripe', 'report-notion', 'landing-brutalist'];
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
const ALL = [...FLAGSHIPS, ...NEW_CASES];

const args = process.argv.slice(2);
const argVal = (name) => {
  const i = args.indexOf(name);
  return i >= 0 ? args[i + 1] : null;
};
const only = argVal('--only')?.split(',').filter(Boolean);
const widths = argVal('--width')
  ? argVal('--width').split(',').map(Number) : [1180, 390];
const jsonOut = argVal('--json');
const selfTest = args.includes('--self-test');
const THRESHOLD = 4.5;

// Collect every visible text item with page-coordinate rects.
const collectFn = () => {
  const items = [];
  const clipOf = (el) => {
    let clip = { l: 0, t: 0, r: document.documentElement.clientWidth,
      b: document.documentElement.scrollHeight };
    for (let n = el.parentElement; n; n = n.parentElement) {
      const s = getComputedStyle(n);
      if (/(hidden|clip|auto|scroll)/.test(s.overflowX + s.overflowY)) {
        const r = n.getBoundingClientRect();
        clip.l = Math.max(clip.l, r.left + scrollX);
        clip.r = Math.min(clip.r, r.right + scrollX);
        clip.t = Math.max(clip.t, r.top + scrollY);
        clip.b = Math.min(clip.b, r.bottom + scrollY);
      }
    }
    return clip;
  };
  const visible = (el) => {
    for (let n = el; n && n !== document.documentElement;
         n = n.parentElement) {
      const s = getComputedStyle(n);
      if (s.display === 'none' || s.visibility === 'hidden' ||
          Number(s.opacity) === 0) return false;
    }
    return true;
  };
  const push = (el, text, rects, kind) => {
    if (!visible(el)) return;
    const cs = getComputedStyle(el);
    const clip = clipOf(el);
    for (const r of rects) {
      const x = Math.max(r.left + scrollX, clip.l);
      const y = Math.max(r.top + scrollY, clip.t);
      const x2 = Math.min(r.right + scrollX, clip.r);
      const y2 = Math.min(r.bottom + scrollY, clip.b);
      if (x2 - x < 2 || y2 - y < 2) continue;
      items.push({ idx: items.length, fixed: !!el.closest('[data-fixed]') || (()=>{for(let n=el;n;n=n.parentElement){const pos=getComputedStyle(n).position;if(pos==='fixed'||pos==='sticky')return true;}return false;})(), text: text.trim().slice(0, 40), kind,
        cls: (el.className.baseVal ?? el.className ?? '').toString()
          .slice(0, 60),
        tag: el.tagName.toLowerCase(),
        color: cs.color, fontSize: parseFloat(cs.fontSize),
        x, y, w: x2 - x, h: y2 - y });
    }
  };
  const walker = document.createTreeWalker(document.body,
    NodeFilter.SHOW_TEXT);
  for (let node = walker.nextNode(); node; node = walker.nextNode()) {
    if (!node.textContent.trim()) continue;
    const el = node.parentElement;
    if (!el || el.closest('script,style,title,svg')) continue;
    const range = document.createRange();
    range.selectNodeContents(node);
    push(el, node.textContent, [...range.getClientRects()], 'text');
  }
  // SVG text (fill, not colour)
  document.querySelectorAll('svg text').forEach((el) => {
    if (el.textContent.trim())
      push(el, el.textContent, [el.getBoundingClientRect()], 'svg-text');
  });
  // Input / textarea placeholder + value, select value
  document.querySelectorAll('input,textarea,select').forEach((el) => {
    if (el.type === 'checkbox' || el.type === 'radio' ||
        el.type === 'hidden') return;
    const text = el.value || el.placeholder || '';
    if (!text.trim()) return;
    const r = el.getBoundingClientRect();
    // Text starts after left padding; shrink rect to the text area so
    // borders/icons in the field do not pollute the sample.
    const cs = getComputedStyle(el);
    const pl = parseFloat(cs.paddingLeft) || 0;
    push(el, text, [{ left: r.left + pl, right: r.right - 4,
      top: r.top + 2, bottom: r.bottom - 2 }],
      el.value ? 'input-value' : 'placeholder');
  });
  return items;
};

// Pixel analysis in-page: A = rendered, B = text hidden.
const analyzeFn = async ({ a64, b64, items, innerWidth }) => {
  const load = (b64) => new Promise((res, rej) => {
    const img = new Image();
    img.onload = () => res(img);
    img.onerror = rej;
    img.src = 'data:image/png;base64,' + b64;
  });
  const [ia, ib] = await Promise.all([load(a64), load(b64)]);
  const W = ia.naturalWidth, H = ia.naturalHeight;
  const scale = W / innerWidth;
  const mk = (img) => {
    const c = document.createElement('canvas');
    c.width = W; c.height = H;
    const ctx = c.getContext('2d', { willReadFrequently: true });
    ctx.drawImage(img, 0, 0);
    return ctx.getImageData(0, 0, W, H).data;
  };
  const A = mk(ia), B = mk(ib);
  const lum = (r, g, b) => {
    const f = (v) => { v /= 255;
      return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
  };
  const results = [];
  for (const it of items) {
    const x0 = Math.max(0, Math.floor(it.x * scale));
    const y0 = Math.max(0, Math.floor(it.y * scale));
    const x1 = Math.min(W, Math.ceil((it.x + it.w) * scale));
    const y1 = Math.min(H, Math.ceil((it.y + it.h) * scale));
    const cand = [];
    let maxDiff = 0;
    for (let y = y0; y < y1; y++) {
      for (let x = x0; x < x1; x++) {
        const i = (y * W + x) * 4;
        const d = Math.max(Math.abs(A[i] - B[i]),
          Math.abs(A[i + 1] - B[i + 1]), Math.abs(A[i + 2] - B[i + 2]));
        if (d > maxDiff) maxDiff = d;
        if (d < 12) continue;
        const la = lum(A[i], A[i + 1], A[i + 2]);
        const lb = lum(B[i], B[i + 1], B[i + 2]);
        cand.push([d, (Math.max(la, lb) + 0.05) /
          (Math.min(la, lb) + 0.05)]);
      }
    }
    // Glyph-core pixels only: antialiased edge pixels are blends of
    // fg/bg and always read low. Take the strongest-diff 30% of
    // changed pixels (a maxDiff threshold breaks when one outlier
    // pixel in the rect diffs far more than the glyphs themselves).
    cand.sort((p, q) => q[0] - p[0]);
    const top = cand.slice(0, Math.max(3, Math.ceil(cand.length * 0.3)));
    const ratios = top.map(([, r]) => r);
    ratios.sort((p, q) => p - q);
    const pct = (p) => ratios.length
      ? ratios[Math.min(ratios.length - 1,
          Math.floor(ratios.length * p))] : 0;
    results.push({ ...it, glyphPixels: cand.length, maxDiff,
      ratioP20: Math.round(pct(0.2) * 100) / 100,
      ratioP50: Math.round(pct(0.5) * 100) / 100,
      ratioMin: ratios.length ? Math.round(ratios[0] * 100) / 100 : 0 });
  }
  return results;
};

const HIDE_CSS = `*,*::before,*::after{color:transparent!important;
-webkit-text-fill-color:transparent!important;text-shadow:none!important;
text-decoration-color:transparent!important;caret-color:transparent!important}
input::placeholder,textarea::placeholder{color:transparent!important;
-webkit-text-fill-color:transparent!important;opacity:1!important}
svg text{fill:transparent!important}`;

async function auditPage(browser, url, width, injectHtml = '') {
  const vh = width === 390 ? 844 : 800;
  const page = await browser.newPage({
    viewport: { width, height: vh },
    deviceScaleFactor: 2 });
  try {
    await page.goto(url, { waitUntil: 'load' });
    await page.waitForTimeout(500);
    await page.addStyleTag({ content:
      '*,*::before,*::after{animation:none!important;' +
      'transition:none!important}' });
    await page.evaluate(() => {
      document.querySelectorAll('.panel,.card,.stat')
        .forEach((el) => el.classList.add('reveal'));
      scrollTo(0, 0);
    });
    await page.waitForTimeout(120);
    if (injectHtml) {
      await page.evaluate((html) => {
        const d = document.createElement('div');
        d.innerHTML = html;
        d.style.cssText = 'position:fixed;left:0;top:0;z-index:99999;' +
          'background:#fff;padding:8px';
        document.body.appendChild(d);
      }, injectHtml);
      await page.waitForTimeout(60);
    }
    await page.evaluate((css) => { window.__hideCss = css; }, HIDE_CSS);
    const items = await page.evaluate(collectFn);
    const docH = await page.evaluate(() =>
      document.documentElement.scrollHeight);
    // Chunked viewport screenshots, not fullPage: fixed/sticky layers
    // (player bar, composer, body::before) paint over lower content
    // in a full-page stitch and fake "invisible" text. Scrolling
    // measures each node where a reader actually sees it; the best
    // chunk wins, so a node briefly under the player bar is judged
    // where it is uncovered. Fixed/sticky nodes are judged at top.
    const best = new Map();
    const positions = [];
    for (let y = 0; y < Math.max(1, docH - vh + 1); y += vh * 0.65)
      positions.push(Math.round(y));
    if (positions[positions.length - 1] !== Math.max(0, docH - vh))
      positions.push(Math.max(0, docH - vh));
    for (const sy of positions) {
      await page.evaluate((y) => scrollTo(0, y), sy);
      await page.waitForTimeout(70);
      const subset = items
        .filter((it) => it.fixed ? sy === 0
          : it.y + it.h > sy && it.y < sy + vh)
        .map((it) => ({ ...it, y: it.y - sy }));
      if (!subset.length) continue;
      const shotA = await page.screenshot({ type: 'png' });
      await page.evaluate(() => {
        document.querySelectorAll('*').forEach((el) => {
          const s = getComputedStyle(el);
          if (s.webkitBackgroundClip === 'text' ||
              s.backgroundClip === 'text') {
            el.dataset.clipText = '1';
            el.style.setProperty('background-image', 'none',
              'important');
            el.style.setProperty('background-color', 'transparent',
              'important');
          }
        });
        const st = document.createElement('style');
        st.id = 'contrast-hide';
        st.textContent = window.__hideCss;
        document.head.appendChild(st);
      });
      await page.waitForTimeout(40);
      const shotB = await page.screenshot({ type: 'png' });
      await page.evaluate(() => {
        document.getElementById('contrast-hide')?.remove();
        document.querySelectorAll('[data-clip-text]').forEach((el) => {
          el.style.removeProperty('background-image');
          el.style.removeProperty('background-color');
          delete el.dataset.clipText;
        });
      });
      const results = await page.evaluate(analyzeFn, {
        a64: shotA.toString('base64'), b64: shotB.toString('base64'),
        items: subset, innerWidth: width });
      for (const r of results) {
        const prev = best.get(r.idx);
        const score = (x) => x.glyphPixels >= 3 ? x.ratioP50 : -1;
        if (!prev || score(r) > score(prev)) best.set(r.idx, r);
      }
    }
    // Second pass at page bottom for fixed/sticky nodes: their
    // collected page rect is their natural (often document-end)
    // position, while on screen they stick to the viewport bottom.
    // Re-collect there and match back by kind/class/text order.
    await page.evaluate(() => scrollTo(0, document.body.scrollHeight));
    await page.waitForTimeout(90);
    const syB = await page.evaluate(() => scrollY);
    const fresh = await page.evaluate(collectFn);
    const queues = new Map();
    for (const it of items) {
      if (!it.fixed) continue;
      const k = `${it.kind}|${it.cls}|${it.text}`;
      if (!queues.has(k)) queues.set(k, []);
      queues.get(k).push(it.idx);
    }
    const subsetB = [];
    for (const f of fresh) {
      if (!f.fixed) continue;
      const q = queues.get(`${f.kind}|${f.cls}|${f.text}`);
      if (!q || !q.length) continue;
      subsetB.push({ ...f, idx: q.shift(), y: f.y - syB });
    }
    if (subsetB.length) {
      const shotA = await page.screenshot({ type: 'png' });
      await page.evaluate(() => {
        const st = document.createElement('style');
        st.id = 'contrast-hide';
        st.textContent = window.__hideCss;
        document.head.appendChild(st);
      });
      await page.waitForTimeout(40);
      const shotB = await page.screenshot({ type: 'png' });
      await page.evaluate(() =>
        document.getElementById('contrast-hide')?.remove());
      const results = await page.evaluate(analyzeFn, {
        a64: shotA.toString('base64'), b64: shotB.toString('base64'),
        items: subsetB, innerWidth: width });
      for (const r of results) {
        const prev = best.get(r.idx);
        const score = (x) => x.glyphPixels >= 3 ? x.ratioP50 : -1;
        if (!prev || score(r) > score(prev)) best.set(r.idx, r);
      }
    }
    return items.map((it) => best.get(it.idx) ||
      { ...it, glyphPixels: 0, maxDiff: 0, ratioP20: 0, ratioP50: 0,
        ratioMin: 0 });
  } finally {
    await page.close();
  }
}

function failuresOf(results) {
  return results.filter((r) =>
    r.glyphPixels < 3 || r.ratioP50 < THRESHOLD);
}

async function main() {
  const browser = await chromium.launch(
    { executablePath: EXE, args: ['--no-sandbox'] });
  try {
    if (selfTest) {
      // Deliberate break: white-on-white + pale-grey-on-white must be
      // caught; a healthy dark-on-white control must pass.
      const url = 'file://' + path.join(ROOT, 'docs/cases',
        'chat-chatgpt.html');
      const inject =
        '<p style="color:#ffffff;background:#ffffff;font-size:16px">' +
        '白底白字探针</p>' +
        '<p style="color:#c9c9c9;background:#ffffff;font-size:16px">' +
        '浅灰低对比探针</p>' +
        '<p style="color:#111111;background:#ffffff;font-size:16px">' +
        '正常对比探针</p>';
      const results = await auditPage(browser, url, 1180, inject);
      const probe = (t) => results.find((r) => r.text.includes(t));
      const white = probe('白底白字探针');
      const pale = probe('浅灰低对比探针');
      const ok = probe('正常对比探针');
      const caught = (r) => r && (r.glyphPixels < 3 ||
        r.ratioP50 < THRESHOLD);
      console.log('self-test white-on-white:', JSON.stringify(white));
      console.log('self-test pale-on-white :', JSON.stringify(pale));
      console.log('self-test healthy       :', JSON.stringify(ok));
      const pass = caught(white) && caught(pale) && ok &&
        !caught(ok);
      console.log(pass
        ? 'check_case_contrast --self-test PASS ' +
          '(white-on-white and low-contrast caught, healthy passes)'
        : 'check_case_contrast --self-test FAIL');
      process.exitCode = pass ? 0 : 1;
      return;
    }

    const targets = only || ALL;
    const report = { threshold: THRESHOLD, widths, cases: {} };
    let totalFail = 0, totalItems = 0, badCases = 0;
    const jobs = Math.max(1, Number(argVal('--jobs') || 3));
    let cursor = 0;
    const worker = async () => {
     while (cursor < targets.length) {
      const slug = targets[cursor++];
      const url = 'file://' + path.join(ROOT, 'docs/cases',
        slug + '.html');
      const perWidth = {};
      let caseFail = 0;
      for (const w of widths) {
        const results = await auditPage(browser, url, w);
        const fails = failuresOf(results);
        totalItems += results.length;
        totalFail += fails.length;
        caseFail += fails.length;
        perWidth[w] = { checked: results.length,
          minRatioP50: results.length
            ? Math.min(...results.map((r) => r.ratioP50)) : null,
          failures: fails };
      }
      report.cases[slug] = perWidth;
      if (caseFail) badCases++;
     }
    };
    await Promise.all(Array.from({ length: jobs }, worker));
    for (const slug of targets) {
      const perWidth = report.cases[slug];
      const caseFail = widths.reduce(
        (n, w) => n + perWidth[w].failures.length, 0);
      if (!caseFail) continue;
      console.log(`${slug}: ${caseFail} failing text nodes`);
      for (const w of widths) {
        for (const f of perWidth[w].failures.slice(0, 12)) {
          console.log(`  @${w} ratio=${f.ratioP50} glyph=${f.glyphPixels}` +
            ` maxDiff=${f.maxDiff} color=${f.color} ${f.kind}` +
            ` <${f.tag} class="${f.cls}"> "${f.text}"`);
        }
        const extra = perWidth[w].failures.length - 12;
        if (extra > 0) console.log(`  @${w} …and ${extra} more`);
      }
    }
    console.log(`case contrast: ${targets.length} cases x ` +
      `${widths.join('/')}px, ${totalItems} text nodes checked, ` +
      `${totalFail} failing (<${THRESHOLD}:1 or invisible) in ` +
      `${badCases} cases`);
    if (jsonOut) {
      fs.writeFileSync(jsonOut, JSON.stringify(report, null, 2));
      console.log(`report: ${jsonOut}`);
    }
    process.exitCode = totalFail ? 1 : 0;
  } finally {
    await browser.close();
  }
}

main().catch((e) => { console.error(e); process.exit(1); });
