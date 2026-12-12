---
name: spec-check
description: "the factory CLI lints the claimed lane's specs/<feature>/tasks/<item-id>/SPEC.md, its fixed sections (numbered, measurable requirements, the coverage table, done-when with its proof) before any argue. Used at step 11 (Spec and argue in the developer's session)."
---

# spec-check

the factory CLI lints the claimed lane's specs/<feature>/tasks/<item-id>/SPEC.md, its fixed sections (numbered, measurable requirements, the coverage table, done-when with its proof) before any argue

## Who

developers

## Used at

- Step 11 · Spec and argue in the developer's session (Developer 3 + spec-writer + critic)

## How

- factory spec-check specs/<feature>/tasks/<item>/SPEC.md [--kind defect]
- Fix every problem it lists before any code.
