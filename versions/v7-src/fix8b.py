"""Re-anchor the 4 pairs that failed in apply_all8 (another area had changed the same text); app-claims-stories #16 is already covered by hotfix-uat's mon.biz."""
import os
SRC = r"F:/ZatProj/ClaudeCode/AgenticTeam/src-v2"
P = {
 "data.js": [
  # health-incident #5, on top of hotfix-uat's "from its deployment receipt"
  ("A breach opens the rollback checkpoint (step 33's rule: roll back if the rollback plan is faster and loses nothing; redeploy v1.7.2 from its deployment receipt, the expansion stays).",
   "A breach inside the window opens the rollback checkpoint: roll back if the rollback plan is faster and loses nothing (redeploy v1.7.2 from its deployment receipt, the expansion stays); an incident after the release closed follows step 33."),
  # app-claims-stories #15, merged with hotfix-uat's biz actor and edge
  ('who:"Team Lead → Developer 1 → release/1.8 → v1.8.1, the stages scaled",act:["prod","lead","d1","repos","ci","grco","pm","biz"],e:[["prod","lead"],["lead","d1"],["d1","repos"],["repos","ci"],["ci","prod"],["grco","pm"],["biz","pm"]],',
   'who:"Team Lead → Developer 1 → release/1.8 → v1.8.1, the stages scaled; Business user 1 runs the fix\'s UAT script, the Business Owner signs",act:["prod","lead","d1","repos","ci","grco","pm","test","tq","uat","u1","biz"],proof:{tq:[{who:"d1",item:"1260",dep:"PR 63 on Test"}]},e:[["test","d1"],["tq","d1"],["uat","u1"],["u1","biz"],["prod","lead"],["lead","d1"],["d1","repos"],["repos","ci"],["ci","prod"],["grco","pm"],["biz","pm"]],'),
 ],
 "app.js": [
  # app-git-replay #4, merged with test-hold's name/head fields
  ("(b.syncs=b.syncs||[]).push({from:g.from,sha:g.sha,fp:g.fp,pr:g.pr,base:g.base,into:g.into,name:g.name,head:g.head,k});b.tip=g.into}}",
   "(b.syncs=b.syncs||[]).push({from:g.from,sha:g.sha,fp:g.fp,pr:g.pr,base:g.base,into:g.into,name:g.name,head:g.head,k,fk:G.mainTip===g.sha?G.mainTipK:k});b.tip=g.into;b.tipK=k}}"),
 ],
}
for f, pairs in P.items():
    p = os.path.join(SRC, f); t = open(p, encoding="utf-8").read()
    for old, new in pairs:
        c = t.count(old); assert c == 1, (f, c, old[:80])
        t = t.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(t); print(f, "ok", len(t))
