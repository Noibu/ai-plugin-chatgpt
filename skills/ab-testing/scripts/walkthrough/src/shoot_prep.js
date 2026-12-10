// STAGE shoot_prep — get the page ready for scroll-and-shoot. Last stage of the capture bundle,
// after capture_blocks. It scrolls to the top and, with one style tag (NB_SHOOT_CSS):
// - hides every fixed element that is showing, except the site header (chat bubbles, consent
//   leftovers, native sticky bars, Shopify's preview toolbar), with visibility, so the layout
//   and the recorded coordinates do not move;
// - holds every sticky element except the header at its place in the page (a sticky buy-box
//   column, a sticky sub-navigation), so each screenshot shows it where capture_blocks measured it.
// - blanks account regions that show more than a generic label, and the text in text fields,
//   so a signed-in browser's details are not in the screenshots (see NB_SHOOT_CSS).
// Nothing is removed: every change is an attribute or the style tag, and unshoot takes them off.
// Returns {docHeight, viewport, headerSelector, hidden, unstuck, masked, positions, positionsTotal, step}:
// positions are the scroll offsets to shoot (step = viewport height minus 16), at most 20;
// positionsTotal says how many the whole page would need. The screenshot taken right after
// this stage, at scroll 0 with the header showing, is the header shot. shoot_next then walks
// the positions.
if (q('#nb-shoot-style')) return emit({ error: 'an earlier capture is still applied to this page: run unshoot or reload, then run the capture again' });
scrollTo({ top: 0, behavior: 'instant' });
const hdr = [q('header'), q('[role="banner"]'), q('sticky-header'), q('#shopify-section-header'), q('.shopify-section-header'), q('.header-wrapper')].find((e) => e && vis(e));
let keep = hdr;
for (let p = hdr; p && p !== document.body; p = p.parentElement) { if (/sticky|fixed/.test(getComputedStyle(p).position)) { keep = p; break; } }
const st = q('#nb-shoot-style') || document.createElement('style');
st.id = 'nb-shoot-style';
st.textContent = NB_SHOOT_CSS;
document.head.appendChild(st);
const related = (e) => !!keep && (keep === e || keep.contains(e) || e.contains(keep));
let hidden = 0, unstuck = 0;
for (const e of qa('body *')) {
  const pos = getComputedStyle(e).position;
  if (pos !== 'fixed' && pos !== 'sticky') continue;
  if (related(e) || e.closest('[data-nb-shoot-hidden]')) continue;
  if (pos === 'fixed' && vis(e)) { e.setAttribute('data-nb-shoot-hidden', ''); hidden++; }
  if (pos === 'sticky') { e.setAttribute('data-nb-shoot-unstick', ''); unstuck++; }
}
// Account regions that show more than a generic label ("Hi, Dana", a signed-in strip, an
// <address>) are blanked for every shot, the header shot included.
const generic = /^(?:(?:my )?account|log ?in|sign ?in|log ?out|sign ?out|register|sign ?up|create (?:an )?account|login|orders?|wish ?list)?$/i;
let masked = 0;
for (const e of qa(capAccountSel)) {
  if (!vis(e) || e === document.body || e.closest('[data-nb-shoot-mask]')) continue;
  const r = e.getBoundingClientRect();
  if (r.height >= 400 || qa('form[action*="/cart"]', e).length) continue;
  if (generic.test(txt(e, 200))) continue;
  e.setAttribute('data-nb-shoot-mask', '');
  masked++;
}
if (keep) keep.setAttribute('data-nb-shoot-header', '');
await sleep(200);
const docH = Math.max(document.documentElement.scrollHeight, document.body.scrollHeight);
const step = Math.max(100, innerHeight - 16);
const all = [];
for (let y = 0; y < docH - 4; y += step) all.push(Math.min(y, Math.max(0, docH - innerHeight)));
const uniq = [...new Set(all)];
const positions = uniq.slice(0, 20);
nbSave({ shoot: { positions, i: -1, shots: [], headerHidden: false, visibleAtScroll: {} } });
return emit({ docHeight: docH, viewport: { width: innerWidth, height: innerHeight }, headerSelector: keep ? sel(keep) : null, hidden, unstuck, masked, step, positions, positionsTotal: uniq.length });
