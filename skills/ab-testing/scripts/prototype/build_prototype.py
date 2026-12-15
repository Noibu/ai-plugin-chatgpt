#!/usr/bin/env python3
"""Build the interactive prototype page.

Usage:
  python build_prototype.py <prototype-dir> [<out.html>]      (default out: <prototype-dir>/index.html)

Standard library only. Reads from <prototype-dir> (references/prototype/README.md), which sits in
the task's output folder, never in the skill:
  state.json            must hold the "connections" block (references/prototype/connections.md)
  capture.json          the page, already planned by plan_slices.py. "level" says how the live
                        page was read: "scripted" (blocks with positions), "snapshot" (screenshots
                        only) or "none". "composedFrom" ("code" or "outline") says the page is
                        drawn from built/ instead of from its screenshots
  shots/…               the screenshots capture.json lists. Each one the page shows is embedded
                        once; blocks, the header, the thumbnail, borrowed elements and stills of
                        the variation are CSS crops of it. No image is rewritten
  built/<id>.html, built/styles.css, built/mock.html     code-built or composed blocks
  prototype-spec.json   the design spec (spec-schema.md), written by validate_spec.py. Without
                        it the page is built with no variation, to look at the page first
  test.json, context.json   the test and the page context; summary.py turns them into the summary
Writes one self-contained HTML file that makes no network request when it opens: no remote image,
font, stylesheet or script, no theme JavaScript, no alert/confirm/prompt, no browser storage.
Every viewer gets the same page. Also records builtFrom, viewport and captureLevel in state.json.

The frame (phone or desktop) is the prototype's own choice: the design's "viewport", else the
test's "prototypeViewport" (test.json, then context.json), else state.json "viewport". It never comes from the size of the
browser window the page was captured in.

It stops, and writes nothing, when the page would be dishonest or broken: browser screenshots in
a phone frame, a screenshot that is listed but missing, a component pointing at a block that is
not on the page, code-built markup that would load something, or a page over the size limit.

The script owns the HTML, the console theme and the phone behavior, so the run never hand-writes
the page. Change the script, not the output.
"""
from __future__ import annotations

import base64
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True  # nothing is written into the skill folder
sys.path.insert(0, str(HERE))
from summary import build_summary, component_sentence  # noqa: E402
from plan_slices import DESKTOP_MIN_WIDTH, listed_shots  # noqa: E402

SIZE_CAP = 3_500_000     # the page is refused above this
SIZE_NOTE = 3_000_000    # above this the file is slow to open and awkward to send


def esc(s):
    return html.escape("" if s is None else str(s), quote=True)


def data_uri(p: Path):
    if not p.is_file():
        return None
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def scope_css(css: str, scope: str) -> str:
    """Prefix every selector of the code-built stylesheet with `scope`, so the theme's CSS can only
    reach the code-built blocks inside the phone. Handles @media/@supports nesting; keeps
    @font-face and @keyframes as they are; maps :root/html/body to the scope itself."""
    out, i, n = [], 0, len(css)
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    n = len(css)

    def block_end(s, start):
        depth = 0
        for j in range(start, len(s)):
            if s[j] == "{":
                depth += 1
            elif s[j] == "}":
                depth -= 1
                if depth == 0:
                    return j
        return len(s) - 1

    while i < n:
        b = css.find("{", i)
        if b == -1:
            break
        head = css[i:b].strip()
        end = block_end(css, b)
        body = css[b + 1:end]
        if head.startswith("@media") or head.startswith("@supports") or head.startswith("@container"):
            out.append(f"{head}{{{scope_css(body, scope)}}}")
        elif head.startswith("@"):
            out.append(f"{head}{{{body}}}")
        elif head:
            sels = []
            for s in head.split(","):
                s = s.strip()
                if not s:
                    continue
                s2 = re.sub(r"^(:root|html|body)\b", "", s).strip()
                sels.append(f"{scope} {s2}" if s2 else scope)
            out.append(f"{', '.join(sels)}{{{body}}}")
        i = end + 1
    return "\n".join(out)


PHONE_CSS = r"""
.phone { position:relative; width:375px; height:min(812px,calc(100dvh - 40px)); min-height:520px; background:#fff; border-radius:34px; border:9px solid #0b0b10; overflow:hidden; box-shadow:0 20px 50px rgba(13,18,28,.25); isolation:isolate; }
.phone.desk { width:100%; max-width:var(--desk-w, 1280px); height:min(760px,calc(100dvh - 40px)); border-radius:10px; border:1px solid var(--line); box-shadow:0 12px 30px rgba(13,18,28,.12); }
.screen { position:absolute; inset:0; overflow-y:auto; overscroll-behavior:contain; scrollbar-width:none; padding-bottom:calc(var(--bar-b, 0px) + 8px); padding-top:var(--bar-t, 0px); transition:padding .25s ease; }
.screen::-webkit-scrollbar { display:none; }
.hdr { position:sticky; top:0; z-index:20; display:block; line-height:0; background:#fff; }
.hdr .cover { position:absolute; }
.strip { display:block; width:100%; background-repeat:no-repeat; background-size:100% auto; }
.strip.blank { background:#fff; }
.nb-crop { display:block; width:100%; background-repeat:no-repeat; }
.blk { position:relative; line-height:0; }
.blk.code { line-height:normal; }
.blk .live.ghost { background:transparent; color:transparent; font-size:0; }
.blk .hot { position:absolute; background:transparent; border:0; padding:0; cursor:pointer; }
.blk .live { position:absolute; display:flex; align-items:center; justify-content:center; border:0; cursor:pointer; line-height:1.1; padding:0 8px; overflow:hidden; white-space:nowrap; }
.blk .patch { position:absolute; display:flex; align-items:center; overflow:hidden; white-space:nowrap; line-height:1.15; }
.ins { line-height:1.4; padding:10px 16px; }
.ins.badge span { display:inline-block; padding:3px 10px; border-radius:999px; font-size:12px; }
.ins.banner { text-align:center; font-size:13px; padding:10px 16px; }
.foot-ph { padding:28px 16px 40px; text-align:center; color:#5d5d66; font:450 13px/1.5 var(--sans); border-top:1px solid #e4e4e8; line-height:1.5; }
.badge-n { position:absolute; min-width:16px; height:16px; padding:0 4px; border-radius:8px; background:#16161d; color:#fff; font:600 10px/16px var(--sans); text-align:center; transform:scale(0); transition:transform .2s; z-index:21; }
.badge-n.show { transform:scale(1); } .badge-n.bump { animation:bump .35s; }
@keyframes bump { 50% { transform:scale(1.35); } }
.bar { position:absolute; left:0; right:0; z-index:30; display:flex; align-items:center; gap:12px; padding:10px 14px 12px 16px; transition:transform .25s ease, visibility 0s linear .25s; visibility:hidden; }
.bar.bottom { bottom:0; transform:translateY(105%); }
.bar.top { top:var(--hdr-h, 0px); transform:translateY(-105%); z-index:19; }
.bar.on { transform:none; visibility:visible; transition:transform .25s ease, visibility 0s; }
.ovl { position:absolute; z-index:31; visibility:hidden; opacity:0; transition:opacity .2s ease, visibility 0s linear .2s; }
.ovl.on { visibility:visible; opacity:1; transition:opacity .2s ease, visibility 0s; }
.ovl.bottom { left:0; right:0; bottom:0; } .ovl.top { left:0; right:0; top:var(--hdr-h, 0px); }
.ovl.center { left:50%; top:50%; transform:translate(-50%,-50%); max-width:90%; } .ovl.bottom-right { right:12px; bottom:calc(14px + var(--bar-b, 0px)); } .ovl.bottom-left { left:12px; bottom:calc(14px + var(--bar-b, 0px)); }
.rep, .nbc { line-height:normal; }
.bar.border-top { border-top:1px solid rgba(0,0,0,.12); } .bar.border-bottom { border-bottom:1px solid rgba(0,0,0,.12); }
.bar.shadow.bottom { box-shadow:0 -4px 14px rgba(0,0,0,.08); } .bar.shadow.top { box-shadow:0 4px 14px rgba(0,0,0,.08); }
.bar .thumb { width:44px; height:44px; border-radius:4px; flex:0 0 auto; }
.bar .meta { flex:1 1 auto; min-width:0; }
.bar .bt { font-weight:600; font-size:15px; line-height:1.3; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.bar .bp, .bar .bv { font-size:14px; line-height:1.3; }
.bar .qty { display:inline-flex; align-items:center; gap:10px; border:1px solid currentColor; padding:4px 10px; font-size:14px; opacity:.85; }
.bar .bar-atc { flex:0 0 auto; min-width:140px; height:46px; padding:0 18px; border:0; cursor:pointer; display:flex; align-items:center; justify-content:center; }
.bar.fullcta .bar-atc { flex:1 1 auto; }
.chat { position:absolute; right:12px; bottom:calc(14px + var(--bar-b, 0px)); z-index:25; display:none; align-items:center; gap:8px; background:#3c3c42; color:#fff; border-radius:16px; padding:12px 16px; font:500 15px var(--sans); box-shadow:0 6px 18px rgba(0,0,0,.25); transition:bottom .25s ease; line-height:1; }
.chat.show { display:flex; }
.toast { position:absolute; left:50%; top:60px; z-index:40; transform:translate(-50%,-12px); background:#16161d; color:#fff; font:500 12.5px var(--sans); padding:8px 12px; border-radius:8px; opacity:0; pointer-events:none; transition:.2s; white-space:nowrap; line-height:1.3; }
.toast.show { opacity:1; transform:translate(-50%,0); }
.compare { display:grid; grid-template-columns:1fr 1fr; gap:14px; width:100%; }
.compare figure { margin:0; border:1px solid var(--line); border-radius:8px; overflow:hidden; background:#fff; }
.compare img { display:block; width:100%; height:auto; }
.compare figcaption { font:540 12px var(--sans); padding:8px 10px; border-top:1px solid var(--line); color:var(--muted); }
.nocap { padding:40px 24px; text-align:center; color:var(--muted); font-size:14px; line-height:1.5; }
@media (max-width:440px) { .phone { width:100%; border-width:0; border-radius:0; } }
"""

PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>__TITLE__</title>
<style>
__THEME__
__PHONE_CSS__
__CODE_CSS__
</style>
<style>
__SHOT_CSS__
</style>
</head>
<body>
<div class="notice">This is a prototype. Nothing here is live on your store.</div>
<div class="wrap">
  <section class="pagehead">
    <p class="crumb" id="eyebrow"></p>
    <h1 id="s-title"></h1>
    <p class="lede" id="s-lede"></p>
  </section>
  <section class="try__TRY_CLASS__" id="try">
    <div class="ctl">
      <h2>Try it</h2>
      <p class="sub" id="try-sub"></p>
      <div class="modes" role="group" aria-label="Version to show" id="modes"></div>
      <div class="row" id="helpers"></div>
      <p class="honest">An approximation of the variation, not the code that will ship.</p>
      __PAGE_NOTE__
    </div>
    <div class="stagewrap">__STAGE__</div>
  </section>
  <div class="light">
    <h2 id="why-h"></h2>
    <div class="why" id="why"></div>
    <h2>How it is set up in Noibu</h2>
    <div class="setup" id="setup"></div>
    <details id="dev"><summary>Notes for developers</summary><div id="dev-body"></div></details>
  </div>
</div>
<footer class="footer"><div class="wrap">
  <p id="f-caveats"></p>
  <p id="f-capture"></p>
  <p id="f-built"></p>
  <p id="f-note"></p>
  <p>Prototype generated with Noibu. An approximation of the variation, not the code that will ship.</p>
