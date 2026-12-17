# Frontend test suite

Automated frontend tests for ymt-ui-style-system cases. Manual opening and
eyeballing missed real defects (contrast groups, truncation, dead controls);
these tests run the same way every time and cannot be talked past.

## Run

```bash
cd tests
npm install                 # playwright-core only; uses system Chromium, no browser download
node run.mjs --style macos  # exit 0 only if every case passes
```

Chromium resolution: `$CHROMIUM_PATH`, else `$PUPPETEER_EXECUTABLE_PATH`, else
`/opt/hatch/bin/hatch-chromium-sandbox`. Page under test: `--url`, else
`$YMT_SELECTOR_URL`, else the selector build at
`../../ts-spaces/ymt-ui-feng-ge-xuan-ze-qi/index.html` (file://).
Results + screenshots land in `../evidence/<style>/` (`test-results.json`,
`test-screenshot-{light,dark}-{1180,768,390}.png`). Override with `--out`.

## What is tested (must-verify list, mapped to state-machine states)

- render: 1180/768/390 x light/dark open + screenshot, no horizontal
  overflow, no title truncation, no clipped text, h1 not occluded;
  phone viewport auto-selects the 390 tier; phone touch targets
  **width and height both >=44px** (every visible button/a/input/checklist
  item; an input in a label is measured by its label). Height-only
  judgement is a known hole: 36x44 traffic lights once passed.
- intake: complete 12-chapter content, not simplified.
- signature_check/components/layout/icons: per-style signature elements
  from `tests/styles/<style>.json`; icons are SVG, no emoji-as-icons.
  `icon-stroke-ratio` numericChecks measure render width, glyph bbox,
  effective stroke (strokeWidth/viewBox x render) and cap
  stroke/glyph ratio per size tier — a small icon keeping a large-tier
  stroke (or a tiny glyph in a big box) fails. Required for muse-onwards
  styles (checker-enforced); older styles grandfathered.
- typography: fonts really loaded (`document.fonts`), not merely named.
- material: backdrop-filter actually applied (per-style selector).
- components: checklist toggle + progress, search filter, search
  no-results hint, signature window buttons, copy really reaches clipboard.
- motion: hover state and keyboard `:focus-visible` outline; spring /
  sliding-selection animation **process** sampled per animation frame
  (real chapter click, rAF sampling of the pill transform, multiple
  distinct intermediate positions incl. overshoot/settle, monotonic
  approach, final alignment <=2px; raw samples in
  `evidence/<style>/spring-samples.json`). Animation process is
  automatable — never list it as a waivable unchecked item, and never
  assert only the end state.
- motion guardrail (muse onwards, checker-enforced): `motionChecks`
  >=2 real-trigger rAF per-frame sampling (measured duration / curve /
  overshoot / intermediates / frame intervals; thresholds measured first,
  each with `source`), `interactionMatrix` >=3 controls (declared states
  really operated; no measurable difference = declared-but-not-implemented
  = fail), perf budget (long frames), regression baseline
  (`evidence/<style>/regression/baseline.json`, explicit
  `--update-baseline` only). Evidence: `motion-samples.json`,
  `interaction-matrix.json`. `--only motion-,matrix- --out /tmp/...`
  runs just these for break-validation without overwriting evidence.
- table/layout guardrail (2026-12-16, all styles): `table-layout-1180/
  768/390` measure vertical one-char-per-line text (≤2 chars/line over
  ≥3 lines, cells and leaf text), text-column floor 72px, data-row
  height ≤96px in table mode, inputs/buttons topmost at centre after
  scroll-into-view, and on phone labelled cards with the first data row
  visible; `table-icons-cross-tier` fails when table icons vanish at
  768/390. Checker also requires `deliver.visual_inspection` for all
  three tiers (screenshot actually opened, verdict + notes) — filed
  screenshots nobody looked at do not pass. `mobile-top-bottom-bar`
  asserts at 390: sidebar hidden, top bar visible, bottom tab bar
  (≤5 tabs, sticky) visible and its buttons really activate. Break-validated: removing
  column floors under a 14-column table fails at 768 with vertical
  cells named; with floors intact the same table scrolls and passes.
- text-restraint guardrail (2026-12-17, all styles): `text-restraint-1180/
  390` measure the case first screen (800px/700px from case top) against
  the style's own `text_restraint` budget in `styles/<style>.yaml`:
  visible chars, long explanation blocks (>60 chars), over-long leaf
  labels (aria-labels not counted), meta-explanation phrases
  (点击查看/使用说明/本页面展示…), whitespace floor. Budgets tiered by
  the original's character from the 2026-12-17 measurement of all 29
  cases (desktop 182-325 chars, phone 76-152). Checker transition rule:
  pre-2026-12-17 test results warn (not measured), fresh runs missing
  the ids fail. Break-validated: injecting a meta-explanation paragraph
  fails both tiers; a lone 点击查看详情 fails the blacklist.
- contrast_audit: scripted contrast over composited backgrounds
  (ancestor chain + opacity + absolutely-positioned background layers such
  as the macOS sliding selection pill), 3 tiers x light/dark, >=4.5:1.

## Adding a style

Copy `styles/macos.json` to `styles/<style>.json` and fill in that style's
own signature selectors, search/window-button selectors (or omit them),
fonts and material selector. Generic cases run unchanged; signature cases
come from the config. A style with no config cannot be tested and therefore
cannot pass the delivery gate.

## Rules

- A failing case names the state-machine state to return to (fix_loop).
  Fix the page, rerun the suite. Never edit a test to match a broken page;
  edit a test only when the test itself is wrong, and say so in the report
  (e.g. programmatic `.focus()` correctly does not trigger
  `:focus-visible` — the hover/focus case navigates by keyboard instead;
  a search input inside a 44px label is measured by its label target;
  the contrast auditor composites the sliding selection pill that paints
  under the active sidebar link).
- Delivery gate: `scripts/check_state_machine.py` requires
  `deliver.test_results` pointing at a `test-results.json` with
  `failed == 0`, and every `unchecked_items` entry must have a matching
  user waiver in `deliver.waivers` — an unchecked must-verify item, or a
  waivable item without a recorded user waiver, fails the gate.
- Waivable only with explicit user waiver: real-device Safari/iOS/Android
  rendering, font-subset limits with no real equivalent (e.g. pixel
  Chinese), clipboard read-back where browser permission forbids it.
  Everything else on the must-verify list — including animation process
  (sample it) and touch-target width (measure both dimensions) — is
  verified by these tests, by the agent — never by asking the user to
  check or to waive it.

## Per-style signature cases (2026-12-14, all 25 styles)

Every style now has `tests/styles/<style>.json` and an evidence package in
`../evidence/<style>/` (screenshots, contrast report, test results,
evidence.json; checker exit 0 for all 25). Config additions beyond macOS:

- `sigTest`: real signature-component interaction steps
  (`click`/`fill`/`press`/`hover`) + expectation (visible/text/class/pressed).
- `motionCheck`: computed-style assertion for the signature motion.
- `material`: `{selector, property, contains}` computed-style material check
  (backdrop-filter, box-shadow, background colour, border radius...).
- Contrast auditor handles gradient backdrops/text correctly: nearest
  opaque layer, worst-case linear-gradient stop, translucent panels above
  the gradient composited over each stop, `background-clip:text` treated
  as text colour, radial dot patterns treated as decoration over the
  solid background colour.
- Evidence packages are built with
  `python3 scripts/make_evidence.py --style <style> [--fixes fixes.json]`
  after the suite passes; real fix_loop failures are recorded via the
  fixes file, never invented.
