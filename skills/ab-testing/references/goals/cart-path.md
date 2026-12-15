# The cart path (checkout goals and "All goals")

Read with the goal's own file when the goal has a cart path ([what each goal reads](../finder/site-read.md)). The cart path adds one in-stock item to the cart, reads the cart, and puts the cart back exactly as it was. That is the most the site read ever changes on a store.

## When it runs

- In an attended run with a checkout-starts or checkout-completes goal, or All goals. It runs without asking first, and a `caveats` line discloses it.
- Never in a scheduled or unattended run: nobody is there to see a problem. The cart is then described from the click data alone, and a `caveats` line says the cart was not read.
- The cart is restored line by line. It is never cleared: the browser may be the person's own, with their own items in the cart.

## Scripted, in order

1. **Product page:** `pdp_cart.js` (`read_pdp`, then `add_to_cart`). Before adding, `add_to_cart` records every cart line's quantity in the tab's session storage and returns the record as `cartSnapshot`. If it can't read the cart or keep the record, it adds nothing and says why.
2. **Cart:** go to the cart URL and run `read_cart.js`.
3. **Checkout entry,** for a checkout-completes goal only: [that goal's file](checkout-completes.md). Then return to the cart URL.
4. **Restore, always last, and always run once an add was attempted,** even when a step before it failed: in the same tab, on the store's own origin, run `restore_cart.js`. It sets each line back to its recorded quantity, removes a line that wasn't there before, re-reads the cart and reports `restored: true` or what differs. With no record it changes nothing.

Use one tab for the whole path. The record lives in that tab's session storage for the store's origin, so a new tab or another host can't restore.

Off Shopify, the scripts can't restore an arbitrary cart exactly. `add_to_cart` therefore adds only when it can confirm the cart is empty, and `restore_cart` removes that one line and confirms the cart is empty again. When the cart can't be confirmed empty, nothing is added and `reason` says so.

Record the outcome in `walkthrough.json` `meta.cartState`.

## Viewed (no script execution)

Without scripts an exact restore can't be guaranteed, so the rule is stricter:

1. Open the cart first. **If it holds anything, add nothing.** Describe the cart from what is visible and from the click data, and say in a `caveats` line that the cart held items so nothing was added.
2. If the cart is empty: on the product page use the page's own add-to-cart control once, view the cart, and (for a checkout-completes goal) the first checkout step.
3. Remove the item with the cart's own remove control, and look at the cart again to confirm it is empty.

## When something goes wrong

- **A result was lost** (a timeout, or the page navigated on its own during the add): don't add again. The item is usually in the cart. Read the cart, then restore.
- **`added: false`:** run `add_to_cart.js` alone once more. If it is false again, stop the cart path, run the restore anyway, and describe the cart from the click data.
- **`add_to_cart` refused because an earlier record is still stored:** run `restore_cart.js` first, then start the path again.
- **The cart was not restored** (`restored: false`, or the item is still visible after a viewed removal): try the restore once more. If it still differs, tell the person in one line what is in the cart that wasn't before, and repeat it in a `caveats` line. Never clear the cart to fix it.

## Disclosure

When an item was added, one `caveats` line says so: one item was added to the cart to read it, and the cart was put back as it was (or what could not be put back). The add shows up in the store's analytics. Walking to the first checkout step can trigger the store's abandoned-checkout message to a signed-in shopper; the path enters nothing and places no order.
