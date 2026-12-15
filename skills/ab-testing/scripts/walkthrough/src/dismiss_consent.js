// STAGE dismiss_consent — close the consent banner (decline only, never accept) and marketing
// popups. The read_* stages already do this themselves; this stage is the first step of the
// capture and settle bundles. It clicks a decline or close control and sends an Escape key.
// Returns {dismissed, left, declineSelector, closeSelector}.
return emit(await dismissOverlays());
