// STAGE shoot_header — hide the site header for the scroll shots. Optional: shoot_next does the
// same thing on its first run. Use it alone only when the positions are scrolled by hand.
// Keeps the layout (visibility, not display), so block coordinates from capture_blocks still
// match the screenshots. Returns {ok, header}.
const e = q('[data-nb-shoot-header]');
const st = q('#nb-shoot-style');
if (st && e && !/data-nb-shoot-header/.test(st.textContent)) st.textContent += '[data-nb-shoot-header]{visibility:hidden!important}';
const s = nbState().shoot;
if (s && st && e) nbSave({ shoot: Object.assign(s, { headerHidden: true }) });
return emit({ ok: !!(st && e), header: e ? sel(e) : null });