</div></footer>
<script>
(() => {
const S = __SUMMARY__;
const CAP = __CAPTURE__;
const SPEC = __SPEC__;
const MODES = __MODES__;
const RELABELS = __RELABELS__;
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

/* ---------- summary ---------- */
$('#eyebrow').textContent = 'A/B test prototype · ' + S.domain;
$('#s-title').textContent = S.title;
$('#s-lede').textContent = S.what;
const evi = (S.evidence || []).map((e) => '<li>' + esc(e) + '</li>').join('');
let whyHead = 'Where this test came from', why;
if (S.origin === 'finder') { whyHead = 'Why this test'; why = '<p>' + esc(S.why) + '</p>' + (evi ? '<ul class="evi">' + evi + '</ul>' : '') + (S.dataLine ? '<p class="muted" style="margin-top:12px">Based on ' + esc(S.dataLine) + '</p>' : ''); }
else if (S.origin === 'draft') why = '<p>Drafted in Noibu before this prototype was made. It is not tied to a measured opportunity from this run.</p>';
else why = '<p>Requested directly by ' + esc(S.requestedBy) + '. It is not based on a measured opportunity from Noibu data.</p>';
$('#why-h').textContent = whyHead;
$('#why').innerHTML = why;
$('#setup').innerHTML = S.setup.map(([l, v]) => '<div class="r"><div class="l">' + esc(l) + '</div><div class="v">' + esc(v) + '</div></div>').join('');
$('#dev-body').innerHTML = '<p>' + esc(S.devNotes) + '</p>' + (S.codeRefs && S.codeRefs.length ? '<ul>' + S.codeRefs.map((c) => '<li><code>' + esc(c) + '</code></li>').join('') + '</ul>' : '');
$('#f-caveats').textContent = (S.caveats || []).join(' ');
$('#f-capture').textContent = S.captureLine || '';
$('#f-built').textContent = S.builtFrom || '';
$('#f-note').textContent = S.pageNote || '';

/* ---------- the prototype ---------- */
const phone = $('#phone'), screen = $('#screen');
const modesEl = $('#modes'), helpers = $('#helpers');
const COMPARE = !!(CAP && CAP.staticCompare);
const NOCAP = !phone && !COMPARE;
$('#try-sub').textContent = NOCAP ? 'There is no capture of the page for this test, so the change is described in words above.'
  : COMPARE ? 'Switch between the page as it is today and the variation. This component is shown as a still comparison.'
  : 'Scroll the page, tap the buttons and switch between the versions. The cart here is simulated.';
const state = { mode: MODES.length > 1 ? MODES[1].key : 'A', cart: 0 };

function modeButtons() {
  modesEl.innerHTML = MODES.map((m) => '<button class="mode" data-mode="' + esc(m.key) + '" aria-pressed="' + (m.key === state.mode) + '"><b>' + esc(m.label) + '</b><span>' + esc(m.desc) + '</span></button>').join('');
  modesEl.querySelectorAll('.mode').forEach((b) => b.addEventListener('click', () => { state.mode = b.dataset.mode; modesEl.querySelectorAll('.mode').forEach((x) => x.setAttribute('aria-pressed', String(x === b))); render(); }));
}
modeButtons();

if (COMPARE) {
  const figs = document.querySelectorAll('.compare figure');
  window.render = function render() { figs.forEach((f) => { f.style.outline = (f.dataset.v === (state.mode === 'A' ? 'A' : 'B')) ? '2px solid var(--primary)' : 'none'; }); };
  render();
  return;
}
if (NOCAP) return;

const toast = $('#toast');
let toastTimer;
function say(msg) { toast.textContent = msg; toast.classList.add('show'); clearTimeout(toastTimer); toastTimer = setTimeout(() => toast.classList.remove('show'), 1400); }
const scale = () => screen.clientWidth / CAP.viewport.width;
const hdrH = () => { const h = $('#hdr'); return h ? h.offsetHeight : 0; };
phone.style.setProperty('--hdr-h', hdrH() + 'px');

/* hotspots: interactive items not modelled by this test */
document.querySelectorAll('.blk .hot').forEach((h) => h.addEventListener('click', () => say('Not part of this test (prototype)')));
/* nothing inside the page leaves the prototype: links and forms in code-built blocks do nothing */
phone.addEventListener('click', (e) => { const a = e.target.closest && e.target.closest('a[href]'); if (!a) return; e.preventDefault(); if (!a.closest('.nbc')) say('Not part of this test (prototype)'); });
phone.addEventListener('submit', (e) => e.preventDefault(), true);
/* labels a replace-copy changes on blocks drawn from code: the element is marked in the markup */
Object.keys(RELABELS).forEach((id) => {
  const el = document.querySelector('.blk.code [data-nb-item="' + id + '"]') || (id === 'atc' ? document.querySelector('.blk.code [data-role="atc"]') : null);
  if (el && !el.dataset.relabel) { el.dataset.label = el.dataset.label || el.textContent.trim(); el.dataset.relabel = JSON.stringify(RELABELS[id]); }
});

/* the page's own add-to-cart, live in every version */
const atcs = [...document.querySelectorAll('[data-role="atc"]')];
const atc = atcs[0] || null;
const atcBase = atc ? atc.textContent : '';
const badge = $('#badge');
let flashTimer;
function syncBars() { document.querySelectorAll('.bar-atc[data-inherit="1"]').forEach((b) => { b.textContent = atc ? atc.textContent : b.textContent; }); }
function added() {
  state.cart += 1;
  if (badge) { badge.classList.remove('bump'); void badge.offsetWidth; badge.classList.add('bump'); }
  if (atc) { atc.textContent = 'Added'; syncBars(); }
  say('Added to cart (prototype, not the real store)');
  clearTimeout(flashTimer);
  flashTimer = setTimeout(() => { if (atc) { atc.textContent = atc.dataset.label || atcBase; render(); syncBars(); } }, 1400);
  render();
}
atcs.forEach((b) => b.addEventListener('click', () => added()));

/* variation components */
const bars = [...document.querySelectorAll('.bar, .ovl')];
const listeners = [];
const NB = window.NB = {
  cart: () => state.cart, version: () => state.mode, toast: (m) => say(String(m)),
  add: () => { if (atc) atc.click(); else added(); },
  on: (fn) => { if (typeof fn === 'function') listeners.push(fn); },
  scrollTo: (id) => { const el = document.querySelector('.blkwrap[data-id="' + id + '"]'); if (el) screen.scrollTo({ top: el.offsetTop - hdrH(), behavior: 'smooth' }); },
};
bars.forEach((bar) => { const b = bar.querySelector('.bar-atc'); if (b) b.addEventListener('click', () => { if (atc) atc.click(); else added(); }); });
let atcOut = false;
if (atc) new IntersectionObserver(([e]) => { atcOut = !e.isIntersecting && e.boundingClientRect.top < e.rootBounds.top; render(); },
  { root: screen, rootMargin: '-' + hdrH() + 'px 0px 0px 0px', threshold: 0 }).observe(atc);
screen.addEventListener('scroll', () => { if (bars.some((b) => /scroll/.test(b.dataset.trigger))) render(); listeners.forEach((f) => { try { f('scroll'); } catch (e) {} }); }, { passive: true });

const blocksEl = $('#blocks');
const baseOrder = [...blocksEl.children].map((c) => c.dataset.id);
function order(key) {
  const ord = baseOrder.slice();
  (SPEC.variations || []).filter((v) => v.key === key).forEach((v) => (v.components || []).forEach((c) => {
    if (c.type !== 'move-block') return;
    const i = ord.indexOf(c.blockId); if (i < 0) return; ord.splice(i, 1);
    const j = ord.indexOf(c.anchorId); if (j < 0) { ord.splice(i, 0, c.blockId); return; }
    ord.splice(c.placement === 'before' ? j : j + 1, 0, c.blockId);
  }));
  return ord;
}
let lastOrderKey = null;
function render() {
  const key = state.mode;
  if (lastOrderKey !== key) {
    const ord = order(key);
    const byId = Object.fromEntries([...blocksEl.children].map((c) => [c.dataset.id, c]));
    ord.forEach((id) => { if (byId[id]) blocksEl.appendChild(byId[id]); });
    lastOrderKey = key;
  }
  document.querySelectorAll('[data-version]').forEach((el) => {
    if (el.classList.contains('bar')) return;
    const on = el.dataset.version === key;
    if (el.classList.contains('patch') || el.classList.contains('ins') || el.classList.contains('rep')) el.style.display = on ? '' : 'none';
  });
  const replaced = new Set([...document.querySelectorAll('.rep')].filter((e) => e.dataset.version === key).map((e) => e.dataset.replaces));
  document.querySelectorAll('.blkwrap').forEach((w) => { const sec = w.querySelector(':scope > .blk'); if (sec) sec.style.display = replaced.has(w.dataset.id) ? 'none' : ''; });
  document.querySelectorAll('[data-nb-bind="cartCount"]').forEach((e) => { e.textContent = state.cart; });
  document.querySelectorAll('[data-relabel]').forEach((el) => {
    const map = JSON.parse(el.dataset.relabel); const lab = map[key] || el.dataset.label;
    if (el.textContent !== 'Added') el.textContent = lab;
  });
  syncBars();
  const top = screen.scrollTop, max = Math.max(1, screen.scrollHeight - screen.clientHeight);
  let b = 0, t = 0;
  bars.forEach((bar) => {
    const tr = bar.dataset.trigger, v = Number(bar.dataset.value || 0);
    const show = bar.dataset.version === key && (tr === 'from-load' || (tr === 'after-buybox' && atcOut) ||
      (tr === 'after-scroll-px' && top >= v) || (tr === 'after-scroll-pct' && top / max * 100 >= v) || (tr === 'cart-not-empty' && state.cart > 0));
    bar.classList.toggle('on', show); bar.inert = !show;
    if (show) { if (bar.classList.contains('top')) t = bar.offsetHeight; else if (bar.classList.contains('bottom')) b = bar.offsetHeight; }
  });
  phone.style.setProperty('--bar-b', b + 'px'); phone.style.setProperty('--bar-t', t + 'px'); phone.style.setProperty('--k', scale());
  if (badge) { badge.textContent = state.cart; badge.classList.toggle('show', state.cart > 0); }
  listeners.forEach((f) => { try { f('render'); } catch (e) {} });
}
window.render = render;

/* helpers */
const hb = [];
if (atc) hb.push(['jump', 'Scroll past the button', true]);
hb.push(['top-btn', 'Back to top', false]);
const usesCart = bars.some((b) => b.dataset.trigger === 'cart-not-empty');
if (usesCart) hb.push(['sim-add', 'Put an item in the cart', true]);
(SPEC.scenarios || []).forEach((sc, i) => hb.push(['sc-' + i, sc.label, false]));
if (atc || usesCart) hb.push(['reset', 'Reset cart', false]);
helpers.innerHTML = hb.map(([id, l, p]) => '<button class="btn' + (p ? ' primary' : '') + '" id="' + id + '">' + esc(l) + '</button>').join('') +
  ($('#chat-bubble') ? '<label class="chk"><input type="checkbox" id="chat"> Show chat bubble</label>' : '');
const on = (id, ev, fn) => { const el = document.getElementById(id); if (el) el.addEventListener(ev, fn); };
on('jump', 'click', () => screen.scrollTo({ top: atc.getBoundingClientRect().top - screen.getBoundingClientRect().top + screen.scrollTop + 260, behavior: 'smooth' }));
on('top-btn', 'click', () => screen.scrollTo({ top: 0, behavior: 'smooth' }));
on('reset', 'click', () => { state.cart = 0; render(); });
on('sim-add', 'click', () => { state.cart += 1; say('Item added (simulated)'); render(); });
(SPEC.scenarios || []).forEach((sc, i) => on('sc-' + i, 'click', () => {
  const a = sc.action;
  if (a === 'add-to-cart') { state.cart += 1; say('Item added (simulated)'); render(); }
  else if (a === 'reset-cart') { state.cart = 0; render(); }
  else if (a === 'top') screen.scrollTo({ top: 0, behavior: 'smooth' });
  else if (a.startsWith('scroll:')) NB.scrollTo(a.slice(7));
}));
on('chat', 'change', (e) => $('#chat-bubble').classList.toggle('show', e.target.checked));
new ResizeObserver(() => { phone.style.setProperty('--hdr-h', hdrH() + 'px'); render(); }).observe(screen);
syncBars();
render();
})();
</script>
__CUSTOM_JS__
</body>
</html>
"""


class Stop(Exception):
    pass


def pct(v, total):
    return f"{(100.0 * float(v) / float(total)):.4f}%" if total else "0%"


def _load(p: Path, default=None):
    return json.loads(p.read_text()) if p.exists() else default


# ---------- screenshots: embedded once, shown as CSS crops ----------

class Shots:
    """Every screenshot the page shows is embedded once, as the background of one CSS class.
    A block, the header, the thumbnail, a borrowed element and a still of the variation are all
    elements that show a region of it. Only screenshots something shows are embedded."""

    def __init__(self, d: Path, cap: dict):
        self.d = d
        self.index = cap.get("shotIndex") or {}
        self.used = []

    def meta(self, sid, where):
        if sid not in self.index:
            known = ", ".join(sorted(self.index)) or "none"
            raise Stop(f"{where}: \"{sid}\" is not a screenshot listed in capture.json (listed: {known}). "
                       "Add it to shots or borrowed and run plan_slices.py again.")
        if sid not in self.used:
            self.used.append(sid)
        return self.index[sid]

    def strip(self, s: dict, page_w: float) -> str:
        """One full-width band of a screenshot: rows y to y+h, in the screenshot's pixels."""
        if not s.get("shot"):
            return f'<div class="strip blank" style="aspect-ratio:{page_w:g}/{s["h"]:g}"></div>'
        m = self.meta(s["shot"], "a block")
        y, h = s["y"], s["h"]
        pos = 100.0 * y / (m["h"] - h) if m["h"] > h else 0.0
        return f'<div class="strip sh-{esc(s["shot"])}" style="aspect-ratio:{m["w"]}/{h};background-position:0 {pos:.4f}%"></div>'

    def crop(self, sid, x, y, w, h, where, cls="", label="") -> str:
        """A region of a screenshot as an element that fills its container's width."""
        m = self.meta(sid, where)
        if w < 1 or h < 1 or x < 0 or y < 0 or x + w > m["w"] or y + h > m["h"]:
            raise Stop(f"{where}: the region {x},{y},{w},{h} is not inside screenshot \"{sid}\", which is {m['w']} by {m['h']} pixels")
        px = 100.0 * x / (m["w"] - w) if m["w"] > w else 0.0
        py = 100.0 * y / (m["h"] - h) if m["h"] > h else 0.0
        aria = f' role="img" aria-label="{esc(label)}"' if label else ' aria-hidden="true"'
        return (f'<span class="nb-crop sh-{esc(sid)}{(" " + cls) if cls else ""}"{aria} '
                f'style="aspect-ratio:{w}/{h};background-size:{100.0 * m["w"] / w:.4f}% auto;background-position:{px:.4f}% {py:.4f}%"></span>')

    def css(self) -> str:
        out = []
        for sid in self.used:
            m = self.index[sid]
            p = self.d / m["file"]
            if not p.is_file():
                raise Stop(f"{m['file']} is listed in capture.json but is not in the prototype folder")
            out.append(f'.sh-{sid}{{background-image:url(data:{m.get("mime", "image/jpeg")};base64,{base64.b64encode(p.read_bytes()).decode()})}}')
        return "\n".join(out)


