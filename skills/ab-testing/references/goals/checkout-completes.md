# Goal: Increase checkout completes (Checkout conversion rate)

Read once this is the goal ([what each goal reads](../finder/site-read.md)). Query numbers are [the battery's](../noibu-query-battery.md).

**Decisive results.** #4 first (zero completion counters means the goal is not measurable here: say so once and ship against checkout starts); #3 depth 2→4 by device; #7 exits at checkout URLs.

**Optional query in Batch 2.** Mobile web vitals on checkout URLs.

**Site read.** [The cart path](cart-path.md), with one more stop between the cart read and the restore, observation only:

- Checkout entry: from the cart, go to the first checkout step and read it, then return to the cart URL before the restore. Scripted: `click_checkout.js`, wait for the navigation, then `read_checkout_entry.js`. Viewed: use the cart's own checkout button and look at the first step.

| Stage | Run on | Returns |
| --- | --- | --- |
| `click_checkout.js` → `read_checkout_entry.js` | cart → first checkout step (**checkout-completes goal only, observation only**) | guest vs account gate, express pay, step labels, field count and labels, whether shipping options are visible. Enters nothing, and records which controls exist, never what a field holds: in the person's own browser the first step can show their saved name, email and address. |

The checkout-entry stop never runs on a split-checkout store or in a scheduled run. A checkout on another host needs its own site approval; when it isn't granted, skip the stop and say so. If the first step shows nothing without data entry, skip it and rely on the funnel numbers, saying so.
