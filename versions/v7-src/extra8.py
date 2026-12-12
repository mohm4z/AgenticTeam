"""Round-8 follow-ups the drafters left open (main session): data.js cross-area ties, the validator's tag check, the generator's permanent texts."""
import os
SRC = r"F:/ZatProj/ClaudeCode/AgenticTeam/src-v2"
S = r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/"
def patch(path, pairs, nl="\n"):
    t = open(path, encoding="utf-8").read()
    for old, new in pairs:
        c = t.count(old); assert c == 1, (os.path.basename(path), c, old[:90])
        t = t.replace(old, new)
    open(path, "w", encoding="utf-8", newline=nl).write(t); print(os.path.basename(path), "ok", len(pairs), "pairs", len(t))

patch(os.path.join(SRC, "data.js"), [
 # the receipts name their deployment number (release-artifact-db left_open 2)
 ("written once by the run and never edited: run, target prod, source d410c9e",
  "written once by the run and never edited: deployment #140, target prod, source d410c9e"),
 ("· receipt DR-0413 · health kept", "· receipt DR-0413 (deployment #144) · health kept"),
 # the rollback plan's authorization outlives the deployment window (health-incident NOTES)
 ("an incident after the release closed follows step 33. The on-call developer recommends",
  "an incident after the release closed follows step 33. CR-0412's rollback plan stays authorized until the health window closes (21:12 UTC+3), past the deployment window's end. The on-call developer recommends"),
 # the protected check covers the fix and forward-port branches too (sync-rule NOTES 2, plan-fidelity NOTES 3)
 ("and, for a feature/* or bugfix/* source, when the PR author or the latest pusher is not 1212's current Assigned To",
  "and, for a feature/*, bugfix/*, fix/* or forward-port/* source, when the PR author or the latest pusher is not 1212's current Assigned To"),
 # the two fix-carrying branches get their row in the branch table (sync-rule NOTES 1)
 ('from:"origin/sprint/NN (release/X.Y for a prerelease fix)",into:"its base, by PR"},',
  'from:"origin/sprint/NN (release/X.Y for a prerelease fix)",into:"its base, by PR"},\n {id:"port",t:"forward-port/<id> · fix/<id>-<slug>",who:"the fix\'s author (the item\'s assignee)",rule:"A release-line or hotfix fix travels back on two short-lived branches of the same item: forward-port/<id>, cut from main, carries it into main by its own PR (56, 59, 62) under main\'s policy; fix/<id>-<slug>, cut from the current sprint/NN tip, carries the completed forward-port cherry-picked onto that tip into sprint/NN by a fix-only PR (57, 60, 63), serialised on the tip, never a merge of main; a pick whose tip moved or that conflicts is re-reviewed, one that comes out empty is abandoned with that reason. Both deleted at merge; the protected check reads their evidence as it reads a task branch\'s.",from:"main (forward-port) · the current sprint/NN tip (fix)",into:"main · sprint/NN, each by PR"},'),
])

# the validator: a tag's object must be its branch's tip (release-artifact-db left_open 1)
patch(S + "v4/check.js", [
 ('else{if(g.id!=="main"&&!["s7","s8","r18","main"].includes(g.id)||true)br[g.id].open=false}}',
  'else{if(g.id!=="main"&&!["s7","s8","r18","main"].includes(g.id)||true)br[g.id].open=false}if(g.into&&br[g.into])br[g.into].tip=g.sha}'),
 ('else if(g.op==="tag"){if(!br[g.id]){console.log("step",k,"tag on unknown",g.id);errs++}}',
  'else if(g.op==="tag"){if(!br[g.id]){console.log("step",k,"tag on unknown",g.id);errs++}else if(br[g.id].tip&&br[g.id].tip!==g.sha){console.log("step",k,"tag off its branch tip",g.name,g.sha,"tip",br[g.id].tip);errs++}}'),
])

