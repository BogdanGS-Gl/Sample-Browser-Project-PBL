#!/usr/bin/env node
/**
 * export_mockups.js — ЕДИНСТВЕННЫЙ канал экспорта мокап-сюта в PNG (single source of truth; кнопки в HTML больше нет).
 * Native-рендер Chromium (никаких html2canvas-артефактов: blur, шрифты, замеры).
 *
 * Использование:
 *   npm init -y && npm i playwright && npx playwright install chromium
 *     (или: npm i puppeteer)
 *   node export_mockups.js [suite.html] [outDir] [--anatomy|--all]
 *
 * Режимы:
 *   (по умолчанию)  clean-экспорт: 7 PNG с каноническими именами SCREENS[].filename
 *                   (mockup_s01_landing.png … mockup_s06_crate.png)
 *   --anatomy       те же экраны с ANATOMY-оверлеем: регионы и компоненты UI обведены
 *                   рамками с подписями (файлы *_anatomy.png) — «из чего состоит экран».
 *                   Оверлей инъектируется в страницу только на время скриншота —
 *                   HTML сюита не меняется вовсе.
 *   --all           оба набора за один прогон (clean + anatomy).
 *
 * Скрипт сам: переключает все табы (SCREENS), скрывает showcase-тулбар,
 * ждёт загрузки CDN (Tailwind/шрифты) и document.fonts.ready, снимает
 * #capture-stage в deviceScaleFactor 2.
 *
 * ANATOMY-подписи задаются конфигом ниже (ANATOMY_OVERRIDES, перс-скрин).
 * Селекторы — attribute-substring по Tailwind-классам, поэтому HTML не трогается.
 * Цвет аннотаций — sky (#38BDF8/#7DD3FC): посторонний палитре Warm Studio hue,
 * чтобы рамки читались как метакомментарий, а не элемент UI
 * (amber занят акцентом, red — только Auto-Loop).
 */
const fs = require('fs');
const path = require('path');

const argv = process.argv.slice(2);
const FLAG_ANATOMY = argv.includes('--anatomy');
const FLAG_ALL = argv.includes('--all');
const positional = argv.filter((a) => !a.startsWith('--'));

const suitePath = path.resolve(positional[0] || path.join(__dirname, 'sample_browser_high_fidelity_mockup_suite4.html'));
const outDir = path.resolve(positional[1] || path.join(__dirname, 'export'));

const doClean = !FLAG_ANATOMY || FLAG_ALL; // clean по умолчанию; --anatomy заменяет, --all добавляет
const doAnatomy = FLAG_ANATOMY || FLAG_ALL;

if (!fs.existsSync(suitePath)) {
  console.error('Suite not found:', suitePath);
  process.exit(1);
}

/* ---------------------------------------------------------------------------
 * ANATOMY MODE (D29) — рамки вокруг элементов интерфейса.
 * tier 1 = регионы (сплошная рамка + подпись), tier 2 = компоненты (пунктир).
 * Запросы скоупятся в #capture-stage, поэтому обёртки страницы
 * (showcase-toolbar, page <main>) не аннотируются.
 * ------------------------------------------------------------------------ */
const ANATOMY_COLORS = { tier1: '#38BDF8', tier2: '#7DD3FC', text: '#0C0B09' };

const ANATOMY_BASE = {
  tier1: [
    { sel: 'header', label: 'App header' },
    { sel: 'aside', posLabels: ['Left sidebar', 'Right drawer'] },
    { sel: 'main', label: 'Main workspace' },
    { sel: 'footer', label: 'Transport bar' },
  ],
  tier2: [
    { sel: 'section' }, // без label → нумерация #1, #2, …
  ],
};

/* Перс-скрин уточнения. Запись с тем же sel заменяет базовую; off: true — исключает.
 * Пустые tier-массивы означают «добавить к базе», а не «заменить всё». */
