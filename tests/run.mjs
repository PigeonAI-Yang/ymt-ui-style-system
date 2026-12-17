#!/usr/bin/env node
// Frontend test suite for ymt-ui-style-system cases.
// One style instance per run. Generic cases (state-machine must-verify list)
// + per-style signature cases from tests/styles/<style>.json.
// Exit 0 only if every case passes. A failing case names the state-machine
// state to return to (fix_loop). Never edit a test to match a broken page:
// fix the test only when the test itself is wrong, and say so in the report.
//
// Usage:
//   cd tests && npm install        # playwright-core only, no browser download
//   node run.mjs --style macos
//   node run.mjs --style macos --url file:///path/to/index.html --out ../evidence/macos
// Chromium: $CHROMIUM_PATH, else $PUPPETEER_EXECUTABLE_PATH, else
// /opt/hatch/bin/hatch-chromium-sandbox, else playwright-core default.
import { chromium } from 'playwright-core';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const skillRoot = path.resolve(here, '..');
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const style = opt('--style', 'macos');
const defaultUrl = 'file://' + path.resolve(skillRoot, '../../ts-spaces/ymt-ui-feng-ge-xuan-ze-qi/index.html');
const url = opt('--url', process.env.YMT_SELECTOR_URL || defaultUrl);
const outDir = path.resolve(opt('--out', path.join(skillRoot, 'evidence', style)));
const cfgPath = path.join(here, 'styles', `${style}.json`);
if (!fs.existsSync(cfgPath)) { console.error(`No per-style test config: ${cfgPath}. Add tests/styles/${style}.json first (signature selectors/search/window buttons/fonts).`); process.exit(2); }
const cfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
const onlyPrefixes=(opt('--only','')||'').split(',').filter(Boolean);
const updateBaseline=args.includes('--update-baseline');
fs.mkdirSync(outDir, { recursive: true });

const exe = process.env.CHROMIUM_PATH || process.env.PUPPETEER_EXECUTABLE_PATH ||
  (fs.existsSync('/opt/hatch/bin/hatch-chromium-sandbox') ? '/opt/hatch/bin/hatch-chromium-sandbox' : undefined);
const WIDTHS = [1180, 768, 390];
const results = [];
function record(id, state, name, pass, detail) {
  results.push({ id, state, name, pass: !!pass, detail: String(detail ?? '') });
  console.log(`${pass ? 'PASS' : 'FAIL'} [${state}] ${id} ${name}${detail ? ' — ' + detail : ''}`);
}
async function check(id, state, name, fn) {
  if (onlyPrefixes.length && !onlyPrefixes.some(p=>id.startsWith(p))) return;
  try { const d = await fn(); record(id, state, name, true, d); }
  catch (e) { record(id, state, name, false, e.message); }
}
const assert = (cond, msg) => { if (!cond) throw new Error(msg); };

const browser = await chromium.launch({ executablePath: exe, args: ['--no-sandbox'] });
async function openCase(viewportWidth, scheme = 'light') {
  const ctx = await browser.newContext({
    viewport: { width: Math.max(viewportWidth + 80, 430), height: 1000 },
    colorScheme: scheme,
    permissions: ['clipboard-read', 'clipboard-write'],
  });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  await page.goto(url);
  await page.waitForTimeout(600);
  await page.locator(`${cfg.cardSelector} .view-btn`).click();
  await page.waitForTimeout(500);
  // Drive the in-page width switcher to the tier under test.
  const mode = viewportWidth === 1180 ? 'desktop' : viewportWidth === 768 ? 'tablet' : 'phone';
  await page.locator(`#widthSeg button[data-wmode="${mode}"]`).click();
  await page.waitForTimeout(500);
  return { ctx, page, errors };
}
const fp = page => page.locator('#fpWrapPage .fp');

// ---------- render: three tiers x light/dark, screenshots, no truncation/overflow/occlusion ----------
for (const scheme of ['light', 'dark']) {
  for (const w of WIDTHS) {
    await check(`render-${scheme}-${w}`, 'render', `${scheme} ${w}px 打开/截图/无溢出无截断无遮挡`, async () => {
      const { ctx, page, errors } = await openCase(w, scheme);
      try {
        assert(await fp(page).count() === 1, 'full case .fp not found');
        assert((await fp(page).getAttribute('class')).includes(cfg.fpClass), `fp class missing ${cfg.fpClass}`);
        const shot = path.join(outDir, `test-screenshot-${scheme}-${w}.png`);
        await page.screenshot({ path: shot });
        const m = await page.evaluate(() => {
          const fp = document.querySelector('#fpWrapPage .fp');
          const title = fp.querySelector('.fp-tb-title');
          const h1 = fp.querySelector('h1');
          let occluded = false;
          if (h1) { const r = h1.getBoundingClientRect(); const el = (r.top >= 0 && r.top < innerHeight) ? document.elementFromPoint(r.left + r.width / 2, r.top + 10) : h1; occluded = !!el && el !== h1 && !h1.contains(el) && !el.contains(h1); }
          const clipped = [...fp.querySelectorAll('h1,h2,.fp-tb-title,button')].filter(e => e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).overflowX === 'visible').map(e => e.className + ':' + e.innerText.trim().slice(0, 20));
          return {
            docOverflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
            titleTruncated: title ? title.scrollWidth > title.clientWidth + 1 : null,
            titleText: title?.innerText, occluded, clipped: clipped.slice(0, 5),
            widthValue: document.getElementById('widthValue')?.innerText,
          };
        });
        assert(errors.length === 0, `pageerrors: ${errors.join('; ')}`);
        assert(m.docOverflow <= 1, `horizontal overflow ${m.docOverflow}px`);
        assert(!m.titleTruncated, `titlebar title truncated: ${m.titleText}`);
        assert(!m.occluded, 'h1 occluded by floating layer');
        assert(m.clipped.length === 0, `clipped text: ${m.clipped.join(', ')}`);
        return `shot=${path.basename(shot)} widthValue=${m.widthValue}`;
      } finally { await ctx.close(); }
    });
  }
}

// ---------- table/layout guardrail (2026-12-16, all styles) ----------
// A squeezed table column becomes one-character-per-line vertical text and
// passes overflow/truncation checks (it overflows *less*). These cases
// measure what eyeballing catches: vertical text, column floors, row
// height, occlusion of inputs/buttons, phone card labels + first row.
async function tableLayoutMeasure(page) {
  return page.evaluate(() => {
    const fp = document.querySelector('#fpWrapPage .fp');
    const visible = e => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e); return r.width > 0 && r.height > 0 && cs.display !== 'none' && cs.visibility !== 'hidden'; };
    const lineCount = e => {
      const range = document.createRange(); range.selectNodeContents(e);
      const tops = new Set([...range.getClientRects()].filter(r => r.width > 0).map(r => Math.round(r.top / 3)));
      return tops.size;
    };
    const vertical = [], narrowCols = [], tallRows = [], occluded = [];
    let tables = 0, cells = 0, maxRowH = 0, minColW = Infinity, tableIcons = 0;
    for (const t of fp.querySelectorAll('table')) {
      if (!visible(t)) continue;
      tables++;
      tableIcons += [...t.querySelectorAll('svg')].filter(visible).length;
      for (const tr of t.querySelectorAll('tbody tr')) {
        if (!visible(tr) || tr.classList.contains('tbl-head')) continue;
        const tableMode = getComputedStyle(tr).display === 'table-row';
        const rh = tr.getBoundingClientRect().height;
        if (tableMode) { maxRowH = Math.max(maxRowH, rh); if (rh > 96) tallRows.push(`${Math.round(rh)}px:${tr.innerText.trim().slice(0, 24)}`); }
        for (const td of tr.children) {
          if (!visible(td)) continue;
          cells++;
          const r = td.getBoundingClientRect(), text = td.innerText.trim();
          if (tableMode && text.length > 2) { minColW = Math.min(minColW, r.width); if (r.width < 72) narrowCols.push(`${Math.round(r.width)}px:${text.slice(0, 16)}`); }
          const lines = text.length >= 3 ? lineCount(td) : 1;
          if (lines >= 3 && text.length / lines <= 2.05) vertical.push(`cell ${lines}行:${text.slice(0, 16)}`);
        }
      }
    }
    // Leaf text blocks outside tables: same vertical-text failure.
    for (const e of fp.querySelectorAll('p,li,span,a,button,h1,h2,h3,h4,div')) {
      if (e.children.length || e.closest('table') || !visible(e)) continue;
      const text = e.innerText?.trim() || '';
      if (text.length < 3 || getComputedStyle(e).writingMode.startsWith('vertical')) continue;
      const r = e.getBoundingClientRect();
      if (r.width >= 44) continue;
      const lines = lineCount(e);
      if (lines >= 3 && text.length / lines <= 2.05) vertical.push(`text ${lines}行 w=${Math.round(r.width)}:${text.slice(0, 16)}`);
    }
    // Occlusion beyond h1: every visible input/button must be topmost at
    // its centre after scrolling it into view.
    for (const e of fp.querySelectorAll('input,button,textarea,select')) {
      if (!visible(e)) continue;
      e.scrollIntoView({ block: 'center', inline: 'nearest' });
      const r = e.getBoundingClientRect();
      const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
      if (cx < 0 || cy < 0 || cx >= innerWidth || cy >= innerHeight) continue;
      const top = document.elementFromPoint(cx, cy);
      if (top && top !== e && !e.contains(top) && !top.contains(e) && !top.closest('label')?.contains(e))
        occluded.push(`${e.tagName}.${String(e.className).slice(0, 24)} covered by ${top.tagName}.${String(top.className).slice(0, 24)}`);
    }
    window.scrollTo(0, 0);
    return { tables, cells, vertical: vertical.slice(0, 6), narrowCols: narrowCols.slice(0, 6),
      tallRows: tallRows.slice(0, 4), occluded: occluded.slice(0, 6),
      maxRowH: Math.round(maxRowH), minColW: minColW === Infinity ? null : Math.round(minColW), tableIcons };
  });
}
for (const w of WIDTHS) {
  await check(`table-layout-${w}`, 'layout', `${w}px 表格无竖字单排/列宽下限/行高上限/输入按钮无遮挡`, async () => {
    const { ctx, page } = await openCase(w);
    try {
      const m = await tableLayoutMeasure(page);
      assert(m.vertical.length === 0, `vertical one-char-per-line text: ${m.vertical.join(' | ')}`);
      assert(m.narrowCols.length === 0, `text columns below 72px floor: ${m.narrowCols.join(' | ')}`);
      assert(m.tallRows.length === 0, `data rows over 96px: ${m.tallRows.join(' | ')}`);
      assert(m.occluded.length === 0, `inputs/buttons occluded: ${m.occluded.join(' | ')}`);
      if (w === 390 && m.tables > 0) {
        const phone = await page.evaluate(() => {
          const t = document.querySelector('#fpWrapPage .fp table');
          const rows = [...t.querySelectorAll('tbody tr')].filter(tr => !tr.classList.contains('tbl-head'));
          const first = rows[0];
          const labels = first ? [...first.children].map(td => td.dataset.label || '') : [];
          return { firstVisible: !!first && first.getBoundingClientRect().height > 0,
            firstText: first?.innerText.trim().slice(0, 30), labels };
        });
        assert(phone.firstVisible, 'phone card stack hides first data row');
        assert(phone.labels.every(l => l.length > 0), `phone cards missing field labels: ${JSON.stringify(phone.labels)}`);
        return `tables=${m.tables} cells=${m.cells} phoneCards=labelled firstRow="${phone.firstText}"`;
      }
      return `tables=${m.tables} cells=${m.cells} minColW=${m.minColW} maxRowH=${m.maxRowH} tableIcons=${m.tableIcons}`;
    } finally { await ctx.close(); }
  });
}
await check('table-icons-cross-tier', 'icons', '表格图标列跨档不消失', async () => {
  const counts = {};
  for (const w of WIDTHS) {
    const { ctx, page } = await openCase(w);
    try { counts[w] = (await tableLayoutMeasure(page)).tableIcons; }
    finally { await ctx.close(); }
  }
  if (counts[1180] > 0) assert(counts[768] > 0 && counts[390] > 0,
    `table icons vanish at smaller tiers: ${JSON.stringify(counts)}`);
  return `tableIcons=${JSON.stringify(counts)}`;
});

