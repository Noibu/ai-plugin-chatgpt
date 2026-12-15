// Shared helpers. build.py includes only the ones each stage script references.
// Each helper is one top-level `const name = ...;` statement; keep it that way.
const clean = (s) => (s || '').replace(/\s+/g, ' ').trim();
const txt = (el, n = 240) => clean(el && (el.innerText !== undefined ? el.innerText : el.textContent)).slice(0, n);
const scripty = (s) => /[{};]|function|window\.|=>|\bvar\b|\bconst\b/.test(s);
const esc = (v) => (window.CSS && CSS.escape ? CSS.escape(v) : String(v).replace(/([^\w-])/g, '\\$1'));
const cx = (names, attr = 'class') => names.split(',').map((n) => `[${attr}*="${n}" i]`).join(',');
const vis = (el) => {
  if (!el || el.nodeType !== 1) return false;
  const r = el.getBoundingClientRect();
  if (r.width < 2 || r.height < 2) return false;
  const cs = getComputedStyle(el);
  return cs.visibility !== 'hidden' && cs.display !== 'none' && cs.opacity !== '0';
};
const aboveFold = (el) => {
  if (!el) return false;
  const r = el.getBoundingClientRect();
  return r.top + window.scrollY < window.innerHeight && r.bottom > 0;
};
const q = (s, root = document) => { try { return root.querySelector(s); } catch (e) { return null; } };
const qa = (s, root = document) => { try { return [...root.querySelectorAll(s)]; } catch (e) { return []; } };
const byText = (re, sels = 'button, a, [role="button"], input[type="submit"]', root = document) =>
  qa(sels, root).filter((el) => vis(el) && re.test(txt(el, 80) || el.getAttribute('aria-label') || el.value || ''));
