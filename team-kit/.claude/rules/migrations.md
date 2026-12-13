---
paths:
  - "**/Migrations/**"
---

# migrations

Owner: the SA. Rules: «Database schema», «Logic lives in the logic layer only — never in a database, never in the client».
Applies to `src/Orders/Infrastructure/Migrations/20261201_Cancel.cs`; not to `src/Orders/Domain/Order.cs`.
Details: the area file of `.factory/rules-details/code/` that covers migrations and the seed, when the project has one (index: its `README.md`).
