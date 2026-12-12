REPS = {
  "data.js": [
    # N9 / F6 / BS: BRANCHES.sprint, the fix-only PR from the sprint tip and the freeze
    (r'''At the sprint's end, after CHECK whole, one integration PR carries it into main; a fix forward-ported to main reaches the open sprint branch the same day by a sync PR from main into sprint/NN, completed by a non-author.",from:"origin/main"''',
     r'''At the sprint's end, after CHECK whole, one integration PR carries it into main. A fix forward-ported to main reaches the open sprint branch the same day by a fix-only PR, never a merge of main: its author cherry-picks the completed forward-port PR onto fix/<id>-<slug>, cut from the current sprint/NN tip; a non-author squash-merges it, its source and target SHA recorded; the sprint build deploys it to Test and the fix's owner proves it there. From CHECK whole on the sprint's last day the sprint is frozen: a later fix goes to the next sprint/NN; one that must still land while the integration PR is open resets that PR's approval under main's policy, and CHECK whole reruns.",from:"origin/main"'''),
    # N9 / BS: BRANCHES.hotfix names the sprint in its rule and its into
    (r'''Forward-ported to main by PR and into the open sprint branch by a sync PR.",from:"the production tag on release/X.Y",into:"release/X.Y, then main by PR"}''',
     r'''Forward-ported to main by PR, then into the open sprint branch by a fix-only PR onto its tip.",from:"the production tag on release/X.Y",into:"release/X.Y, then main by PR, then the open sprint/NN by a fix-only PR"}'''),
    # R11: BRANCHES_REMOVED no longer contradicts the Test room
    (r'''are not used: an environment runs a tagged artifact, not a branch, so four sprint-end PRs''',
     r'''are not used: Test runs the sprint build of sprint/NN, and SIT onwards run one tagged artifact by digest, never a branch, so four sprint-end PRs'''),
    # Step 26: the event, the CI line, Test, what, how, monitor
    (r'''{op:"sync",id:"s8",from:"main",sha:"4e21a07",pr:57,into:"6d7e1f3"}''',
     r'''{op:"sync",id:"s8",from:"main",sha:"4e21a07",fp:56,pr:57,base:"1f6c2d8",into:"6d7e1f3"}'''),
    (r'''· sync PR 57 → sprint/08"''',
     r'''· fix-only PR 57 → sprint/08"'''),
    ('''\n  env:{qa:["v1.8-rc.2 · sha256:a71e…",''',
     '''\n  env:{test:["sprint/08 @ 6d7e1f3","fix-only PR 57 deployed · migration gate: no change · smoke green · AB#1230 proved by Developer 2"],qa:["v1.8-rc.2 · sha256:a71e…",'''),
    (r'''reaches sprint/08 the same day by sync PR 57 from main, completed by the deputy.",''',
     r'''reaches sprint/08 the same day by fix-only PR 57: Dev 2 cherry-picks PR 56 onto fix/1230-double-click from the sprint/08 tip 1f6c2d8, the deputy squash-merges it, and Dev 2 proves it on Test.",'''),
    (r'''sync PR 57 from main into sprint/08, completed by the deputy, brings it to the open sprint branch."]''',
     r'''fix-only PR 57, PR 56 cherry-picked onto sprint/08 @ 1f6c2d8 and squash-merged by the deputy, brings only that fix to the open sprint branch, never the rest of main."]'''),
    (r'''"sync PR 57 → sprint/08"]''',
     r'''"fix-only PR 57 → sprint/08 · completed"]'''),
    # Step 29
    (r'''{op:"sync",id:"s8",from:"main",sha:"8b3e6c1",pr:60,into:"2c8f0d9"}''',
     r'''{op:"sync",id:"s8",from:"main",sha:"8b3e6c1",fp:59,pr:60,base:"6d7e1f3",into:"2c8f0d9"}'''),
    (r'''· sync PR 60 → sprint/08"''',
     r'''· fix-only PR 60 → sprint/08"'''),
    (r'''env:{qa:["v1.8-rc.3 · sha256:5be2…",''',
     r'''env:{test:["sprint/08 @ 2c8f0d9","fix-only PR 60 deployed · migration gate: no change · smoke green · AB#1255 proved by Developer 3"],qa:["v1.8-rc.3 · sha256:5be2…",'''),
    (r'''The fix reaches sprint/08 by sync PR 60.",''',
     r'''The fix reaches sprint/08 by fix-only PR 60: Dev 3 cherry-picks PR 59 onto fix/1255-logging-cve from the sprint/08 tip 6d7e1f3, the lead squash-merges it, and Dev 3 proves it on Test.",'''),
    (r'''; sync PR 60 carries it into sprint/08."''',
     r'''; fix-only PR 60 carries only that fix onto sprint/08 @ 6d7e1f3."'''),
    (r'''"sync PR 60 → sprint/08"]''',
     r'''"fix-only PR 60 → sprint/08 · completed"]'''),
    # Step 33
    (r'''{op:"sync",id:"s8",from:"main",sha:"c91d0a4",pr:63,into:"a0c4d12"}''',
     r'''{op:"sync",id:"s8",from:"main",sha:"c91d0a4",fp:62,pr:63,base:"2c8f0d9",into:"a0c4d12"}'''),
    (r'''· sync PR 63 → sprint/08"''',
     r'''· fix-only PR 63 → sprint/08"'''),
    (r'''env:{prod:["v1.8.1 · sha256:c0d4…",''',
     r'''env:{test:["sprint/08 @ a0c4d12","fix-only PR 63 deployed · migration gate: no change · smoke green · AB#1260 proved by Developer 1"],prod:["v1.8.1 · sha256:c0d4…",'''),
    (r'''reaches sprint/08 by sync PR 63.",''',
     r'''reaches sprint/08 by fix-only PR 63: Dev 1 cherry-picks PR 62 onto fix/1260-cancel-timeout from the sprint/08 tip 2c8f0d9, the lead squash-merges it, and Dev 1 proves it on Test.",'''),
    (r'''The hotfix reaches the open sprint through main and sync PR 63, so the next release carries it.''',
     r'''The hotfix reaches the open sprint by fix-only PR 63, PR 62's commit picked onto the sprint/08 tip, so the next release carries it without the rest of main.'''),
    (r'''; sync PR 63 in sprint/08",model:''',
     r'''; fix-only PR 63 in sprint/08",model:'''),
    # WHATIF (the hotfix card) and FAQ
    (r'''"Forward-ported to main by PR; a sync PR from main carries it into the open sprint branch."''',
     r'''"Forward-ported to main by PR; a fix-only PR, that PR cherry-picked onto the sprint tip, carries it into the open sprint branch."'''),
    (r'''then forward-port/<id> from main by PR and a sync PR into the open sprint''',
     r'''then forward-port/<id> from main by PR and a fix-only PR onto the open sprint's tip'''),
  ],
  "app.js": [
    # M5 / BS: gitFold keeps the forward-port PR and the sprint tip the fix landed on
    (r'''(b.syncs=b.syncs||[]).push({from:g.from,sha:g.sha,pr:g.pr,into:g.into,k})''',
     r'''(b.syncs=b.syncs||[]).push({from:g.from,sha:g.sha,fp:g.fp,pr:g.pr,base:g.base,into:g.into,k})'''),
    # gitLine (the Repos line)
    (r'''g.op==="sync"?`sync PR ${g.pr}: ${names(g.from)} @ ${g.sha} into ${names(g.id)} → ${g.into}`''',
     r'''g.op==="sync"?`fix-only PR ${g.pr}: PR ${g.fp} (${names(g.from)} @ ${g.sha}) cherry-picked onto ${names(g.id)} @ ${g.base} → ${g.into}`'''),
    # The Repos side panel
    (r'''<dt>Sync PRs from main</dt><dd>${(()=>{const sy=Object.values(G.br).concat(G.hist).flatMap(b=>(b.syncs||[]).map(s=>"PR "+s.pr+": main @ "+esc(s.sha)+" → "+esc(b.name)+" @ "+esc(s.into)));''',
     r'''<dt>Fix-only PRs into the sprint</dt><dd>${(()=>{const sy=Object.values(G.br).concat(G.hist).flatMap(b=>(b.syncs||[]).map(s=>"PR "+s.pr+": PR "+s.fp+" (main @ "+esc(s.sha)+") onto "+esc(b.name)+" @ "+esc(s.base)+" → "+esc(s.into)));'''),
    # The 3D Repos wall label and its comment
    (r'''/* sync PRs: main folded into the open sprint branch, a connector from the main row at its step */''',
     r'''/* fix-only PRs: a forward-port PR's commit cherry-picked onto the open sprint's tip, a connector from the main row at its step */'''),
    (r'''const txt="sync PR "+s.pr+" · main @ "+esc(s.sha)+" → "+esc(b.name)+" @ "+esc(s.into);''',
     r'''const txt="fix-only PR "+s.pr+" · PR "+s.fp+" picked onto "+esc(b.name)+" @ "+esc(s.base)+" → "+esc(s.into);'''),
  ],
  "shell.html": [],
  "plan": [],
}

