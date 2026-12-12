"""The protected publisher and completer, against a fake Azure: each refusal the rehearsal names, and the one pass."""
import copy
import json
import unittest

import _util  # noqa: F401  (puts the factory on the path)
from factory import boards as B
from factory import gatekeeper as G
from factory import prprep

REPO, PROJECT, PR, ITEM = "repo-1", "proj-1", 41, 1212
HEAD, OLD_HEAD, TREE = "a" * 40, "b" * 40, "c" * 40
PERSON, OTHER, SERVICE = "person-id", "someone-else", "build-service-id"
STATUS_POLICY = G.STATUS_POLICY_TYPE
REPORT = "\n".join(["RESULT: the cancel endpoint", "SCOPE: src/Orders.Api/Cancel", "REUSE: none", "CLEANUP: none",
                    "TESTS: (regenerated)", "MODELS: coder opus", "UNVERIFIED: none", "RISKS: none"]) + "\n"
EVIDENCE = {"artifact_type": "verify", "schema_version": 1, "tree": TREE, "base": "d" * 40, "factory_release": "0.1.0-pilot",
            "commands": [{"label": "server", "command": "dotnet test", "exit": 0, "counts": {"passed": 2, "failed": 0, "skipped": 0},
                          "summary_found": True}],
            "counts": {"passed": 2, "failed": 0, "skipped": 0}, "selection": {"tests": ["Orders.Api.Tests"], "client": [], "full": False},
            "changed": ["src/Orders.Api/Cancel/A.cs"], "at": "2026-12-10T00:00:00Z", "ok": True}


def bundle_parts(**record_changes):
    ev = json.dumps(EVIDENCE, indent=1).encode()
    rep = REPORT.encode()
    rec = {"artifact_type": "publication-record", "schema_version": 1, "item": ITEM, "generation": 3,
           "branch": "feature/1212-cancel-endpoint", "head": HEAD, "tree": TREE, "verify_digest": G.sha256(ev),
           "report_digest": G.sha256(rep), "factory_release": "0.1.0-pilot", "base": "d" * 40, "target": "refs/heads/sprint/07"}
    rec.update(record_changes)
    return rec, ev, rep


class FakeApi:
    """The parts of Azure DevOps the gates read and write, as plain data."""

    def __init__(self):
        rec, ev, rep = bundle_parts()
        shown = prprep.prepare(ITEM, "Cancel endpoint", REPORT, EVIDENCE, rec)
        self.prs = {PR: {"pullRequestId": PR, "status": "active", "repository": {"id": REPO, "project": {"id": PROJECT}},
                         "sourceRefName": "refs/heads/feature/1212-cancel-endpoint", "targetRefName": "refs/heads/sprint/07",
                         "lastMergeSourceCommit": {"commitId": HEAD}, "createdBy": {"id": PERSON},
                         "title": shown["title"], "description": shown["description"]}}
        self.iters = {PR: [{"id": 1, "sourceRefCommit": {"commitId": OLD_HEAD}}, {"id": 2, "sourceRefCommit": {"commitId": HEAD}}]}
        self.links = {PR: [ITEM]}
        self.items = {ITEM: {"id": ITEM, "fields": {B.FIELD_CLAIM_PC: "dev3", B.FIELD_CLAIM_GEN: 3, "System.AssignedTo": {"id": PERSON},
                                                    "System.Title": "Cancel endpoint"}}}
        self.trees = {HEAD: TREE, OLD_HEAD: "e" * 40}
        self.statuses_ = {PR: []}
        self.runs = {}
        self.evals = {PR: [
            {"status": "queued", "configuration": {"isEnabled": True, "isBlocking": True, "type": {"id": STATUS_POLICY, "displayName": "Status"},
                                                   "settings": {"statusGenre": "factory", "statusName": "publication", "authorId": SERVICE}}},
            {"status": "queued", "configuration": {"isEnabled": True, "isBlocking": True, "type": {"id": STATUS_POLICY, "displayName": "Status"},
                                                   "settings": {"statusGenre": "factory", "statusName": "completion", "authorId": SERVICE}}},
            {"status": "approved", "configuration": {"isEnabled": True, "isBlocking": True, "type": {"id": "build", "displayName": "Build"},
                                                     "settings": {}}},
            {"status": "rejected", "configuration": {"isEnabled": True, "isBlocking": False, "type": {"id": "x", "displayName": "Optional"},
                                                     "settings": {}}}]}
        self.completed = []
        self.as_identity = SERVICE

    def pr(self, pr_id):
        return copy.deepcopy(self.prs[pr_id])

    def iterations(self, repo, pr_id):
        return copy.deepcopy(self.iters[pr_id])

    def pr_work_items(self, repo, pr_id):
        return list(self.links[pr_id])

    def item(self, item_id):
        return copy.deepcopy(self.items[item_id])

    def commit_tree(self, repo, sha):
        return self.trees[sha]

    def statuses(self, repo, pr_id):
        return copy.deepcopy(self.statuses_[pr_id])

    def post_status(self, repo, pr_id, status):
        s = dict(status, id=len(self.statuses_[pr_id]) + 1, createdBy={"id": self.as_identity})
        self.statuses_[pr_id].append(s)
        ctx = (status["context"]["genre"], status["context"]["name"])
        for e in self.evals[pr_id]:
            st = e["configuration"]["settings"]
            if (st.get("statusGenre"), st.get("statusName")) == ctx and st.get("authorId") == self.as_identity:
                e["status"] = "approved" if status["state"] == "succeeded" else "rejected"
        return s

    def run(self, run_id):
        return copy.deepcopy(self.runs[run_id])

    def evaluations(self, pr):
        return copy.deepcopy(self.evals[pr["pullRequestId"]])

    def complete(self, repo, pr_id, head, message):
        self.completed.append((pr_id, head, message))
        self.prs[pr_id]["status"] = "completed"
        self.prs[pr_id]["lastMergeCommit"] = {"commitId": "f" * 40}


