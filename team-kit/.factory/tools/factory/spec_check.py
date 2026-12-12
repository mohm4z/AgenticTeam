"""spec-check: a lane spec is complete before any code starts.

Required sections, no open clarification marker, every acceptance criterion with at least one Gherkin scenario tagged with its id
and every scenario tagged with a known criterion, the item's paths listed and none protected, the non-goals stated, the reuse
search named, and a fail-first test named for a defect.
"""
import re

from . import paths as P
from .policy import PROTECTED

SECTIONS = ["Story", "Acceptance", "Scenarios", "Paths", "Non-goals", "Reuse", "Tests", "Risks"]


def check(text, kind="story"):
    """The list of problems; empty when the spec passes."""
    problems = []
    heads = {m.group(1).strip().lower(): m.start() for m in re.finditer(r"^##\s+(.+?)\s*$", text, re.M)}
    for s in SECTIONS:
        if s.lower() not in heads:
            problems.append("missing section: %s" % s)
    if "[NEEDS CLARIFICATION" in text:
        problems.append("an open [NEEDS CLARIFICATION] marker remains")
    body = lambda name: _section(text, name)
    story = body("Story")
    if story and not re.search(r"\d{4}-\d{2}-\d{2}", story):
        problems.append("the Story section does not say the date it was read")
    acs = set(re.findall(r"\bAC-(\d+)\b", body("Acceptance")))
    if not acs and "acceptance" in heads:
        problems.append("no acceptance criterion (AC-n) listed")
    tagged = {}
    for m in re.finditer(r"((?:@AC-\d+\s*)+)\s*\n\s*Scenario(?: Outline)?:\s*(.+)", body("Scenarios")):
        for ac in re.findall(r"AC-(\d+)", m.group(1)):
            tagged.setdefault(ac, []).append(m.group(2).strip())
    untagged = len(re.findall(r"^\s*Scenario(?: Outline)?:", body("Scenarios"), re.M)) - sum(
        1 for _ in re.finditer(r"((?:@AC-\d+\s*)+)\s*\n\s*Scenario", body("Scenarios")))
    if untagged > 0:
        problems.append("%d scenario(s) carry no @AC tag" % untagged)
    for ac in sorted(acs, key=int):
        if ac not in tagged:
            problems.append("AC-%s has no scenario" % ac)
    for ac in sorted(set(tagged) - acs, key=int):
        problems.append("a scenario names AC-%s, which the Acceptance section does not list" % ac)
    globs = [l.strip().lstrip("-* ").strip("`") for l in body("Paths").splitlines() if l.strip().startswith(("-", "*"))]
    if not globs and "paths" in heads:
        problems.append("no path listed")
    for g in globs:
        probe = g.replace("**", "x").replace("*", "x")
        if P.matches(probe, PROTECTED):
            problems.append("a listed path is protected: %s" % g)
    if "non-goals" in heads and not body("Non-goals").strip():
        problems.append("the Non-goals section is empty (write 'none' if there are none)")
    if "reuse" in heads and not re.search(r"(?i)searched|search", body("Reuse")):
        problems.append("the Reuse section does not name what was searched")
    if kind == "defect" and not re.search(r"(?i)fail[- ]first|fails first|failing first", body("Tests")):
        problems.append("a defect's spec names no fail-first test")
    return problems


def paths_of(text):
    return [l.strip().lstrip("-* ").strip("`") for l in _section(text, "Paths").splitlines() if l.strip().startswith(("-", "*"))]


def _section(text, name):
    m = re.search(r"^##\s+%s\s*$(.*?)(?=^##\s|\Z)" % re.escape(name), text, re.M | re.S | re.I)
    return m.group(1) if m else ""
