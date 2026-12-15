// STAGE read_checkout_entry — OBSERVATION ONLY of the first checkout step: guest vs
// account gate, express pay, how many fields, which steps. Enters nothing, clicks
// nothing. If the step shows nothing without data entry, say so and rely on the funnel.
//
// A checkout can be prefilled, or the browser signed in. This stage reports WHICH controls,
// wallets and fields exist and never what they hold: no input value, no page text quoted
// from the contact / address area, nothing from a signed-in customer block. The checkout
// token in the URL is left out too. signedIn and prefilledFields say only that details were
// present, so the reader knows they were there and were not read.
const safePath = location.pathname.split('/').map((seg) => (seg.length >= 16 && /\d/.test(seg) ? '[id]' : seg)).join('/');
const out = { url: location.origin + safePath, reached: false, gate: null, signedIn: false, expressPay: [], steps: [], fieldCount: null, fieldsAboveFold: null, prefilledFields: null, fieldLabels: [], shippingOptionsVisible: [], notes: [] };
out.reached = /checkout|\/checkouts?\//i.test(location.pathname) || !!qa('h1, h2').find((el) => vis(el) && /checkout|contact|shipping|payment|information/i.test(txt(el, 40)));
if (!out.reached) { out.notes.push('this does not look like a checkout step (still on ' + safePath + ')'); return emit(out); }
const main = q('main') || document.body;
const lines = (main.innerText || '').split(/\n+/).map((l) => l.trim()).filter((l) => l.length > 2 && l.length < 200);
// Gate signals are names only; the matching line is never quoted (it can read "Logged in as ...").
const gates = [];
for (const [k, re] of [['loginPrompt', /(log ?in|sign ?in)\b/i], ['guestOption', /continue as guest|guest checkout|checkout as guest/i], ['createAccount', /create (an )?account|sign ?up/i], ['emailFirst', /^(email|e-mail)/i]]) if (lines.some((l) => re.test(l))) gates.push(k);
const pwd = qa('input[type="password"]').some(vis);
out.gate = { accountRequired: pwd && !gates.includes('guestOption'), signals: gates, passwordFieldVisible: pwd };
out.signedIn = lines.some((l) => /\b(log ?out|sign ?out)\b|not you\?|logged in as|signed in as/i.test(l));
// Express pay: the wallet's name, never the button's own text (a recognised shopper's button can carry their email or card).
const wallets = [['shop pay', /shop-?\s?pay|shopify-?pay/i], ['paypal', /paypal/i], ['apple pay', /apple-?\s?pay/i], ['google pay', /google-?\s?pay|g-?pay\b/i], ['amazon pay', /amazon-?\s?pay/i], ['venmo', /venmo/i], ['klarna', /klarna/i], ['afterpay', /afterpay|clearpay/i], ['affirm', /affirm/i], ['meta pay', /meta-?\s?pay|facebook-?\s?pay/i]];
const payEls = qa('shopify-payment-button, ' + cx('dynamic-checkout,express,wallet,paypal,shop-pay,apple-pay,google-pay,amazon-pay') + ', iframe[title*="PayPal" i], button[aria-label*="pay" i]').filter(vis);
for (const el of payEls.filter((e) => !payEls.some((o) => o !== e && e.contains(o)))) {
  const hay = [txt(el, 60), el.getAttribute('title'), el.getAttribute('aria-label'), el.id, typeof el.className === 'string' ? el.className : '', el.getAttribute('data-testid')].join(' ');
  const hit = wallets.find(([, re]) => re.test(hay));
  out.expressPay.push(hit ? hit[0] : 'unnamed express button');
}
out.expressPay = [...new Set(out.expressPay)].slice(0, 6);
// Steps: only elements whose whole text is a step label, reported as that label.
const stepRe = /^\W*(?:\d+\W+)?(cart|information|contact(?: information)?|shipping(?: method| address)?|delivery(?: method)?|payment(?: method)?|review(?: order)?|(?:order )?details)\W*$/i;
out.steps = [...new Set(qa('nav li, ' + cx('breadcrumb') + ' li, ' + cx('step') + ', h2', main).filter(vis).map((el) => (txt(el, 40).match(stepRe) || [])[1]).filter(Boolean).map((t) => t.toLowerCase()))].slice(0, 6);
// Fields: how many, and what each is FOR (placeholder / label attribute / name). Values are counted, never returned.
const fields = qa('input:not([type="hidden"]):not([type="checkbox"]):not([type="radio"]):not([type="submit"]), select, textarea', main).filter(vis);
out.fieldCount = fields.length; out.fieldsAboveFold = fields.filter(aboveFold).length;
out.prefilledFields = fields.filter((f) => f.tagName !== 'SELECT' && typeof f.value === 'string' && f.value.trim().length > 0).length;
const personal = (s) => /@|\d{4,}/.test(s);
out.fieldLabels = [...new Set(fields.map((f) => { const l = clean(f.getAttribute('placeholder') || f.getAttribute('aria-label') || f.name || f.id).slice(0, 60); return l && personal(l) ? '[' + (f.getAttribute('type') || f.tagName.toLowerCase()) + ' field]' : l; }).filter(Boolean))].slice(0, 12);
// Shipping methods: the labelled options of a shipping-method control that state a price or a time, masked.
for (const el of qa(cx('shipping-method,shipping_method,shipping-rate,shipping_rate,delivery-method,delivery_method') + ', ' + cx('shipping_rate,shipping-rate,shipping_method,shipping-method', 'name'), main)) {
  if (!vis(el) && !(el.labels && el.labels[0] && vis(el.labels[0]))) continue;
  const label = el.tagName === 'INPUT' ? (el.labels && el.labels[0]) || el.closest('label') : null;
  for (const src of label ? [label] : qa('label', el).filter(vis)) {
    const t = noPii(txt(src, 100));
    if (/free|[$€£¥]\s?\d|\d\s?(business |working )?days?/i.test(t) && !out.shippingOptionsVisible.includes(t)) out.shippingOptionsVisible.push(t);
  }
}
out.shippingOptionsVisible = out.shippingOptionsVisible.slice(0, 4);
if (out.signedIn || out.prefilledFields) out.notes.push('this checkout shows saved customer details (' + (out.signedIn ? 'signed in' : 'not signed in') + ', ' + out.prefilledFields + ' prefilled field(s)); none of them were read');
if (!fields.length && !gates.length) out.notes.push('step shows nothing without data entry; rely on funnel numbers');
return emit(out);
