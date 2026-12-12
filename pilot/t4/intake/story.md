# Cancel my placed order

As a customer I want to cancel my order while it is still Placed so that it is not shipped and I do not have to call support.

## Domain check (business-analyst's read-only pass, against guards/glossary.json, docs/ARCHITECTURE.md and the contract)
- Matched: order, customer, Placed, Shipped, ship, version and its conflict, warehouse feed, audit line, permission.
- No banned word used (client, purchase, dispatch, delivery method).
- New term: Cancelled (a new order state); the design names it.
- For the SA: the contract lists success answers only, so the refusal codes and statuses are the design's to add.

## Screens
- No Figma file exists for the storefront: the cancel screen's four states are written as acceptance criteria instead of frames.

## Open points
- [NEEDS CLARIFICATION: Does cancelling an order also return the customer's money?] Options: (a) no, refunds stay with support by hand, e.g. support refunds O-1001 as today; (b) the product marks a refund as due, e.g. finance reads a "refund due" mark; (c) the product refunds automatically through a payment provider.
- [NEEDS CLARIFICATION: Is a partly shipped order in scope?] The product ships an order whole today. Options: (a) out of scope, e.g. a two-item order always ships whole; (b) planned later, so a partly shipped order is refused.
- [NEEDS CLARIFICATION: May shop staff cancel an order for a customer?] Options: (a) customers only, e.g. support cannot act on a call; (b) customers and staff holding a staff permission, e.g. a support user cancels O-1001 for the caller.
- [NEEDS CLARIFICATION: How does the product know an order is the signed-in customer's?] Options: (a) the order's customer name equals the signed-in user's name, e.g. user Dana cancels orders named Dana; (b) a new owner id on the order, e.g. a customer account id.
- [NEEDS CLARIFICATION: What does a second cancel of a cancelled order answer?] Options: (a) the same success, e.g. a double click shows Cancelled; (b) a refusal saying it is already cancelled.
- [NEEDS CLARIFICATION: Is the customer asked to confirm before cancelling?] Options: (a) yes, one step, e.g. "Cancel order O-1001? This cannot be undone."; (b) no, one click.
- [NEEDS CLARIFICATION: May a cancelled order be restored?] Options: (a) no, the customer places a new order; (b) yes, within a time window, e.g. one hour.
- [NEEDS CLARIFICATION: Does the customer give a reason?] Options: (a) no; (b) an optional reason kept with the audit line, e.g. "ordered by mistake".
- [NEEDS CLARIFICATION: How does the warehouse learn of a cancel?] Options: (a) the order stays in the feed with the state Cancelled, e.g. the reader sees Cancelled on its next read; (b) a separate cancel list, a new interface for the warehouse.
- [NEEDS CLARIFICATION: What is today's baseline for the goal?] Options: (a) the owner gives it now, e.g. 12 cancel calls and 3 ship-after-stop a month; (b) it is measured from the release and the goal's numbers set after one month.
