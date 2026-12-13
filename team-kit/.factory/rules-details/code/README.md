# Code rule details of this project

How this project writes its code, area by area: the concrete form, in its own codebase, of the sections of
`.claude/rules/code-rules.md`. That file and `CLAUDE.md` are the binding rules, cited by section name; where a file here
differs from them, they win and the file is corrected in the same change. The project's values (stack, layout, limits,
branches, checks) are `.factory/PROJECT-VALUES.md`; a file here points to a value by its row, it does not restate it.

The kit ships this folder holding this README only. Each project fills it with its own area files, in the change that
first needs one. Until an area has its file, the sections of `code-rules.md` and their `.factory/rules-details/` text
are the whole rule for that area, and the pointers to this folder (in `CLAUDE.md`, `AGENTS.md`, `code-rules.md` and the
path rules of `.claude/rules/`) have nothing more to add.

## One file per area

One file per area of the codebase, named for the area, never for a kind (`Helpers`, `Misc`). Each file:

1. **Opens with its binding Articles.** An «Article N — <name>» heading holds the area's rules, numbered `N.M` and
   written with **MUST**, **MUST NOT**, **SHOULD** and **MAY** as RFC 2119 defines them. Each rule says what enforces it:
   the test, build setting or lint rule that fails when it is broken; a rule with none is enforced by review. An
   Article's number belongs to one area file and is never reused by another.
2. **Then the sections that say how the work is done**, each under its own heading: where the files go, the shape to
   copy (a reference file the project keeps as its example), and the steps.
3. **Names the sections of `code-rules.md` it applies**, by name, and adds to them; it never repeats or contradicts them.

A file states facts of this codebase only (its folders, types, commands and examples). A value the project decides is
cited by its row («Project values: <row>»), never copied.

### Template list

A suggested split, to keep, merge or rename as the codebase needs. Add a row to the index below for each file written.

| Area | Suggested file | Sections it applies |
|---|---|---|
| The system: its parts, the stack, where files and documents live | `architecture.md` | «One approach, never two», «Where a file lives» |
| Server code: layers, naming, logic, endpoints, concurrency, idempotency | `backend.md` | «Where a file lives», «One type per file», «Code quality standard», «Logic lives in the logic layer only», «A request happens more than once» |
| Errors: the catalogue, codes, status, the failure shape | `errors.md` | «Errors», «API responses» |
| Data: schema, mapping, reads and writes, migrations, the seed, cache, audit | `data-persistence.md` | «Database schema», «Reference data is seeded», «Reuse is proved, and data access has one home», «Caching» |
| Security: sign-in, permissions, secrets | `security-permissions.md` | «The authority split», «The screen offers exactly what the server accepts», «Settings» |
| Messaging and outside systems: events, real time, calls between services, third parties | `messaging-integration.md` | «Real-time, background jobs, search and messaging», «No simulation in the code», «An integration and its mock move together» |
| Client code: folders, server calls, forms, labels, styles | `frontend.md` | «Reuse is proved, and data access has one home», «Support matrix and accessibility» |
| Observability: logs, the trace id, metrics, health | `observability.md` | «Technical logs and business audit are two things» |
| Background jobs | `background-jobs.md` | «Real-time, background jobs, search and messaging», «A request happens more than once» |
| Deployment and configuration | `deploy-config.md` | «Built once, configured per environment» |
| Tests: test projects, guard checks, the review list | `testing.md` | «Code quality standard», «The service graph» |

### Index

The project's files, one row each. Empty until the project writes its first.

| Area | File | Articles | Sections it applies |
|---|---|---|---|

## How a rule here is cited

- A rule of an area file: `rule N.M`; in a code comment, `Code rule N.M`, so a search finds every place that relies on it.
- A section of an area file: the file and the section's heading, `errors.md «<heading>»`. Never by a section-sign number: the kit's text check (`tests/engine/test_kit_text.py`) fails on the section sign in any file under `.factory/rules-details/`, this folder included, so a project bringing area files that cite that way rewrites those citations to the heading form when it adds them.
- A section of `CLAUDE.md` or `code-rules.md`: by its name, as `CLAUDE.md` says; never by a number.

## When the code and a rule disagree

Which rule is intended when two rules disagree is `CLAUDE.md` «When rules conflict…». When a rule and the **code**
disagree, never silently follow either side: decide which of three cases it is and act as the table says.

| Case | How you know | What you do |
|---|---|---|
| **The rule's text is wrong** | The code is intended: it is the area's reference file, a test holds it, or a written decision describes it | Correct the text in the current change when it is in the area the change touches, with every copy of it. A wrong text outside that area, found in passing, is registered (`CLAUDE.md` «Every task is registered first») |
| **The code is wrong** | A rule that is still intended is broken, and no evidence of an exception exists | Never change the rule to match the code. If the fix is the task, fix it with a test that failed before; otherwise it is a finding, registered |
| **An approved exception** | Written evidence exists: a numbered decision in a design document the project keeps, an exemption with its reason in the test that enforces the rule, a row of Project values: Accepted risks, or a code comment that cites one of these | Keep the code. Write the exception, with its evidence, into the rule it departs from, so nobody "fixes" it. Without such evidence it is not an exception: treat it as a defect |

When you cannot tell which case it is, stop and ask the lead.
