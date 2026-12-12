# v3.4 static fixes of the plan: removed agents, rules as tests, the hunt, the ported hooks. Counted, all-or-nothing.
import io, os, sys
P = os.environ["PLAN_OUT"]
t = io.open(P, encoding="utf-8").read(); n0 = len(t)
R = [
 ("factory-business/    business-analyst,\n                         domain-checker skills (drafts)",
  "factory-business/    business-analyst skills (drafts,\n                         domain check, UAT scripts)"),
 ("pr-reviewer, qa-verifier, domain-checker, business-analyst, lead-assistant</td>",
  "pr-reviewer, qa-verifier, business-analyst, lead-assistant, the scout</td>"),
 ("<td>scrum-master digests, splitter formatting, researcher retrieval, summaries</td>",
  "<td>Splitter formatting, summaries and command jobs; the daily digest and the sprint metrics need no model (a scheduled factory CLI job)</td>"),
 ("factory-azdo/        splitter, scrum-master,\n                         lead-assistant, ADO MCP (read)",
  "factory-azdo/        splitter, lead-assistant,\n                         the digest job, ADO MCP (read)"),
 ("factory-research/    researcher, MS Learn MCP", "factory-research/    deep-research, MS Learn MCP"),
 ("<li><code>factory-azdo</code>: splitter, scrum-master, lead-assistant</li>",
  "<li><code>factory-azdo</code>: splitter, lead-assistant, the scheduled digest</li>"),
 ("<td>researcher (separate session), the coder, solution-architect</td>",
  "<td>deep-research (a separate session with no repository), the coder, solution-architect</td>"),
 ("CodeQL or Semgrep, architecture tests and mutation checks are added later, on a measured need.",
  "Every project rule a machine can check is a guard test from the design on (the dependency direction, one data-access home per table, the error catalogue, the response envelope, forbidden direct calls, the rules file agreeing with its detail files), run in every PR validation among the tests test-select picks. CodeQL or Semgrep and mutation checks are added later, on a measured need."),
 ("Independent critic when Claude wrote the work; on a risk-tagged PR the one independent review slot,",
  "Independent critic when Claude wrote the work, and the hunter of every task but a small one, after the coder (the pr-reviewer refutes each finding); on a risk-tagged PR the one independent review slot,"),
 ("<td>Rejects a prompt that probably contains a secret (key, token, connection string), without logging it. Flags a request that changes scope or authority.</td>",
  "<td>Rejects a prompt, or an @-mentioned file or folder in it, that probably contains a secret (key, token, connection string) or a personal record, before it leaves the PC and without logging it; standard library only, fails closed, with its own test suite (ported from a tested project guard). Flags a request that changes scope or authority.</td>"),
 ("so a new tool or MCP method fails closed instead of passing unmatched; all matching hooks run together and any deny wins.",
  "so a new tool or MCP method fails closed instead of passing unmatched, and an Agent call that names no model is refused; all matching hooks run together and any deny wins. The deny rules live in one data file per agent class with their own tests, the command splitter ported whole from a tested project guard."),
]
for i, (o, n) in enumerate(R, 1):
    c = t.count(o)
    if c != 1: sys.exit(f"#{i}: found {c}: {o[:80]!r}")
    t = t.replace(o, n)
io.open(P, "w", encoding="utf-8", newline="\n").write(t)
left = {w: t.count(w) for w in ["domain-checker", "uat-assistant", "test-case-writer", "release-assistant", "vuln-triager", "scrum-master", "researcher", "points..", "..<"]}
print("post34:", len(R), "applied", n0, "->", len(t), left)