// MD document tab tables obey the same table rules (2026-12-16): the MD
// pane rendered bare <table> with no wrapper/floors, outside table-layout-*
// which only measures #fpWrapPage. Measure the MD pane itself per tier.
for (const w of WIDTHS) {
  await check(`md-table-layout-${w}`, 'layout', `${w}px MD文档页签表格无竖字单排/列宽下限/手机卡片标签`, async () => {
    const { ctx, page } = await openCase(w);
    try {
      await page.locator('button[data-view="md"]').click();
      await page.waitForTimeout(400);
      const m = await page.evaluate(() => {
        const doc = document.querySelector('#mdDoc');
        const visible = e => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e); return r.width > 0 && r.height > 0 && cs.display !== 'none' && cs.visibility !== 'hidden'; };
        const lineCount = e => { const range = document.createRange(); range.selectNodeContents(e);
          return new Set([...range.getClientRects()].filter(r => r.width > 0).map(r => Math.round(r.top / 3))).size; };
        const vertical = [], narrowCols = [], tallRows = [];
        let tables = 0, cells = 0, minColW = Infinity, maxRowH = 0, firstText = '', labels = [];
        for (const t of doc.querySelectorAll('table')) {
          if (!visible(t)) continue;
          tables++;
          const rows = [...t.querySelectorAll('tbody tr')];
          if (rows[0]) { firstText = rows[0].innerText.trim().slice(0, 30);
            labels = [...rows[0].children].map(td => td.dataset.label || ''); }
          for (const tr of rows) {
            if (!visible(tr)) continue;
            const tableMode = getComputedStyle(tr).display === 'table-row';
            const rh = tr.getBoundingClientRect().height;
            if (tableMode) { maxRowH = Math.max(maxRowH, rh); if (rh > 96) tallRows.push(`${Math.round(rh)}px:${tr.innerText.trim().slice(0, 24)}`); }
            for (const td of tr.children) {
              if (!visible(td)) continue;
              cells++;
              const r = td.getBoundingClientRect(), text = td.innerText.trim();
              if (tableMode && text.length > 2) { minColW = Math.min(minColW, r.width);
                if (r.width < 72) narrowCols.push(`${Math.round(r.width)}px:${text.slice(0, 16)}`); }
              const lines = text.length >= 3 ? lineCount(td) : 1;
              if (lines >= 3 && text.length / lines <= 2.05) vertical.push(`cell ${lines}行:${text.slice(0, 16)}`);
            }
          }
        }
        return { tables, cells, vertical: vertical.slice(0, 6), narrowCols: narrowCols.slice(0, 6),
          tallRows: tallRows.slice(0, 4), minColW: minColW === Infinity ? null : Math.round(minColW),
          maxRowH: Math.round(maxRowH), firstText, labels,
          wrapped: !!doc.querySelector('.md-tbl-wrap table') };
      });
      assert(m.tables > 0, 'MD pane has no table');
      assert(m.wrapped, 'MD table not inside .md-tbl-wrap scroll wrapper');
      assert(m.vertical.length === 0, `MD vertical one-char-per-line text: ${m.vertical.join(' | ')}`);
      assert(m.narrowCols.length === 0, `MD text columns below 72px floor: ${m.narrowCols.join(' | ')}`);
      assert(m.tallRows.length === 0, `MD data rows over 96px: ${m.tallRows.join(' | ')}`);
      assert(m.firstText.length > 0, 'MD first data row hidden');
      assert(m.labels.every(l => l.length > 0), `MD cells missing field labels: ${JSON.stringify(m.labels)}`);
      return `mdTables=${m.tables} cells=${m.cells} minColW=${m.minColW} maxRowH=${m.maxRowH} firstRow="${m.firstText}"`;
    } finally { await ctx.close(); }
  });
}

// Hidden columns must be discoverable (Yang, 2026-12-16): inject a
// 14-column table into the case and the MD pane at tablet width; the
// scroll wrapper must show a hint, columns cap at 320px with ellipsis,
// and clicking a truncated cell bubbles the full text.
await check('table-overflow-768', 'layout', '768px 多列表格横滚提示/列宽上限省略号/气泡全文', async () => {
  const { ctx, page } = await openCase(768);
  try {
    const m = await page.evaluate(() => {
      const heads = ['标题','平台','状态','负责人','排期','渠道','类型','优先级','预算','备注','链接','来源','更新','操作'];
      const long = '春季新品发布长文完整标题不能被截断看不见全文内容说明';
      const mk = () => {
        const wrap = document.createElement('div');
        wrap.className = 'fp-tbl-wrap md-tbl-wrap';
        wrap.innerHTML = '<table><thead><tr>' + heads.map(h => `<th>${h}</th>`).join('') +
          '</tr></thead><tbody><tr>' + heads.map((h, i) =>
            `<td>${i === 0 ? long : h + '内容字段值'}</td>`).join('') + '</tr></tbody></table>';
        return wrap;
      };
      const fpMain = document.querySelector('#fpWrapPage .fp-main') || document.querySelector('#fpWrapPage .fp');
      const w1 = mk(); w1.id = 'overflow-probe'; fpMain.appendChild(w1);
      const md = document.querySelector('#mdDoc');
      const w2 = mk(); w2.className = 'md-tbl-wrap'; md.appendChild(w2);
      const pane = md.closest('.pane'); const prevDisplay = pane.style.display;
      pane.style.display = 'block';  // MD pane hidden until tab click; measure real layout
      enhanceTables();
      const probe = w => {
        const td = w.querySelector('tbody td');
        const hint = w.parentNode.querySelector(':scope > .tbl-scroll-hint');
        return { scrollable: w.scrollWidth > w.clientWidth + 2,
          hint: !!hint && hint.innerText.includes('左右滑动'),
          colW: Math.round(td.getBoundingClientRect().width),
          truncated: td.scrollWidth > td.clientWidth + 2,
          title: td.title || '', full: td.dataset.full || '' };
      };
      const out = { fp: probe(w1), md: probe(w2), long };
      pane.style.display = prevDisplay;
      return out;
    });
    for (const [k, v] of Object.entries({ fp: m.fp, md: m.md })) {
      assert(v.scrollable, `${k} 14-col table not horizontally scrollable`);
      assert(v.hint, `${k} scrollable table missing visible scroll hint`);
      assert(v.colW <= 322, `${k} column exceeds 320px cap: ${v.colW}`);
      assert(v.truncated && v.title === m.long && v.full === m.long,
        `${k} truncated cell lacks ellipsis title/full text: ${JSON.stringify(v)}`);
    }
    await page.evaluate(() => {
      document.querySelector('#overflow-probe tbody td').click();
    });
    await page.waitForTimeout(200);
    const bubble = await page.evaluate(() => document.querySelector('.cell-bubble')?.innerText || '');
    assert(bubble === m.long, `click bubble does not show full text: "${bubble}"`);
    return `fpColW=${m.fp.colW} mdColW=${m.md.colW} hint+bubble ok`;
  } finally { await ctx.close(); }
});

