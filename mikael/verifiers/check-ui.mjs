// Adapted from theOffice .claude/scripts/check-ui.mjs (MIT, Copyright (c) 2026 Gustavo Mendes). Changes: paths and role names only.
// UI checks in headless Edge/Chrome over CDP. No dependencies (Node 22+ for global WebSocket).
// CLI:  node scripts/check-ui.mjs <file|url> [more pages...] [--widths 360,768,1440] [--shots <dir>]
//       exit 0 = clean, 2 = findings, 1 = the check itself failed.
// Lib:  import { launch } from './check-ui.mjs'; const b = await launch(); const p = await b.page();
//       await p.view(360, 800); await p.load(url); await p.ev('document.title'); await b.close();
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const sleep = ms => new Promise(r => setTimeout(r, ms));

function findBrowser() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  const pf = [process.env['ProgramFiles(x86)'], process.env.ProgramFiles, process.env.LOCALAPPDATA].filter(Boolean);
  const fixed = [
    ...pf.flatMap(d => [`${d}/Microsoft/Edge/Application/msedge.exe`, `${d}/Google/Chrome/Application/chrome.exe`]),
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/microsoft-edge',
  ];
  // Some Windows installs only have versioned EdgeCore folders.
  const core = pf.map(d => `${d}/Microsoft/EdgeCore`).filter(fs.existsSync)
    .flatMap(d => fs.readdirSync(d).sort((a, b) => b.localeCompare(a, undefined, { numeric: true })).map(v => `${d}/${v}/msedge.exe`));
  const hit = [...fixed, ...core].find(fs.existsSync);
  if (!hit) throw new Error('no Edge/Chrome found; set CHROME_PATH');
  return hit;
}