def publisher_env():
    return {"TF_BUILD": "True", "BUILD_DEFINITIONNAME": G.PUBLISHER, "BUILD_REPOSITORY_NAME": "orders",
            "BUILD_REPOSITORY_ID": REPO, "BUILD_SOURCEBRANCH": "refs/heads/main"}


class BundleTests(unittest.TestCase):
    def test_round_trip(self):
        rec, ev, rep = bundle_parts()
        self.assertEqual(G.read_bundle(G.make_bundle(rec, ev, rep)), (rec, ev, rep))

    def test_not_base64_or_oversized_or_incomplete_refused(self):
        rec, ev, rep = bundle_parts()
        for bad, words in (("not base64 !!", "not a bundle"),
                           (G.make_bundle(rec, b"x" * (G.MAX_BUNDLE + 10), rep), "larger than"),
                           (G.make_bundle({k: v for k, v in rec.items() if k != "target"}, ev, rep), "target")):
            with self.subTest(words=words):
                with self.assertRaises(G.Refused) as cm:
                    G.read_bundle(bad)
                self.assertIn(words, str(cm.exception))


class PipelineIdentityTests(unittest.TestCase):
    def test_only_the_named_protected_pipeline_on_main(self):
        G.check_pipeline("publisher", publisher_env())
        for change, words in (({"TF_BUILD": ""}, "not inside a pipeline run"),
                              ({"BUILD_DEFINITIONNAME": "orders-ci"}, "orders-ci"),
                              ({"BUILD_SOURCEBRANCH": "refs/heads/evil"}, "refs/heads/evil")):
            with self.subTest(change=change):
                with self.assertRaises(G.Refused) as cm:
                    G.check_pipeline("publisher", dict(publisher_env(), **change))
                self.assertIn(words, str(cm.exception))
        with self.assertRaises(G.Refused):
            G.check_pipeline("completer", publisher_env())

    def test_the_gate_names_its_own_repository_or_refuses(self):
        self.assertEqual(G.check_pipeline("publisher", publisher_env()), REPO)
        with self.assertRaises(G.Refused) as cm:
            G.check_pipeline("publisher", dict(publisher_env(), BUILD_REPOSITORY_ID=""))
        self.assertIn("repository", str(cm.exception))