// Floating bubbles (nameplate/identity/toast/tooltip/popover/message bubble):
// text must stay inside the bubble at phone width, even with long text.
// 2026-12-17: Muse top nameplate text overflowed its pill, squeezed by the
// side buttons; overflow checks missed it because the pill itself fit.
await check('floating-bubble-overflow-390', 'layout', '390px 悬浮气泡文字不超出气泡范围', async () => {
  const { ctx, page } = await openCase(390);
  try {
    const m = await page.evaluate(() => {
      const fp = document.querySelector('#fpWrapPage .fp');
      const fpR = fp.getBoundingClientRect();
      const visible = e => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
        return r.width > 0 && r.height > 0 && cs.display !== 'none' && cs.visibility !== 'hidden'; };
      const sel = '[class*="bubble"],[class*="nameplate"],[class*="identity"],[class*="toast"],[class*="tooltip"],[class*="popover"]';
      // Shared floating-bubble probe so every style is really measured,
      // even styles whose case has no bubble of its own.
      const probe = document.createElement('div');
      probe.className = 'cell-bubble';
      probe.textContent = 'Finch · AI 省钱助手完整名称不能超出悬浮气泡范围外面去';
      probe.style.cssText = 'position:fixed;top:8px;left:50%;transform:translateX(-50%)';
      document.body.appendChild(probe);
      const els = [...fp.querySelectorAll(sel), probe].filter(visible);
      // Stress: long text in leaf bubbles must wrap or ellipsis-clip inside.
      for (const e of els) if (!e.children.length && e.innerText.trim())
        e.textContent = 'Finch · AI 省钱助手完整名称不能超出悬浮气泡范围外面去';
      const bad = [];
      for (const e of els) {
        if (!visible(e)) continue;
        const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
        const clipped = cs.overflowX === 'hidden' || cs.overflow === 'hidden';
        if (r.right > Math.max(fpR.right, innerWidth) + 2 || r.left < Math.min(fpR.left, 0) - 2)
          bad.push(`bubble outside case ${String(e.className).slice(0,40)} right=${Math.round(r.right)} fpRight=${Math.round(fpR.right)}`);
        if (clipped || e.children.length) continue;
        const range = document.createRange(); range.selectNodeContents(e);
        for (const tr of range.getClientRects()) {
          if (tr.width && (tr.right > r.right + 2 || tr.left < r.left - 2 || tr.bottom > r.bottom + 2)) {
            bad.push(`text outside bubble ${String(e.className).slice(0,40)} textRight=${Math.round(tr.right)} bubbleRight=${Math.round(r.right)}`);
            break;
          }
        }
      }
      return { bubbles: els.length, bad: bad.slice(0, 6) };
    });
    assert(m.bad.length === 0, `floating bubble text overflow: ${m.bad.join(' | ')}`);
    return `bubbles=${m.bubbles} longTextStress=inside`;
  } finally { await ctx.close(); }
});


// ---------- text restraint (2026-12-17, all styles) ----------
// Yang: originals carry meaning by icons/interaction/habit, not by
// paragraphs explaining every function; our cases piled text and the
// cognitive load proved distillation missed the original's text
// density. Measure the case first screen (desktop 800px / phone 700px
// from the case top) against this style's own text_restraint budget
// in styles/<style>.yaml: visible chars, long explanation blocks
// (>60 chars), over-long labels, meta-explanation phrases, whitespace
// floor. 2026-12-17 measurement of all 29 cases: desktop 182-325
// chars, phone 76-152, zero >60-char blocks, labels mostly <=8.
// One over-long label is tolerated (a single compound control name)
// but reported in the detail; a second one, or any label over 28
// chars, fails. aria-labels are not visible copy and not counted.
function textRestraintBudget() {
  const yamlPath = path.join(skillRoot, 'styles', `${style}.yaml`);
  const text = fs.readFileSync(yamlPath, 'utf8');
  const grab = (re, what) => {
    const m = text.match(re);
    assert(m, `styles/${style}.yaml text_restraint missing ${what}`);
    return m.slice(1).map(Number);
  };
  const [budget1180, budget390] = grab(/桌面1180≤(\d+)字,手机390≤(\d+)字/, 'first-screen budget');
  const [labelLimit] = grab(/标签\/按钮≤(\d+)字/, 'label limit');
  const [longBlockMax] = grab(/长说明块≤(\d+)块/, 'long-block allowance');
  const [ws1180, ws390] = grab(/桌面留白≥(\d+)%,手机留白≥(\d+)%/, 'whitespace floor');
  return { budget1180, budget390, labelLimit, longBlockMax, ws1180, ws390 };
}
async function textRestraintMeasure(page, firstScreenH) {
  return page.evaluate(H => {
    const fp = document.querySelector('#fpWrapPage .fp');
    const fr = fp.getBoundingClientRect();
    const top = fr.top, bottom = top + H;
    const vis = e => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
      return r.width > 0 && r.height > 0 && cs.display !== 'none' &&
        cs.visibility !== 'hidden' && Number(cs.opacity) > 0; };
    const inFirst = r => r.bottom > top + 1 && r.top < bottom - 1;
    let chars = 0, textArea = 0;
    const walker = document.createTreeWalker(fp, NodeFilter.SHOW_TEXT);
    let n;
    while (n = walker.nextNode()) {
      const t = n.textContent.replace(/\s+/g, '');
      if (!t) continue;
      const el = n.parentElement;
      if (!el || !vis(el)) continue;
      const range = document.createRange(); range.selectNodeContents(n);
      const all = [...range.getClientRects()].filter(r => r.width > 0);
      const inside = all.filter(inFirst);
      if (!inside.length) continue;
      chars += Math.round(t.length * inside.length / Math.max(all.length, 1));
      for (const r of inside) textArea += r.width * r.height;
    }
    const blocks = [];
    for (const e of fp.querySelectorAll('p,li,h1,h2,h3,h4,td,th,blockquote,figcaption,div,span,a,button,label')) {
      if (e.children.length && !/^(P|LI|H1|H2|H3|H4|TD|TH|BLOCKQUOTE|FIGCAPTION)$/.test(e.tagName)) continue;
      const host = e.closest('p,li,td,th,blockquote');
      if (host && e !== host) continue;
      if (!vis(e) || !inFirst(e.getBoundingClientRect())) continue;
      const t = (e.innerText || '').replace(/\s+/g, ' ').trim();
      if (t) blocks.push(t);
    }
    const longBlocks = blocks.filter(t => t.replace(/\s/g, '').length > 60);
    const labels = [];
    for (const e of fp.querySelectorAll('button,a,[class*="pill"],[class*="badge"],[class*="chip"],[class*="tag"],label')) {
      if ([...e.children].some(c => c.tagName !== 'svg' && c.tagName !== 'SVG')) continue;
      if (!vis(e) || !inFirst(e.getBoundingClientRect())) continue;
      const t = (e.innerText || '').replace(/\s+/g, ' ').trim();
      if (t) labels.push(t);
    }
    const metaRes = [
      /点击.{0,8}(查看|打开|切换|进入|展开|收起|关闭|选择|跳转)/,
      /(点|按)(这里|此处|下面|上方|下方|按钮).{0,8}(查看|打开|切换|进入|展开)/,
      /通过点击/, /使用说明|操作说明|功能介绍|使用方法|操作指南|如何使用|使用教程/,
      /(本页面|这个页面|此页面|本界面|这个界面|本案例|这个案例|本页).{0,14}(展示|演示|介绍|说明|用于|可以|支持)/,
      /在这里(你)?可以/, /支持.{0,12}功能/,
      /(鼠标)?悬停.{0,6}(查看|显示|展开)|长按.{0,6}(查看|打开)/,
      /click (here )?to (view|open|see|switch)/i, /hover to (view|see|reveal)/i,
      /this (page|case|demo) (shows|demonstrates|is)/i, /how to use/i,
    ];
    const meta = blocks.filter(t => metaRes.some(re => re.test(t)));
    return { chars, blocks: blocks.length,
      longBlocks: longBlocks.map(t => t.slice(0, 40)),
      labels: labels.map(t => ({ t: t.slice(0, 32), len: t.replace(/\s/g, '').length }))
        .sort((a, b) => b.len - a.len),
      meta: meta.map(t => t.slice(0, 40)),
      whitespace: Math.round((1 - textArea / (fr.width * H)) * 1000) / 10 };
  }, firstScreenH);
}
for (const [w, h] of [[1180, 800], [390, 700]]) {
  await check(`text-restraint-${w}`, 'layout', `${w}px 首屏文字克制: 字数预算/长说明块/超长标签/元解释/留白`, async () => {
    const b = textRestraintBudget();
    const budget = w === 1180 ? b.budget1180 : b.budget390;
    const wsFloor = w === 1180 ? b.ws1180 : b.ws390;
    const { ctx, page } = await openCase(w);
    try {
      const m = await textRestraintMeasure(page, h);
      const overLabels = m.labels.filter(l => l.len > b.labelLimit);
      const maxLabel = m.labels[0]?.len || 0;
      assert(m.chars <= budget,
        `first-screen chars=${m.chars} > budget ${budget} (text piled up; cut copy, let icons/interaction carry it)`);
      assert(m.longBlocks.length <= b.longBlockMax,
        `long explanation blocks (>60 chars)=${m.longBlocks.length} > ${b.longBlockMax}: ${m.longBlocks.join(' | ')}`);
      assert(m.meta.length === 0,
        `meta-explanation in first screen: ${m.meta.join(' | ')} (explain by icon/affordance, not words)`);
      assert(overLabels.length <= 1 && maxLabel <= 28,
        `over-long labels (>${b.labelLimit} chars)=${overLabels.length} max=${maxLabel}: ${overLabels.map(l => l.t).join(' | ')}`);
      assert(m.whitespace >= wsFloor,
        `whitespace=${m.whitespace}% < floor ${wsFloor}% (first screen too dense)`);
      return `chars=${m.chars}/${budget} longBlocks=${m.longBlocks.length}/${b.longBlockMax} ` +
        `maxLabel=${maxLabel}/${b.labelLimit} overLabels=${overLabels.length} meta=0 whitespace=${m.whitespace}%>=${wsFloor}%`;
    } finally { await ctx.close(); }
  });
}

