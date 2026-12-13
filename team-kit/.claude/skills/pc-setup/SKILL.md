---
name: pc-setup
description: Lead a new PC's setup with the developer, one step at a time, with .factory/tools/dev-pc/setup.ps1. Use when the user says "start the setup", "set up this PC", "setup this PC", "ابدأ التجهيز", "جهّز الجهاز" or "جهز الجهاز", on a freshly cloned PC, or when factory doctor fails or a tool is missing.
---

# Set up this PC

The developer should not need to know the steps: you run the script, read its checklist, and walk them through what only
they can do. Answer in the project's answer language (CLAUDE.md «Project values: Answer language»), short and plain, one
step at a time. Paths and commands stay as written.

**You never read**, open, print or repeat the token file (`factory.env`, `pilot.env`) or `blocked-words.txt`, and never ask the
developer to paste a token or a blocked word into the chat. Notepad is where they type them; the script only counts them.

1. **See where the PC stands.** From the clone's root, in PowerShell:
   `powershell -NoProfile -ExecutionPolicy Bypass -File .factory\tools\dev-pc\setup.ps1 -Check`
   It changes nothing and prints a numbered checklist: `✓` done, `✗` still to do (the line says how), `-` not checked.
   Tell the developer in two lines how many items are left, then take them in order.
2. **Do what the script can do.** Say what will be installed or set (the ✗ tools, Claude Code, the .NET and npm tools, git's
   long paths and credential manager, the work folder, PATH, the project's restore), then run it without `-Check`:
   `powershell -NoProfile -ExecutionPolicy Bypass -File .factory\tools\dev-pc\setup.ps1`
   It asks y/N for an optional tool and for the work folder: relay each question and the developer's answer; never answer
   for them. winget may open a UAC prompt: tell them to accept it on their screen.
3. **The developer's own steps.** For each one still ✗, say exactly what to click or type, wait for their «done», then run
   `-Check` again and confirm that line turned ✓ before the next:
   - **The token file.** The script opens it in Notepad. In Azure DevOps: the user icon (top right) → Personal access
     tokens → New Token → this organisation, scopes **Work Items: Read & write** and **Code: Read & write** (the lead also
     needs those `.factory/docs/dev-cycle.md` §1 names) → Create → copy. In Notepad, paste it after `AZDO_PAT=`, save, close.
   - **The blocked words.** The script opens `blocked-words.txt` in Notepad: the developer asks the lead for the project's
     words, types one per line, saves, closes. Until it lists one word, the prompt guard stops every message.
   - **Claude's sign-in.** In a new terminal: `claude`, then sign in in the browser it opens. Check with `claude auth status`.
     A line that says the npm install is broken: follow it (the native installer, then remove the npm one).
   - **Azure Repos.** `git -C <clone> fetch origin`: the browser opens once; sign in with the Azure account.
   - **codex** (only if installed): `codex login`.
   - **The PC's place.** A line saying the clone is not at `<work folder>\<pc>\<repository>`: the clone is moved by cloning
     it again there; give the developer the exact `git clone` line with their work folder and PC name.
4. **Finish.** When `-Check` shows no ✗: tell the developer to open a **new terminal** (it sees the new PATH and variables),
   then run `factory doctor`. No FAIL means the PC is ready; a WARN is read out with its fix. A FAIL: go back to the item it
   names.

When the clone's hooks say Python is missing, every prompt is blocked before you see it: the hook's message carries the one
command to copy into PowerShell. After it runs, the developer opens Claude again and says «ابدأ التجهيز» (start the setup),
and this skill takes over.