const goodClass = (c) => /^[a-zA-Z][\w-]{2,40}$/.test(c) && !/^(css|sc|jsx|_|is-|has-)-?/.test(c) && !/[a-f0-9]{6,}|\d{3,}/.test(c);
const goodId = (id) => typeof id === 'string' && id.length > 0 && !/\d{3,}|[a-f0-9]{8,}/.test(id);
const unique = (s) => { try { return document.querySelectorAll(s).length === 1; } catch (e) { return false; } };
const sel = (el) => {
  if (!el || el.nodeType !== 1) return null;
  const id0 = el.getAttribute('id');
  if (goodId(id0) && unique('#' + esc(id0))) return '#' + esc(id0);
  for (const a of ['data-testid', 'data-test', 'data-id', 'name', 'data-action', 'aria-label']) {
    const v = el.getAttribute(a);
    if (v && v.length < 60) {
      const s = `${el.tagName.toLowerCase()}[${a}="${v.replace(/"/g, '\\"')}"]`;
      if (unique(s)) return s;
    }
  }
  const parts = [];
  let cur = el;
  for (let depth = 0; cur && cur.nodeType === 1 && depth < 6; depth++) {
    const cid = cur.getAttribute('id');
    if (goodId(cid)) { parts.unshift('#' + esc(cid)); break; }
    let part = cur.tagName.toLowerCase();
    const cls = [...cur.classList].filter(goodClass).slice(0, 2);
    if (cls.length) part += '.' + cls.map(esc).join('.');
    const p = cur.parentElement;
    if (p && (!cls.length || !unique(parts.length ? part + ' > ' + parts.join(' > ') : part))) {
      const sib = [...p.children].filter((c) => c.tagName === cur.tagName);
      if (sib.length > 1) part += `:nth-of-type(${sib.indexOf(cur) + 1})`;
    }
    parts.unshift(part);
    if (unique(parts.join(' > '))) break;
    cur = p;
  }
  return parts.join(' > ');
};
const isColumn = (el) => {
  if (!el || el === document.body) return true;
  if (/group-block-content|product__info|product-info|product-details|shopify-section|cart__contents|cart-items|drawer__inner/.test(el.className || '')) return true;
  const cs = getComputedStyle(el);
  const kids = el.children.length;
  return (cs.display === 'grid' && kids >= 2) || (cs.display === 'flex' && /column/.test(cs.flexDirection) && kids >= 3);
};
const block = (el) => {
  if (!el) return null;
  let cur = el;
  for (let i = 0; i < 12 && cur.parentElement && cur.parentElement !== document.body; i++) {
    if (isColumn(cur.parentElement)) break;
    cur = cur.parentElement;
  }
  return { block: sel(cur), column: sel(cur.parentElement) };
};
const rec = (el) => (el ? { selector: sel(el), text: txt(el, 48), aboveFold: aboveFold(el), ...block(el) } : null);
const platform = () => {
  if (window.Shopify && window.Shopify.shop) return 'shopify';
  if (window.BCData) return 'bigcommerce';
  if (window.dw || qa('a[href*="/on/demandware.store/"]').length) return 'salesforce-commerce-cloud';
  if (document.body.classList.contains('woocommerce') || qa('.woocommerce').length) return 'woocommerce';
  if (qa('[data-mage-init], body.catalog-product-view, body.cms-index-index').length) return 'magento';
  return 'custom';
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const shopifyCart = async () => { try { const r = await fetch('/cart.js', { credentials: 'same-origin' }); return r.ok ? await r.json() : null; } catch (e) { return null; } };
const priceText = (root = document) => {
  const m = txt(root, 20000).match(/(?:[$€£¥]|CA\$|US\$|A\$|C\$|USD|CAD|EUR|GBP|AUD)\s?\d[\d,.]*/);
  return m ? m[0] : null;
};
// Close the consent banner (decline only, never accept) and marketing popups. Returns what it did.
const dismissOverlays = async () => {
  const out = { dismissed: [], left: [], declineSelector: null, closeSelector: null };
  const overlays = qa('[role="dialog"], [aria-modal="true"], ' + cx('consent,gdpr,popup,modal,newsletter,overlay') + ',' + cx('consent,onetrust,Cybot,popup', 'id'))
    .filter((el) => vis(el) && (/fixed|sticky/.test(getComputedStyle(el).position) || el.getAttribute('role') === 'dialog'));
  const declineRe = /^(decline( all)?|reject( all)?|refuse( all)?|deny( all)?|(only |strictly )?(necessary|essential)( only)?|no,? thanks?|not now|maybe later|continue without|i do not accept)$/i;
  const closeRe = /^(close|dismiss|×|✕|x)$/i;
  for (const o of overlays.slice(0, 6)) {
    const label = txt(o, 140);
    const decline = byText(declineRe, 'button, a, [role="button"]', o)[0];
    const close = byText(closeRe, 'button, a, [role="button"]', o)[0] || qa('button[aria-label*="close" i], a[aria-label*="close" i], [class*="close" i]', o).find(vis);
    const isConsent = /consent|privacy|tracking|we use|your experience/i.test(label) || /consent|onetrust|Cybot|gdpr/i.test(o.id + ' ' + o.className);
    if (decline) { out.declineSelector = out.declineSelector || sel(decline); try { decline.click(); } catch (e) {} out.dismissed.push({ kind: isConsent ? 'consent' : 'popup', via: 'decline', text: label }); continue; }
    if (close && (!isConsent || !byText(/accept|agree|allow|got it|ok/i, 'button, a, [role="button"]', o).length)) { out.closeSelector = out.closeSelector || sel(close); try { close.click(); } catch (e) {} out.dismissed.push({ kind: isConsent ? 'consent' : 'popup', via: 'close', text: label }); continue; }
    out.left.push({ kind: isConsent ? 'consent (no decline control; left unanswered)' : 'overlay', text: label, selector: sel(o) });
  }
  try { document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); } catch (e) {}
  if (out.dismissed.length) await sleep(500);
  return { dismissed: out.dismissed.map((d) => d.kind + ' via ' + d.via + ': ' + d.text.slice(0, 60)), left: out.left.map((l) => l.kind + ': ' + l.text.slice(0, 60) + ' [' + l.selector + ']'), declineSelector: out.declineSelector, closeSelector: out.closeSelector };
};

