---
name: pc-setup
description: Set up this PC for the developer — Claude runs .factory/tools/dev-pc/setup.ps1 itself and walks them through it one step at a time. Use when the user says "start the setup", "set up this PC", "setup this PC", "ابدأ التجهيز", "جهّز الجهاز" or "جهز الجهاز", when a notice says this PC isn't set up yet, on a freshly cloned PC, or when factory doctor fails or a tool is missing.
---

# Set up this PC

You run the setup; the developer never runs a script or answers y/N in a terminal. You run the script, read its checklist,
explain each line, and ask the developer only for what only a person can do: press Yes on a Windows permission window (UAC),
type the token in Notepad, type the blocked words in Notepad, sign in (Claude, Azure, codex). Answer in the project's answer
language («Project values: Answer language»), short and plain, one step at a time. Paths and commands stay as
written.

**You never read**, open, print or repeat the token file (`factory.env`, `pilot.env`) or `blocked-words.txt`, and never ask the
developer to paste a token or a blocked word into the chat. Notepad is where they type them; the script only counts them.

**Setup mode.** Until the PC is set up (setup mode) (Python missing, or no blocked word listed) every message reaches you with a notice
«⚠ this PC isn't set up yet: messages are not checked for blocked words» (FACTORY.md «Accepted risk: unchecked prompts while
a PC is not set up»). Without Python the only tool call allowed is the setup script itself, exactly as the notice's context
gives it (the clone's full path, quoted, optionally `-Check`): run nothing else until Python answers.

The command, from the clone's root (use the full path the notice gives when Python is missing):
`powershell -NoProfile -ExecutionPolicy Bypass -File .factory\tools\dev-pc\setup.ps1`
Run it with a long timeout (600000 ms): an install can take minutes, and the script waits while Notepad is open.

1. **See where the PC stands.** You run it with `-Check` (`setup.ps1 -Check`): it changes nothing and prints a numbered
   checklist, `✓` done, `✗` still to do (the line says how), `-` not checked. Tell the developer in two lines how many items
   are left and what you will do first.
   - **The PC's name, first, when its `pc name` line is `✗`.** Ask one plain question: «ما اسم هذا الجهاز؟» (what is this
     PC's name?), with an example: dev1 for a developer's PC, lead for the lead's. Never ask about a «work folder»: you derive
     it. Run `-Check -PcName <name>`: its `pc name` line then says where the clone belongs (`<work folder>\<pc>\<repository>`).
     A drive root or a projects folder is never a PC's name; never propose one.
   - **The move, if the clone is not there.** Propose it in one line with the exact paths, for example «سأنقل المشروع من
     E:\Projects\Shop إلى E:\Projects\dev1\Shop» (I will move the project from … to …), and ask yes/no. On a yes you run
     `git clone <the clone's origin URL> <the new path>` (the token file lives outside the clone; if the old clone has
     `.factory\tools\guards\blocked-words.txt`, copy that file across with `Copy-Item`, never opening it). Then tell the
     developer to open Claude in the new folder and say «ابدأ التجهيز»; the old folder can be deleted afterwards. Without
     Python only the setup script may run, so the move waits until its first run (with `-PcName`) has installed Python.
2. **Do what the script can do.** Say in one line what it will install or set, tell the developer a Windows permission window
   (UAC) may open, sometimes behind other windows, and that they press Yes; then you run it without `-Check`. Read its output
   and explain each `✓`/`✗` line in plain words.
   - An `asked:` line is a question only the developer answers (an optional tool, removing a broken npm Claude): ask it as one
     question with the options, the recommended one first; on a yes, you run the script again with `-Install <key>` (the key
     the line names; several: `-Install a,b`).
   - Every run without `-Check` carries `-PcName <name>` once the name is known. `-WorkFolder <folder>` is only for a
     developer who asks for another work folder than the one derived.
3. **What only the developer can do.** For each one still `✗`, say exactly what to click or type, wait for their «done», then
   you run `-Check` again and confirm that line turned `✓` before the next:
   - **The token.** The script opens the token file in Notepad. In Azure DevOps: the user icon (top right) → Personal access
     tokens → New Token → this organisation, scopes **Work Items: Read & write** and **Code: Read & write** (the lead also
     needs those `.factory/docs/dev-cycle.md` §1 names) → Create → copy. In Notepad: paste it after `AZDO_PAT=`, save, close.
   - **The blocked words.** The script opens `blocked-words.txt` in Notepad: the developer asks the lead for the project's
     words, types one per line, saves, closes. When the list holds its first word, say «messages are now checked» (the
     prompt guard checks every message from then on).
   - **Claude's sign-in.** In a new terminal: `claude`, then sign in in the browser it opens. You check with
     `claude auth status`. A line that says the npm install is broken: ask, then `-Install claude-native`.
   - **Azure Repos.** You run `git -C <clone> fetch origin`: the browser opens once; the developer signs in with the Azure
     account.
   - **codex** (only if installed): the developer runs `codex login` and signs in.
   - **The PC's place.** A `pc name` line saying the clone belongs elsewhere: propose the move as in step 1 and do it on a yes.
4. **Finish.** When `-Check` shows no `✗`: a **new terminal** sees the new PATH and variables, so ask the developer to open
   Claude again in the clone if `factory` is not found; then you run `factory doctor`. No FAIL: say «الجهاز جاهز» (the PC is
   ready). A WARN is read out with its fix; a FAIL sends you back to the item it names.
