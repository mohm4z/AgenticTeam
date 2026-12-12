"""The evidence-report shape every hand-off to people uses, and the versioned schemas of machine artifacts."""
import json
import re

SECTIONS = ["RESULT", "SCOPE", "REUSE", "CLEANUP", "TESTS", "MODELS", "UNVERIFIED", "RISKS"]

ARTIFACT_SCHEMAS = {
    ("verify", 1): {"tree": str, "base": str, "factory_release": str, "commands": list, "counts": dict, "selection": dict},
    ("review-findings", 1): {"item": int, "revision": str, "findings": list},
    ("hunt-journal", 1): {"item": int, "revision": str, "hunters": list, "findings": list, "digest": str},
    ("publication-record", 1): {"item": int, "generation": int, "branch": str, "head": str, "tree": str, "verify_digest": str},
    ("build-manifest", 1): {"version": str, "commit": str, "tree": str, "artifacts": list, "full_suite_run": str},
}


def missing_sections(text):
    """The report sections absent from the text (each section is a line starting with its name)."""
    found = set()
    for line in text.splitlines():
        m = re.match(r"^\s*(?:#+\s*|\*\*)?([A-Z]+)\b", line)
        if m and m.group(1) in SECTIONS:
            found.add(m.group(1))
    return [s for s in SECTIONS if s not in found]


def find_artifact(text):
    """The first JSON object in the text that has an artifact_type, or None."""
    for m in re.finditer(r"\{", text):
        depth = 0
        for j in range(m.start(), len(text)):
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
                if depth == 0:
                    try:
                        obj = json.loads(text[m.start():j + 1])
                    except ValueError:
                        break
                    if isinstance(obj, dict) and "artifact_type" in obj:
                        return obj
                    break
    return None


def schema_errors(obj):
    key = (obj.get("artifact_type"), obj.get("schema_version", 1))
    schema = ARTIFACT_SCHEMAS.get(key)
    if schema is None:
        return ["unknown artifact type %s version %s" % key]
    errs = []
    for field, typ in schema.items():
        if field not in obj:
            errs.append("missing %s" % field)
        elif not isinstance(obj[field], typ) or (typ is int and isinstance(obj[field], bool)):
            errs.append("%s is not %s" % (field, typ.__name__))
    return errs
