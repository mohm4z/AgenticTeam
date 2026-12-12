"""T3's configuration of the sandbox, written once: configure.py applies it and check_config.py reads it back against it.

Each value cites the plan's rule it holds (BRANCHES, ENVS and the steps of the factory's model), or the yes that changed it:
- PR self-approval in the sandbox only (Mohammad, 2026-12-10, TRIAL-PLAN §9 item 4): hides the non-author-reviewer check.
- Deployment approval by the run's own requester in the sandbox only (Mohammad, 2026-12-10, §9 item 4): hides the
  "approver is not the requester" check.
"""

PROCESS = {
    "name": "Factory Pilot",
    "parent": "Agile",
    "description": "The agentic factory trial's process: Agile with the claim fields and the Ready state.",
}

# The fields the factory reads and writes (factory/boards.py, claims.py, publish.py).
FIELDS = [
    {"referenceName": "Custom.FactoryClaimPC", "name": "Factory claim PC", "type": "string",
     "description": "The PC holding the claim; empty when unclaimed (factory claim, release, reassign)."},
    {"referenceName": "Custom.FactoryClaimGeneration", "name": "Factory claim generation", "type": "integer",
     "description": "Incremented by every claim, release and reassign; a session bound to an older one stops."},
    {"referenceName": "Custom.FactoryKey", "name": "Factory key", "type": "string",
     "description": "The task's key in its feature's split (factory publish)."},
    {"referenceName": "Custom.FactoryPaths", "name": "Factory paths", "type": "plainText",
     "description": "The paths the task may change, one per line (factory publish, scope-check)."},
    {"referenceName": "Custom.FactoryOpenPR", "name": "Factory open PR", "type": "string",
     "description": "The task's open pull request id, set by the protected publisher."},
    {"referenceName": "Custom.FactoryLanded", "name": "Factory landed", "type": "string",
     "description": "The squash commit that landed the task, set by the protected completer."},
]
FIELD_TYPES = ["User Story", "Task", "Bug", "Feature"]   # the claimable kinds, and the Feature for its Ready (step 4)
READY_STATE = {"name": "Ready", "stateCategory": "Proposed", "color": "5688E0"}   # "My Ready items"; a reverted task returns to Ready

ITERATIONS = [
    {"name": "Sprint 07", "startDate": "2026-12-13T00:00:00Z", "finishDate": "2026-12-24T00:00:00Z"},
    {"name": "Sprint 08", "startDate": "2026-12-27T00:00:00Z", "finishDate": "2027-01-07T00:00:00Z"},
]

REPOS = ["orders", "factory"]
PRODUCT_REPO = "orders"
VALIDATION_PIPELINE = "orders-ci"

# BRANCHES: main exact; sprint/NN, release/X.Y and patch/X.Y.Z by prefix, each with the same protection.
PROTECTED_REFS = [("refs/heads/main", "exact"), ("refs/heads/sprint/", "prefix"),
                  ("refs/heads/release/", "prefix"), ("refs/heads/patch/", "prefix")]

# Path owners on protected paths (BRANCHES main): the lead.
OWNED_PATHS = ["/contracts/*", "/src/Orders.Data/Migrations/*", "/pipelines/*", "/guards/*", "/tests/Orders.Guards/*",
               "/AGENTS.md", "/CLAUDE.md", "/.claude/*", "/docs/rules/*", "/factory.json"]

# The required statuses, posted only by the project's build service identity (the protected publisher and completer).
STATUSES = [("factory", "publication"), ("factory", "completion")]

POLICY_TYPES = {
    "reviewers": "fa4e907d-c16b-4a4c-9dfa-4906e5d171dd",
    "build": "0609b952-1397-4640-95ec-e00a01b2c241",
    "work_items": "40e92b44-2fe1-4dd6-b3d8-74a9c21d0c6e",
    "comments": "c6a1889d-b943-4856-b76f-9e46bb6b0df2",
    "merge_strategy": "fa4e907d-c16b-4a4c-9dfa-4916e5d171ab",
    "path_owners": "fd2167ab-b0be-447a-8ec8-39368250530e",
    "status": "cbdc66da-9728-4af8-aada-9a5a32e4a226",
}


def branch_policies(repo_id, ref, match, ids):
    """The policies of one protected ref. ids: person (the lead), build_service, validation_pipeline."""
    scope = [{"repositoryId": repo_id, "refName": ref, "matchKind": match}]
    out = [
        # requireVoteOnLastIteration off is a trial deviation (Mohammad, 2026-12-10, sandbox only): with it on, Azure does not
        # count an approval of the latest push by its own pusher, which one identity cannot get past. A real team keeps it on.
        ("reviewers", {"minimumApproverCount": 1, "creatorVoteCounts": True, "allowDownvotes": False,
                       "resetOnSourcePush": True, "requireVoteOnLastIteration": False, "resetRejectionsOnSourcePush": False,
                       "blockLastPusherVote": False, "scope": scope}),
        ("build", {"buildDefinitionId": ids["validation_pipeline"], "displayName": "PR validation",
                   "queueOnSourceUpdateOnly": False, "manualQueueOnly": False, "validDuration": 0, "scope": scope}),
        ("work_items", {"scope": scope}),
        ("comments", {"scope": scope}),
        ("merge_strategy", {"allowSquash": True, "allowNoFastForward": False, "allowRebase": False,
                            "allowRebaseMerge": False, "scope": scope}),
        ("path_owners", {"requiredReviewerIds": [ids["person"]], "minimumApproverCount": 1, "creatorVoteCounts": True,
                         "filenamePatterns": OWNED_PATHS, "message": "A protected path: the lead reviews it.",
                         "scope": scope}),
    ]
    if ids.get("statuses_ready"):
        for genre, name in STATUSES:
            out.append(("status", {"statusGenre": genre, "statusName": name, "authorId": ids["build_service"],
                                   "invalidateOnSourceUpdate": True, "policyApplicability": None, "scope": scope}))
    return out


