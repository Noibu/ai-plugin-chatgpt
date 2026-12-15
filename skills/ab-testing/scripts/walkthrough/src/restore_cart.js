// STAGE restore_cart — put the cart back to what add_to_cart recorded before it added the
// walkthrough's item. Run it on a storefront page of the same site, in the same tab.
//
// It acts on the record in sessionStorage (NW_CART_KEY) and on nothing else: with no record
// it changes nothing and returns {restored:false, reason:"no snapshot"}.
// - Shopify: every current line goes back to its recorded quantity through /cart/change.js,
//   one request at a time; a line that was not recorded goes to 0. A recorded line is never
//   removed and the cart is never cleared. Then /cart.js is read again and compared, line by
//   line, with the record.
// - Other platforms: the add only happened on an empty cart, so the one added line is removed
//   (the platform's cart API when there is one, else the cart page's own remove control) and
//   the cart is confirmed empty. When more than the added line is there, nothing is removed.
// The record is deleted only after the cart is confirmed to match it. Until then a second run
// is safe: it starts again from the same record.
const stored = readSnapshot();
if (!stored.snapshot) return emit({ restored: false, reason: stored.bad ? 'no usable snapshot: ' + stored.bad : 'no snapshot' });
const snap = stored.snapshot;
const out = { platform: snap.platform, restored: false, reason: null, snapshotTakenAt: snap.takenAt, itemCountSnapshot: snap.item_count, itemCountBefore: null, itemCountAfter: null, lineCountSnapshot: snap.lines.length, lineCountBefore: null, lineCountAfter: null, changes: [], differences: [], snapshotCleared: false, notes: [] };
const done = () => { try { sessionStorage.removeItem(NW_CART_KEY); out.snapshotCleared = true; } catch (e) { out.notes.push('the cart matches the record, but the record could not be deleted from sessionStorage'); } out.restored = true; return emit(out); };
if (snap.platform === 'shopify') {
  let cart = await shopifyCart();
  if (!cart || !Array.isArray(cart.items)) { out.reason = 'could not read /cart.js; nothing was changed'; return emit(out); }
  out.itemCountBefore = cart.item_count; out.lineCountBefore = cart.items.length;
  const tried = new Set();
  for (let i = 0; i < 100; i++) {
    // A recorded line only ever goes back to its recorded quantity (1 or more); only a line that was not recorded goes to 0.
    const step = cartPlan(snap, snapLines(cart)).rows.find((r) => r.quantity !== r.target && (r.inSnapshot ? r.target >= 1 : r.target === 0) && !tried.has(r.key + '>' + r.target));
    if (!step) break;
    tried.add(step.key + '>' + step.target);
    const change = { variantId: step.id, from: step.quantity, to: step.target, wasInCartBefore: step.inSnapshot, status: null };
    try {
      const r = await fetch('/cart/change.js', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify({ id: step.key, quantity: step.target }) });
      change.status = r.status;
      let next = null;
      try { next = r.ok ? await r.json() : null; } catch (e) {}
      if (!next || !Array.isArray(next.items)) next = await shopifyCart();
      if (next && Array.isArray(next.items)) cart = next;
    } catch (e) { change.status = 'request failed: ' + String(e && e.message || e).slice(0, 80); }
    out.changes.push(change);
  }
  if (out.changes.length) await sleep(600);
  const after = await shopifyCart();
  if (!after || !Array.isArray(after.items)) { out.reason = '/cart.js could not be read again, so the result is not confirmed; the cart record is kept'; return emit(out); }
  out.itemCountAfter = after.item_count; out.lineCountAfter = after.items.length;
  const fin = cartPlan(snap, snapLines(after));
  out.differences = fin.rows.filter((r) => r.quantity !== r.target).map((r) => ({ variantId: r.id, quantity: r.quantity, expected: r.target })).concat(fin.missing.map((l) => ({ variantId: l.id, quantity: 0, expected: l.quantity, note: 'was in the cart before the walkthrough and is no longer there; not re-added' })));
  if (out.changes.length) out.notes.push('the cart changed through the cart API; reload the page before reading the cart UI again');
  if (fin.equal) return done();
  out.reason = 'the cart does not match the record after ' + out.changes.length + ' change(s); see differences. The cart record is kept, so restore_cart can be run again';
  return emit(out);
}
// Other platforms: the record says the cart was empty.
const api = await otherCart(snap.platform);
if (api) {
  out.itemCountBefore = api.count; out.lineCountBefore = api.lines.length;
  if (api.count === 0) { out.itemCountAfter = 0; out.lineCountAfter = 0; out.notes.push('the ' + api.via + ' reports no items'); return done(); }
  const ours = snap.added && snap.added.length ? api.lines.filter((l) => snap.added.some((a) => a.id === l.id)) : api.lines.length === 1 ? api.lines : [];
  if (!ours.length) { out.reason = 'the cart holds ' + api.lines.length + ' line(s) and the one the walkthrough added could not be told apart; nothing was removed'; return emit(out); }
  for (const l of ours) {
    const change = { line: l.id, from: l.quantity, to: 0, status: null };
    try { change.status = await api.remove(l.id); } catch (e) { change.status = 'request failed: ' + String(e && e.message || e).slice(0, 80); }
    out.changes.push(change);
  }
  await sleep(600);
  const after = await otherCart(snap.platform);
  if (!after) { out.reason = 'the cart could not be read again, so the result is not confirmed; the cart record is kept'; return emit(out); }
  out.itemCountAfter = after.count; out.lineCountAfter = after.lines.length;
  if (after.count === 0) return done();
  out.reason = after.lines.some((l) => ours.some((o) => o.id === l.id)) ? 'the added line is still in the cart; the cart record is kept' : 'the added line was removed, but ' + after.lines.length + ' other line(s) are in the cart that were not there before the walkthrough; they were left alone';
  return emit(out);
}
// No cart API: work on the cart surface that is open here.
const drawer = cartDrawer();
const onCartPage = /\/cart|\/basket|\/bag/i.test(location.pathname);
const root = drawer || (onCartPage ? (q('main') || document.body) : null);
const badgeZero = () => { const b = cartBadge(); return b !== null && /^0$/.test(b.trim()); };
const lineRows = () => (root ? qa(cx('cart-item,line-item,cart__item') + ', tr[class*="cart" i], [data-cart-item], cart-item', root).filter(vis) : []);
const removeControls = () => (root ? [...new Set(byText(/^(remove|delete|×|✕)$/i, 'a, button, [role="button"]', root).concat(qa('a[href*="quantity=0"], a[href*="/cart/change"], button[name="remove"], a[aria-label*="remove" i], button[aria-label*="remove" i], a[title*="remove" i], ' + cx('remove') + ':not(input)', root).filter(vis)))].filter((el, i, arr) => !arr.some((o) => o !== el && el.contains(o))) : []);
const emptyNow = () => badgeZero() || (!!root && !lineRows().length && !removeControls().length && /(cart|bag|basket) is (currently )?empty|no items in your|nothing in your (cart|bag|basket)/i.test(txt(root, 3000)));
const lineCount = () => lineRows().length || removeControls().length;
out.lineCountBefore = root ? lineCount() : null;
if (emptyNow()) { out.lineCountAfter = 0; out.notes.push('the cart shows as empty here'); return done(); }
if (!root) { out.reason = 'no cart page or open cart drawer here, and the cart is not shown as empty; open the cart page and run restore_cart again'; return emit(out); }
if (out.lineCountBefore !== 1) { out.reason = out.lineCountBefore ? 'the cart shows ' + out.lineCountBefore + ' lines and the walkthrough added one; nothing was removed' : 'no cart line or remove control was recognised on this cart surface; nothing was removed'; return emit(out); }
const rm = removeControls()[0];
if (!rm) { out.reason = 'the cart shows one line but no remove control was found; nothing was removed'; return emit(out); }
const href = rm.tagName === 'A' && rm.getAttribute('href');
if (href && /quantity=0|\/cart\/change|remove|delete/i.test(href)) {
  try { const r = await fetch(href, { credentials: 'same-origin', redirect: 'follow' }); out.changes.push({ line: 'the one cart line', to: 0, status: r.status, via: 'the remove link' }); } catch (e) { out.changes.push({ line: 'the one cart line', to: 0, status: 'request failed: ' + String(e && e.message || e).slice(0, 80), via: 'the remove link' }); }
  out.reason = 'removal was requested through the remove link; reload the cart page and run restore_cart again to confirm the cart is empty';
  return emit(out);
}
try { rm.click(); out.changes.push({ line: 'the one cart line', to: 0, status: 'clicked', via: 'the remove control' }); } catch (e) { out.reason = 'the remove control could not be clicked: ' + String(e && e.message || e).slice(0, 80); return emit(out); }
await sleep(2500);
out.lineCountAfter = lineCount();
if (emptyNow()) { out.lineCountAfter = 0; return done(); }
out.reason = 'the remove control was clicked but the cart is not shown as empty yet; reload the cart page and run restore_cart again to confirm';
return emit(out);