class PublisherTests(unittest.TestCase):
    def setUp(self):
        self.api = FakeApi()

    def publish(self, **record_changes):
        rec, ev, rep = bundle_parts(**record_changes)
        return G.publish(self.api, PR, G.make_bundle(rec, ev, rep), "https://run/7")

    def last_status(self):
        return self.api.statuses_[PR][-1]

    def assertRefused(self, words, **record_changes):
        with self.assertRaises(G.Refused) as cm:
            self.publish(**record_changes)
        self.assertIn(words, str(cm.exception))
        self.assertEqual(self.last_status()["state"], "failed")
        self.assertEqual(self.last_status()["iterationId"], 2)

    def test_a_correct_publication_posts_the_status_on_the_current_iteration(self):
        out = self.publish()
        self.assertEqual(out["iteration"], 2)
        s = self.last_status()
        self.assertEqual((s["state"], s["context"], s["iterationId"], s["targetUrl"]),
                         ("succeeded", {"genre": "factory", "name": "publication"}, 2, "https://run/7"))

    def test_a_record_for_an_older_iteration_is_refused(self):
        self.assertRefused("current iteration", head=OLD_HEAD, tree="e" * 40)

    def test_a_record_for_another_pr_is_refused(self):
        self.assertRefused("source is", branch="feature/9-other")
        self.assertRefused("target", target="refs/heads/main")

    def test_a_pr_of_another_repository_is_refused(self):
        # a project may hold a second repository with its own factory-publisher: each gate judges only its own repository's PRs
        rec, ev, rep = bundle_parts()
        with self.assertRaises(G.Refused) as cm:
            G.publish(self.api, PR, G.make_bundle(rec, ev, rep), "https://run/7", own_repo="repo-other")
        self.assertIn("another repository", str(cm.exception))
        self.assertEqual(self.last_status()["state"], "failed")

    def test_a_moved_claim_is_refused(self):
        self.api.items[ITEM]["fields"][B.FIELD_CLAIM_GEN] = 4
        self.assertRefused("claim generation is 4")

    def test_an_author_who_is_not_the_assignee_is_refused(self):
        self.api.prs[PR]["createdBy"] = {"id": OTHER}
        self.assertRefused("Assigned To")

    def test_evidence_the_record_does_not_bind_is_refused(self):
        self.assertRefused("evidence is not the one", verify_digest="0" * 64)

    def test_evidence_made_on_another_tree_is_refused(self):
        self.api.trees[HEAD] = "9" * 40
        self.assertRefused("tree")

    def test_a_pr_linked_to_another_item_is_refused(self):
        self.api.links[PR] = [ITEM, 77]
        self.assertRefused("linked")

    def test_an_edited_description_is_refused(self):
        self.api.prs[PR]["description"] += "\nAll tests pass."
        self.assertRefused("description")


class CompleterTests(unittest.TestCase):
    def setUp(self):
        self.api = FakeApi()
        rec, ev, rep = bundle_parts()
        self.bundle = G.make_bundle(rec, ev, rep)
        G.publish(self.api, PR, self.bundle, "https://dev.azure.com/org/proj/_build/results?buildId=7")
        self.api.runs[7] = {"id": 7, "definition": {"name": G.PUBLISHER}, "result": "succeeded", "sourceBranch": "refs/heads/main",
                            "repository": {"id": REPO}, "templateParameters": {"pr": str(PR), "bundle": self.bundle}}

    def complete(self):
        return G.complete(self.api, PR, "https://run/8", sleep=lambda s: None)

    def assertRefused(self, words):
        with self.assertRaises(G.Refused) as cm:
            self.complete()
        self.assertIn(words, str(cm.exception))
        self.assertEqual(self.api.completed, [])
        self.assertEqual(self.api.prs[PR]["status"], "active")

    def test_a_published_pr_completes_with_the_published_head(self):
        out = self.complete()
        self.assertEqual(self.api.completed, [(PR, HEAD, self.api.prs[PR]["title"])])
        self.assertEqual(out["merge"], "f" * 40)
        s = self.api.statuses_[PR][-1]
        self.assertEqual((s["context"]["name"], s["state"], s["iterationId"]), ("completion", "succeeded", 2))

    def test_a_description_only_edit_on_a_green_pr_is_refused(self):
        self.api.prs[PR]["description"] = self.api.prs[PR]["description"].replace("passed", "passed (all of them)")
        self.assertRefused("description")
        self.assertEqual(self.api.statuses_[PR][-1]["state"], "failed")

    def test_a_push_after_the_publication_is_refused(self):
        self.api.prs[PR]["lastMergeSourceCommit"] = {"commitId": "9" * 40}
        self.api.iters[PR].append({"id": 3, "sourceRefCommit": {"commitId": "9" * 40}})
        self.assertRefused("no publication by the protected publisher for its current iteration 3")

    def test_auto_complete_is_refused(self):
        self.api.prs[PR]["autoCompleteSetBy"] = {"id": PERSON}
        self.assertRefused("auto-complete")

    def test_a_publication_status_from_another_identity_counts_for_nothing(self):
        self.api.statuses_[PR] = []
        self.api.as_identity = PERSON
        self.api.post_status(REPO, PR, {"state": "succeeded", "context": {"genre": "factory", "name": "publication"},
                                        "iterationId": 2, "targetUrl": "https://dev.azure.com/org/proj/_build/results?buildId=7"})
        self.api.as_identity = SERVICE
        self.assertRefused("no publication by the protected publisher")

    def test_a_publication_from_another_pipeline_or_for_another_pr_is_refused(self):
        self.api.runs[7]["definition"]["name"] = "orders-ci"
        self.assertRefused("not a successful run of the protected publisher")
        self.api.runs[7]["definition"]["name"] = G.PUBLISHER
        self.api.runs[7]["templateParameters"]["pr"] = "40"
        self.assertRefused("for PR 40")

    def test_a_publication_by_a_publisher_of_another_repository_is_refused(self):
        self.api.runs[7]["repository"] = {"id": "repo-other"}
        self.assertRefused("another repository")

    def test_the_completer_refuses_a_pr_of_another_repository(self):
        with self.assertRaises(G.Refused) as cm:
            G.complete(self.api, PR, "https://run/8", sleep=lambda s: None, own_repo="repo-other")
        self.assertIn("another repository", str(cm.exception))
        self.assertEqual(self.api.completed, [])

    def test_a_blocking_policy_not_approved_is_refused(self):
        self.api.evals[PR][2]["status"] = "rejected"
        self.assertRefused("Build is rejected")

    def test_the_merge_strategy_policy_is_read_from_its_settings_not_its_evaluation(self):
        # Azure evaluates the merge-strategy policy against the PR's pending completion options, which are empty until the
        # completer names squash, so it reads rejected on a correct PR; what counts is that the policy allows squash.
        strategy = {"status": "rejected", "configuration": {"isEnabled": True, "isBlocking": True,
                    "type": {"id": G.MERGE_STRATEGY_POLICY_TYPE, "displayName": "Require a merge strategy"},
                    "settings": {"allowSquash": True}}}
        self.api.evals[PR].append(strategy)
        self.assertEqual(G.check_completion(self.api, PR)[-1], [])
        strategy["configuration"]["settings"]["allowSquash"] = False
        self.assertRefused("does not allow a squash merge")

    def test_a_completion_azure_refuses_withdraws_the_completion_status(self):
        # T3 rehearsal, PR 259: Azure refused the merge (the gate's identity lacked a right) after factory/completion was
        # posted succeeded, and the mark stayed, so anyone allowed to complete could then merge outside the gate.
        def refuse(*args):
            raise G.Refused("completing PR %d: HTTP 403 TF401027" % PR)
        self.api.complete = refuse
        with self.assertRaises(G.Refused):
            self.complete()
        self.assertEqual(self.api.statuses_[PR][-1]["state"], "failed")
        self.assertIn("TF401027", self.api.statuses_[PR][-1]["description"])

    def test_a_completion_that_never_lands_withdraws_the_completion_status(self):
        self.api.complete = lambda *args: None                     # accepted, but the PR stays active
        with self.assertRaises(G.Refused):
            self.complete()
        self.assertEqual(self.api.statuses_[PR][-1]["state"], "failed")

    def test_a_claim_moved_after_the_publication_is_refused(self):
        self.api.items[ITEM]["fields"][B.FIELD_CLAIM_GEN] = 4
        self.assertRefused("claim generation is 4")


