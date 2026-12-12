"""verify_answer.py <answer file> <schema file> <out base> [small] — the verify stage's check of Codex Sol's answer (Azure 2001).
verify-sol.sh runs it on the answer Codex wrote (verify/sol-answer-r<k>.md) with verify-verdict.schema.json, the copy of lane-run.js's
VERDICT, and <lane>/logs/verify-r<k> as <out base>. It takes the last JSON object of the answer — the verifier's final message is one
object, but a model may say something before it — and checks it against the schema: every required key present with its type, each
enum kept, no top-level key the schema does not name. «state» is the run's own key, the state line the job fills in, so it is left out
of the schema for the verifier: an answer that carries it is refused like any other key the schema does not name. A number is never
a boolean. On success it writes <out base>.json (the object; with «small», plus «standing»: true when
any discrepancy is blocking, whatever the verdict — the key lane_state.py reads to end a small run's round) and <out base>.md (Codex's whole answer), and
prints one line «VERDICT <verdict> discrepancies=<n> blocking=<b>», exit 0. Any failure writes neither file and exits 1 with one line
naming it; a wrong call is its usage line, exit 2. It reads no setting and reaches nothing.
"""
import json
import os
import sys

RUN_KEYS = ("state",)   # the keys the run fills in itself, never the verifier
TYPES = {"object": dict, "array": list, "string": str, "number": (int, float), "boolean": bool}


class Refused(Exception):
    """The answer is not a verdict; its message is the one line said."""


def last_object(text):
    """The last top-level JSON object in the text, or None: each «{» is tried in turn, and an object found is stepped over whole."""
    decoder, found, i = json.JSONDecoder(), None, text.find("{")
    while i != -1:
        try:
            value, end = decoder.raw_decode(text, i)
        except ValueError:
            i = text.find("{", i + 1)
            continue
        if isinstance(value, dict):
            found = value
        i = text.find("{", end)
    return found


def of_type(value, kind):
    """Whether the value is of the schema's type: a boolean is no number."""
    if kind in ("number", "object", "array", "string") and isinstance(value, bool):
        return False
    return isinstance(value, TYPES[kind])


def check(value, schema, where, top=False):
    """Refused at the first place the value does not keep the schema."""
    kind = schema.get("type")
    if kind and not of_type(value, kind):
        raise Refused(f"{where} is not of type {kind}")
    if "enum" in schema and value not in schema["enum"]:
        raise Refused(f"{where} is {json.dumps(value)}, not one of {', '.join(schema['enum'])}")
    if kind == "object":
        properties = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                raise Refused(f"{where} has no «{key}»")
        if top:
            extra = sorted(key for key in value if key not in properties)
            if extra:
                raise Refused(f"{where} has a key the schema does not name: «{extra[0]}»")
        for key, rule in properties.items():
            if key in value:
                check(value[key], rule, f"{where}.{key}")
    if kind == "array" and "items" in schema:
        for index, item in enumerate(value):
            check(item, schema["items"], f"{where}[{index}]")


def for_verifier(schema):
    """The schema without the run's own keys."""
    return {**schema, "properties": {k: v for k, v in schema["properties"].items() if k not in RUN_KEYS},
            "required": [k for k in schema["required"] if k not in RUN_KEYS]}


def main(argv):
    if len(argv) not in (4, 5) or (len(argv) == 5 and argv[4] != "small"):
        print("usage: verify_answer.py <answer file> <schema file> <out base> [small]")
        return 2
    answer_file, schema_file, base = argv[1], argv[2], argv[3]
    small = len(argv) == 5
    try:
        try:
            with open(answer_file, encoding="utf-8") as stream:
                text = stream.read()
        except (OSError, UnicodeDecodeError) as error:
            raise Refused(f"the answer could not be read: {error.__class__.__name__}")
        try:
            with open(schema_file, encoding="utf-8") as stream:
                schema = for_verifier(json.load(stream))
        except (OSError, ValueError, KeyError, TypeError) as error:
            raise Refused(f"the schema could not be read: {error.__class__.__name__}")
        verdict = last_object(text)
        if verdict is None:
            raise Refused("the answer holds no JSON object")
        check(verdict, schema, "the answer", top=True)
        blocking = sum(1 for item in verdict["discrepancies"] if item["severity"] == "blocking")
        if small:
            verdict["standing"] = blocking > 0
        try:
            with open(base + ".json", "w", encoding="utf-8", newline="\n") as stream:
                json.dump(verdict, stream, ensure_ascii=False)
            with open(base + ".md", "w", encoding="utf-8", newline="") as stream:
                stream.write(text)
        except OSError as error:
            for leftover in (base + ".json", base + ".md"):
                if os.path.exists(leftover):
                    os.remove(leftover)
            raise Refused(f"the verdict could not be written: {error.__class__.__name__}")
    except Refused as refused:
        print(f"refused: {refused}")
        return 1
    print(f"VERDICT {verdict['verdict']} discrepancies={len(verdict['discrepancies'])} blocking={blocking}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