// Mobile navigation: sidebar becomes top bar + bottom bar (390 only).
await check('mobile-top-bottom-bar', 'layout', '手机侧边栏变顶部栏+底部栏', async () => {
  const { ctx, page } = await openCase(390);
  try {
    const m = await page.evaluate(() => {
      const fp = document.querySelector('#fpWrapPage .fp');
      const vis = e => !!e && e.getBoundingClientRect().width > 0 &&
        e.getBoundingClientRect().height > 0 && getComputedStyle(e).display !== 'none';
      const sidebar = fp.querySelector('.fp-sidebar');
      const top = fp.querySelector('.fp-topnav');
      const bottom = fp.querySelector(':scope > .fp-bottomnav');
      const fpR = fp.getBoundingClientRect();
      const bR = bottom?.getBoundingClientRect();
      return {
        sidebarVisible: vis(sidebar),
        topVisible: vis(top), topButtons: top ? top.querySelectorAll('button').length : 0,
        bottomVisible: vis(bottom),
        bottomButtons: bottom ? bottom.querySelectorAll('button').length : 0,
        bottomAtCaseBottom: !!bR && Math.abs(bR.bottom - fpR.bottom) < 4,
        bottomSticky: bottom ? getComputedStyle(bottom).position : null,
      };
    });
    assert(!m.sidebarVisible, 'phone sidebar still visible (must become top+bottom bars)');
    assert(m.topVisible && m.topButtons >= 3, `top bar missing: ${JSON.stringify(m)}`);
    assert(m.bottomVisible && m.bottomButtons >= 3, `bottom bar missing: ${JSON.stringify(m)}`);
    assert(m.bottomSticky === 'sticky', `bottom bar not sticky: ${m.bottomSticky}`);
    // Bottom bar buttons really work (delegate to nav, mark active).
    const btn = fp(page).locator('.fp-bottomnav button').nth(1);
    await btn.scrollIntoViewIfNeeded(); await btn.click(); await page.waitForTimeout(300);
    const on = await btn.evaluate(e => e.classList.contains('on'));
    assert(on, 'bottom bar button click did not activate');
    return `topButtons=${m.topButtons} bottomButtons=${m.bottomButtons} sticky=${m.bottomSticky} atBottom=${m.bottomAtCaseBottom}`;
  } finally { await ctx.close(); }
});

// ---------- mobile auto-tier ----------
await check('mobile-auto-tier', 'render', '手机视口打开自动切390档', async () => {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  const page = await ctx.newPage();
  try {
    await page.goto(url); await page.waitForTimeout(600);
    await page.locator(`${cfg.cardSelector} .view-btn`).click(); await page.waitForTimeout(500);
    const v = await page.evaluate(() => document.getElementById('widthValue')?.innerText);
    assert(v === '390', `widthValue=${v}, expected 390`);
    return `widthValue=${v}`;
  } finally { await ctx.close(); }
});

// ---------- content completeness ----------
await check('content-12-chapters', 'intake', '完整12章内容未简化', async () => {
  const { ctx, page } = await openCase(1180);
  try {
    const n = await fp(page).locator('.fp-sec-head').count();
    assert(n === 12, `sections=${n}`);
    return `sections=${n}`;
  } finally { await ctx.close(); }
});

// ---------- signature elements + SVG icons ----------
for (const sig of cfg.signature || []) {
  await check(`signature-${sig.selector}`, sig.state || 'signature_check', `标志性元素: ${sig.name}`, async () => {
    const { ctx, page } = await openCase(1180);
    try {
      const n = await fp(page).locator(sig.selector).count();
      assert(n >= (sig.min || 1), `count=${n} < ${sig.min || 1}`);
      return `count=${n}`;
    } finally { await ctx.close(); }
  });
}
await check('icons-svg', 'icons', '图标为SVG且无emoji凑图标', async () => {
  const { ctx, page } = await openCase(1180);
  try {
    const m = await fp(page).evaluate(el => ({
      svgs: el.querySelectorAll('svg').length,
      emoji: (el.innerText.match(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/gu) || []).length,
    }));
    assert(m.svgs >= 20, `svg count=${m.svgs}`);
    assert(m.emoji === 0, `emoji in case text=${m.emoji}`);
    return `svg=${m.svgs} emoji=${m.emoji}`;
  } finally { await ctx.close(); }
});

// ---------- typography: fonts really loaded ----------
await check('fonts-loaded', 'typography', '字体真加载(非只写名字)', async () => {
  const { ctx, page } = await openCase(1180);
  try {
    const m = await page.evaluate(async fonts => {
      await document.fonts.ready;
      const faces = [...document.fonts].map(f => ({ family: f.family, status: f.status }));
      return fonts.map(name => ({ name, check: document.fonts.check(`16px "${name}"`), faces: faces.filter(f => f.family.includes(name)) }));
    }, cfg.fonts || []);
    const bad = m.filter(f => !f.check || (f.faces.length && !f.faces.some(x => x.status === 'loaded')));
    assert(bad.length === 0, `not loaded: ${JSON.stringify(bad)} (offline sandbox font fetch may be the cause; that is a waivable item only with user waiver)`);
    return m.map(f => `${f.name}:loaded`).join(' ');
  } finally { await ctx.close(); }
});

// ---------- material ----------
if (cfg.material) await check('material', 'material', '材质实现(计算样式)', async () => {
  const { ctx, page } = await openCase(1180);
  try {
    const prop = cfg.material.property || 'backdropFilter';
    const want = cfg.material.contains || cfg.material.backdropFilterContains;
    const v = await fp(page).locator(cfg.material.selector).first().evaluate((e, pr) => getComputedStyle(e)[pr], prop);
    assert(v && String(v).includes(want), `${prop}=${v}, expected contains ${want}`);
    return `${prop}=${v}`;
  } finally { await ctx.close(); }
});
// ---------- signature component interaction (per-style) ----------
if (cfg.sigTest) await check('signature-interaction', 'components', `标志性组件真交互: ${cfg.sigTest.name || ''}`, async () => {
  const { ctx, page } = await openCase(1180);
  try {
    for (const step of cfg.sigTest.steps || []) {
      if (step.click) { const el = fp(page).locator(step.click).first(); await el.scrollIntoViewIfNeeded(); await el.click(); }
      if (step.fill) await fp(page).locator(step.fill[0]).first().fill(step.fill[1]);
      if (step.press) await page.keyboard.press(step.press);
      if (step.hover) await fp(page).locator(step.hover).first().hover();
      await page.waitForTimeout(step.wait || 350);
    }
    const ex = cfg.sigTest.expect || {};
    const el = fp(page).locator(ex.selector).first();
    assert(await el.count() === 1, `expect selector ${ex.selector} count=${await el.count()}`);
    const m = await el.evaluate(e => ({ text: e.innerText || '', cls: String(e.className), display: getComputedStyle(e).display, visibility: getComputedStyle(e).visibility, pressed: e.getAttribute('aria-pressed') }));
    if (ex.visible) assert(m.display !== 'none' && m.visibility !== 'hidden', `expected visible, got ${JSON.stringify(m)}`);
    if (ex.textIncludes) assert(m.text.includes(ex.textIncludes), `text "${m.text.slice(0,80)}" missing "${ex.textIncludes}"`);
    if (ex.classIncludes) assert(m.cls.includes(ex.classIncludes), `class "${m.cls}" missing "${ex.classIncludes}"`);
    if (ex.pressed) assert(m.pressed === ex.pressed, `aria-pressed=${m.pressed}`);
    return `steps=${(cfg.sigTest.steps||[]).length} expect ${ex.selector} ok text="${m.text.trim().slice(0,40)}"`;
  } finally { await ctx.close(); }
});
if (cfg.motionCheck) await check('signature-motion', 'motion', '标志性动效计算样式', async () => {
  const { ctx, page } = await openCase(1180);
  try {
    const v = await fp(page).locator(cfg.motionCheck.selector).first().evaluate((e, pr) => getComputedStyle(e)[pr], cfg.motionCheck.property);
    assert(v && !/^(none|0s|0ms)$/.test(String(v).trim()), `${cfg.motionCheck.property}=${v}`);
    if (cfg.motionCheck.contains) assert(String(v).includes(cfg.motionCheck.contains), `${cfg.motionCheck.property}=${v} missing ${cfg.motionCheck.contains}`);
    return `${cfg.motionCheck.property}=${v}`;
  } finally { await ctx.close(); }
});