CROP = re.compile(r"\{crop:\s*([\w-]+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\}")
IMG = re.compile(r"\{img:([\w./-]+)\}")
MIMES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp", ".svg": "image/svg+xml"}


def expand_images(html_: str, d: Path, shots: Shots, where: str) -> str:
    """{crop:<shot>,x,y,w,h} becomes an element showing that region of a listed screenshot;
    {img:<path>} becomes the data URI of a file in the prototype folder."""
    def img(m):
        rel = m.group(1)
        p = d / rel
        if rel.startswith("/") or ".." in Path(rel).parts or not p.is_file():
            raise Stop(f"{where}: {{img:{rel}}} is not a file in the prototype folder")
        mime = MIMES.get(p.suffix.lower())
        if not mime:
            raise Stop(f"{where}: {{img:{rel}}} must be a PNG, JPEG, GIF, WebP or SVG file")
        return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()
    out = CROP.sub(lambda m: shots.crop(m.group(1), *(int(g) for g in m.groups()[1:]), where=where), html_)
    out = IMG.sub(img, out)
    if "{crop:" in out:
        raise Stop(f"{where}: a {{crop:…}} is not written as {{crop:<shot>,x,y,w,h}} (a screenshot id and a region in its pixels)")
    return out


# ---------- what must never be in the page: anything that loads or runs on open ----------