const ANATOMY_OVERRIDES = {
  s1: {
    tier1: [
      { sel: '[class*="px-8 pt-6"]', label: 'App header' },
      { sel: '[class*="max-w-[740px]"]', label: 'Hero + search + presets' },
    ],
    tier2: [{ sel: 'input', label: 'Search field' }],
  },
  s2: {
    tier1: [{ sel: 'section', label: 'Results area' }],
    tier2: [
      { sel: '[class*="grid-cols"]', label: 'Results grid' },
      { sel: '[class*="aspect-"]', label: 'Card thumbnail' },
      { sel: 'input', label: 'Search field' },
    ],
  },
  s3: {
    tier2: [
      { sel: '[class*="aspect-"]', label: 'YouTube player (IFrame)' },
      { sel: '[class*="items-stretch"]', label: 'Segmented timeline' },
      { sel: 'section', label: 'Passage tags card' },
    ],
  },
  s3m: {
    tier1: [{ sel: '[class*="w-[378px]"]', label: 'Mobile device frame' }],
    tier2: [{ sel: '[class*="aspect-"]', label: 'Player (4:3)' }],
  },
  s4: {
    tier1: [{ sel: '[class*="max-w-[548px]"]', label: 'Tagging modal' }],
    tier2: [{ sel: 'section', off: true }],
  },
  s5: {
    tier1: [{ sel: '[class*="max-w-[404px]"]', label: 'Auth modal' }],
    // затемнённый S3-бэкдроп не аннотируем — только поднятая модалка
    tier1off: ['aside', 'main', 'footer', 'header'],
    tier2: [{ sel: 'section', off: true }],
  },
  s6: {
    tier1: [{ sel: 'section', label: 'Crate list area' }],
    tier2: [{ sel: 'input', label: 'Search field' }],
  },
  s7: {
    tier1: [{ sel: '[class*="max-w-[492px]"]', label: 'Report modal' }],
    tier1off: ['aside', 'main', 'footer', 'header'],
    tier2: [{ sel: 'section', off: true }],
  },
  s8: {
    tier1: [{ sel: 'section', label: 'Review workspace' }],
    tier2: [{ sel: '[class*="aspect-"]', label: 'Audition player' }],
  },
};

function anatomyConfigFor(screenId) {
  const ov = ANATOMY_OVERRIDES[screenId] || {};
  const map = new Map();
  ANATOMY_BASE.tier1.forEach((e) => map.set(e.sel, Object.assign({ tier: 1 }, e)));
  ANATOMY_BASE.tier2.forEach((e) => map.set(e.sel, Object.assign({ tier: 2 }, e)));
  (ov.tier1 || []).forEach((e) => map.set(e.sel, Object.assign({ tier: 1 }, e)));
  (ov.tier2 || []).forEach((e) => map.set(e.sel, Object.assign({ tier: 2 }, e)));
  (ov.tier1off || []).forEach((sel) => map.delete(sel));
  return { colors: ANATOMY_COLORS, entries: [...map.values()].filter((e) => !e.off) };
}

