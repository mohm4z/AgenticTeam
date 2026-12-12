# Cancel an order before it ships

## Story
Read 2026-12-10 (item 3278, as received from Operations): customers cancel an order themselves from the store while it is not yet shipped ("dispatched" in the request: the glossary's word is ship); support staff cancel for a customer who calls; the warehouse must never ship a cancelled order.

Answers (the lead, played in the trial):
- 2026-12-10 · Who may cancel? → the customer who placed the order, and support staff holding a staff cancel permission (lead)
- 2026-12-10 · Until when? → while the order is Placed; once Shipped it is refused with a clear message (lead)
- 2026-12-10 · Does the store ask first? → yes, once: "Cancel order {number}? This cannot be undone." (lead)
- 2026-12-10 · Refund, reason, undo? → none: out of scope (lead)
- 2026-12-10 · What does the warehouse see? → the order stays in its feed with the state Cancelled, and shipping it is refused (lead)
- 2026-12-10 · A second cancel of the same order? → the same success, nothing changes (lead)

Decided from the code (no question): an order holds only its customer's name, so "the customer's own order" is the one whose customer name equals the signed-in user's name; the server tells the store which orders may be cancelled (canCancel), the store never decides it; a refusal of a shipped order is 409 with a new code CF00003; ship and cancel both compare the version the caller read with the stored one before writing.

## Acceptance
- AC-1 A customer cancels their own Placed order with its current version: 200, the order is Cancelled, its cancelled time is set, its version rises by one, and one audit line names the customer.
- AC-2 A Shipped order is refused: 409 CF00003 "Order {0} has shipped and can no longer be cancelled."; nothing changes.
- AC-3 Cancelling an order already Cancelled returns the same success; nothing changes and no audit line is written.
- AC-4 A stale version is refused: 409 CF00001; nothing changes.
- AC-5 Another customer's order is refused 403; a user without the cancel permission 403; no sign-in 401; an unknown number 404.
- AC-6 Support staff holding orders.cancel.staff cancel any Placed order; the audit line names the staff user.
- AC-7 A cancelled order never ships (GRD-CANCEL-NO-SHIP): shipping a Cancelled order is refused 409 CF00002, a ship with a version other than the stored one is refused 409 CF00001, and the warehouse feed lists the order as Cancelled with no shipped time.
- AC-8 The store shows a Cancel button only on orders the server marks canCancel; it asks "Cancel order {number}? This cannot be undone."; No leaves the order as it was; Yes cancels and the order shows Cancelled; a failure shows a plain message and the order keeps its last known state.

## Scenarios
@AC-1
Scenario: A customer cancels their placed order
  Given Dana's order O-1 is Placed at version 1
  When Dana cancels O-1 with version 1
  Then the answer is 200 and O-1 is Cancelled at version 2 with its cancelled time set
  And one audit line "order.cancelled" names Dana

@AC-2
Scenario: A shipped order is refused
  Given O-2 is Shipped
  When its customer cancels it with its current version
  Then the answer is 409 CF00003 and O-2 is still Shipped

@AC-3
Scenario: Cancelling twice
  Given O-1 is Cancelled at version 2
  When Dana cancels O-1 again with version 2
  Then the answer is 200, O-1 is still at version 2 and no new audit line is written

@AC-4
Scenario: A stale version
  Given O-3 is Placed at version 2
  When its customer cancels it with version 1
  Then the answer is 409 CF00001 and O-3 is unchanged

@AC-5
Scenario Outline: Who may not cancel
  When <caller> cancels Dana's Placed order <number>
  Then the answer is <status>
  Examples:
    | caller                         | number | status |
    | another customer               | O-1    | 403    |
    | a user without orders.cancel   | O-1    | 403    |
    | nobody signed in               | O-1    | 401    |
    | Dana                           | O-404  | 404    |

@AC-6
Scenario: Support cancels for a customer
  Given Dana's order O-4 is Placed
  When the support user cancels O-4 with its current version
  Then O-4 is Cancelled and the audit line names the support user

@AC-7
Scenario: A cancelled order never ships
  Given O-1 is Cancelled at version 2
  When the warehouse ships O-1 with version 2
  Then the answer is 409 CF00002, O-1 stays Cancelled and has no shipped time
  And the feed lists O-1 as Cancelled with no shipped time

@AC-7
Scenario: A ship with a version other than the stored one
  Given O-5 is Placed at version 1
  When the warehouse ships O-5 with version 2
  Then the answer is 409 CF00001 and O-5 is still Placed

@AC-8
Scenario: The store asks before it cancels
  Given Dana sees her Placed order O-6 with a Cancel button
  When she presses Cancel
  Then the store asks "Cancel order O-6? This cannot be undone."
  When she answers No
  Then O-6 is still Placed
  When she presses Cancel and answers Yes
  Then O-6 shows Cancelled and its Cancel button is gone

@AC-8
Scenario: The store shows a failure plainly
  Given the server refuses the cancel of O-7
  When Dana confirms the cancel
  Then the store shows a plain message and O-7 keeps its last known state

## Paths
- src/Orders.Domain/**
- src/Orders.Data/**
- src/Orders.Api/**
- contracts/orders.openapi.json
- contracts/consumers/storefront.json
- tests/Orders.Domain.Tests/**
- tests/Orders.Data.Tests/**
- tests/Orders.Api.Tests/**
- storefront/src/**

## Non-goals
Refunds, a cancel reason, undoing a cancel, a partly shipped order, a new feed interface, a real sign-in.

## Reuse
Searched the order service (ShipAsync is the model: FindForChangeAsync, the version as the original value, one save with the audit line), the error catalogue (CF00001, CF00002 reused; CF00003 is the next free code), PermissionCodes and the permission filter, AuditActions, the feed's FeedItemDto (state already carried), the storefront's endpoints, hooks, query keys and labels.

## Tests
Orders.Domain.Tests (the state), Orders.Data.Tests (the column and the migration), Orders.Api.Tests (AC-1 to AC-7 through the API; GRD-CANCEL-NO-SHIP is the class CancelledNeverShipsTests there, since the guard folders are the lead's alone), Orders.Guards (run as always: the contract only adds), the storefront's vitest files (AC-8).

## Risks
A new state value reaches the warehouse and the store: both read it as "not waiting to ship"; the cancel permissions are granted only in the trial's settings.