_LOAD_ATTR = re.compile(r"""\b(src|srcset|poster)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.I)
_BAD_TAG = re.compile(r"<\s*(script|iframe|frame|object|embed|link|base)\b|<\s*meta\b[^>]*http-equiv", re.I)
_HANDLER = re.compile(r"""\son[a-z]+\s*=\s*["']?""", re.I)
_SVG_REF = re.compile(r"""<\s*(?:use|image)\b[^>]*?\b(?:xlink:)?href\s*=\s*["']?\s*(?!#|data:)""", re.I)
_CSS_URL = re.compile(r"""url\(\s*(?:["']|&quot;|&#39;)?\s*(?!data:|#)[^)]*\)""", re.I)


def check_built_html(name: str, text: str):
    """Code-built markup is static: no script, frame, stylesheet link, handler, or image that
    would be fetched when the page opens. Images are data URIs, {img:…} or {crop:…}."""
    bad = []
    m = _BAD_TAG.search(text)
    if m:
        bad.append(f"a <{(m.group(1) or 'meta http-equiv').lower()}> tag")
    if _HANDLER.search(text):
        bad.append("an inline event handler (on…=)")
    for a in _LOAD_ATTR.finditer(text):
        val = (a.group(2) if a.group(2) is not None else a.group(3) if a.group(3) is not None else a.group(4) or "").strip()
        if val and not val.startswith(("data:", "{img:", "#")):
            bad.append(f'{a.group(1).lower()}="{val[:60]}"')
    if _SVG_REF.search(text):
        bad.append("an SVG <use> or <image> that points at a file")
    if _CSS_URL.search(text) or re.search(r"@import", text, re.I):
        bad.append("a url() or @import in a style")
    if bad:
        raise Stop(f"{name} would load or run something when the prototype opens: {'; '.join(bad[:5])}. "
                   "Remove scripts, frames, links and handlers; make every image a data URI, {img:<file in the prototype folder>} or {crop:<shot>,x,y,w,h}.")


def sanitize_css(css: str):
    """Drop what a stylesheet would fetch: @import, @font-face rules whose files are not inlined,
    and every url() that is not a data URI. Returns (css, how many things were removed)."""
    n = [0]

    def count(repl):
        def f(m):
            n[0] += 1
            return repl
        return f
    css = re.sub(r"@import[^;]*;", count(""), css, flags=re.I)

    def face(m):
        if _CSS_URL.search(m.group(0)):
            n[0] += 1
            return ""
        return m.group(0)
    css = re.sub(r"@font-face\s*\{[^{}]*\}", face, css, flags=re.I)
    css = _CSS_URL.sub(count("none"), css)
    return css, n[0]


# ---------- tokens ----------

DEFAULT_TOKENS = {"bg": "#ffffff", "font": "inherit", "surface": "#f2f2f2",
                  "text": {"color": "#16161d", "font": "inherit", "size": "14px"},
                  "atc": {"bg": "#16161d", "color": "#ffffff", "radius": "4px", "size": "14px", "weight": "600"},
                  "title": {"weight": "600"}}


def _rgb(c):
    c = (c or "").strip().lower()
    h = c.lstrip("#")
    if c.startswith("#") and len(h) in (3, 6) and re.fullmatch(r"[0-9a-f]+", h):
        h = "".join(x * 2 for x in h) if len(h) == 3 else h
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = re.match(r"^rgba?\(\s*(\d+)[ ,]+(\d+)[ ,]+(\d+)", c)
    return tuple(int(x) for x in m.groups()) if m else None


def _contrast_text(bg: str) -> str:
    t = _rgb(bg)
    if not t:
        return "#16161d"
    r, g, b = t
    return "#16161d" if (0.299 * r + 0.587 * g + 0.114 * b) > 150 else "#ffffff"


def with_default_tokens(tokens) -> dict:
    """A page read without a script has no measured tokens. Fill what is missing with neutral
    values so a bar or an inserted line is still drawn and readable."""
    given = tokens if isinstance(tokens, dict) else {}
    out = {}
    for k, v in DEFAULT_TOKENS.items():
        g = given.get(k)
        if isinstance(v, dict):
            g = g if isinstance(g, dict) else {}
            merged = dict(v)
            merged.update({a: b for a, b in g.items() if b not in (None, "")})
            if k == "atc" and g.get("bg") and not g.get("color"):
                merged["color"] = _contrast_text(g["bg"])
            out[k] = merged
        else:
            out[k] = g if g not in (None, "") else v
    for k, v in given.items():
        out.setdefault(k, v)
    return out


def _style_from_tokens(t) -> str:
    if not t:
        return ""
    m = {"bg": "background", "color": "color", "font": "font-family", "size": "font-size", "weight": "font-weight",
         "radius": "border-radius", "letterSpacing": "letter-spacing", "transform": "text-transform"}
    return "".join(f"{css}:{t[k]};" for k, css in m.items() if t.get(k))


def _css_color(v, default="#ffffff"):
    v = str(v or "").strip()
    return v if re.fullmatch(r"[#\w(),.%\s/-]{1,60}", v) else default


# ---------- blocks ----------

def _relabels(spec: dict) -> dict:
    out = {}
    for v in spec.get("variations", []):
        for c in v.get("components", []):
            if c.get("type") == "replace-copy":
                out.setdefault(c.get("itemId"), {})[v["key"]] = c.get("text", "")
    return out


def render_block(b: dict, d: Path, cap: dict, spec: dict, shots: Shots) -> str:
    relabels = _relabels(spec)
    built = d / "built" / f"{b['id']}.html"
    composed = bool(cap.get("composedFrom"))
    if composed and not built.is_file():
        return ""
    if (composed or b.get("render") == "code") and built.is_file():
        inner = built.read_text()
        check_built_html(f"built/{b['id']}.html", inner)
        inner = expand_images(inner, d, shots, f"built/{b['id']}.html")
        return f'<section class="blk code nb-code" data-id="{esc(b["id"])}">{inner}</section>'
    strips = b.get("strips") or []
    if not strips:
        return ""
    vw = cap["viewport"]["width"]
    bh = max(1, b.get("height", 1))
    page_w = vw * (cap.get("scale") or 1)
    parts = [f'<section class="blk" data-id="{esc(b["id"])}" role="img" aria-label="{esc((b.get("text") or b.get("role") or "Part of the page")[:120])}">']
    parts += [shots.strip(s, page_w) for s in strips]
    tokens = cap.get("tokens") or {}
    for it in b.get("items", []):
        r = it.get("rect") or {}
        if not r.get("w") or not r.get("h"):
            continue
        pos = f'left:{pct(r["x"], vw)};top:{pct(r["y"], bh)};width:{pct(r["w"], vw)};height:{pct(r["h"], bh)};'
        rl = relabels.get(it.get("id"))
        label = it.get("label") or "Add to cart"
        if it.get("kind") == "atc":
            data = f' data-relabel="{esc(json.dumps(rl))}"' if rl else ""
            if it.get("approx"):
                # Marked by eye on a screenshot: a clear tap target over the button's own pixels.
                parts.append(f'<button type="button" class="live ghost" data-role="atc" data-label="{esc(label)}"{data} '
                             f'aria-label="{esc(label)}" style="{pos}">{esc(label)}</button>')
            else:
                st = esc(_style_from_tokens(tokens.get("atc")))
                size = esc((tokens.get("atc") or {}).get("size") or "14px")
                parts.append(f'<button type="button" class="live" data-role="atc" data-label="{esc(label)}"{data} '
                             f'style="{pos}{st}font-size:calc({size} * var(--k, 1));">{esc(label)}</button>')
        elif rl:
            st = esc(_style_from_tokens(it.get("style") or {}))
            for key, text in rl.items():
                parts.append(f'<div class="patch" data-version="{esc(key)}" style="display:none;{pos}{st}">{esc(text)}</div>')
        elif it.get("kind") in ("button", "link", "qty", "variant") and not it.get("rebuild"):
            parts.append(f'<button type="button" class="hot" aria-label="{esc(it.get("label") or "Control")} (not part of this test)" style="{pos}"></button>')
    parts.append("</section>")
    return "".join(parts)


def render_inserts(spec: dict, cap: dict) -> dict:
    """{anchorId: {"before": [html], "after": [html]}} for every insert-block, tagged by version."""
    t = cap.get("tokens") or {}
    txt = (t.get("text") or {})
    out = {}
    for v in spec.get("variations", []):
        for c in v.get("components", []):
            if c.get("type") != "insert-block":
                continue
            kind = c.get("kind", "text")
            if kind == "banner":
                a = t.get("atc") or {}
                style = f'background:{a.get("bg", "#16161d")};color:{a.get("color", "#fff")};font-family:{txt.get("font", "inherit")};'
                body = esc(c.get("text", ""))
            elif kind == "badge":
                style = f'font-family:{txt.get("font", "inherit")};color:{txt.get("color", "#16161d")};'
                body = f'<span style="{esc("background:" + str(t.get("surface", "#f2f2f2")) + ";color:" + str(txt.get("color", "#16161d")))}">{esc(c.get("text", ""))}</span>'
            else:
                style = f'font-family:{txt.get("font", "inherit")};color:{txt.get("color", "#16161d")};font-size:{txt.get("size", "14px")};'
                body = esc(c.get("text", ""))
            el = f'<div class="ins {esc(kind)}" data-version="{esc(v["key"])}" style="display:none;{esc(style)}">{body}</div>'
            out.setdefault(c.get("anchorId"), {"before": [], "after": []})[c.get("placement", "after")].append(el)
    return out


def render_bars(spec: dict, cap: dict, shots: Shots) -> str:
    copy = cap.get("copy") or {}
    tokens = cap.get("tokens") or {}
    th = cap.get("thumb") if isinstance(cap.get("thumb"), dict) else None
    out = []
    for v in spec.get("variations", []):
        for c in v.get("components", []):
            if c.get("type") != "sticky-bar":
                continue
            st = c.get("style") or {}
            bgv = st.get("background", "inherit")
            bg = {"inherit": tokens.get("bg") or "#ffffff", "light": "#ffffff", "dark": "#111114"}.get(bgv, bgv)
            ink = _contrast_text(bg) if bgv != "inherit" else ((tokens.get("text") or {}).get("color") or _contrast_text(bg))
            cta = c.get("cta") or {}
            cst = cta.get("style")
            atc_t = tokens.get("atc") or {}
            if cst in (None, "inherit"):
                btn_style = _style_from_tokens(atc_t)
            else:
                btn_style = (f'background:{cst.get("background", "#16161d")};color:{cst.get("color", _contrast_text(cst.get("background", "#16161d")))};'
                             f'border-radius:{cst.get("radius", atc_t.get("radius", "0px"))};'
                             + _style_from_tokens({k: atc_t.get(k) for k in ("font", "size", "weight", "letterSpacing", "transform")}))
            show = c.get("show") or {}
            label = cta.get("label") or "inherit"
            inherit = label == "inherit"
            classes = ["bar", "top" if c.get("position") == "top" else "bottom"]
            if st.get("border", "top") in ("top", "bottom"):
                classes.append(f'border-{st.get("border", "top")}')
            if st.get("shadow", True):
                classes.append("shadow")
            if cta.get("width") == "full":
                classes.append("fullcta")
            trig = c.get("trigger") or {}
            meta = ""
            if show.get("title", True):
                meta += f'<div class="bt" style="{esc(_style_from_tokens(tokens.get("title")) + "font-size:15px;color:" + str(ink))}">{esc(copy.get("title", ""))}</div>'
            if show.get("price", True) and copy.get("price"):
                meta += f'<div class="bp" style="{esc("color:" + str(ink))}">{esc(copy.get("price", ""))}</div>'
            if show.get("variant") and copy.get("variant"):
                meta += f'<div class="bv" style="{esc("color:" + str(ink))}">{esc(copy.get("variant"))}</div>'
            img = shots.crop(th["shot"], th["x"], th["y"], th["w"], th["h"], "the product thumbnail", cls="thumb") if (show.get("image") and th) else ""
            qty = f'<span class="qty" style="{esc("color:" + str(ink))}">− 1 +</span>' if show.get("quantity") else ""
            btn_text = esc(copy.get("atc") or "Add to cart") if inherit else esc(label)
            out.append(
                f'<div class="{" ".join(classes)}" id="bar-{esc(c.get("id", "bar"))}-{esc(v["key"])}" data-version="{esc(v["key"])}" '
                f'data-trigger="{esc(trig.get("mode", "after-buybox"))}" data-value="{esc(trig.get("value", trig.get("offsetPx", 0)))}" '
                f'data-nb-variation="{esc(v.get("name", ""))}" style="{esc("background:" + str(bg) + ";color:" + str(ink))}" inert>'
                f'{img}<div class="meta">{meta}</div>{qty}'
                f'<button class="bar-atc" type="button" data-nb-proxy="add-to-cart" data-inherit="{1 if inherit else 0}" '
                f'aria-label="Add {esc(copy.get("title") or "this product")} to cart" style="{esc(btn_style)}">{btn_text}</button></div>')
    return "".join(out)


def _fill(html_: str, cap: dict, d: Path, shots: Shots, where: str) -> str:
    copy = cap.get("copy") or {}
    out = html_.replace("{cartCount}", '<span data-nb-bind="cartCount">0</span>')
    out = expand_images(out, d, shots, where)
    for k, v in (("productTitle", copy.get("title")), ("price", copy.get("price")), ("atcLabel", copy.get("atc"))):
        out = out.replace("{" + k + "}", esc(v or ""))
    return out


def render_custom(spec: dict, cap: dict, d: Path, shots: Shots) -> dict:
    """Custom components (references/prototype/components.md, "custom"): authored HTML/CSS/JS, or a
    still of the change. Returns replacements and inserts keyed by block id, overlay HTML, scoped
    CSS and the components' scripts."""
    out = {"replace": {}, "insert": {}, "overlays": [], "css": [], "js": []}
    for v in spec.get("variations", []):
        for c in v.get("components", []):
            if c.get("type") != "custom":
                continue
            where = f'variation {v["key"]} custom {c.get("id")}'
            cls = f'nbc nbc-{v["key"]}-{c["id"]}'
            if c.get("render") == "shot":
                parts = [x.strip() for x in str(c.get("img") or "").split(",")]
                m = shots.meta(parts[0], where)
                try:
                    box = [int(x) for x in parts[1:]] if len(parts) == 5 else [0, 0, m["w"], m["h"]]
                except ValueError:
                    raise Stop(f"{where}: img is a screenshot id, alone or followed by x,y,w,h in its pixels")
                body = shots.crop(parts[0], *box, where=where, cls="shot", label=c.get("describe") or "The variation")
            else:
                body = _fill(c.get("html") or "", cap, d, shots, where)
            pl = c.get("placement") or {}
            mode = pl.get("mode")
            if mode == "replace":
                out["replace"].setdefault(pl.get("blockId"), []).append(
                    f'<div class="{cls} rep" data-version="{esc(v["key"])}" data-replaces="{esc(pl.get("blockId"))}" style="display:none">{body}</div>')
            elif mode == "insert":
                out["insert"].setdefault(pl.get("anchorId"), {"before": [], "after": []})[pl.get("position", "after")].append(
                    f'<div class="{cls} ins" data-version="{esc(v["key"])}" style="display:none">{body}</div>')
            else:
                tr = c.get("trigger") or {"mode": "from-load"}
                out["overlays"].append(
                    f'<div class="{cls} ovl {esc(pl.get("position", "bottom"))}" data-version="{esc(v["key"])}" '
                    f'data-trigger="{esc(tr.get("mode", "from-load"))}" data-value="{esc(tr.get("value", 0))}" inert>{body}</div>')
            if c.get("css"):
                out["css"].append(scope_css(c["css"], f'.phone .nbc-{v["key"]}-{c["id"]}'))
            if c.get("js"):
                js = c["js"].replace("</", "<\\/")
                out["js"].append(
                    f"try {{ (function (root, NB) {{\n{js}\n}})(document.querySelector('.nbc-{v['key']}-{c['id']}'), window.NB); }} "
                    f"catch (e) {{ console.warn('prototype component {c['id']}:', e && e.message); }}")
    return out


EMPTY = {"replace": {}, "insert": {}, "overlays": [], "css": [], "js": []}


def _is_above(b: dict, hdr: dict) -> bool:
    """A block that ends above the header (an announcement bar). Needs real geometry on both."""
    top, height, htop = b.get("top"), b.get("height"), hdr.get("top")
    if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (top, height, htop)):
        return False
    return htop > 0 and top + height <= htop + 2