// ---------- numeric design tokens (brand styles) ----------
for (const nc of cfg.numericChecks || []) {
  await check(`numeric-${nc.kind || nc.selector}-${nc.property}`, nc.state || 'layout', `设计数值: ${nc.name}`, async () => {
    const { ctx, page } = await openCase(nc.width || 1180);
    try {
      if (nc.kind === 'arrow-icon') {
        const m = await fp(page).locator(nc.selector).first().evaluate(e => {
          const svg = e.querySelector('[class*="arrow"] svg') || e.querySelector('svg'), path = svg && svg.querySelector('path');
          const r = svg ? svg.getBoundingClientRect() : null;
          const cw = svg ? parseFloat(getComputedStyle(svg).width) : 0;
          return { has: !!path, d: path && path.getAttribute('d'),
            stroke: path && getComputedStyle(path).stroke,
            color: svg && getComputedStyle(svg).color,
            w: r && Math.round(r.width || cw), h: r && Math.round(r.height || cw) };
        });
        assert(m.has && m.d, `send button has no arrow SVG path: ${JSON.stringify(m)}`);
        assert(m.w >= 12 && m.w <= 22, `arrow icon width=${m.w} outside 12-22`);
        assert(m.stroke && m.stroke !== 'none', `arrow stroke invisible: ${m.stroke}`);
        return `arrow ${m.w}x${m.h} stroke=${m.stroke}`;
      }
      if (nc.kind === 'icon-distinct') {
        const crypto = await import('node:crypto');
        const d = await fp(page).locator(nc.selector).first().evaluate(e => {
          const paths=[...e.querySelectorAll('svg path')].map(p=>p.getAttribute('d')||'');
          return paths.join('|');
        });
        const hash = crypto.createHash('sha256').update(d).digest('hex').slice(0,16);
        assert(d, 'send icon path empty');
        assert(!(nc.notHashes||[]).includes(hash), `send icon hash ${hash} same as another brand style`);
        assert(hash === nc.hash, `send icon hash ${hash} != expected ${nc.hash} (icon changed without updating guardrail)`);
        return `send icon hash=${hash} distinct`;
      }
      if (nc.kind === 'icon-stroke-ratio') {
        // Stroke must tier down with render size: effective stroke =
        // strokeWidth/viewBox*renderWidth; ratio vs glyph bbox width capped.
        // A thick stroke on a small glyph (scaled-down icon) fails here.
        const m = await fp(page).locator(nc.selector).first().evaluate(e => {
          const svg = e.tagName === 'svg' ? e : e.querySelector('svg');
          const shapes = svg ? [...svg.querySelectorAll('path,rect,circle')] : [];
          const r = svg ? svg.getBoundingClientRect() : null;
          const vb = svg && svg.viewBox && svg.viewBox.baseVal.width || 24;
          let glyph = 0, stroke = 0, x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
          for (const sh of shapes) {
            try { const b = sh.getBBox();
              x0 = Math.min(x0, b.x); y0 = Math.min(y0, b.y);
              x1 = Math.max(x1, b.x + b.width); y1 = Math.max(y1, b.y + b.height);
            } catch {}
            stroke = Math.max(stroke, parseFloat(getComputedStyle(sh).strokeWidth) || 0);
          }
          if (x1 > x0) glyph = Math.max(x1 - x0, y1 - y0);
          const scale = r ? r.width / vb : 0;
          return { render: r && +r.width.toFixed(1), glyphPx: +(glyph * scale).toFixed(1),
            effStroke: +(stroke * scale).toFixed(2), ratio: glyph ? +(stroke / glyph).toFixed(3) : null,
            fill: shapes[0] && getComputedStyle(shapes[0]).fill };
        });
        assert(m.ratio !== null && m.ratio <= (nc.maxRatio ?? 0.1),
          `icon stroke/glyph ratio=${m.ratio} > ${nc.maxRatio ?? 0.1} (render=${m.render}px glyph=${m.glyphPx}px effStroke=${m.effStroke}px): small icon line too thick, tier stroke down / enlarge glyph`);
        if (nc.maxEffective) assert(m.effStroke <= nc.maxEffective,
          `effective stroke=${m.effStroke}px > ${nc.maxEffective}px at render=${m.render}px`);
        if (nc.minGlyph) assert(m.glyphPx >= nc.minGlyph,
          `glyph=${m.glyphPx}px < ${nc.minGlyph}px inside render=${m.render}px (glyph too small in its box)`);
        return `render=${m.render} glyph=${m.glyphPx} effStroke=${m.effStroke} ratio=${m.ratio}`;
      }
      if (nc.kind === 'send-states') {
        const loc = fp(page).locator(nc.selector).first();
        const snap = () => loc.evaluate(e => { const f=e.querySelector('.send-face')||e; const cs=getComputedStyle(f);
          return {state:e.dataset.state||'', bg:cs.backgroundColor, op:cs.opacity, disp:cs.display,
            d:(e.querySelector('svg path')||{}).getAttribute?.('d')||''}; });
        const empty = await snap();
        await fp(page).locator(nc.input).first().fill('测试三态');
        await page.waitForTimeout(250);
        const typed = await snap();
        await loc.click(); await page.waitForTimeout(250);
        const gen = await snap();
        assert(empty.state==='empty' && typed.state==='typed', `send states empty/typed wrong: ${JSON.stringify({empty,typed})}`);
        assert(gen.state==='generating', `send generating state wrong: ${JSON.stringify(gen)}`);
        assert(empty.bg!==typed.bg || empty.op!==typed.op || empty.disp!==typed.disp, 'empty vs typed send look identical');
        return `states empty=${empty.bg} typed=${typed.bg} gen=${gen.state}`;
      }
      const v = await fp(page).locator(nc.selector).first().evaluate((e, pr) => {
        if (pr === 'width' || pr === 'height') return Math.round(e.getBoundingClientRect()[pr]) + 'px';
        return getComputedStyle(e)[pr];
      }, nc.property);
      if (nc.range) {
        const num = parseFloat(v);
        assert(num >= nc.range[0] && num <= nc.range[1],
          `${nc.property}=${v} outside guardrail ${nc.range[0]}-${nc.range[1]}`);
      } else {
        assert(v && String(v).includes(nc.contains), `${nc.property}=${v}, expected contains ${nc.contains}`);
      }
      return `${nc.property}=${v} @${nc.width || 1180}`;
    } finally { await ctx.close(); }
  });
}

// ---------- mobile first screen (brand styles, 2026-12-15 杨反馈局促) ----------
if (cfg.mobile) await check('mobile-first-screen', 'layout', '390首屏不局促: 问候+输入框可见/标题≤2层/正文行高≥1.6', async () => {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  const page = await ctx.newPage();
  try {
    await page.goto(url); await page.waitForTimeout(600);
    await page.locator(`${cfg.cardSelector} .view-btn`).click(); await page.waitForTimeout(600);
    const m = await page.evaluate(({g, c, b}) => {
      const q = s => document.querySelector(s);
      const rect = e => e ? e.getBoundingClientRect() : null;
      const gr = rect(q(g)), cr = rect(q(c));
      const heads = [...document.querySelectorAll('.fp h1,.fp h2')].filter(e => {
        const r = e.getBoundingClientRect(), fs = parseFloat(getComputedStyle(e).fontSize);
        return r.top >= 0 && r.top < 844 && r.height > 0 && fs > 20;
      }).map(e => ({t: e.innerText.slice(0,20), fs: parseFloat(getComputedStyle(e).fontSize), top: Math.round(e.getBoundingClientRect().top)}));
      const be = q(b), bs = be ? getComputedStyle(be) : null;
      return {gTop: gr && Math.round(gr.top), cTop: cr && Math.round(cr.top), heads,
        bodyFs: bs && parseFloat(bs.fontSize), bodyLh: bs && parseFloat(bs.lineHeight)};
    }, {g: `.fp ${cfg.mobile.greeting}`, c: `.fp ${cfg.mobile.composer}`, b: `.fp ${cfg.mobile.body}`});
    assert(m.gTop !== null && m.gTop < 844, `greeting top=${m.gTop} not in first screen`);
    assert(m.cTop !== null && m.cTop < 844, `composer top=${m.cTop} not in first screen`);
    assert(m.heads.length <= 2, `big headings in first screen=${JSON.stringify(m.heads)}`);
    assert(m.heads.every(h => h.fs <= 28), `title >28px: ${JSON.stringify(m.heads)}`);
    assert(m.bodyFs >= 15 && m.bodyFs <= 16, `body font=${m.bodyFs}`);
    assert(m.bodyLh >= m.bodyFs * 1.6, `body line-height=${m.bodyLh} < 1.6x${m.bodyFs}`);
    return `greetingTop=${m.gTop} composerTop=${m.cTop} heads=${m.heads.length} body=${m.bodyFs}/${m.bodyLh}`;
  } finally { await ctx.close(); }
});

// ---------- interactions ----------
await check('checklist-toggle', 'components', '清单勾选与进度更新', async () => {
  const { ctx, page } = await openCase(1180);
  try {
    const item = fp(page).locator('.fp-checklist li').first();
    await item.scrollIntoViewIfNeeded(); await item.click(); await page.waitForTimeout(300);
    const prog = await fp(page).locator('.fp-check-progress').innerText();
    assert(/1\s*\/\s*7/.test(prog), `progress=${prog}`);
    return `progress=${prog.replace(/\n/g, ' ')}`;
  } finally { await ctx.close(); }
});
if (cfg.search) {
  await check('search-filter', 'components', '搜索过滤章节', async () => {
    const { ctx, page } = await openCase(1180);
    try {
      await fp(page).locator(cfg.search.input).fill(cfg.search.query); await page.waitForTimeout(400);
      const vis = await fp(page).locator(cfg.search.links).evaluateAll(els => els.filter(e => e.offsetParent !== null).length);
      assert(vis >= 1 && vis < 12, `visible links=${vis}`);
      return `query=${cfg.search.query} visible=${vis}`;
    } finally { await ctx.close(); }
  });
  await check('search-empty', 'components', '搜索无结果提示', async () => {
    const { ctx, page } = await openCase(1180);
    try {
      await fp(page).locator(cfg.search.input).fill(cfg.search.emptyQuery); await page.waitForTimeout(400);
      const shown = await fp(page).locator(cfg.search.noResults).evaluate(e => getComputedStyle(e).display !== 'none' && e.innerText.trim().length > 0);
      assert(shown, 'no-results hint not shown');
      return 'hint shown';
    } finally { await ctx.close(); }
  });
}
if (cfg.windowButtons) await check('window-buttons', 'components', '红黄绿按钮真交互(关/最小化/缩放/重开)', async () => {
  const { ctx, page } = await openCase(1180);
  try {
    const w = cfg.windowButtons;
    await fp(page).locator(w.min).click(); await page.waitForTimeout(300);
    assert(await fp(page).evaluate(e => e.classList.contains('mac-min')), 'minimize did not apply mac-min');
    await fp(page).locator(w.min).click(); await page.waitForTimeout(300);
    await fp(page).locator(w.zoom).click(); await page.waitForTimeout(300);
    assert(await fp(page).evaluate(e => e.classList.contains('mac-zoom')), 'zoom did not apply mac-zoom');
    await fp(page).locator(w.zoom).click(); await page.waitForTimeout(300);
    await fp(page).locator(w.close).click(); await page.waitForTimeout(300);
    assert(await fp(page).evaluate(e => e.classList.contains('mac-closed')), 'close did not apply mac-closed');
    await fp(page).locator(w.reopen).click(); await page.waitForTimeout(300);
    assert(!(await fp(page).evaluate(e => e.classList.contains('mac-closed'))), 'reopen did not restore');
    return 'close/min/zoom/reopen all responded';
  } finally { await ctx.close(); }
});
await check('copy-clipboard', 'components', '复制按钮真复制到剪贴板', async () => {
  const { ctx, page } = await openCase(1180);
  try {
    const btn = fp(page).locator('.fp-copy-btn').first();
    await btn.scrollIntoViewIfNeeded(); await btn.click(); await page.waitForTimeout(500);
    const clip = await page.evaluate(() => navigator.clipboard.readText()).catch(e => `ERR:${e.message}`);
    assert(clip && !clip.startsWith('ERR:') && clip.length > 10, `clipboard=${String(clip).slice(0, 80)}`);
    return `clipboard ${clip.length} chars`;
  } finally { await ctx.close(); }
});
await check('hover-focus', 'motion', '悬停/聚焦状态', async () => {
  const { ctx, page } = await openCase(1180);
  try {
    const lights = fp(page).locator('.mac-lights');
    if (await lights.count()) {
      await lights.hover(); await page.waitForTimeout(350);
      const op = await fp(page).locator('.mac-light svg').first().evaluate(e => getComputedStyle(e).opacity);
      assert(Number(op) > 0.5, `traffic-light hover symbol opacity=${op}`);
    }
    const btn = fp(page).locator('.fp-plan-btn');
    // Programmatic .focus() correctly does not trigger :focus-visible;
    // navigate by keyboard (Shift+Tab then Tab) like a real keyboard user.
    await btn.focus(); await page.keyboard.press('Shift+Tab'); await page.keyboard.press('Tab'); await page.waitForTimeout(200);
    const outline = await btn.evaluate(e => { const s = getComputedStyle(e); return s.outlineStyle + '/' + s.outlineWidth; });
    assert(!outline.startsWith('none'), `focus outline=${outline}`);
    return `hover symbol visible, focus outline=${outline}`;
  } finally { await ctx.close(); }
});