# the generator: permanent texts instead of post-generation pairs
patch(S + "v6/gen_plan_v7.py", [
 ("the incident branch: taken only when the health window fails", "the incident branch: a later production incident after the release was kept"),
 ("denies any unlisted tool, the migration generator is pinned and its output read-only; the evidence report's tree hash binds ARGUE.md, and the protected check compares it with the source commit's tree",
  "denies any unlisted tool, Migrations/ is read-only in the writer's sandbox, and the launcher runs the pinned dotnet-ef credential-free on a read-only copy and imports only the migration pair and the snapshot after a lease recheck; the final argue verdict is posted in the PR thread with the head SHA Codex read, which the lead checks before approving, so ARGUE.md never names its own commit, and a lane's ARGUE.md under specs/ lies inside the task's tree hash; the protected check compares the evidence report's tree hash with the source commit's tree"),
 ("against the change record, and the hotfix starts from the SHA the record names on a patch/X.Y.Z ref;",
  "against the change record; the hotfix starts from the production tag on release/X.Y, and a required status at PR completion checks that the tip equals the final tag's shipped SHA, else patch/X.Y.Z is cut from that SHA;"),
 ("the plan's counts, roster and UAT roles follow the model,", "the plan's counts (34 steps, 14 people, 17 agent definitions, 43 instances), roster and UAT roles follow the model,"),
 ("and the eighth a full review of v3.2 (ROUND8_COUNTS), all applied in this version",
  "and the eighth a full review of v3.2 (20 new findings, 14 High; 59 rows still partly fixed; 7 cycle gaps), applied in this version where two independent readers confirmed them against the sources: 85 of its 87 points, 2 rejected with their reasons in the record"),
 ("<tr><td>Round 8: ROUND8_TITLE</td><td>v3.2: the whole set, read again against the owner's cycle</td><td><b>ROUND8_VERDICT</b></td><td>ROUND8_FIXES</td></tr>",
  "<tr><td>Round 8: the generation, the receipt, the live base</td><td>v3.2: the whole set, read again against the owner's cycle</td><td><b>Not ready:</b> 59 of the 65 earlier rows only partly fixed, 20 new findings (14 High) and 7 cycle gaps: the Claim generation did not fence a write already in flight or a detached child, and the protected check compared a tree hash without authenticating the evidence or its generation; Playwright and the MCP allowlists did not follow the agent's class, and the generator had no input digest; the SA wrote contracts/ outside the baseline PR; a revert could not pass the slice it removed; a fix after the freeze could reach the integration landing unqualified; a tag event did not prove its object was the vetted tip; the Test records lacked bundle, schema, run and data results; the production check did not compare the bundle, the window had no date and nothing recorded what was live; the hotfix started from a tag, not from the live deployment; the health percentages were impossible from whole calls; the second story had no evidence of its own; on the map the Feature card still routed to the removed owner, the fix-only connector started at the wrong slot, declutter hid names Show agents promised, labels caught pointer input and an active agent appeared twice. Two points were rejected: N9 (the sources already carry the fix-only rule it asked to loosen) and R12 (the cross-family verdict stays an attestation the lead checks, not a protected status, so no pipeline runs Codex)</td><td>v3.3: the launcher reads the Claim generation with an uncached GET and stops every process under the session's agent identity, the generation rides in the evidence report and the protected check compares it, and a successor starts from the SHA the lead recorded, a later push being salvage; Playwright runs per process into each class's own output folder, the MCP allowlists and the catch-all follow the calling agent's class, and the migration generator runs credential-free on a read-only copy, only its pair and snapshot imported; the SA writes contracts/ only on the design-baseline branch, the Codex verdict is an attestation the lead checks against the head and target, and every port names its source and target SHA, its reviewer, its validation run and its Test deployment; a failed revert is terminal and returns the item to Ready, and Test needs a release condition after it; fix-only picks are serialised on the sprint tip, a moved or conflicted pick re-reviewed, a late forward-port qualified through the integration landing, sprint refs archived, and the two fix-carrying branches have their row; a tag's object is checked against the vetted tip and only the release job creates tags; every DB-bearing deployment records its bundle, schema, run and data result and the partial-apply decision; the production check compares the bundle, the window carries its day in UTC, and deployment receipt DR-0412 is the record of what is live; the hotfix starts from the production tag whose SHA equals the live receipt's source, CR-0413 has its own window and signer, and rc.3's UAT is an equivalence record under flags r14; the health window counts whole calls (1 of 612), and the keep decision, a later incident, the restoration and the hotfix's own window are four records; the model carries one story, AB#1200, with its own walkthrough and acceptance; on the map the Feature card routes to the BA, the fix-only connector starts at the forward-port commit, Show agents keeps every name, labels take no pointer input, each agent has one key and the room returns by id</td></tr>"),
])