def render_stage(d: Path, cap: dict, spec: dict, shots: Shots, frame: str):
    """Returns (stage html, desktop?, custom parts, ids of the blocks on the page)."""
    if cap.get("staticCompare"):
        sc = cap["staticCompare"]
        a, b = data_uri(d / sc.get("before", "")), data_uri(d / sc.get("after", ""))
        if not a or not b:
            raise Stop("staticCompare needs \"before\" and \"after\": two image files in the prototype folder")
        return ('<div class="compare">'
                f'<figure data-v="A"><img src="{a}" alt="The page as it is today"><figcaption>Original</figcaption></figure>'
                f'<figure data-v="B"><img src="{b}" alt="The page with the variation applied"><figcaption>Variation</figcaption></figure>'
                "</div>"), False, EMPTY, []
    blocks = cap.get("blocks") or []
    if not blocks and (d / "built" / "mock.html").is_file():
        blocks = [{"id": "mock", "render": "code"}]
        cap = dict(cap, blocks=blocks)
    desk = frame == "desktop"
    inserts = render_inserts(spec, cap)
    custom = render_custom(spec, cap, d, shots)
    for k, v in custom["insert"].items():
        e = inserts.setdefault(k, {"before": [], "after": []})
        e["before"] += v["before"]
        e["after"] += v["after"]
    header = {} if cap.get("composedFrom") else (cap.get("header") or {})
    hdr = ""
    if header.get("strip"):
        vw, hh = cap["viewport"]["width"], max(1, header.get("height", 1))
        cover = ""
        br = header.get("badgeRect")
        if isinstance(br, dict) and br.get("w") and br.get("h"):
            # The store's own cart count is covered, so the prototype's simulated count is the only one.
            cover = (f'<span class="cover" style="left:{pct(br["x"] - 2, vw)};top:{pct(max(0, br["y"] - 2), hh)};width:{pct(br["w"] + 4, vw)};'
                     f'height:{pct(br["h"] + 4, hh)};background:{esc(_css_color(header.get("background")))}"></span>')
        cart = header.get("cartRect")
        if isinstance(cart, dict) and cart.get("w"):
            badge = (f'<span class="badge-n" id="badge" style="left:{pct(cart["x"] + cart["w"] - 12, vw)};'
                     f'top:{pct(max(0, cart["y"] - 2), hh)}">0</span>')
        else:
            badge = '<span class="badge-n" id="badge" style="right:10px;top:6px">0</span>'
        hdr = (f'<header class="hdr" id="hdr" style="background:{esc(_css_color(header.get("background")))}">'
               f'{shots.strip(header["strip"], vw)}{cover}{badge}</header>')
    rendered = [(b, render_block(b, d, cap, spec, shots)) for b in blocks]
    rendered = [(b, h) for b, h in rendered if h]
    ids = [b["id"] for b, _ in rendered]
    wrapped = []
    for b, html_ in rendered:
        ins = inserts.get(b["id"], {"before": [], "after": []})
        # inserts sit outside the section so a move-block moves only the block; wrap each block with its inserts
        inner = "".join(ins["before"]) + html_ + "".join(custom["replace"].get(b["id"], [])) + "".join(ins["after"])
        wrapped.append((b, f'<div class="blkwrap" data-id="{esc(b["id"])}">{inner}</div>'))
    chat = ""
    if any(isinstance(o, dict) and o.get("kind") == "chat" for o in cap.get("overlays") or []):
        chat = ('<div class="chat" id="chat-bubble"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" '
                'style="stroke:#fff;fill:none;stroke-width:1.8"><path d="M5 5h14a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-6l-4 3v-3H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z"/></svg>Chat</div>')
    above = "".join(w for b, w in wrapped if hdr and _is_above(b, header))
    rest = "".join(w for b, w in wrapped if not (hdr and _is_above(b, header)))
    narrow = ""
    cw = (cap.get("viewport") or {}).get("width")
    if desk and not cap.get("composedFrom") and isinstance(cw, (int, float)) and cw < DESKTOP_MIN_WIDTH:
        narrow = f' style="--desk-w:{cw:g}px"'
    stage = (f'<main class="phone{" desk" if desk else ""}" id="phone"{narrow} aria-label="Preview of the page">'
             f'<div class="screen" id="screen"><div id="above">{above}</div>{hdr}<div id="blocks">{rest}</div>'
             '<div class="foot-ph">End of the page. Scroll back up to see the change again.</div></div>'
             f'{render_bars(spec, cap, shots)}{"".join(custom["overlays"])}{chat}<div class="toast" id="toast" role="status"></div></main>')
    return stage, desk, custom, ids