if __name__ == "__main__":
    unittest.main()


class PipelineChoiceTests(unittest.TestCase):
    """A project may hold several repositories, each with its own factory-publisher and factory-completer (in other folders):
    a pull request is gated by the pair that builds its own repository."""

    PIPES = [{"id": 1, "name": G.PUBLISHER, "folder": "\pilot"}, {"id": 2, "name": G.PUBLISHER, "folder": "\\"},
             {"id": 3, "name": G.COMPLETER, "folder": "\\"}, {"id": 4, "name": "factory-ci", "folder": "\\"}]
    REPOS = {1: "repo-pilot", 2: REPO, 3: REPO, 4: REPO}

    def config(self, pipe_id):
        return {"configuration": {"type": "yaml", "repository": {"id": self.REPOS[pipe_id], "type": "azureReposGit"}}}

    def test_the_pipeline_that_builds_the_prs_repository_is_chosen(self):
        self.assertEqual(G.pick_pipeline(self.PIPES, G.PUBLISHER, REPO, self.config), 2)
        self.assertEqual(G.pick_pipeline(self.PIPES, G.COMPLETER, REPO, self.config), 3)

    def test_no_pipeline_of_that_name_for_the_repository_is_refused(self):
        with self.assertRaises(G.Refused) as cm:
            G.pick_pipeline(self.PIPES, G.COMPLETER, "repo-pilot", self.config)
        self.assertIn("repo-pilot", str(cm.exception))
        with self.assertRaises(G.Refused):
            G.pick_pipeline(self.PIPES, "missing", REPO, self.config)

    def test_two_pipelines_of_that_name_for_one_repository_are_refused(self):
        repos = {**self.REPOS, 1: REPO}
        with self.assertRaises(G.Refused) as cm:
            G.pick_pipeline(self.PIPES, G.PUBLISHER, REPO, lambda i: {"configuration": {"repository": {"id": repos[i]}}})
        self.assertIn("2 pipelines", str(cm.exception))

    def test_the_person_queues_the_completer_of_the_prs_repository(self):
        api = FakeApi()
        queued = []
        api.queue = lambda name, params, repo=None: queued.append((name, params, repo)) or 9
        G.request_completion(api, PR)
        self.assertEqual(queued, [(G.COMPLETER, {"pr": str(PR)}, REPO)])
