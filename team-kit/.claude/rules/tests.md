---
paths:
  - "tests/**"
  - "**/*.test.ts"
  - "**/*.test.tsx"
---

# tests

Owner: the QA engineer. Rules: «Code quality standard», «A request happens more than once — concurrency, jobs, offline».
Applies to `tests/Orders.Tests/CancelOrderTests.cs`; not to `src/Orders/Application/CancelOrder.cs`.
Details: the area file of `.factory/rules-details/code/` that covers tests, when the project has one (index: its `README.md`).