def modes(spec: dict, cap: dict) -> list:
    out = [{"key": "A", "label": "Original", "desc": "The page as it is today."}]
    for v in spec.get("variations", []):
        if v.get("key") == "A":
            continue
        desc = " ".join(component_sentence(c, cap) for c in v.get("components", []))
        out.append({"key": v["key"], "label": f"Variation {v['key']}: {v.get('name', '')}", "desc": desc})
    return out


# ---------- what kind of page this is, and the checks before anything is drawn ----------

TIERS = ("tier1-codebase", "tier2-live-theme", "tier3-screenshots")
COMPOSE_HELP = ("A mobile prototype is composed instead: set \"composedFrom\" in capture.json to \"code\" (the blocks written from the store's code) "
                "or \"outline\" (a simplified page that is not a capture), write built/<id>.html for the blocks, and run plan_slices.py again. "
                "The screenshots stay available as crop sources. See references/prototype/capture.md.")


def page_note(kind: str, frame: str, cap: dict) -> str:
    """The one plain line the page shows whenever it is not a measured capture at desktop size."""
    w = (cap.get("viewport") or {}).get("width")
    narrow = kind in ("capture", "stills") and isinstance(w, (int, float)) and w < DESKTOP_MIN_WIDTH
    if kind == "capture":
        return f"Captured in a browser window {w:g} px wide, which is neither the phone layout nor the full desktop layout." if narrow else ""
    if kind == "stills":
        size = f"in a browser window {w:g} px wide (neither the phone layout nor the full desktop layout)" if narrow else "at desktop size"
        return f"Built from screenshots of the live page {size}. Positions and colours are approximate."
    if kind == "code":
        return "Composed from your store's code" + (" at phone size" if frame == "mobile" else "") + ", not captured from the live page."
    if cap.get("shots"):  # drawn here, with the store's own pictures cropped from its screenshots
        return ("A simplified phone-size version of the page, built from desktop screenshots of your store. It is not a capture of your phone layout."
                if frame == "mobile" else "A simplified version of the page, built from screenshots of your store. It is not a capture.")
    return ("A simplified phone-size outline of the page" if frame == "mobile" else "A simplified outline of the page") + ", not a capture of your store."


def frame_of(spec: dict, test, ctx: dict, st: dict) -> str:
    """Phone or desktop: the prototype's own choice, never the browser window's size."""
    for v in (spec.get("viewport") if spec.get("variations") else None, (test or {}).get("prototypeViewport"), ctx.get("prototypeViewport"), st.get("viewport")):
        if v in ("mobile", "desktop"):
            return v
    raise Stop("no frame chosen for this prototype: set \"prototypeViewport\" to \"mobile\" or \"desktop\" in test.json (the size the test targets), or seed the design with its \"viewport\"")


def check_page(d: Path, st: dict, cap, frame: str) -> str:
    """Stops with a plain message when the folder can't give an honest page. Returns the page's
    kind: capture (read by script), stills (screenshots only), code or outline (composed)."""
    conn = st.get("connections")
    if not isinstance(conn, dict):
        raise Stop("run the connection check first (references/prototype/connections.md): state.json has no \"connections\" block")
    if conn.get("tier") not in TIERS:
        raise Stop(f"state.json connections.tier must be one of {', '.join(TIERS)} (references/prototype/connections.md)")
    if cap is None:
        raise Stop("capture.json is missing. Write it first (references/prototype/capture.md); when the live page was not looked at it is "
                   "{\"level\": \"none\", \"composedFrom\": \"code\" or \"outline\", \"blocks\": [...]} plus the blocks in built/.")
    if cap.get("staticCompare"):
        return "capture"
    level = cap.get("level")
    if level not in ("scripted", "snapshot", "none"):
        raise Stop("capture.json needs \"level\": \"scripted\", \"snapshot\" or \"none\" (references/prototype/capture.md)")
    if not cap.get("planned") or not isinstance(cap.get("shotIndex"), dict):
        raise Stop("capture.json has not been planned: run plan_slices.py on this folder first")
    index = cap["shotIndex"]
    for sid, _, entry in listed_shots(cap):
        p = d / entry["file"]
        if sid not in index or index[sid].get("file") != entry["file"]:
            raise Stop(f"{entry['file']} was added to capture.json after plan_slices.py ran: run plan_slices.py again")
        if not p.is_file():
            raise Stop(f"{entry['file']} is listed in capture.json but is not in the prototype folder; save the screenshot there or take it off the list, then run plan_slices.py again")
        if p.stat().st_size != index[sid].get("bytes"):
            raise Stop(f"{entry['file']} changed after plan_slices.py ran: run plan_slices.py again")
    composed = cap.get("composedFrom")
    if composed not in (None, "code", "outline"):
        raise Stop("capture.json composedFrom is \"code\" or \"outline\"; leave it out when the page is shown from its screenshots")
    if level == "none" and not composed:
        raise Stop("with level \"none\" capture.json needs \"composedFrom\": \"code\" or \"outline\"")
    blocks = cap.get("blocks") or []
    code_tier = conn["tier"] in ("tier1-codebase", "tier2-live-theme")
    if composed:
        have = [b for b in blocks if (d / "built" / f"{b['id']}.html").is_file()]
        if blocks and not have:
            raise Stop("a composed page is drawn from built/, and none of its blocks has a file there yet: write built/<id>.html for the blocks the page shows (ids: "
                       + ", ".join(str(b.get("id")) for b in blocks[:12]) + ")")
        if not blocks and not (d / "built" / "mock.html").is_file():
            raise Stop("a composed page is drawn from built/: list its blocks in capture.json and write built/<id>.html for each, or write the whole page as built/mock.html")
        if composed == "code" and not code_tier:
            raise Stop("capture.json says the page was composed from the store's code, but state.json connections.tier is tier3-screenshots (no code was read). "
                       "Use \"composedFrom\": \"outline\", or record the connection the code came from.")
        for b in have:
            if any(it.get("kind") == "atc" for it in b.get("items") or []) and 'data-role="atc"' not in (d / "built" / f"{b['id']}.html").read_text():
                raise Stop(f"block {b['id']} lists the add-to-cart button, but built/{b['id']}.html has no element with data-role=\"atc\"; put it on the button so the prototype can drive it")
        return composed
    if frame == "mobile":
        raise Stop("this prototype is for mobile, and a browser screenshot is never shown in the phone frame (a narrow browser window is not a phone). " + COMPOSE_HELP)
    if not blocks:
        raise Stop("capture.json has no blocks, so there is no page to show")
    coded = [b for b in blocks if b.get("render") == "code" and (d / "built" / f"{b['id']}.html").is_file()]
    if not any(b.get("strips") for b in blocks) and not coded:
        raise Stop("no block has screenshot rows (strips): check shots in capture.json and run plan_slices.py again")
    if coded and not code_tier:
        raise Stop("a block is drawn from code, but state.json connections.tier is tier3-screenshots (no code was read); run plan_slices.py with --code none, or record the connection the code came from")
    return "capture" if level == "scripted" else "stills"