// The MAIN product form on a PDP: visible, inside main, after the visible h1, never a hidden
// header / mega-menu / drawer product card. Returns { form, h1, info } (info = the buy-box column).
const productForm = () => {
  const main = q('main') || document.body;
  const h1 = qa('h1', main).find(vis) || qa('h1').find(vis) || null;
  const bad = (el) => !!el.closest('header, nav, footer, [class*="menu" i], [id*="menu" i], [class*="mega" i], [class*="drawer" i]:not([class*="product-info" i]), [id*="drawer" i], [class*="recommend" i], [class*="upsell" i], [class*="card" i], product-card, dynamic-product-card, main-product[id*="card" i]');
  const forms = qa('form[action*="/cart/add"], form[data-product-form], product-form form, form[id*="product" i]').filter((f) => !bad(f) && (vis(f) || qa('button, input[type="submit"]', f).some(vis)));
  const after = (f) => !h1 || !!(h1.compareDocumentPosition(f) & Node.DOCUMENT_POSITION_FOLLOWING);
  const form = forms.find(after) || forms[0] || null;
  const info = (form && form.closest('main-product, product-info, .product__info-wrapper, .product__info-container, .product-single__meta, ' + cx('product-info,product__info,product-details,buy-box,product-form-wrapper'))) || (h1 && h1.closest('section, ' + cx('product'))) || (form && form.parentElement) || main;
  return { form, h1, info, candidates: forms.length };
};
// The open cart drawer, if any. Judged by VISIBLE descendants, not the host's own box: custom
// elements like <modal-dialog> are often display:inline with a 0x0 rect while their panel is laid out.
const cartDrawer = () => {
  const cands = qa('cart-drawer, modal-dialog, dialog, [role="dialog"], [aria-modal="true"], ' + cx('cart-drawer,cartdrawer,mini-cart,minicart,side-cart,slide-cart,ajax-cart,cart-notification') + ', ' + cx('cart-drawer,cartdrawer,mini-cart,minicart', 'id'));
  const panel = (el) => vis(el) && el.getBoundingClientRect().height > 150 ? el : qa('*', el).find((c) => vis(c) && c.getBoundingClientRect().height > 150 && c.getBoundingClientRect().width > 200) || null;
  return cands.find((el) => !/menu|search|newsletter|filter|country|geo/i.test(el.id + ' ' + el.className) && /cart|bag|basket|checkout/i.test(txt(el, 600)) && panel(el)) || null;
};
// Cart helpers shared by add_to_cart and restore_cart. The walkthrough puts one item in the
// cart and must leave the cart exactly as it found it, so the cart is recorded BEFORE the add,
// kept in sessionStorage (add and restore run in separate evaluations, across navigations),
// and restore_cart acts on that record and nothing else.
const NW_CART_KEY = 'noibu.abWalkthrough.cartSnapshot';
const snapLines = (c) => ((c && c.items) || []).map((i) => ({ key: String(i.key), id: i.id, quantity: i.quantity }));
const readSnapshot = () => {
  try {
    const s = sessionStorage.getItem(NW_CART_KEY);
    if (!s) return { snapshot: null, bad: null };
    const v = JSON.parse(s);
    const ok = v && v.origin === location.origin && Array.isArray(v.lines) && v.lines.every((l) => l && typeof l.key === 'string' && Number.isInteger(l.quantity) && l.quantity > 0);
    return ok ? { snapshot: v, bad: null } : { snapshot: null, bad: 'the stored cart record is not valid' };
  } catch (e) { return { snapshot: null, bad: 'the stored cart record could not be read: ' + String(e && e.message || e).slice(0, 80) }; }
};
const writeSnapshot = (snap) => {
  try {
    const s = JSON.stringify(snap);
    sessionStorage.setItem(NW_CART_KEY, s);
    return sessionStorage.getItem(NW_CART_KEY) === s ? null : 'sessionStorage did not keep the cart record';
  } catch (e) { return 'sessionStorage is not available: ' + String(e && e.message || e).slice(0, 80); }
};
// Pair each current cart line with the recorded line it came from: by line key, else by
// variant id when that variant sits on exactly one line on both sides (Shopify can re-key a
// line when it changes). target is the quantity the line had before the walkthrough, 0 for a
// line that was not there. missing lists recorded lines that are no longer in the cart.
const cartPlan = (snap, lines) => {
  const byKey = new Map(snap.lines.map((l) => [l.key, l]));
  const used = new Set(lines.filter((l) => byKey.has(l.key)).map((l) => l.key));
  const once = (arr, id) => arr.filter((l) => String(l.id) === String(id)).length === 1;
  const rows = lines.map((l) => {
    let s = byKey.get(l.key) || null;
    if (!s && once(lines, l.id) && once(snap.lines, l.id)) {
      const c = snap.lines.find((x) => String(x.id) === String(l.id));
      if (!used.has(c.key)) { s = c; used.add(c.key); }
    }
    return { key: l.key, id: l.id, quantity: l.quantity, target: s ? s.quantity : 0, inSnapshot: !!s };
  });
  const missing = snap.lines.filter((l) => !used.has(l.key));
  return { rows, missing, equal: !missing.length && rows.every((r) => r.quantity === r.target) };
};
const cartBadge = () => {
  const b = qa(cx('cart-count,cart__count,cart-item-count,bubble') + ', [data-cart-count], ' + cx('cart-count', 'id')).find(vis);
  return b ? txt(b, 10) : null;
};
// Off Shopify: the cart as the platform's own storefront API reports it, with a remove(id)
// for one line. null when the platform has no such API here (the caller falls back to the page).
const otherCart = async (plat) => {
  const json = async (r) => (r.ok && /json/i.test(r.headers.get('content-type') || '') ? r.json() : null);
  try {
    if (plat === 'bigcommerce') {
      const a = await json(await fetch('/api/storefront/carts', { credentials: 'same-origin', headers: { Accept: 'application/json' } }));
      if (!Array.isArray(a)) return null;
      const c = a[0] || null;
      const groups = (c && c.lineItems) || {};
      const lines = ['physicalItems', 'digitalItems', 'customItems', 'giftCertificates'].flatMap((k) => groups[k] || []).map((i) => ({ id: String(i.id), quantity: i.quantity || 1 }));
      return { via: 'BigCommerce storefront cart API', count: lines.reduce((n, l) => n + l.quantity, 0), lines, remove: async (id) => (await fetch('/api/storefront/carts/' + c.id + '/items/' + id, { method: 'DELETE', credentials: 'same-origin', headers: { Accept: 'application/json' } })).status };
    }
    if (plat === 'woocommerce') {
      const link = q('link[rel="https://api.w.org/"]');
      const root = ((link && link.getAttribute('href')) || '/wp-json/').replace(/\/?$/, '/') + 'wc/store/v1/cart';
      const r = await fetch(root, { credentials: 'same-origin', headers: { Accept: 'application/json' } });
      const c = await json(r);
      if (!c || !Array.isArray(c.items)) return null;
      const nonce = r.headers.get('Nonce') || r.headers.get('X-WC-Store-API-Nonce') || '';
      const lines = c.items.map((i) => ({ id: String(i.key), quantity: i.quantity || 1 }));
      return { via: 'WooCommerce Store API', count: lines.reduce((n, l) => n + l.quantity, 0), lines, remove: async (id) => (await fetch(root + '/remove-item', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', Accept: 'application/json', Nonce: nonce }, body: JSON.stringify({ key: id }) })).status };
    }
  } catch (e) {}
  return null;
};
// Text read from a cart or checkout surface can carry a shopper's own details when the
// browser is signed in. Mask what looks like an email address or a phone / card / order number.
const noPii = (s) => String(s || '').replace(/[\w.+-]+@[\w-]+(?:\.[\w-]+)+/g, '[email]').replace(/\+?\d[\d\s().-]{8,}\d/g, '[number]');
// Capture helpers (the prototype's reference capture: capture_blocks, shoot_prep, shoot_header,
// shoot_next, unshoot). The capture runs in the person's own browser, which may be signed in to
// the store, so page text goes through capText: it leaves out account regions (a greeting, an
// account menu, an <address>), then drops email addresses, phone-like and card-like numbers,
// a street address written the English way ("12 Elm Street") and a greeting that names
// someone. It never reads a form field's value. These are patterns, not a guarantee: a name
// or an address written some other way in ordinary page text is not recognised.
const capScrub = (s) => clean(String(s || '')
  .replace(/[\w.+-]+@[\w-]+(?:\.[\w-]+)+/g, ' ')
  .replace(/(?:\+\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b/g, ' ')
  .replace(/\b\d{12,19}\b/g, ' ')
  .replace(/\b\d{1,5}\s+(?:[A-Z][\w'’.-]*\s+){1,4}(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Court|Ct|Way|Place|Pl|Terrace|Crescent|Close|Square|Sq)\b\.?/g, ' ')
  .replace(/\b(?:[Hh]i|HI|[Hh]ello|HELLO|[Hh]ey|HEY|[Ww]elcome [Bb]ack|WELCOME BACK|[Ww]elcome|WELCOME|[Ss]igned in as|SIGNED IN AS|[Ll]ogged in as|LOGGED IN AS)[,!:]?\s+(?![Tt][Oo]\b|[Bb][Aa][Cc][Kk]\b|[Tt][Hh][Ee]\b)[A-Z][\w'’.-]*(?:\s+[A-Z][\w'’.-]*)?[!,.]?/g, ' '));
const capAccountSel = 'address, [data-customer], a[href*="/account"], a[href*="/customer"], ' + cx('account,customer,greeting,my-account').split(',').map((s) => s + ':not([class*="review" i])').join(',') + ', ' + cx('account,customer', 'id');
const capText = (el, n = 240) => {
  if (!el) return '';
  const own = el.closest ? el.closest(capAccountSel) : null;
  if (own && own !== document.body && own !== document.documentElement && own.getBoundingClientRect().height < 400) return '';
  let t = clean(el.innerText !== undefined ? el.innerText : el.textContent);
  for (const a of qa(capAccountSel, el)) {
    const s = clean(a.innerText !== undefined ? a.innerText : a.textContent);
    if (s && s.length < 200) t = t.split(s).join(' ');
  }
  return capScrub(t).slice(0, n);
};
// The first background colour that is not transparent, from the element up. `dflt` when there is none.
const capOpaque = (el, dflt = 'rgb(255, 255, 255)') => {
  for (let p = el; p && p.nodeType === 1; p = p.parentElement) {
    const c = getComputedStyle(p).backgroundColor;
    if (c && !/^transparent$|rgba\(\s*0,\s*0,\s*0,\s*0\s*\)|,\s*0\s*\)$|\/\s*0\s*\)$/.test(c)) return c;
  }
  return dflt;
};
// What the capture stages changed on the page, kept on the <html> element so a later evaluation
// on the same page (shoot_header, shoot_next, unshoot) can read it. A DOM attribute, not a
// window property and not browser storage: it survives whichever JavaScript world each
// evaluation runs in, it is gone on reload, and unshoot removes it.
const NB_CAP_ATTR = 'data-nb-capture';
const nbState = () => { try { return JSON.parse(document.documentElement.getAttribute(NB_CAP_ATTR) || '{}') || {}; } catch (e) { return {}; } };
const nbSave = (patch) => { const s = Object.assign(nbState(), patch); try { document.documentElement.setAttribute(NB_CAP_ATTR, JSON.stringify(s)); } catch (e) {} return s; };
// The style tag the scroll-and-shoot stages share. Fixed overlays are hidden with visibility
// (layout and recorded coordinates do not move); sticky elements other than the header are
// held at their place in the page so every screenshot shows them where capture_blocks measured them.
// The screenshots end up on a page other people may open, so two things are kept out of them
// as well: account regions that show more than a generic label (data-nb-shoot-mask, set by
// shoot_prep) and whatever is typed or prefilled in a text field (the text is made
// transparent; quantity fields, buttons and placeholders are left alone).
const NB_SHOOT_CSS = '[data-nb-shoot-hidden],[data-nb-shoot-mask],#PBarNextFrameWrapper,#preview-bar-iframe{visibility:hidden!important}[data-nb-shoot-unstick]{position:relative!important;top:auto!important;bottom:auto!important;left:auto!important;right:auto!important}html{scroll-behavior:auto!important}'
  + 'input:not([type="submit"]):not([type="button"]):not([type="checkbox"]):not([type="radio"]):not([type="number"]):not([type="range"]):not([type="image"]):not([type="hidden"]):not([name*="quantity" i]):not([name^="updates"]):not(:placeholder-shown),textarea:not(:placeholder-shown){-webkit-text-fill-color:transparent!important}';
// One overlay selector: is it showing in the viewport now? An element the capture itself hid counts as showing.
const nbShowing = (s) => qa(s).some((e) => {
  const r = e.getBoundingClientRect();
  if (r.width < 2 || r.height < 2 || r.bottom <= 0 || r.top >= innerHeight || r.right <= 0 || r.left >= innerWidth) return false;
  if (e.closest('[data-nb-shoot-hidden]')) return true;
  const cs = getComputedStyle(e);
  return cs.visibility !== 'hidden' && cs.display !== 'none' && cs.opacity !== '0';
});
// Output layer. Every generated script resolves to ONE JSON string, its whole result, and
// leaves the same string on window.__nw so a host that cuts a long return value can read it
// again. Results enter a model's context, so nwPack bounds them without rewriting the data:
// an unbroken run of 64+ letters/digits (a token, a hash, inline image data) keeps its first
// 16 characters, a string is cut at 400 characters, and while the JSON is over `max` the
// longest array loses its last item (counted in _trimmed). If that is not enough the result
// becomes {capped, head}, which is still valid JSON. build.py sets `max` per stage.
const nwPack = (out, max = 6000) => {
  const clip = (v) => {
    if (typeof v !== 'string') return v;
    const s = v.replace(/[A-Za-z0-9+_=]{64,}/g, (m) => m.slice(0, 16) + '…[' + m.length + ' chars]');
    return s.length > 400 ? s.slice(0, 400) + '…' : s;
  };
  const walk = (v) => Array.isArray(v) ? v.map(walk) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, walk(x)])) : clip(v);
  const o = walk(out);
  let s = JSON.stringify(o);
  for (let i = 0; i < 400 && s.length > max; i++) {
    const arrs = [];
    const scan = (v) => { if (Array.isArray(v)) { if (v.length > 1) arrs.push(v); v.forEach(scan); } else if (v && typeof v === 'object') Object.values(v).forEach(scan); };
    scan(o);
    if (!arrs.length) break;
    arrs.sort((a, b) => JSON.stringify(b).length - JSON.stringify(a).length)[0].pop();
    if (o && typeof o === 'object' && !Array.isArray(o)) o._trimmed = (o._trimmed || 0) + 1;
    s = JSON.stringify(o);
  }
  if (s.length > max) {
    let head = s.slice(0, max);
    do { head = head.slice(0, Math.max(0, head.length - 40)); s = JSON.stringify({ capped: true, head }); } while (s.length > max && head.length);
  }
  return s;
};
const nwSend = (s) => { try { window.__nw = s; } catch (e) {} return s; };
