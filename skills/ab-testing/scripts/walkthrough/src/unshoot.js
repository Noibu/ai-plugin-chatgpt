// STAGE unshoot — put the page back after a capture. Run it once the last screenshot is saved
// (and after a borrowed-element shot that used the settle bundle).
// Takes off everything the capture stages added: the two style tags, the hidden / unstick /
// mask / header attributes and the capture record; plays the videos settle_capture paused; scrolls to
// the top. It cannot bring back what settle_capture finished or removed (finished animations,
// stopped carousels, a testing tool's anti-flicker tag), and it leaves a page settle_capture
// un-hid visible. reloadAdvised says when any of that happened; a reload is always the
// complete reset and is safe to do in any case.
// Returns {restored {hidden, unstuck, masked, header, styles, videos}, reloadAdvised, clean}.
const state = nbState();
const settle = state.settle || {};
const restored = { hidden: 0, unstuck: 0, masked: 0, header: 0, styles: 0, videos: 0 };
for (const [attr, key] of [['data-nb-shoot-hidden', 'hidden'], ['data-nb-shoot-unstick', 'unstuck'], ['data-nb-shoot-mask', 'masked'], ['data-nb-shoot-header', 'header']]) {
  qa('[' + attr + ']').forEach((e) => { e.removeAttribute(attr); restored[key]++; });
}
for (const id of ['nb-shoot-style', 'nb-settle-style']) { const t = q('#' + id); if (t) { t.remove(); restored.styles++; } }
qa('video[data-nb-paused]').forEach((v) => { v.removeAttribute('data-nb-paused'); try { const p = v.play(); if (p && p.catch) p.catch(() => {}); } catch (e) {} restored.videos++; });
document.documentElement.removeAttribute(NB_CAP_ATTR);
scrollTo({ top: 0, behavior: 'instant' });
const left = qa('[data-nb-shoot-hidden], [data-nb-shoot-unstick], [data-nb-shoot-mask], [data-nb-shoot-header], #nb-shoot-style, #nb-settle-style').length;
return emit({ restored, reloadAdvised: !!settle.needsReload, clean: left === 0 && !document.documentElement.hasAttribute(NB_CAP_ATTR) });