export async function launch() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'check-ui-'));
  const proc = spawn(findBrowser(), ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${dir}`,
    '--no-first-run', '--no-default-browser-check', '--disable-gpu', 'about:blank'], { stdio: 'ignore' });
  const portFile = path.join(dir, 'DevToolsActivePort');
  for (let i = 0; i < 100 && !fs.existsSync(portFile); i++) await sleep(100);
  if (!fs.existsSync(portFile)) { proc.kill(); throw new Error('browser did not start'); }
  const port = fs.readFileSync(portFile, 'utf8').split('\n')[0].trim();
  const sockets = [];
  return {
    async page() {
      let t;
      for (let i = 0; i < 50 && !t; i++) {
        t = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(x => x.type === 'page');
        if (!t) await sleep(100);
      }
      const pg = await connect(t.webSocketDebuggerUrl);
      sockets.push(pg.ws);
      return pg;
    },
    async close() {
      sockets.forEach(ws => ws.close()); // an open socket keeps Node alive
      proc.kill();
      await sleep(300);
      try { fs.rmSync(dir, { recursive: true, force: true }); } catch { /* profile still locked: the OS temp cleanup gets it */ }
    },
  };
}

async function connect(url) {
  const ws = new WebSocket(url);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let id = 0;
  const pending = new Map(), waiters = [], logs = [];
  ws.onmessage = m => {
    const d = JSON.parse(m.data);
    if (d.id && pending.has(d.id)) {
      const { res, rej } = pending.get(d.id); pending.delete(d.id);
      return d.error ? rej(new Error(d.error.message)) : res(d.result);
    }
    if (d.method === 'Runtime.exceptionThrown') logs.push('exception: ' + (d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text).split('\n')[0]);
    if (d.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(d.params.type))
      logs.push(`console.${d.params.type}: ` + d.params.args.map(a => a.value ?? a.description).join(' '));
    if (d.method === 'Log.entryAdded' && d.params.entry.level === 'error') logs.push(`log: ${d.params.entry.text} ${d.params.entry.url || ''}`.trim());
    for (const w of waiters.splice(0)) w.method === d.method ? w.res(d.params) : waiters.push(w);
  };
  const send = (method, params = {}) => new Promise((res, rej) => {
    const i = ++id; pending.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params }));
  });
  const once = method => new Promise(res => waiters.push({ method, res }));
  await Promise.all(['Page.enable', 'Runtime.enable', 'Log.enable'].map(m => send(m)));
  const ev = async expr => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result.value;
  };
  const key = async (k, code = k, vk = 0) => {
    for (const type of ['keyDown', 'keyUp']) await send('Input.dispatchKeyEvent', { type, key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk });
  };
  return {
    send, ev, key, sleep, logs, ws,
    view: (w, h) => send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: w < 720 }),
    reduce: on => send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: on ? 'reduce' : 'no-preference' }] }),
    async load(u) {
      const loaded = once('Page.loadEventFired');
      const nav = await send('Page.navigate', { url: u });
      if (nav.errorText) throw new Error(`cannot open ${u}: ${nav.errorText}`);
      await loaded;
      await ev('document.fonts.ready.then(() => new Promise(r => setTimeout(r, 300)))');
    },
    async shot(file) { fs.writeFileSync(file, Buffer.from((await send('Page.captureScreenshot', { format: 'png' })).data, 'base64')); },
  };
}

// Runs in the page. Returns findings for the current viewport.
const LAYOUT = W => `(() => {
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && !el.closest('[hidden],[inert],[aria-hidden="true"]'); };
  const name = el => (el.getAttribute('aria-label') || el.getAttribute('title') || el.textContent ||
    [...el.querySelectorAll('img[alt]')].map(i => i.alt).join('') || el.labels?.[0]?.textContent ||
    (el.getAttribute('aria-labelledby') || '').split(' ').map(id => document.getElementById(id)?.textContent || '').join('')).trim();
  const tag = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.classList[0] ? '.' + el.classList[0] : '');
  const W = ${W}, out = [];
  // Check elements, not only the page: overflow-x: clip keeps scrollWidth at W and hides the cut.
  const wide = [...document.body.querySelectorAll('*')].filter(e => vis(e) && e.getBoundingClientRect().right > W + 1);
  if (document.documentElement.scrollWidth > W || wide.length) {
    out.push('horizontal overflow: page ' + document.documentElement.scrollWidth + 'px, viewport ' + W + 'px; widest: ' +
      wide.slice(-5).map(e => tag(e) + ' right=' + Math.round(e.getBoundingClientRect().right)).join(', '));
  }
  const ctrls = [...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,[role=button],[tabindex]:not([tabindex="-1"])')].filter(vis);
  const small = ctrls.filter(e => { const r = e.getBoundingClientRect(); return r.width < 24 || r.height < 24; });
  if (small.length) out.push('targets under 24px: ' + small.length + ' (' + small.slice(0, 5).map(e => { const r = e.getBoundingClientRect(); return tag(e) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height); }).join(', ') + ')');
  const unnamed = ctrls.filter(e => !name(e));
  if (unnamed.length) out.push('controls without a name: ' + unnamed.slice(0, 5).map(tag).join(', '));
  const noAlt = [...document.querySelectorAll('img:not([alt])')].filter(vis);
  if (noAlt.length) out.push('images without alt: ' + noAlt.slice(0, 5).map(e => e.getAttribute('src')).join(', '));
  // Source over 2x its displayed size (at DPR 1) wastes bytes: srcset/sizes or a smaller file. Lazy images not yet loaded are skipped.
  const fat = [...document.images].filter(i => vis(i) && i.complete && i.naturalWidth > 2 * i.getBoundingClientRect().width + 1);
  if (fat.length) out.push('images over 2x their display width: ' + fat.length + ' (' + fat.slice(0, 5).map(i => (i.currentSrc || i.src).split('/').pop() + ' ' + i.naturalWidth + 'px shown at ' + Math.round(i.getBoundingClientRect().width)).join(', ') + ')');
  const noDims = [...document.images].filter(i => vis(i) && !(i.getAttribute('width') && i.getAttribute('height')) && getComputedStyle(i).aspectRatio === 'auto');
  if (noDims.length) out.push('images without width/height or aspect-ratio (layout shift): ' + noDims.slice(0, 5).map(i => i.getAttribute('src')).join(', '));
  return out;
})()`;

const FOCUS = `(() => { const el = document.activeElement; if (!el || el === document.body) return null;
  const s = getComputedStyle(el); const ring = (s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0) || s.boxShadow !== 'none';
  return { tag: el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.classList[0] ? '.' + el.classList[0] : ''), ring }; })()`;

const MOTION = `document.getAnimations().filter(a => a.playState === 'running' && (a.effect?.getComputedTiming().duration || 0) > 1)
  .map(a => (a.animationName || a.transitionProperty || a.id || 'waapi') + ' ' + Math.round(a.effect.getComputedTiming().duration) + 'ms')`;

// 15-design: type, spacing and radii in rem, widths in %; px only for hairlines, borders, rings.
// So any px above 2 in these properties (or in a custom property, where tokens live) is a slip.
const PX_PROPS = /^(--|font-size$|margin|padding|gap$|row-gap$|column-gap$|border(-[a-z]+)*-radius$|(min-|max-)?width$|inset|top$|right$|bottom$|left$)/;
const PX_UNITS = `(() => {
  const hits = new Set(), walk = (rules, at) => { for (const r of rules) {
    if (r.style) for (const prop of r.style) {
      const v = r.style.getPropertyValue(prop), big = (v.match(/-?[\\d.]+px/g) || []).filter(x => Math.abs(parseFloat(x)) > 2);
      if (big.length && ${PX_PROPS}.test(prop)) hits.add((at ? at + ' ' : '') + r.selectorText + ' { ' + prop.replace(/-(top|right|bottom|left|block|inline)(-start|-end)?$/, '') + ': ' + v.trim() + ' }');
    }
    if (r.cssRules) walk(r.cssRules, r.media ? '@media ' + r.media.mediaText : at);
  } };
  let unread = 0;
  for (const s of document.styleSheets) { try { walk(s.cssRules, ''); } catch { unread++; } }
  return { hits: [...hits], unread };
})()`;

async function checkPage(p, url, widths, shots) {
  const findings = [];
  p.logs.length = 0;
  for (const w of widths) {
    await p.view(w, w < 720 ? 800 : 900);
    await p.load(url);
    if (w < 720 && !(await p.ev(`!!document.querySelector('meta[name=viewport]')`)))
      findings.push(`[${w}] no <meta name="viewport" content="width=device-width">: phones lay the page out at 980px`);
    for (const f of await p.ev(LAYOUT(w))) findings.push(`[${w}] ${f}`);
    if (shots) {
      fs.mkdirSync(shots, { recursive: true });
      await p.shot(path.join(shots, `${path.basename(new URL(url).pathname, '.html') || 'index'}-w${w}.png`));
    }
  }
  // Keyboard focus: Tab through up to 30 stops at the widest width.
  const seen = new Set(), noRing = [];
  for (let i = 0; i < 30; i++) {
    await p.key('Tab', 'Tab', 9);
    const f = await p.ev(FOCUS);
    if (!f || seen.has(f.tag)) break;
    seen.add(f.tag);
    if (!f.ring) noRing.push(f.tag);
  }
  if (noRing.length) findings.push(`[focus] no outline or box-shadow on focus (check for another indicator): ${noRing.slice(0, 5).join(', ')}${noRing.length > 5 ? ` +${noRing.length - 5}` : ''}`);
  await p.reduce(true);
  await p.load(url);
  await sleep(700);
  const moving = await p.ev(MOTION);
  if (moving.length) findings.push(`[reduced motion] still animating after load: ${moving.slice(0, 5).join(', ')}`);
  await p.reduce(false);
  const px = await p.ev(PX_UNITS);
  if (px.hits.length) findings.push(`[css] px where rem or % belongs (${px.hits.length}): ${px.hits.slice(0, 5).join('; ')}${px.hits.length > 5 ? ` +${px.hits.length - 5}` : ''}`);
  if (px.unread) findings.push(`[css] ${px.unread} stylesheet(s) unreadable from this origin, px not checked: serve over http`);
  for (const l of [...new Set(p.logs)]) findings.push(`[console] ${l}`);
  // The same finding at several widths prints once: "[360, 768] ...".
  const merged = new Map();
  for (const f of findings) {
    const [, where, text] = f.match(/^\[([^\]]+)\] (.*)$/);
    merged.set(text, [...(merged.get(text) || []), where]);
  }
  return [...merged].map(([text, where]) => `- [${where.join(', ')}] ${text}`);
}

async function main(argv) {
  const opt = n => { const i = argv.indexOf(n); return i > -1 ? argv[i + 1] : undefined; };
  const targets = argv.filter((a, i) => !a.startsWith('--') && !['--widths', '--shots'].includes(argv[i - 1]));
  if (!targets.length) { console.log('usage: node check-ui.mjs <file|url> [more pages...] [--widths 360,768,1440] [--shots <dir>]'); return 1; }
  const widths = (opt('--widths') || '360,768,1440').split(',').map(Number);
  const shots = opt('--shots');
  const b = await launch();
  let total = 0;
  try {
    const p = await b.page();
    console.log(`widths ${widths.join(', ')} · focus stops · reduced motion · px units · images`);
    for (const t of targets) {
      const url = /^[a-z]+:\/\//i.test(t) ? t : pathToFileURL(path.resolve(t)).href;
      const lines = await checkPage(p, url, widths, shots);
      total += lines.length;
      console.log(`\ncheck-ui ${url}\n` + (lines.length ? lines.join('\n') + `\n${lines.length} findings` : 'clean'));
    }
  } finally { await b.close(); }
  if (targets.length > 1) console.log(`\n${targets.length} pages, ${total} findings`);
  return total ? 2 : 0;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href)
  main(process.argv.slice(2)).then(c => process.exit(c), e => { console.error('check-ui failed:', e.message); process.exit(1); });
