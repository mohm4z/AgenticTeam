"""T4, steps 1–4: the BA files the Feature and its story in Boards, then records the business owner's answers.

  python intake.py file      step 2–3: search first; create the Feature (New, the brief) and its story (New, the acceptance
                             with its open points), the story under the Feature
  python intake.py clarify   step 4: each answer a comment on the story by the business owner (played); the BA replaces every
                             marker with a dated question and answer, puts the answered acceptance in, and moves both to Ready
  python intake.py show      the two items' state, markers left and comments

Every text is checked before it leaves (a secret, or a word the prompt guard blocks: line numbers only, never the text).
The ids are kept in intake/ids.json; running a step again finds its items instead of making new ones.
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PILOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PILOT, "t0"))
sys.path.insert(0, os.path.join(PILOT, "factory", "plugins", "factory-core", "lib"))
import azdo  # noqa: E402
from factory import secrets_scan  # noqa: E402

GUARD_DIR = r"F:/ZatProj/ClaudeCode/Bayan/Bayan/tools/prompt-guard"   # its matcher only; the word list is never printed
INTAKE = os.path.join(HERE, "intake")
IDS = os.path.join(INTAKE, "ids.json")
MARKER = re.compile(r"^- \[NEEDS CLARIFICATION: (?P<q>[^\]]+)\].*$", re.M)


def call(method, path, ok=(200, 201), **kw):
    status, body = azdo.call(method, path, **kw)
    if status not in ok:
        raise SystemExit(f"{method} {path.split('?')[0]}: HTTP {status} {(body or {}).get('message', '')[:300]}")
    return body


def read(name):
    with open(os.path.join(INTAKE, name), encoding="utf-8") as f:
        return f.read()


def checked(label, text):
    sys.path.insert(0, GUARD_DIR)
    import prompt_guard
    words = prompt_guard.load_word_list()
    found = secrets_scan.find_secret(text)
    lines = [i for i, line in enumerate(text.splitlines(), 1) if prompt_guard.words_in(line, words)]
    if found or lines:
        raise SystemExit(f"refused to send {label}: {found or ''} {('a blocked word on lines %s' % lines[:10]) if lines else ''}")
    return text


def to_html(md, skip_title=True):
    out, in_list = [], False
    for line in md.splitlines():
        if skip_title and line.startswith("# "):
            continue
        if line.startswith("- "):
            if not in_list:
                out.append("<ul>"); in_list = True
            out.append("<li>%s</li>" % html.escape(line[2:]))
            continue
        if in_list:
            out.append("</ul>"); in_list = False
        if line.startswith("## "):
            out.append("<h3>%s</h3>" % html.escape(line[3:]))
        elif line.strip():
            out.append("<p>%s</p>" % html.escape(line))
    if in_list:
        out.append("</ul>")
    return "".join(out)


def gherkin_html(text):
    return "<pre>%s</pre>" % html.escape(text)


def title_of(md):
    return md.splitlines()[0].lstrip("# ").strip()


def find(kind, title):
    q = ("SELECT [System.Id] FROM WorkItems WHERE [System.TeamProject] = @project AND [System.WorkItemType] = '%s' "
         "AND [System.Title] = '%s' AND [System.State] <> 'Removed'" % (kind, title.replace("'", "''")))
    hits = call("POST", "wit/wiql", body={"query": q})["workItems"]
    return [h["id"] for h in hits]


def ops(fields, relations=()):
    return [{"op": "add", "path": "/fields/" + k, "value": v} for k, v in fields.items()] + \
           [{"op": "add", "path": "/relations/-", "value": r} for r in relations]


def load_ids():
    return json.load(open(IDS, encoding="utf-8")) if os.path.exists(IDS) else {}


def save_ids(ids):
    with open(IDS, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ids, f, indent=1)


def file_items():
    ids = load_ids()
    feature_md, story_md = read("feature.md"), read("story.md")
    acceptance = read("acceptance-v1.feature")
    for label, text in (("the Feature", feature_md), ("the story", story_md), ("the acceptance", acceptance)):
        checked(label, text)
    ftitle, stitle = title_of(feature_md), title_of(story_md)
    found = find("Feature", ftitle)                                   # step 2: the BA searches Boards first
    if found:
        ids["feature"] = found[0]
        print(f"Feature {found[0]} exists: reused")
    else:
        made = call("POST", "wit/workitems/$Feature", body=ops({"System.Title": ftitle, "System.Description": to_html(feature_md)}))
        ids["feature"] = made["id"]
        print(f"Feature {made['id']} created (New)")
    found = find("User Story", stitle)
    if found:
        ids["story"] = found[0]
        print(f"story {found[0]} exists: reused")
    else:
        parent = call("GET", f"wit/workitems/{ids['feature']}")["url"]
        made = call("POST", "wit/workitems/$User%20Story", body=ops(
            {"System.Title": stitle, "System.Description": to_html(story_md),
             "Microsoft.VSTS.Common.AcceptanceCriteria": gherkin_html(acceptance)},
            [{"rel": "System.LinkTypes.Hierarchy-Reverse", "url": parent}]))
        ids["story"] = made["id"]
        print(f"story {made['id']} created (New) under Feature {ids['feature']}, "
              f"{len(MARKER.findall(story_md))} open points, {acceptance.count('Scenario:')} scenarios")
    save_ids(ids)


def clarify():
    ids = load_ids()
    answers = json.loads(read("answers.json"))
    story_md = read("story.md")
    questions = [m.group("q") for m in MARKER.finditer(story_md)]
    if [a["q"] for a in answers["answers"]] != questions:
        raise SystemExit("the answers do not match the story's open points one for one")
    have = call("GET", f"wit/workItems/{ids['story']}/comments", version="7.1-preview.4")["comments"]
    posted = {re.sub(r"<[^>]+>", "", c["text"]) for c in have}
    for a in answers["answers"]:                                      # each answer by the business owner, on the story
        text = checked("an answer", f"{answers['role']}, {answers['date']}: {a['q']} → {a['a']}")
        if html.escape(text) not in posted and text not in posted:
            call("POST", f"wit/workItems/{ids['story']}/comments", version="7.1-preview.4", body={"text": html.escape(text)})
    answered = story_md
    for a in answers["answers"]:                                      # the BA replaces each marker with the dated Q and A
        answered = re.sub(r"^- \[NEEDS CLARIFICATION: %s\].*$" % re.escape(a["q"]),
                          lambda m: f"- {answers['date']} · {a['q']} → {a['a']} ({answers['role']})", answered, flags=re.M)
    answered = answered.replace("## Open points", "## Clarifications")
    acceptance = read("acceptance-v2.feature")
    if "NEEDS CLARIFICATION" in answered + acceptance:
        raise SystemExit("a marker is left: the story stays New")
    checked("the answered story", answered); checked("the answered acceptance", acceptance)
    story = call("GET", f"wit/workitems/{ids['story']}")
    call("PATCH", f"wit/workitems/{ids['story']}", body=[{"op": "test", "path": "/rev", "value": story["rev"]}] + ops(
        {"System.Description": to_html(answered), "Microsoft.VSTS.Common.AcceptanceCriteria": gherkin_html(acceptance),
         "System.State": "Ready"}))
    feature = call("GET", f"wit/workitems/{ids['feature']}")
    call("PATCH", f"wit/workitems/{ids['feature']}", body=[{"op": "test", "path": "/rev", "value": feature["rev"]}] + ops(
        {"Microsoft.VSTS.Common.Priority": answers["priority"], "System.State": "Ready"}))
    print(f"story {ids['story']}: {len(answers['answers'])} answers as comments, no marker left, "
          f"{acceptance.count('Scenario:')} scenarios, Ready; Feature {ids['feature']}: priority {answers['priority']}, Ready")


def show():
    ids = load_ids()
    for k in ("feature", "story"):
        f = call("GET", f"wit/workitems/{ids[k]}?$expand=relations")
        fl = f["fields"]
        text = (fl.get("System.Description") or "") + (fl.get("Microsoft.VSTS.Common.AcceptanceCriteria") or "")
        comments = call("GET", f"wit/workItems/{ids[k]}/comments", version="7.1-preview.4")["totalCount"]
        parent = [r["url"].rsplit("/", 1)[1] for r in f.get("relations") or [] if r["rel"] == "System.LinkTypes.Hierarchy-Reverse"]
        print(f"{k} {ids[k]}: {fl['System.WorkItemType']}, {fl['System.State']}, priority {fl.get('Microsoft.VSTS.Common.Priority')}, "
              f"markers {text.count('NEEDS CLARIFICATION')}, comments {comments}, parent {parent or '-'}")


if __name__ == "__main__":
    {"file": file_items, "clarify": clarify, "show": show}.get((sys.argv[1:] or [""])[0], lambda: sys.exit(__doc__))()
