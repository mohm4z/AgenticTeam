Feature: Cancel an order before it ships

Scenario: Cancel a placed order
  Given I am signed in as the customer who placed order "O-1001"
  And order "O-1001" is Placed at version 3
  When I cancel order "O-1001" with version 3
  Then the order is Cancelled and its version increases
  And an audit line records who cancelled it and when

Scenario: Refuse a shipped order
  Given order "O-1002" is Shipped
  When I try to cancel order "O-1002"
  Then the cancel is refused with a message that a shipped order cannot be cancelled
  And the order stays Shipped with its version unchanged

Scenario: Cancel an order already cancelled
  Given order "O-1003" is Cancelled
  When I cancel order "O-1003" again
  Then I get the same success as the first cancel, and nothing changes (the version stays)

Scenario: Stale view, the order shipped meanwhile
  Given I loaded order "O-1004" at version 2 while it was Placed
  And the warehouse shipped it, so it is Shipped at version 3
  When I cancel order "O-1004" with version 2
  Then the cancel is refused with a conflict (409, as a stale ship request is)
  And I am shown the current state Shipped and the order is unchanged

Scenario: Stale view, still placed
  Given I loaded order "O-1005" at version 2 and another change raised it to version 3 while it stayed Placed
  When I cancel with version 2
  Then the cancel is refused with a conflict, I see the current version, and I can retry with version 3

Scenario: Another customer's order
  Given order "O-1006" was placed by customer "Dana" and I am signed in as customer "Omar"
  When I try to cancel "O-1006"
  Then the cancel is refused as not permitted, the order is unchanged, and the answer reveals nothing of the order
  # An order is the signed-in customer's when its customer name equals the user's name (Business Owner, 2026-12-10)

Scenario: Staff cancel for a customer
  Given I am signed in as staff holding the staff cancel permission
  And order "O-1007", placed by customer "Dana", is Placed
  When I cancel order "O-1007"
  Then the order is Cancelled and the audit line names me as the one who cancelled it

Scenario: Not signed in, or without the cancel permission
  Given I am not signed in, or my user lacks the cancel permission
  When I try to cancel any order
  Then the cancel is refused and the order is unchanged

Scenario: Unknown order
  When I cancel order "NO-SUCH"
  Then I get a not-found answer

Scenario: What the warehouse sees
  Given order "O-1001" was Placed and is in the warehouse feed
  When it is cancelled
  Then the feed shows "O-1001" with the state Cancelled and no shipped time
  And the warehouse does not ship it on its next read

Scenario: Cancel screen, confirmation
  Given order "O-1001" is Placed and shown in the storefront
  When I choose to cancel it
  Then I am asked "Cancel order O-1001? This cannot be undone."
  And choosing No leaves it Placed, choosing Yes cancels it

Scenario: Cancel screen, loading
  Given I open order "O-1001" in the storefront
  While the order is loading
  Then I see a loading indication and the cancel button is disabled

Scenario: Cancel screen, empty
  Given none of my orders is Placed
  When I open my orders list
  Then I see a message that I have no order that can be cancelled, and no cancel button

Scenario: Cancel screen, error
  Given the cancel request fails (a conflict, a refusal, or no answer from the server)
  Then I see a plain message for that cause, the order keeps its last known state, and I can retry or reload

Scenario: Cancel screen, keyboard
  Given I use only the keyboard
  Then I can reach the cancel button with Tab and activate it with Enter or Space, and focus is never trapped

Scenario: Cancel screen, screen reader
  Given I use a screen reader
  Then the cancel button's name includes the order number, the loading, success and error results are announced,
  And the order's state is given as text, never by colour alone