# Repository permissions on the product repo (Git Repositories namespace). Bits: 4 contribute, 8 force push, 16 create
# branch, 32 create tag, 128 bypass policies when pushing, 16384 contribute to pull requests, 32768 bypass policies when
# completing, 1048576 bypass reviewer.
GIT_NAMESPACE = "2e9eb7ed-3c0a-47d4-87c1-0ffdd275fd87"
NO_BYPASS = 8 | 128 | 32768 | 1048576
REPO_ACES = {
    "Project Administrators": {"allow": 0, "deny": NO_BYPASS},                  # the lead keeps tag creation
    # Tags are the lead's; but with one identity the lead is also a Contributor (through the team) and a deny beats an allow,
    # so in the trial Contributors keep their default tag right (a recorded deviation) and the pipelines' identity is denied.
    "Contributors": {"allow": 0, "deny": NO_BYPASS},
    "Build Administrators": {"allow": 0, "deny": NO_BYPASS | 32},
    "Readers": {"allow": 0, "deny": NO_BYPASS | 32},
    # The gates' identity: pull request statuses here; Contribute only on the protected refs below (unset here, not denied).
    "build service": {"allow": 16384, "deny": NO_BYPASS | 16 | 32},
}

# Completing a PR needs Contribute on its target (TF401027, completer run 14 on PR 259), so the gates' identity holds it on the
# protected refs alone: main and the sprint/, release/ and patch/ folders. A push to them stays refused by their policies (no
# bypass), and the feature branches stay out of its reach.
PROTECTED_BRANCHES = ["main", "sprint/", "release/", "patch/"]
BRANCH_ACES = {"build service": {"allow": 4, "deny": 0}}


def branch_token(project_id, repo_id, branch):
    """Azure's security token for a branch or a branch folder: each path segment as UTF-16LE hex."""
    hexed = "/".join(s.encode("utf-16-le").hex() for s in branch.strip("/").split("/"))
    return f"repoV2/{project_id}/{repo_id}/refs/heads/{hexed}/"

# ENVS: six environments; one deployment at a time in each; Test takes the sprint branches, every later stage the rc tags;
# UAT, pre-production and production need an approval (the requester may approve: the yes above).
ENVIRONMENTS = [
    {"name": "Test", "branches": "refs/heads/sprint/*", "approval": False},
    {"name": "SIT", "branches": "refs/tags/v*", "approval": False},
    {"name": "QA", "branches": "refs/tags/v*", "approval": False},
    {"name": "UAT", "branches": "refs/tags/v*", "approval": True},
    {"name": "PreProd", "branches": "refs/tags/v*", "approval": True},
    {"name": "Production", "branches": "refs/tags/v*", "approval": True},
]
CHECK_TYPES = {
    "approval": {"id": "8c6f20a7-a545-4486-9777-f762fafe0d4d", "name": "Approval"},
    "lock": {"id": "2ef31ad6-baa0-403a-8b45-2cbc9b4e5563", "name": "ExclusiveLock"},
    "task": {"id": "fe1de3ee-a436-41b4-bb20-f6eb4cb879a7", "name": "Task Check"},
    "template": {"id": "4020e66e-b0f3-47e1-bc88-48f3cc59b5f3", "name": "ExtendsCheck"},
}
BRANCH_CONTROL = {"id": "86b05a0c-73e6-4f7d-b3cf-e38f3b39a75b", "name": "evaluatebranchProtection", "version": "0.0.1"}
CHECK_TIMEOUT_MINUTES = 43200

# PIPELINES: every run on the pool extends the one protected template from factory@refs/heads/main (the pool's Required template
# check), and only the named pipelines may use the pool and read the factory repo.
POOL = "TestTeamWork-pilot"
FACTORY_REPO = "factory"
GATE_PIPELINES = [("factory-publisher", "pipelines/publisher.yml"), ("factory-completer", "pipelines/completer.yml")]
REQUIRED_TEMPLATE = {"repositoryType": "git", "repositoryName": "TestTeamWork/factory", "repositoryRef": "refs/heads/main",
                     "templatePath": "pipelines/templates/protected.yml"}
GATES_READ = "orders"          # the gates read this repo's pull requests: only they are authorised on it
