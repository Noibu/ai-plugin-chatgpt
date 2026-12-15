// STAGE shoot_next — move to the next scroll position of the capture. Run it once per position,
// after the header shot, and take a full-viewport screenshot after each run; the result says
// what to name it. The same file every time: the position it is at is kept on the page
// (NB_CAP_ATTR), so no script is ever written by hand to scroll.
// Each run: hides the header (first run only), scrolls to the next position, waits for the
// frame, records whether each overlay capture_blocks listed (a native sticky add-to-cart, a
// free-shipping bar, quick add) is showing there, then hides any fixed element that only
// appeared after scrolling (a back-to-top button, a late chat bubble).
// Returns {index, of, shot, scrollY, last, headerHidden, newlyHidden, overlaysShowing}. Save the
// screenshot as shots/<shot> and record scrollY as returned (the browser clamps the last one).
// After the last position one more run returns {done:true, shots, visibleAtScroll} and moves
// nothing: shots is the list for capture.json, visibleAtScroll is {selector: [true/false per shot]}.
// Without shoot_prep's record it changes nothing and returns {error}.
const state = nbState();
const s = state.shoot;
if (!s || !Array.isArray(s.positions) || !s.positions.length) return emit({ error: 'no capture record on this page: run the capture bundle first (a reload clears the record)' });
if (s.i >= s.positions.length - 1) return emit({ done: true, shots: s.shots, visibleAtScroll: s.visibleAtScroll });
const st = q('#nb-shoot-style');
const hdr = q('[data-nb-shoot-header]');
if (!st) return emit({ error: 'the capture style is gone from this page: run the capture bundle again' });
if (hdr && !/data-nb-shoot-header/.test(st.textContent)) st.textContent += '[data-nb-shoot-header]{visibility:hidden!important}';
s.headerHidden = !!hdr;
s.i += 1;
scrollTo({ top: s.positions[s.i], behavior: 'instant' });
await sleep(700);
const showing = {};
for (const selector of (state.overlays || [])) {
  const on = nbShowing(selector);
  showing[selector] = on;
  (s.visibleAtScroll[selector] = s.visibleAtScroll[selector] || []).push(on);
}
let newly = 0;
for (const e of qa('body *')) {
  if (getComputedStyle(e).position !== 'fixed' || !vis(e)) continue;
  if (e.closest('[data-nb-shoot-hidden]') || (hdr && (hdr === e || hdr.contains(e) || e.contains(hdr)))) continue;
  e.setAttribute('data-nb-shoot-hidden', '');
  newly++;
}
if (newly) await sleep(150);
const y = Math.round(scrollY);
const shot = 's' + s.i + '.jpg';
s.shots.push({ file: 'shots/' + shot, scrollY: y });
nbSave({ shoot: s });
return emit({ index: s.i, of: s.positions.length, shot, scrollY: y, last: s.i === s.positions.length - 1, headerHidden: s.headerHidden, newlyHidden: newly, overlaysShowing: showing });