NOTES = [
  "N9: BRANCHES.sprint (data.js) now sends a forward-ported fix to the open sprint by a fix-only PR (the forward-port PR cherry-picked onto fix/<id>-<slug> cut from the sprint tip, squash-merged by a non-author, deployed to Test, proved by the fix's owner) and freezes the sprint from CHECK whole on its last day; BRANCHES.hotfix rule and into, steps 26/29/33 (event, cit, what, how, mon, out), WHATIF hotfix card and FAQ renamed in the same change; app.js gitLine, side panel and Repos wall renamed (refuter's BETTER).",
  "R11: BRANCHES_REMOVED (data.js; the plan's generated 'Not a branch' row follows) says Test runs the sprint build of sprint/NN and SIT onwards one tagged artifact by digest; the SVG's feature/1241-returns-ui is hard-coded in the plan generator, see left_open.",
  "F6: merged with N9: squash-only kept, no whole-main sync, the freeze sentence in BRANCHES.sprint takes the refuter's form (a later fix goes to the next sprint/NN; one that must still land while the integration PR is open resets its approval under main's policy and CHECK whole reruns), no second revalidation rule.",
  "M5: the three op:'sync' events carry base 1f6c2d8 / 6d7e1f3 / 2c8f0d9 and fp 56 / 59 / 62; gitFold copies both; gitLine, the side panel and the wall print 'onto sprint/08 @ base → into'; steps 26/29/33 get env.test (sprint/08 @ into, deployed, migration gate, smoke, AB# proved by Developer 2 / 3 / 1); the completer is named in what: the deputy for 57, the lead for 60 and 63, the lead kept in mon.",
  "BS: the valid part (fix-only PR from the sprint tip, squash kept, the freeze) is the N9/F6 change; events keep op:'sync' and from:'main' (the validator requires them) but add fp and base so the label reads 'PR 56 (main @ 4e21a07) cherry-picked onto sprint/08 @ 1f6c2d8'; release and RC untouched; the hotfix completion check at PR 61 is left to prod-auth-hotfix (N8).",
]