/* Выполняется ВНУТРИ страницы (page.evaluate) — самодостаточная, без замыканий. */
function injectAnatomy(cfg) {
  const stage = document.querySelector('#capture-stage');
  if (!stage) return;
  stage.style.position = 'relative';
  const prev = document.getElementById('anatomy-overlay');
  if (prev) prev.remove();
  const sr = stage.getBoundingClientRect();
  const layer = document.createElement('div');
  layer.id = 'anatomy-overlay';
  layer.setAttribute('style', 'position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;z-index:2147483647;');
  let n = 0;
  cfg.entries.forEach(function (entry) {
    stage.querySelectorAll(entry.sel).forEach(function (el) {
      if (el.closest('#anatomy-overlay')) return;
      const r = el.getBoundingClientRect();
      if (r.width < 10 || r.height < 10) return; // скрытые/нулевые (showcase-toolbar и пр.)
      if (r.bottom < sr.top + 4 || r.right < sr.left + 4 || r.top > sr.bottom - 4 || r.left > sr.right - 4) return;
      n += 1;
      const color = entry.tier === 1 ? cfg.colors.tier1 : cfg.colors.tier2;
      let label = entry.label;
      if (entry.posLabels) {
        const center = r.left + r.width / 2;
        label = entry.posLabels[center < sr.left + sr.width / 2 ? 0 : 1];
      }
      const box = document.createElement('div');
      box.setAttribute(
        'style',
        'position:absolute;left:' + (r.left - sr.left) + 'px;top:' + (r.top - sr.top) + 'px;' +
        'width:' + r.width + 'px;height:' + r.height + 'px;' +
        'border:' + (entry.tier === 1 ? '2px solid' : '1.5px dashed') + ' ' + color + ';border-radius:6px;'
      );
      const tag = document.createElement('div');
      tag.textContent = label || ('#' + n);
      tag.setAttribute(
        'style',
        'position:absolute;left:2px;' + (r.top - sr.top > 20 ? 'top:-12px;' : 'top:2px;') +
        'max-width:96%;overflow:hidden;text-overflow:ellipsis;' +
        'background:' + color + ';color:' + cfg.colors.text + ';' +
        'font:700 10px/1.2 "IBM Plex Sans",sans-serif;padding:3px 6px;border-radius:4px;white-space:nowrap;'
      );
      box.appendChild(tag);
      layer.appendChild(box);
    });
  });
  stage.appendChild(layer);
}

async function launch() {
  try {
    const { chromium } = require('playwright');
    return { browser: await chromium.launch(), kind: 'playwright' };
  } catch (e) {
    try {
      const puppeteer = require('puppeteer');
      return { browser: await puppeteer.launch(), kind: 'puppeteer' };
    } catch (e2) {
      console.error(
        'Не найден playwright/puppeteer. Установите один из вариантов:\n' +
        '  npm init -y && npm i playwright && npx playwright install chromium\n' +
        '  # либо\n' +
        '  npm i puppeteer'
      );
      process.exit(1);
    }
  }
}

const settle = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const { browser, kind } = await launch();

  let page;
  if (kind === 'playwright') {
    page = await browser.newPage({ viewport: { width: 1680, height: 1050 }, deviceScaleFactor: 2 });
  } else {
    page = await browser.newPage();
    await page.setViewport({ width: 1680, height: 1050, deviceScaleFactor: 2 });
  }

  await page.goto('file://' + suitePath, { waitUntil: 'networkidle', timeout: 90000 });
  await page.evaluate(() => (document.fonts ? document.fonts.ready : Promise.resolve()));
  await settle(500);

  const screens = await page.evaluate(() => SCREENS.map((s) => ({ id: s.id, filename: s.filename })));
  fs.mkdirSync(outDir, { recursive: true });

  // скрыть showcase-тулбар (как Screenshot Mode по клавише H)
  await page.evaluate(() => { if (!state.screenshotMode) toggleScreenshotMode(); });

  for (const s of screens) {
    await page.evaluate((id) => goToScreen(id), s.id);
    await page.evaluate(() => (document.fonts ? document.fonts.ready : Promise.resolve()));
    await settle(350);
    const el = await page.$('#capture-stage');

    if (doClean) {
      const out = path.join(outDir, s.filename);
      await el.screenshot({ path: out });
      console.log('saved', out);
    }

    if (doAnatomy) {
      const out = path.join(outDir, s.filename.replace(/\.png$/i, '_anatomy.png'));
      await page.evaluate(injectAnatomy, anatomyConfigFor(s.id));
      await settle(60);
      await el.screenshot({ path: out });
      await page.evaluate(() => { const l = document.getElementById('anatomy-overlay'); if (l) l.remove(); });
      console.log('saved', out);
    }
  }

  await browser.close();
  const mode = FLAG_ALL ? 'clean+anatomy' : FLAG_ANATOMY ? 'anatomy' : 'clean';
  console.log('DONE — ' + screens.length + ' экран(а), режим ' + mode + ', PNG в ' + outDir + ' (engine: ' + kind + ', scale 2x)');
})();