def check_components(spec: dict, cap: dict, ids: list, d: Path):
    """Every block a component points at must be on the page, or the change would silently not show."""
    on_page = set(ids)
    items = {}
    for b in cap.get("blocks") or []:
        for it in b.get("items") or []:
            items[it.get("id")] = (it, b)
    for v in spec.get("variations", []):
        for c in v.get("components", []):
            where = f'variation {v.get("key")} {c.get("type")} {c.get("id")}'
            refs = []
            if c.get("type") == "move-block":
                refs = [c.get("blockId"), c.get("anchorId")]
            elif c.get("type") == "insert-block":
                refs = [c.get("anchorId")]
            elif c.get("type") == "custom":
                pl = c.get("placement") or {}
                refs = [pl.get("blockId")] if pl.get("mode") == "replace" else [pl.get("anchorId")] if pl.get("mode") == "insert" else []
            for r in refs:
                if r not in on_page:
                    raise Stop(f"{where}: \"{r}\" is not a block on this page (blocks: {', '.join(ids) or 'none'}); point it at one of them")
            if c.get("type") == "replace-copy":
                it, b = items.get(c.get("itemId"), (None, None))
                if it is None:
                    if cap.get("blocks"):
                        raise Stop(f"{where}: \"{c.get('itemId')}\" is not an item on this page")
                    continue
                built = d / "built" / f"{b['id']}.html"
                if b.get("render") == "code" and built.is_file():
                    text = built.read_text()
                    if f'data-nb-item="{it.get("id")}"' not in text and not (it.get("kind") == "atc" and 'data-role="atc"' in text):
                        raise Stop(f"{where}: to change this label on a block drawn from code, mark its element in built/{b['id']}.html with data-nb-item=\"{it.get('id')}\"")
                elif not (it.get("rect") or {}).get("w"):
                    raise Stop(f"{where}: item \"{it.get('id')}\" has no position on its screenshot, so its label can't be changed in place; use a custom component that replaces the block")


def build(d: Path):
    st = _load(d / "state.json", {}) or {}
    cap = _load(d / "capture.json")
    spec = _load(d / "prototype-spec.json", {"variations": []})
    test = _load(d / "test.json")
    if not isinstance(test, dict) and not (d / "summary.json").exists():
        raise Stop("test.json is missing: write the test's page.json entry there first (references/prototype/README.md)")
    ctx = _load(d / "context.json", {}) or {}
    frame = frame_of(spec, test, ctx, st)
    kind = check_page(d, st, cap, frame)
    cap = dict(cap, tokens=with_default_tokens(cap.get("tokens")))
    if (d / "summary.json").exists():
        summ = _load(d / "summary.json")
    else:
        summ = build_summary(test, spec if spec.get("variations") else {}, cap, ctx)
    summ["pageNote"] = page_note(kind, frame, cap)
    shots = Shots(d, cap)
    stage, desk, custom, ids = render_stage(d, cap, spec, shots, frame)
    if not cap.get("staticCompare"):
        check_components(spec, cap, ids, d)
    left_out = [b["id"] for b in cap.get("blocks") or [] if b["id"] not in ids]
    used_code = kind == "code" or (kind == "capture" and any(b.get("render") == "code" and (d / "built" / f"{b['id']}.html").is_file() for b in cap.get("blocks") or []))
    code_css, removed = "\n".join(custom["css"]), 0
    if (d / "built" / "styles.css").exists():
        css, removed = sanitize_css((d / "built" / "styles.css").read_text())
        code_css = scope_css(css, ".phone .nb-code") + "\n" + code_css
    vw = (cap.get("viewport") or {}).get("width") if not cap.get("composedFrom") else None
    cap_js = {"viewport": {"width": vw or (1280 if desk else 375)}, "staticCompare": cap.get("staticCompare")}
    note = summ["pageNote"]
    page = PAGE
    for k, v in {
        "__TITLE__": esc(f"{summ.get('title', 'A/B test')}: A/B test prototype"),
        "__THEME__": (HERE / "theme.css").read_text(),
        "__PHONE_CSS__": PHONE_CSS,
        "__SHOT_CSS__": shots.css(),
        "__CODE_CSS__": code_css.replace("</", "<\\/"),
        "__TRY_CLASS__": " desktop" if desk else "",
        "__PAGE_NOTE__": f'<p class="pagenote">{esc(note)}</p>' if note else "",
        "__STAGE__": stage,
        "__SUMMARY__": json.dumps(summ, ensure_ascii=False).replace("</", "<\\/"),
        "__CAPTURE__": json.dumps(cap_js).replace("</", "<\\/"),
        "__SPEC__": json.dumps({"variations": [dict(v, components=[{k: x for k, x in c.items() if k not in ("html", "css", "js")} for c in v.get("components", [])]) for v in spec.get("variations", [])],
                                "scenarios": spec.get("scenarios", [])}, ensure_ascii=False).replace("</", "<\\/"),
        "__RELABELS__": json.dumps(_relabels(spec), ensure_ascii=False).replace("</", "<\\/"),
        "__CUSTOM_JS__": ("<script>\n" + "\n".join(custom["js"]) + "\nif (window.render) window.render();\n</script>") if custom["js"] else "",
        "__MODES__": json.dumps(modes(spec, cap), ensure_ascii=False).replace("</", "<\\/"),
    }.items():
        page = page.replace(k, v)
    info = {"kind": kind, "viewport": frame, "builtFrom": "outline" if kind == "outline" else "code" if used_code else "screenshots",
            "captureLevel": cap.get("level"), "shots": len(shots.used), "cssRemoved": removed, "leftOut": left_out if cap.get("composedFrom") else [],
            "shotsTaken": len(cap.get("shots") or []) + len(cap.get("borrowed") or [])}
    return page, info


def cap_composed(info):
    return info["kind"] in ("code", "outline")


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    d = Path(argv[1])
    args = [a for a in argv[2:] if not a.startswith("--")]
    out = Path(args[0]) if args else d / "index.html"
    if not d.is_dir():
        sys.exit(f"{d} is not a folder")
    try:
        page, info = build(d)
    except Stop as e:
        sys.exit(f"not built: {e}")
    total = len(page.encode())
    if total > SIZE_CAP:
        sys.exit(f"not built: the page would be {total / 1e6:.2f} MB, over the {SIZE_CAP / 1e6:.1f} MB limit, and nothing was written. "
                 f"It embeds {info['shots']} screenshot(s), which can't be made smaller here. Take fewer screenshots (stop below the tested area), "
                 "or remove blocks from the end of capture.json (the footer first) and run plan_slices.py again: a screenshot no block shows is not embedded.")
    out.write_text(page)
    st_path = d / "state.json"
    st = _load(st_path, {}) or {}
    stamp = {"builtFrom": info["builtFrom"], "viewport": info["viewport"], "captureLevel": info["captureLevel"]}
    if any(st.get(k) != v for k, v in stamp.items()):
        st.update(stamp)
        st_path.write_text(json.dumps(st, indent=2))
    line = f"wrote {out} ({total / 1e6:.2f} MB): {info['kind']} page, {info['viewport']}, {info['shots']} screenshot(s) embedded"
    if info["leftOut"]:
        line += f"; {len(info['leftOut'])} block(s) with no file in built/ are not on the page ({', '.join(info['leftOut'][:8])}{'…' if len(info['leftOut']) > 8 else ''})"
    if info["cssRemoved"]:
        line += f"; removed {info['cssRemoved']} thing(s) built/styles.css would have fetched (font files, images, imports)"
    print(line)
    if cap_composed(info) and info["shotsTaken"] and not info["shots"]:
        print(f"warning: this page shows no picture from the {info['shotsTaken']} screenshot(s) that were taken, so it has grey boxes where the store has photos. "
              "Crop the product photos, the hero image and the logo from the screenshots with {crop:<shot>,x,y,w,h} in built/, then build again. "
              "See references/prototype/components.md, \"A composed page\".")
    if total > SIZE_NOTE:
        print(f"note: over {SIZE_NOTE / 1e6:.0f} MB, which is slow to open and awkward to send. Take fewer screenshots if the file is for sharing.")


if __name__ == "__main__":
    main(sys.argv)
