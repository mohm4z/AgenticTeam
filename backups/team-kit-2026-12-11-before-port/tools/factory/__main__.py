"""The factory CLI. Person's commands: claim, release, reassign, publish, launch, stop, push, open-pr, complete, deploy-gate;
the lead-only cycle's one-command steps: request, start, open, finish, merge; and doctor (is this PC ready).
Agent-allowed commands: verify, evidence, test-select, scope-check, spec-check, migration-gate.
Protected-pipeline commands (refused anywhere else): gate-publish, gate-complete."""
import argparse
import json
import os
import sys

from . import binding as BND
from . import boards as B
from . import claims, cycle, gatekeeper, gates, gitutil, launcher, prprep, publish, selection, spec_check, verify

PCS_ROOT_ENV = "FACTORY_PCS"


def _pcs(a):
    return a.pcs or os.environ.get(PCS_ROOT_ENV) or os.path.join(os.getcwd(), "pcs")


def _print(obj):
    print(json.dumps(obj, indent=1, ensure_ascii=False))


def main(argv=None):
    p = argparse.ArgumentParser(prog="factory")
    p.add_argument("--boards", default=os.environ.get("FACTORY_BOARDS", "azure"))
    p.add_argument("--pcs", default=None)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("claim", "release"):
        s = sub.add_parser(name); s.add_argument("item", type=int); s.add_argument("--pc", required=True)
    s = sub.add_parser("reassign"); s.add_argument("item", type=int); s.add_argument("--to", required=True)
    s = sub.add_parser("publish"); s.add_argument("split"); s.add_argument("--dry-run", action="store_true"); s.add_argument("--recorded")
    s = sub.add_parser("request", help="the lead files a hand-written request; again with --spec once it is clarified")
    s.add_argument("text"); s.add_argument("--title"); s.add_argument("--spec"); s.add_argument("--type", default="User Story")
    s.add_argument("--iteration"); s.add_argument("--area")
    s = sub.add_parser("start", help="a developer claims a task and prepares its worktree; factory open runs its session")
    s.add_argument("item", type=int); s.add_argument("--pc", required=True); s.add_argument("--repo", required=True)
    s.add_argument("--profile", default="coder"); s.add_argument("--base", default="origin/main"); s.add_argument("--feature", default="F")
    sub.add_parser("doctor", help="is this PC ready? one line per check, with the fix; never prints a token")
    s = sub.add_parser("open", help="run the task's bound Claude session in this terminal")
    s.add_argument("item", type=int); s.add_argument("--pc", required=True)
    s = sub.add_parser("finish", help="verify, push and open the PR, refused without the report")
    s.add_argument("item", type=int); s.add_argument("--pc", required=True)
    s = sub.add_parser("merge", help="the lead approves and the completer merges; the PR's items are marked landed")
    s.add_argument("pr", type=int); s.add_argument("--no-wait", action="store_true")
    s = sub.add_parser("launch"); s.add_argument("item", type=int); s.add_argument("--pc", required=True)
    s.add_argument("--profile", default="coder"); s.add_argument("--repo", required=True); s.add_argument("--base", default="origin/main")
    s.add_argument("--feature", default="F"); s.add_argument("--dry-run", action="store_true"); s.add_argument("--auto-allow", action="store_true")
    s = sub.add_parser("stop"); s.add_argument("item", type=int); s.add_argument("--pc", required=True)
    s = sub.add_parser("watch"); s.add_argument("item", type=int); s.add_argument("--pc", required=True)
    s = sub.add_parser("push"); s.add_argument("item", type=int); s.add_argument("--pc", required=True)
    s = sub.add_parser("open-pr"); s.add_argument("item", type=int); s.add_argument("--pc", required=True)
    s = sub.add_parser("complete"); s.add_argument("pr", type=int)
    s = sub.add_parser("gate-publish"); s.add_argument("--pr", type=int, required=True); s.add_argument("--stage")
    s.add_argument("--post", action="store_true")
    s = sub.add_parser("gate-complete"); s.add_argument("--pr", type=int, required=True)
    s = sub.add_parser("verify"); s.add_argument("--base", required=True); s.add_argument("--worktree", default=".")
    s = sub.add_parser("evidence"); s.add_argument("--worktree", default=".")
    s = sub.add_parser("test-select"); s.add_argument("--base", required=True); s.add_argument("--worktree", default=".")
    s = sub.add_parser("scope-check"); s.add_argument("--base", required=True); s.add_argument("--worktree", default=".")
    s.add_argument("--paths", nargs="*")
    s = sub.add_parser("spec-check"); s.add_argument("spec"); s.add_argument("--kind", default="story", choices=["story", "defect"])
    s = sub.add_parser("migration-gate"); s.add_argument("--base", required=True); s.add_argument("--worktree", default=".")
    s = sub.add_parser("pr-prep"); s.add_argument("item", type=int); s.add_argument("--title", required=True); s.add_argument("--worktree", default=".")
    s = sub.add_parser("deploy-gate"); s.add_argument("manifest"); s.add_argument("--env", required=True); s.add_argument("--receipts", required=True)
    s.add_argument("--artifacts"); s.add_argument("--mode", default="deploy"); s.add_argument("--authorization"); s.add_argument("--change-record")
    s.add_argument("--receipt", action="store_true", help="write the cutover receipt instead of checking")
    a = p.parse_args(argv)

    try:
        if a.cmd in ("claim", "release", "reassign", "publish"):
            boards = B.open_boards(a.boards)
            if a.cmd == "claim":
                _print(claims.claim(boards, a.item, a.pc, record_dir=os.path.join(launcher.pc_dir(_pcs(a), a.pc), "claims")))
            elif a.cmd == "release":
                _print(claims.release(boards, a.item, a.pc, record_dir=os.path.join(launcher.pc_dir(_pcs(a), a.pc), "claims")))
            elif a.cmd == "reassign":
                _print(claims.reassign(boards, a.item, a.to, record_dir=os.path.join(launcher.pc_dir(_pcs(a), a.to), "claims")))
            else:
                split = publish.load_split(a.split)
                recorded = json.load(open(a.recorded, encoding="utf-8")) if a.recorded else None
                _print(publish.publish(boards, split, recorded, dry_run=a.dry_run))
        elif a.cmd == "request":
            _print(cycle.file_request(B.open_boards(a.boards), a.text, a.title, a.spec, a.type, a.iteration, a.area))
        elif a.cmd == "start":
            _print(cycle.start(B.open_boards(a.boards), a.item, a.pc, _pcs(a), a.repo, a.boards, a.profile, a.base, a.feature))
        elif a.cmd == "doctor":
            from . import doctor
            return doctor.main()
        elif a.cmd == "open":
            return cycle.open_session(os.path.join(launcher.pc_dir(_pcs(a), a.pc), "bindings", "%d.json" % a.item))
        elif a.cmd == "finish":
            bpath = os.path.join(launcher.pc_dir(_pcs(a), a.pc), "bindings", "%d.json" % a.item)
            _print(cycle.finish(bpath, gatekeeper.AzureApi(), B.open_boards(BND.load(bpath)["boards"])))
        elif a.cmd == "merge":
            _print(cycle.merge(gatekeeper.AzureApi(), B.open_boards(a.boards), a.pr, wait=not a.no_wait))
        elif a.cmd == "launch":
            _print(launcher.launch(a.item, a.pc, a.profile, _pcs(a), a.repo, a.boards, base=a.base, feature=a.feature,
                                   dry_run=a.dry_run, auto_allow=a.auto_allow))
        elif a.cmd in ("stop", "watch", "push"):
            bpath = os.path.join(launcher.pc_dir(_pcs(a), a.pc), "bindings", "%d.json" % a.item)
            fn = {"stop": launcher.stop, "watch": launcher.watch_once, "push": launcher.push}[a.cmd]
            _print({a.cmd: fn(bpath)})
        elif a.cmd == "open-pr":
            bpath = os.path.join(launcher.pc_dir(_pcs(a), a.pc), "bindings", "%d.json" % a.item)
            b = BND.load(bpath)
            with open(os.path.join(b["state_dir"], "publication-record.json"), encoding="utf-8") as f:
                record = json.load(f)
            _print(gatekeeper.open_pr(gatekeeper.AzureApi(), b, record, B.open_boards(b["boards"])))
        elif a.cmd == "complete":
            _print(gatekeeper.request_completion(gatekeeper.AzureApi(), a.pr))
        elif a.cmd in ("gate-publish", "gate-complete"):
            gatekeeper.check_pipeline("publisher" if a.cmd == "gate-publish" else "completer")
            run_url = "%s%s/_build/results?buildId=%s" % (os.environ["SYSTEM_COLLECTIONURI"], os.environ["SYSTEM_TEAMPROJECT"],
                                                          os.environ["BUILD_BUILDID"])
            api = gatekeeper.AzureApi()
            if a.cmd == "gate-publish":
                _print(gatekeeper.publish(api, a.pr, os.environ.get("FACTORY_BUNDLE", ""), run_url, stage_dir=a.stage, post=a.post))
            else:
                _print(gatekeeper.complete(api, a.pr, run_url))
        elif a.cmd == "verify":
            ev = verify.run(os.path.abspath(a.worktree), a.base)
            print(verify.tests_section(ev))
            return 0 if ev["ok"] else 1
        elif a.cmd == "evidence":
            with open(os.path.join(a.worktree, ".verify", "evidence.json"), encoding="utf-8") as f:
                print(verify.tests_section(json.load(f)))
        elif a.cmd == "test-select":
            _print(selection.select(gitutil.changed_files(a.worktree, a.base), selection.load_config(a.worktree)))
        elif a.cmd == "scope-check":
            b = BND.load()
            allowed = a.paths or (b or {}).get("paths") or []
            from .policy import PROTECTED
            outside, prot = selection.scope(gitutil.changed_files(a.worktree, a.base), allowed, PROTECTED)
            _print({"outside": outside, "protected": prot})
            return 1 if outside or prot else 0
        elif a.cmd == "spec-check":
            with open(a.spec, encoding="utf-8") as f:
                problems = spec_check.check(f.read(), a.kind)
            _print({"problems": problems})
            return 1 if problems else 0
        elif a.cmd == "migration-gate":
            cfg = selection.load_config(a.worktree)
            man_path = os.path.join(a.worktree, cfg["data"]["manifest"])
            man = json.load(open(man_path, encoding="utf-8")) if os.path.exists(man_path) else None
            problems = gates.migration_gate(gitutil.changed_files(a.worktree, a.base), cfg["data"], man)
            _print({"problems": problems})
            return 1 if problems else 0
        elif a.cmd == "pr-prep":
            _print(prprep.prepare_from_worktree(a.item, a.title, a.worktree))
        elif a.cmd == "deploy-gate":
            if a.receipt:
                _print(gates.write_receipt(a.manifest, a.env, a.receipts, mode=a.mode, change_record=a.change_record))
                return 0
            auth = json.load(open(a.authorization, encoding="utf-8")) if a.authorization else None
            problems = gates.deploy_check(a.manifest, a.env, a.receipts, a.artifacts, a.mode, auth, a.change_record)
            _print({"problems": problems})
            return 1 if problems else 0
    except (claims.ClaimRefused, B.Conflict, B.Unreadable, publish.PublishRefused, launcher.LaunchRefused, prprep.PrepRefused,
            gatekeeper.Refused, cycle.Refused) as e:
        print("refused: %s" % e, file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
