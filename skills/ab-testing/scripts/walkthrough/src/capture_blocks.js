// STAGE capture_blocks — the prototype's reference capture. Runs in the capture bundle on the
// test's surface, after dismiss_consent, settle_capture and probe_theme, at whatever size the
// browser window has: it records that size and never assumes a phone. Scrolls to the top, then
// returns: level "scripted", url (no query string), viewport {width, height, dpr, name},
// docHeight, signedIn (true / false / null when it cannot tell), header {selector, top, height, sticky, background, cartRect, badgeRect},
// blocks [{id, role, selector, top, height, text, items [{id, kind, label, selector, rect, rebuild, style}]}],
// overlays [{kind, selector, presentInDom, visible, rect?}], tokens, copy {title, price, atc,
// variant, imageRect}, siteCopy (short visible lines of the buy box, for the copy rules).
// All coordinates are CSS px: block top in document coordinates, item rects relative to their
// block's top-left, header cartRect / badgeRect relative to the header's top-left.
// viewport.name is "desktop" at 700 px and wider, else "narrow": a narrow window is the
// window's width, not a phone (no touch, no phone user agent), so nothing here says "mobile".
// Page text goes through capText (no account regions, emails, phone-like numbers or greetings
// by name); no form field value is read, only the label of a submit button and the checked option's name.
// Selector rules: the buy box is scoped to the product information region (never [class*=card]
// from the root), and ids are read with getAttribute('id') (a form's input[name=id] shadows el.id).
// A capture's changes still on the page (a hidden header, held sticky elements) would be measured as the page.
if (q('#nb-shoot-style')) return emit({ level: 'scripted', error: 'an earlier capture is still applied to this page: run unshoot or reload, then run the capture again' });
scrollTo({ top: 0, behavior: 'instant' });
await sleep(400);
const vw = innerWidth, vh = innerHeight;
const docH = Math.max(document.documentElement.scrollHeight, document.body ? document.body.scrollHeight : 0);
const R = (r) => ({ x: Math.round(r.left), y: Math.round(r.top + scrollY), w: Math.round(r.width), h: Math.round(r.height) });
const styleOf = (el) => { const cs = getComputedStyle(el); return { bg: capOpaque(el), color: cs.color, font: cs.fontFamily.slice(0, 80), size: cs.fontSize, weight: cs.fontWeight, transform: cs.textTransform, radius: cs.borderRadius, letterSpacing: cs.letterSpacing }; };
const buttonLabel = (e) => (/^(submit|button)$/i.test(e.getAttribute('type') || '') && e.tagName === 'INPUT' ? e.value : '') || '';
const out = { level: 'scripted', url: location.origin + location.pathname, viewport: { width: vw, height: vh, dpr: window.devicePixelRatio || 1, name: vw >= 700 ? 'desktop' : 'narrow' }, docHeight: docH };

const hdr0 = [q('header'), q('[role="banner"]'), q('sticky-header'), q('#shopify-section-header'), q('.shopify-section-header'), q('.header-wrapper')].find((e) => e && vis(e));
let hdrEl = null;
if (hdr0) {
  hdrEl = hdr0;
  for (let p = hdr0; p && p !== document.body; p = p.parentElement) { if (/sticky|fixed/.test(getComputedStyle(p).position)) { hdrEl = p; break; } }
  const r = hdrEl.getBoundingClientRect();
  out.header = { selector: sel(hdrEl), top: Math.max(0, Math.round(r.top + scrollY)), height: Math.round(r.height), sticky: /sticky|fixed/.test(getComputedStyle(hdrEl).position), background: capOpaque(hdr0, '#ffffff') };
  const cart = qa('a[href$="/cart"], a[href*="/cart"], cart-icon, #cart-icon-bubble, [aria-label*="cart" i], [aria-label*="bag" i]', hdrEl).find(vis);
  if (cart) {
    const c = cart.getBoundingClientRect(), h = hdrEl.getBoundingClientRect();
    out.header.cartRect = { x: Math.round(c.left - h.left), y: Math.round(c.top - h.top), w: Math.round(c.width), h: Math.round(c.height) };
    const badge = qa('[class*="count" i], [class*="badge" i], [class*="bubble" i]', cart).find(vis);
    if (badge) { const bb = badge.getBoundingClientRect(); out.header.badgeRect = { x: Math.round(bb.left - h.left), y: Math.round(bb.top - h.top), w: Math.round(bb.width), h: Math.round(bb.height) }; }
  }
}