// ---------- touch targets at phone tier ----------
// Scope: every visible button/a/input/.fp-checklist li in the case (an input
// inside a <label> is measured by its label hit area). BOTH dimensions must
// be >=44px: a 36x44 target fails. Height-only judgement was a real hole
// (macOS traffic lights at 36px wide passed) — do not weaken this back.
await check('touch-targets-390', 'render', '手机档触控目标宽高均≥44px', async () => {
  const { ctx, page } = await openCase(390);
  try {
    const m = await fp(page).evaluate(el => {
      const targets = [...el.querySelectorAll('button,a,input,.fp-checklist li')]
        .filter(e => e.offsetParent !== null)
        .map(e => { const t = e.closest('label,button,a') || e; const r = t.getBoundingClientRect(); return { cls: String(e.className), text: (e.innerText || e.placeholder || e.getAttribute('aria-label') || '').trim().slice(0, 16), w: Math.round(r.width * 10) / 10, h: Math.round(r.height * 10) / 10 }; });
      return {
        checked: targets.length,
        small: targets.filter(x => x.w < 44 || x.h < 44),
        lights: targets.filter(x => x.cls.includes('mac-light')).map(x => `${x.w}x${x.h}`),
        minW: Math.min(...targets.map(x => x.w)), minH: Math.min(...targets.map(x => x.h)),
      };
    });
    assert(m.small.length === 0, `targets with width or height <44px: ${JSON.stringify(m.small.slice(0, 8))} (checked=${m.checked} lights=${m.lights.join(',')})`);
    return `checked=${m.checked} minW=${m.minW} minH=${m.minH} lights=${m.lights.join(',')} all width&height >=44px`;
  } finally { await ctx.close(); }
});

