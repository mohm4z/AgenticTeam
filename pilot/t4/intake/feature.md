# Customer cancels an order before it ships

A customer can cancel an order that is still Placed; once it is Shipped it can no longer be cancelled.
If the order changed since the customer loaded it, the cancel is refused and the current state is shown.
The warehouse feed shows a cancelled order, so the warehouse stops preparing it.
The goal is to move cancellations from support calls to the storefront and end ship-after-stop incidents.

## Outcome brief (business-analyst draft, edited by the BA)
- Problem: a customer who changes their mind about a Placed order must call support, and some orders ship anyway.
- Goal: within 60 days of release, 90% or more of today's support cancellations are made by the customer, and no order ships after a cancel.
- Value: fewer support calls, no ship-after-stop incidents, a customer who can fix a mistake at once.
- Non-goals: no cancel after shipping; no editing of an order; no return flow; no change to placing or shipping methods.
- Risks: the race with the warehouse (an order shipped while the customer cancels); feed readers meeting a new state; one customer cancelling another's order.

## Value sizing (a suggestion; the business owner sets the priority)
- Value: medium to high. Effort: M (a new state, an operation, the feed, a storefront screen, the race and the permission rules).