// Is the browser signed in to the store? Truthiness only: no customer id, name or email is read.
// true / false on Shopify, true when a sign-out link is on the page, else null (cannot tell).
let signedIn = null;
try {
  const sa = window.ShopifyAnalytics && window.ShopifyAnalytics.meta && window.ShopifyAnalytics.meta.page;
  if ((window.__st && window.__st.cid) || (sa && sa.customerId)) signedIn = true;
  else if (qa('a[href*="logout" i], a[href*="log-out" i], a[href*="signout" i], a[href*="sign_out" i], a[href*="sign-out" i]').length) signedIn = true;
  else if (window.Shopify && window.Shopify.shop) signedIn = false;
} catch (e) {}
out.signedIn = signedIn;

const main = q('main') || q('#MainContent') || document.body;
const pf = productForm();
const atcEl = pf.form ? qa('button[type="submit"], button[name="add"], input[type="submit"], .add-to-cart-button, [class*="add-to-cart" i]', pf.form).find((b) => vis(b) && !b.closest('header, .sticky-add-to-cart, sticky-add-to-cart')) : null;
const isFixed = (el) => /fixed/.test(getComputedStyle(el).position);
const stacked = (kids, w) => { const s = kids.slice().sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top); for (let i = 1; i < s.length; i++) { if (s[i].getBoundingClientRect().top < s[i - 1].getBoundingClientRect().bottom - 4) return false; } return s.every((k) => k.getBoundingClientRect().width >= 0.8 * w); };
const split = (el, depth) => {
  const r = el.getBoundingClientRect();
  const kids = [...el.children].filter((k) => vis(k) && !isFixed(k) && k.getBoundingClientRect().height > 8);
  if (depth < 4 && kids.length === 1) return split(kids[0], depth + 1);
  const titled = /^H[1-4]$/.test(kids[0] && kids[0].tagName || '') && kids[0].getBoundingClientRect().height < 90;
  if (depth < 4 && kids.length >= 2 && !titled && r.height > 0.5 * vh && stacked(kids, r.width)) return kids.flatMap((k) => split(k, depth + 1));
  return [el];
};
let els = [...main.children].filter((k) => vis(k) && !isFixed(k) && (!hdrEl || !hdrEl.contains(k)) && k.getBoundingClientRect().height > 8).flatMap((k) => split(k, 0));
const before = [...document.body.children].filter((k) => vis(k) && !isFixed(k) && k !== main && !k.contains(main) && (!hdrEl || (!hdrEl.contains(k) && !k.contains(hdrEl))) && k.getBoundingClientRect().bottom + scrollY <= (main.getBoundingClientRect().top + scrollY + 2));
const foot = q('footer') || q('#shopify-section-footer') || q('.shopify-section-footer');
els = before.concat(els);
if (foot && vis(foot) && !main.contains(foot)) els.push(foot);
els = els.filter((e, i, a) => a.findIndex((x) => x === e || x.contains(e)) === i);
els.sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top);
const roleOf = (el) => {
  const t = txt(el, 400);
  if (el === foot || el.closest('footer')) return 'footer';
  if (atcEl && el.contains(atcEl)) return 'buybox';
  if (/subtotal|estimated total|order total/i.test(t) && byText(/check ?out/i, 'button, a, input[type="submit"]', el).length) return 'cart-totals';
  if (qa('[class*="cart-item" i], [class*="line-item" i], cart-items', el).length) return 'cart-items';
  if (/you may also like|recommended|related products|frequently bought|pairs well/i.test(t)) return 'recommendations';
  if (/reviews?\b|stars?\b|rated/i.test(t.slice(0, 80))) return 'reviews';
  if (qa('a[href*="/products/"]', el).filter(vis).length >= 4) return 'collection-grid';
  if ([el, ...qa('img, picture, video', el)].filter((i) => /^(IMG|PICTURE|VIDEO)$/.test(i.tagName) && vis(i)).some((i) => i.getBoundingClientRect().width > 0.6 * el.getBoundingClientRect().width) && t.length < 80) return 'gallery';
  if (el.getBoundingClientRect().height < 70 && t.length < 140) return 'announcement';
  return 'section';
};
const usedIds = new Set();
const bid = (el, role, i) => { let base = role === 'section' ? 'block' + (i + 1) : role; let id = base, n = 2; while (usedIds.has(id)) id = base + n++; usedIds.add(id); return id; };
const accountLink = (e) => /\/(account|customer)/i.test(e.getAttribute('href') || '');
out.blocks = els.slice(0, 24).map((el, i) => {
  const r = el.getBoundingClientRect();
  const role = roleOf(el);
  const top = Math.round(r.top + scrollY);
  const b = { id: bid(el, role, i), role, selector: sel(el), top, height: Math.round(r.height), text: capText(el, 90) };
  const items = [];
  const itemIds = new Set();
  const add = (e, kind, rebuild) => {
    if (!e || !vis(e) || items.length >= 8) return;
    const ir = e.getBoundingClientRect();
    let id = kind === 'atc' ? 'atc' : kind + (items.filter((x) => x.kind === kind).length + 1);
    if (itemIds.has(id)) id = b.id + '-' + id;
    itemIds.add(id);
    const label = accountLink(e) ? 'Account' : (capText(e, 50) || capScrub(e.getAttribute('aria-label')) || buttonLabel(e)).slice(0, 50);
    items.push({ id, kind, label, selector: sel(e), rebuild: !!rebuild,
      rect: { x: Math.round(ir.left), y: Math.round(ir.top + scrollY - top), w: Math.round(ir.width), h: Math.round(ir.height) }, style: styleOf(e) });
  };
  if (atcEl && el.contains(atcEl)) add(atcEl, 'atc', true);
  if (role === 'buybox') {
    if (pf.h1 && el.contains(pf.h1)) add(pf.h1, 'title', true);
    const pr = qa('.price, [class*="price" i]', el).find((e) => vis(e) && /\d/.test(txt(e, 30)) && !e.closest('.sticky-add-to-cart, sticky-add-to-cart'));
    if (pr) add(pr, 'price', true);
    add(qa('input[name="quantity"], quantity-input, [class*="quantity" i] input', el).find(vis), 'qty', false);
    add(qa('select, variant-selects, variant-radios, fieldset', el).find(vis), 'variant', false);
  }
  qa('button, a[href], [role="button"]', el).filter((e) => vis(e) && e !== atcEl && !items.some((x) => x.selector === sel(e))).sort((x, y) => (y.getBoundingClientRect().width * y.getBoundingClientRect().height) - (x.getBoundingClientRect().width * x.getBoundingClientRect().height)).slice(0, 6)
    .forEach((e) => add(e, e.tagName === 'A' ? 'link' : 'button', false));
  b.items = items;
  return b;
});
for (let i = 0; i < out.blocks.length - 1; i++) {
  const b = out.blocks[i], nextTop = out.blocks[i + 1].top;
  const hTop = out.header && out.header.top >= b.top + b.height - 2 && out.header.top < nextTop ? out.header.top : nextTop;
  const gap = hTop - b.top;
  if (gap > 0 && gap < b.height + 400) b.height = gap;
}
const ov = [];
const chatRe = /chat|gorgias|intercom|zendesk|tidio|drift|livechat|messenger|hubspot|crisp|tawk|richpanel|reamaze|inbox|kustomer|helpscout|freshchat/i;
qa('iframe, div, button, a').filter((e) => isFixed(e) && vis(e)).forEach((e) => {
  const r = e.getBoundingClientRect();
  const sig = (e.getAttribute('id') || '') + ' ' + (typeof e.className === 'string' ? e.className : '') + ' ' + (e.getAttribute('title') || '') + ' ' + (e.getAttribute('src') || '').slice(0, 60);
  if (r.width < 260 && r.height < 260 && r.right > vw - 120 && r.bottom > vh - 160 && chatRe.test(sig) && !ov.some((o) => o.kind === 'chat')) ov.push({ kind: 'chat', selector: sel(e), presentInDom: true, visible: true, rect: R(r) });
});
qa('sticky-add-to-cart, [class*="sticky-add" i], [class*="sticky-atc" i], [id*="sticky-atc" i], [class*="sticky-cart" i], [class*="product-sticky" i], [class*="sticky-buy" i]').slice(0, 3)
  .forEach((e) => ov.push({ kind: 'native-sticky-atc', selector: sel(e), presentInDom: true, visible: vis(e) }));