// ---------- spring / sliding-selection animation process ----------
// Animation *process* is automatable and must never be listed as a waivable
// unchecked item: really click a different chapter link, sample the sliding
// pill's transform every animation frame, and assert it travels through
// multiple intermediate positions and settles on the target. Asserting only
// the end state does not verify the animation.
if (cfg.spring) await check('spring-animation-process', 'motion', '弹簧选中蓝底动画过程逐帧采样', async () => {
  const { ctx, page } = await openCase(1180);
  try {
    await page.waitForTimeout(700); // let any entry transition settle
    const links = fp(page).locator(cfg.spring.links);
    const targetIdx = cfg.spring.targetIndex ?? 4;
    assert(await links.count() > targetIdx, `spring links=${await links.count()}`);
    assert(await fp(page).locator(cfg.spring.pill).count() === 1, 'sliding pill not found before click');
    // Install the rAF sampler BEFORE the real click so no frame is missed.
    await page.evaluate(pillSel => {
      const pill = document.querySelector(`#fpWrapPage .fp ${pillSel}`);
      window.__springSamples = [];
      const t0 = performance.now();
      const tick = () => {
        const cs = getComputedStyle(pill);
        const m = new DOMMatrixReadOnly(cs.transform);
        const r = pill.getBoundingClientRect();
        window.__springSamples.push({ t: Math.round(performance.now() - t0), tx: Math.round(m.e * 100) / 100, ty: Math.round(m.f * 100) / 100, left: Math.round(r.left * 100) / 100, top: Math.round(r.top * 100) / 100, transition: cs.transitionProperty + ' ' + cs.transitionDuration });
        if (performance.now() - t0 < 1100) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    }, cfg.spring.pill);
    await links.nth(targetIdx).click(); // real chapter switch
    await page.waitForTimeout(1300);
    const data = await page.evaluate(({ pillSel, linksSel, targetIdx }) => {
      const fpEl = document.querySelector('#fpWrapPage .fp');
      const pill = fpEl.querySelector(pillSel);
      const active = fpEl.querySelector(`${linksSel}.fp-active`) || fpEl.querySelectorAll(linksSel)[targetIdx];
      const pr = pill.getBoundingClientRect(), ar = active.getBoundingClientRect();
      return {
        samples: window.__springSamples || [],
        activeText: active.innerText.trim(),
        finalDelta: { dx: Math.round((pr.left - ar.left) * 100) / 100, dy: Math.round((pr.top - ar.top) * 100) / 100, dw: Math.round((pr.width - ar.width) * 100) / 100, dh: Math.round((pr.height - ar.height) * 100) / 100 },
      };
    }, { pillSel: cfg.spring.pill, linksSel: cfg.spring.links, targetIdx });
    const s = data.samples;
    const start = s[0], end = s[s.length - 1];
    const axis = Math.abs(end.ty - start.ty) >= Math.abs(end.tx - start.tx) ? 'ty' : 'tx';
    const dir = Math.sign(end[axis] - start[axis]) || 1;
    const travel = Math.abs(end[axis] - start[axis]);
    // Intermediate = a sampled position that is neither the start nor the
    // settled end; spring overshoot past the target and the settle-back
    // positions count (they are the process). An instant swap yields 0.
    // Headless Chromium on this blur-heavy page renders ~12fps, so a 450ms
    // transition yields only ~5 distinct positions; >=3 distinct
    // intermediates + monotonic approach + overshoot/settle still separates
    // a real spring from an end-state swap (0 intermediates).
    const intermediates = [...new Set(s.map(x => Math.round(x[axis] * 2) / 2))]
      .filter(v => Math.abs(v - start[axis]) > 0.5 && Math.abs(v - end[axis]) > 0.5);
    // Reasonable approach: progress is monotonic until the spring peak
    // (overshoot past the target is expected for a spring curve), then it
    // settles back; the final samples must be stationary on the target.
    const peakIdx = s.reduce((bi, x, i) => (dir * x[axis] > dir * s[bi][axis] ? i : bi), 0);
    let monotonicToPeak = true;
    for (let i = 1; i <= peakIdx; i++) if (dir * (s[i][axis] - s[i - 1][axis]) < -0.6) monotonicToPeak = false;
    const overshoot = Math.round(dir * (s[peakIdx][axis] - end[axis]) * 100) / 100;
    const tail = s.slice(-5).map(x => x[axis]);
    const tailSpread = Math.round((Math.max(...tail) - Math.min(...tail)) * 100) / 100;
    const summary = { axis, start: start?.[axis], end: end?.[axis], travel: Math.round(travel * 100) / 100, sampleCount: s.length, distinctIntermediates: intermediates.length, monotonicToPeak, overshoot, tailSpread, finalDelta: data.finalDelta, activeText: data.activeText, transition: s[0]?.transition };
    // Save raw samples as evidence even if an assertion below fails.
    fs.writeFileSync(path.join(outDir, 'spring-samples.json'), JSON.stringify({ style, ranAt: new Date().toISOString(), summary, samples: s }, null, 2) + '\n');
    assert(s.length >= 15, `only ${s.length} rAF samples captured`);
    assert(travel >= 60, `pill travel ${travel}px too small to prove sliding (start=${start[axis]} end=${end[axis]})`);
    assert(intermediates.length >= 3, `only ${intermediates.length} distinct intermediate positions — animation process not observed (end-state only?)`);
    assert(monotonicToPeak, 'pill did not approach target monotonically before spring peak');
    assert(Math.abs(data.finalDelta.dx) <= 2 && Math.abs(data.finalDelta.dy) <= 2, `final pill/target misalignment ${JSON.stringify(data.finalDelta)}`);
    assert(tailSpread <= 0.6, `pill still moving at end of sampling, tail spread=${tailSpread}px`);
    return `samples=${s.length} travel=${summary.travel}px intermediates=${intermediates.length} overshoot=${overshoot}px monotonicToPeak=${monotonicToPeak} finalDelta=${data.finalDelta.dx},${data.finalDelta.dy} active=${data.activeText} raw=spring-samples.json`;
  } finally { await ctx.close(); }
});


// ---------- motion guardrail: generic per-frame sampler + matrix + perf + regression ----------
// Generalised from the macOS spring sampler: real trigger, rAF sampling,
// measured duration/curve/overshoot/frame intervals. Declaring a transition
// in CSS is not evidence it moves; an instant swap yields 0 intermediates.
const motionSummaries=[]; const matrixResults=[]; const motionAttempts=[];
async function sampleMotion(page, mc){
  const windowMs = mc.windowMs || Math.min(2000,(mc.expect?.durationMs?.[1]||400)*2+300);
  await page.evaluate(({sel,prop,windowMs})=>{
    const el=document.querySelector(`#fpWrapPage .fp ${sel}`);
    window.__motionSamples=[]; const t0=performance.now();
    const val=()=>{const cs=getComputedStyle(el);
      if(prop==='transformY') return new DOMMatrixReadOnly(cs.transform).f;
      if(prop==='transformX') return new DOMMatrixReadOnly(cs.transform).e;
      if(prop==='scale') return new DOMMatrixReadOnly(cs.transform).a;
      // shadowX: x-offset of the first box-shadow layer (neumorphism
      // raised->inset flip). Inset/outset layers do not interpolate, so a
      // discrete flip yields 0 intermediates and fails as it should.
      if(prop==='shadowX'){const m=cs.boxShadow.match(/(-?[\d.]+)px/);return m?parseFloat(m[1]):0;}
      if(prop==='opacity') return parseFloat(cs.opacity);
      if(prop==='width') return el.getBoundingClientRect().width;
      if(prop==='backgroundColor'){const m=cs.backgroundColor.match(/[\d.]+/g).map(Number);const a=m.length>3?m[3]:1;return ((m[0]+m[1]+m[2])/3)*a+255*(1-a);}
      return parseFloat(cs[prop])||0;};
    const tick=()=>{window.__motionSamples.push({t:Math.round(performance.now()-t0),v:Math.round(val()*1000)/1000});
      if(performance.now()-t0<windowMs) requestAnimationFrame(tick);};
    requestAnimationFrame(tick);
  },{sel:mc.target,prop:mc.property,windowMs});
  const trig=mc.trigger||{type:'none'};
  if(trig.type==='type') await fp(page).locator(trig.selector).first().fill(trig.text||'你好');
  else if(trig.type==='click'){const el=fp(page).locator(trig.selector).first();await el.scrollIntoViewIfNeeded();await el.click();}
  else if(trig.type==='hover'){const el=fp(page).locator(trig.selector).first();await el.scrollIntoViewIfNeeded();await el.hover();}
  else if(trig.type==='press'){const el=fp(page).locator(trig.selector).first();await el.scrollIntoViewIfNeeded();const b=await el.boundingBox();await page.mouse.move(b.x+b.width/2,b.y+b.height/2);await page.mouse.down();}
  await page.waitForTimeout(windowMs+150);
  if(trig.type==='press') await page.mouse.up();
  const samples=await page.evaluate(()=>window.__motionSamples||[]);
  const vs=samples.map(x=>x.v), start=vs[0], end=vs[vs.length-1];
  const range=Math.max(...vs)-Math.min(...vs);
  const intermediates=[...new Set(vs.map(v=>Math.round(v*200)/200))].filter(v=>Math.abs(v-start)>range*0.02&&Math.abs(v-end)>range*0.02);
  let durationMs=null;
  if(mc.kind==='loop'){const peak=samples.reduce((a,x)=>Math.abs(x.v-start)>Math.abs(a.v-start)?x:a,samples[0]);durationMs=peak.t*2;}
  else{const first=samples.find(x=>Math.abs(x.v-start)>range*0.02);
    const settle=samples.find((x,i)=>i>0&&Math.abs(x.v-end)<=Math.max(range*0.02,0.01)&&samples.slice(i,i+3).every(y=>Math.abs(y.v-end)<=Math.max(range*0.02,0.01)));
    if(first&&settle) durationMs=settle.t-first.t;}
  const dir=Math.sign(end-start)||1;
  const overshoot=Math.round(Math.max(0,...vs.map(v=>dir*(v-end)))*1000)/1000;
  const gaps=samples.slice(1).map((x,i)=>x.t-samples[i].t);
  // curve: progress in first vs last third of measured duration
  let slopeRatio=null;
  if(durationMs&&range>0){const tEnd=(samples.find(x=>Math.abs(x.v-start)>range*0.02)?.t||0)+durationMs;
    const at=f=>{const x=samples.reduce((a,y)=>Math.abs(y.t-f*tEnd)<Math.abs(a.t-f*tEnd)?y:a,samples[0]);return Math.abs(x.v-start)/range;};
    const p1=at(1/3),p2=at(2/3); slopeRatio=Math.round((p1/Math.max(1-p2,0.01))*100)/100;}
  const summary={name:mc.name,samples:samples.length,start,end,range:Math.round(range*1000)/1000,
    intermediates:intermediates.length,durationMs,overshoot,slopeRatio,
    maxFrameMs:gaps.length?Math.max(...gaps):0,longFrames:gaps.filter(g=>g>100).length,
    fps:Math.round(samples.length/(windowMs/1000))};
  return {summary,samples};
}
function assertMotion(mc,sum){
  const ex=mc.expect||{};
  assert(sum.samples>=8,`only ${sum.samples} frames sampled`);
  assert(sum.range>0.001,`no motion observed range=${sum.range} (instant swap / dead transition?)`);
  assert(sum.intermediates>=(ex.minIntermediates??3),`intermediates=${sum.intermediates} < ${ex.minIntermediates??3}: animation process not observed`);
  if(ex.durationMs) assert(sum.durationMs!==null&&sum.durationMs>=ex.durationMs[0]&&sum.durationMs<=ex.durationMs[1],
    `measured duration=${sum.durationMs}ms outside ${ex.durationMs[0]}-${ex.durationMs[1]}ms`);
  if(ex.overshoot) assert(sum.overshoot>=ex.overshoot[0]&&sum.overshoot<=ex.overshoot[1],
    `overshoot=${sum.overshoot} outside ${ex.overshoot[0]}-${ex.overshoot[1]}`);
  if(ex.curve==='ease-out') assert(sum.slopeRatio>1.2,`curve not ease-out slopeRatio=${sum.slopeRatio}`);
  if(ex.curve==='linear') assert(sum.slopeRatio>=0.6&&sum.slopeRatio<=1.7,`curve not linear slopeRatio=${sum.slopeRatio}`);
  if(ex.curve==='ease-in-out') assert(sum.slopeRatio>=0.5&&sum.slopeRatio<=2.2,`curve not ease-in-out slopeRatio=${sum.slopeRatio}`);
}
for(const mc of cfg.motionChecks||[]){
  await check(`motion-${mc.name}`,'motion',`动画逐帧采样: ${mc.name}`,async()=>{
    let lastErr,attempts=[];
    for(let attempt=1;attempt<=2;attempt++){
      const {ctx,page}=await openCase(mc.width||1180);
      try{await page.waitForTimeout(400);
        await fp(page).locator(mc.target).first().evaluate(e=>e.scrollIntoView({block:'center'})); await page.waitForTimeout(250);
        const {summary,samples}=await sampleMotion(page,mc);
        attempts.push({attempt,summary}); motionAttempts.push({name:mc.name,attempt,summary});
        fs.writeFileSync(path.join(outDir,'motion-samples.json'),JSON.stringify({style,ranAt:new Date().toISOString(),checks:motionSummaries.concat([{...summary,samples}]),attempts:motionAttempts},null,2)+'\n');
        assertMotion(mc,summary);
        motionSummaries.push(summary);
        return `duration=${summary.durationMs}ms intermediates=${summary.intermediates} range=${summary.range} overshoot=${summary.overshoot} slope=${summary.slopeRatio} maxFrame=${summary.maxFrameMs}ms attempts=${attempt}`;
      }catch(e){lastErr=e;}finally{await ctx.close();}
    }
    throw lastErr;
  });
}
if((cfg.motionChecks||[]).length){
  await check('motion-reduced','motion','reduced-motion: 动画关停且内容可见',async()=>{
    const {ctx,page}=await openCase(1180);
    try{await page.emulateMedia({reducedMotion:'reduce'});await page.waitForTimeout(300);
      const m=await fp(page).locator(cfg.reducedMotionSelector||'.muse-blob').first().evaluate(e=>({anim:getComputedStyle(e).animationName,visible:e.offsetParent!==null}));
      assert(m.anim==='none',`reduced-motion animationName=${m.anim}`);
      assert(m.visible,'content hidden under reduced-motion');
      return `animation=${m.anim} visible=${m.visible}`;
    }finally{await ctx.close();}
  });
  await check('motion-perf','motion','性能门槛: 长帧/最长帧/有效帧率',async()=>{
    assert(motionSummaries.length>0,'no motion summaries (motion checks failed first)');
    const b=cfg.perfBudget||{maxLongFrameMs:200,maxLongFrames:2,minFps:10};
    const maxFrame=Math.max(...motionSummaries.map(s=>s.maxFrameMs));
    const longFrames=motionSummaries.reduce((a,s)=>a+s.longFrames,0);
    const minFps=Math.min(...motionSummaries.map(s=>s.fps));
    assert(maxFrame<=b.maxLongFrameMs,`maxFrame=${maxFrame}ms > ${b.maxLongFrameMs}ms`);
    assert(longFrames<=b.maxLongFrames* motionSummaries.length,`longFrames=${longFrames}`);
    assert(minFps>=b.minFps,`fps=${minFps} < ${b.minFps}`);
    return `maxFrame=${maxFrame}ms longFrames=${longFrames} minFps=${minFps}`;
  });
}
// interaction state matrix: declared states must really differ
for(const ctl of cfg.interactionMatrix||[]){
  await check(`matrix-${ctl.name}`,'components',`交互状态矩阵: ${ctl.name} [${ctl.states.join('/')}]`,async()=>{
    const {ctx,page}=await openCase(ctl.width||1180);
    try{
      const el=fp(page).locator(ctl.selector).first(); await el.evaluate(e=>e.scrollIntoView({block:'center'})); await page.waitForTimeout(250);
      const snap=()=>fp(page).locator(ctl.snapshotSelector||ctl.selector).first().evaluate(e=>{const cs=getComputedStyle(e);
        return {bg:cs.backgroundColor,color:cs.color,transform:cs.transform,filter:cs.filter,outline:cs.outlineStyle+'/'+cs.outlineWidth,shadow:cs.boxShadow,opacity:cs.opacity,pressed:e.getAttribute('aria-pressed'),cls:String(e.className)};});
      const base=await snap(); const diffs={};
      const differs=(a,b)=>Object.keys(a).filter(k=>a[k]!==b[k]);
      for(const st of ctl.states){
        if(st==='default'){diffs.default=['visible'];continue;}
        if(st==='hover'){await el.hover();await page.waitForTimeout(350);diffs.hover=differs(base,await snap());await page.mouse.move(5,5);}
        else if(st==='active'){const b=await el.boundingBox();await page.mouse.move(b.x+b.width/2,b.y+b.height/2);await page.mouse.down();await page.waitForTimeout(350);diffs.active=differs(base,await snap());await page.mouse.up();}
        else if(st==='focus-visible'){await el.focus();await page.keyboard.press('Shift+Tab');await page.keyboard.press('Tab');await page.waitForTimeout(250);diffs['focus-visible']=differs(base,await snap());}
        else if(st==='selected'){await el.click();await page.waitForTimeout(350);const s=await snap();diffs.selected=differs(base,s);assert(s.pressed==='true'||/on|selected|active/.test(s.cls),`selected state not marked pressed=${s.pressed} cls=${s.cls}`);}
        else if(st==='keyboard'){await el.focus();await page.keyboard.press('Enter');await page.waitForTimeout(350);diffs.keyboard=differs(base,await snap());}
        else if(st==='disabled'){const d=await el.evaluate(e=>e.disabled||e.getAttribute('aria-disabled'));assert(d,'declared disabled but control is enabled');diffs.disabled=['disabled'];}
        else throw new Error(`unknown matrix state ${st}`);
        assert(diffs[st].length>0,`state ${st} has no measurable difference from default (declared but not implemented)`);
      }
      matrixResults.push({name:ctl.name,selector:ctl.selector,diffs});
      fs.writeFileSync(path.join(outDir,'interaction-matrix.json'),JSON.stringify({style,ranAt:new Date().toISOString(),controls:matrixResults},null,2)+'\n');
      return Object.entries(diffs).map(([k,v])=>`${k}:${v.join('+')}`).join(' ');
    }finally{await ctx.close();}
  });
}
if((cfg.motionChecks||[]).length){
  await check('motion-regression','motion','回归基线: 动画数值与截图哈希对比',async()=>{
    const crypto=await import('node:crypto');
    const shotPath=path.join(outDir,'test-screenshot-light-1180.png');
    const hash=fs.existsSync(shotPath)?crypto.createHash('sha256').update(fs.readFileSync(shotPath)).digest('hex').slice(0,16):null;
    const current={style,screenshotHash:hash,motion:motionSummaries.map(s=>({name:s.name,durationMs:s.durationMs,intermediates:s.intermediates}))};
    const dir=path.join(outDir,'regression'); fs.mkdirSync(dir,{recursive:true});
    const basePath=path.join(dir,'baseline.json');
    if(updateBaseline||!fs.existsSync(basePath)){
      fs.writeFileSync(basePath,JSON.stringify({...current,updatedAt:new Date().toISOString(),reason:updateBaseline?'explicit --update-baseline':'initial baseline'},null,2)+'\n');
      return `baseline ${updateBaseline?'updated':'created'} hash=${hash}`;
    }
    const base=JSON.parse(fs.readFileSync(basePath,'utf8'));
    const changes=[];
    if(base.screenshotHash&&hash&&base.screenshotHash!==hash) changes.push('screenshot hash changed');
    for(const m of current.motion){const b=(base.motion||[]).find(x=>x.name===m.name);
      if(b&&b.durationMs&&m.durationMs&&Math.abs(m.durationMs-b.durationMs)/b.durationMs>0.3) changes.push(`${m.name} duration ${b.durationMs}->${m.durationMs}ms (>30%)`);}
    if(changes.length&&!cfg.regressionReview) throw new Error(`regression-review required: ${changes.join('; ')} (confirm in config regressionReview or --update-baseline with reason)`);
    return changes.length?`reviewed changes: ${changes.join('; ')}`:`no regression vs baseline hash=${hash}`;
  });
}

// ---------- contrast audit (scripted, composited backgrounds) ----------
const contrastFn = () => {
  const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(',').map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const over = (fg, bg) => ({ r: fg.r * fg.a + bg.r * (1 - fg.a), g: fg.g * fg.a + bg.g * (1 - fg.a), b: fg.b * fg.a + bg.b * (1 - fg.a), a: 1 });
  const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const fp = document.querySelector('#fpWrapPage .fp');
  let checked = 0, min = 99; const failing = [];
  for (const el of fp.querySelectorAll('*')) {
    const text = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (!text || el.offsetParent === null) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || Number(cs.opacity) === 0) continue;
    let fg = parse(cs.color); if (!fg) continue;
    // composite background up the ancestor chain over white/black page base
    let bg = { r: 255, g: 255, b: 255, a: 1 }; const chain = [];
    for (let n = el; n && n !== document.body; n = n.parentElement) chain.unshift(n);
    let opacity = 1;
    for (const n of chain) { const s = getComputedStyle(n); opacity *= Number(s.opacity); const c = parse(s.backgroundColor); if (c && c.a > 0) bg = over(c, bg);
      // Absolutely-positioned background layers (e.g. macOS sliding selection
      // pill .mac-sel, pointer-events:none) paint under the text but are not
      // ancestors; composite any such layer covering the text centre.
      const r = el.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
      for (const kid of n.children || []) { if (kid === el || kid.contains(el)) continue; const ks = getComputedStyle(kid); if (ks.position !== 'absolute') continue; const kr = kid.getBoundingClientRect(); if (cx < kr.left || cx > kr.right || cy < kr.top || cy > kr.bottom) continue; const kc = parse(ks.backgroundColor); if (kc && kc.a > 0) bg = over(kc, bg); } }
    fg = { ...fg, a: fg.a * opacity };
    if (cs.webkitBackgroundClip === 'text' || cs.backgroundClip === 'text') {
      bg = { r: 255, g: 255, b: 255, a: 1 };
      for (const n of chain.slice(0, -1)) { const c = parse(getComputedStyle(n).backgroundColor); if (c && c.a > 0) bg = over(c, bg); }
    }
    // Gradient backgrounds/text: audit the worst-case colour stop, not
    // transparent-on-white. Phase cards paint white text on an opaque
    // linear-gradient (backgroundColor transparent) and gradient headlines
    // use background-clip:text with transparent colour; both were ratio 1.
    const stops = img => {
      if (!img || img === 'none') return [];
      // Only linear gradients form an opaque backdrop layer. Radial dot
      // patterns (Memphis terrazzo) and orbs are decoration over the solid
      // background-color, not the surface text sits on.
      const starts = [...img.matchAll(/(linear|radial|conic)-gradient\(/g)];
      const src = starts.filter((m, i) => m[1] === 'linear')
        .map(m => img.slice(m.index, starts[starts.indexOf(m) + 1]?.index ?? img.length)).join(',');
      if (!src) return [];
      return [...src.matchAll(/rgba?\(([^)]+)\)/g)].map(m => parse(m[0])).filter(c => c && c.a >= 0.9);
    };
    let bgCandidates = [bg];
    // Nearest opaque layer wins: a card's solid surface covers the page
    // gradient behind it, so only the first gradient/solid met walking
    // up from the text counts (the element's own gradient is its text
    // fill when colour is transparent, handled below).
    for (let i = chain.length - 1; i >= 0; i--) {
      const n = chain[i], ns = getComputedStyle(n);
      if (!(n === el && fg.a < 0.05)) {
        const st = stops(ns.backgroundImage);
        if (st.length) {
          // Translucent panels above the gradient still darken it:
          // composite every layer between gradient and text over each stop.
          bgCandidates = st.map(c => {
            let b = over(c, { r: 255, g: 255, b: 255, a: 1 });
            for (const above of chain.slice(i + 1)) {
              const ac = parse(getComputedStyle(above).backgroundColor);
              if (ac && ac.a > 0) b = over(ac, b);
            }
            return b;
          });
          break;
        }
      }
      const c = parse(ns.backgroundColor);
      if (c && c.a >= 0.85) { bgCandidates = [bg]; break; }
    }
    let fgCandidates = [fg];
    const clipText = cs.webkitBackgroundClip === 'text' || cs.backgroundClip === 'text';
    if (clipText) {
      // background-clip:text — the element's own background (gradient stops
      // or solid colour) IS the text colour; the backdrop is the ancestor.
      const st = stops(cs.backgroundImage);
      const solid = parse(cs.backgroundColor);
      fgCandidates = st.length ? st : (solid && solid.a > 0 ? [solid] : [fg]);
      bgCandidates = [bg];
      for (let i = chain.length - 2; i >= 0; i--) {
        const ns = getComputedStyle(chain[i]);
        const ast = stops(ns.backgroundImage);
        if (ast.length) {
          bgCandidates = ast.map(c => {
            let b = over(c, { r: 255, g: 255, b: 255, a: 1 });
            for (const above of chain.slice(i + 1, -1)) {
              const ac = parse(getComputedStyle(above).backgroundColor);
              if (ac && ac.a > 0) b = over(ac, b);
            }
            return b;
          });
          break;
        }
        const c = parse(ns.backgroundColor);
        if (c && c.a >= 0.99) break;
      }
    } else if (fg.a < 0.05) {
      const st = stops(cs.backgroundImage);
      if (st.length) fgCandidates = st;
    }
    let ratio = 99;
    for (const b of bgCandidates) for (const f of fgCandidates) {
      const eff = over({ ...f, a: f.a * (fg.a < 0.05 ? opacity : 1) }, b);
      const r = (Math.max(lum(eff), lum(b)) + 0.05) / (Math.min(lum(eff), lum(b)) + 0.05);
      if (r < ratio) ratio = r;
    }
    checked++; if (ratio < min) min = ratio;
    if (ratio < 4.5) failing.push({ cls: el.className, text: el.innerText.trim().slice(0, 24), ratio: Math.round(ratio * 100) / 100 });
  }
  return { checked, minRatio: Math.round(min * 100) / 100, failingGroups: failing.length, failing: failing.slice(0, 10) };
};
for (const scheme of ['light', 'dark']) for (const w of WIDTHS) {
  await check(`contrast-${scheme}-${w}`, 'contrast_audit', `对比度脚本审计 ${scheme} ${w}px ≥4.5:1`, async () => {
    const { ctx, page } = await openCase(w, scheme);
    try {
      const r = await page.evaluate(contrastFn);
      assert(r.failingGroups === 0, `failing=${r.failingGroups} min=${r.minRatio} e.g. ${JSON.stringify(r.failing.slice(0, 3))}`);
      return `checked=${r.checked} min=${r.minRatio}`;
    } finally { await ctx.close(); }
  });
}

await browser.close();
const failed = results.filter(r => !r.pass);
const report = { style, url, ranAt: new Date().toISOString(), total: results.length, passed: results.length - failed.length, failed: failed.length, results };
fs.writeFileSync(path.join(outDir, 'test-results.json'), JSON.stringify(report, null, 2) + '\n');
console.log(`\n${style}: ${report.passed}/${report.total} passed, ${failed.length} failed. Report: ${path.join(outDir, 'test-results.json')}`);
if (failed.length) console.log('Return via fix_loop to: ' + [...new Set(failed.map(f => f.state))].join(' -> '));
process.exit(failed.length ? 1 : 0);