qa('[class*="free-shipping" i], [class*="shipping-bar" i]').slice(0, 2).forEach((e) => ov.push({ kind: 'free-shipping-bar', selector: sel(e), presentInDom: true, visible: vis(e) }));
qa('[class*="quick-add" i], quick-add-modal').slice(0, 2).forEach((e) => ov.push({ kind: 'quick-add', selector: sel(e), presentInDom: true, visible: vis(e) }));
out.overlays = ov;
// shoot_next reports, at every scroll position, whether each native component is showing.
nbSave({ overlays: [...new Set(ov.filter((o) => o.kind !== 'chat' && o.selector).map((o) => o.selector))] });
const bodyCs = getComputedStyle(document.body);
const p0 = qa('p', main).find((e) => vis(e) && txt(e, 200).length > 40) || document.body;
out.tokens = { bg: capOpaque(document.body), text: { color: getComputedStyle(p0).color, font: getComputedStyle(p0).fontFamily.slice(0, 80), size: getComputedStyle(p0).fontSize }, font: bodyCs.fontFamily.slice(0, 80) };
if (atcEl) { const s = styleOf(atcEl); s.bg = getComputedStyle(atcEl).backgroundColor !== 'rgba(0, 0, 0, 0)' ? getComputedStyle(atcEl).backgroundColor : s.bg; s.height = Math.round(atcEl.getBoundingClientRect().height) + 'px'; out.tokens.atc = s; }
if (pf.h1) out.tokens.title = styleOf(pf.h1);
const gal = qa('img', main).filter((i) => vis(i) && i.getBoundingClientRect().width > 0.4 * vw).sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top)[0];
const priceEl = pf.info ? qa('.price, [class*="price" i]', pf.info).find((e) => vis(e) && /\d/.test(txt(e, 30))) : null;
const varEl = pf.form ? qa('select option:checked, input[type="radio"]:checked + label, input[type="radio"]:checked', pf.form).find(Boolean) : null;
out.copy = { title: pf.h1 ? capText(pf.h1, 90) : null, price: priceEl ? (txt(priceEl, 40).match(/[^\d]{0,4}\d[\d,.]*\S*/) || [txt(priceEl, 20)])[0] : null,
  atc: atcEl ? (capText(atcEl, 40) || buttonLabel(atcEl) || 'Add to cart') : null, variant: varEl ? (capText(varEl, 40) || (varEl.tagName === 'INPUT' ? capScrub(varEl.value).slice(0, 40) : '') || null) : null,
  imageRect: gal ? R(gal.getBoundingClientRect()) : null };
// Lines of the buy box and the first two blocks. A line that held anything capScrub removes is left out whole.
const lineSource = (e) => { if (!e || !capText(e, 5)) return []; let t = e.innerText || ''; for (const a of qa(capAccountSel, e)) { const s = a.innerText || ''; if (s.trim() && s.length < 200) t = t.split(s).join('\n'); } return t.split(/\n+/); };
out.siteCopy = [...new Set([...lineSource(pf.info), ...els.slice(0, 2).flatMap(lineSource)].map((s) => clean(s)).filter((s) => s.length > 3 && s.length < 70 && capScrub(s) === s))].slice(0, 14);
return emit(out);
