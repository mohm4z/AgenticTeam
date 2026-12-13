# The hooks' path when Python does not answer: a PC not set up yet. Sourced by .claude/settings.json with the event's kind
# (prompt or tool); bash builtins only, because a PC without Python may have nothing else on PATH. It always exits.
#   prompt  the message goes through with a notice on screen, and Claude is told to start the pc-setup skill (the lead's
#           accepted risk «unchecked prompts while a PC is not set up», FACTORY.md)
#   tool    only the setup script itself runs, exactly as written below, with only its own -Check, -PcName <name> and
#           -Install <keys>; every other call stops
d="$CLAUDE_PROJECT_DIR"
case "$d" in /[a-zA-Z]/*) d="${d:1:1}:${d:2}";; esac
b='\'
d="${d//\//$b}"
c="powershell -ExecutionPolicy Bypass -File \"$d\\.factory\\tools\\dev-pc\\setup.ps1\""
if [ "$1" = prompt ]; then
    j="${c//\\/\\\\}"
    j="${j//\"/\\\"}"
    printf '%s' "{\"systemMessage\": \"⚠ هذا الجهاز لم يُجهَّز بعد (Python غير مثبّت أو غير موجود في PATH): الرسائل لا تُفحص بحثًا عن الكلمات المحظورة حتى ينتهي التجهيز. — ⚠ This PC isn't set up yet (Python is not installed or not on PATH): messages are not checked for blocked words until the setup ends.\", \"hookSpecificOutput\": {\"hookEventName\": \"UserPromptSubmit\", \"additionalContext\": \"This PC is not set up yet: Python is missing, so this message was not checked for blocked words (an accepted risk, FACTORY.md). Start the pc-setup skill now, before anything else. Until Python answers, the only tool call allowed is the setup script, exactly: $j (followed only by -Check, -PcName <name> or -Install <keys>). Run it yourself and walk the developer through it one step at a time; if this PC's name is not known yet, ask it first in plain words (for example dev1 or lead), never about a work folder.\"}}"
    exit 0
fi
IFS= read -r -d '' in
named='"tool_name"[[:space:]]*:[[:space:]]*"(Bash|PowerShell)"'
command='"command"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)"'
if [[ $in =~ $named ]] && [[ $in =~ $command ]]; then
    got="${BASH_REMATCH[1]}"
    got="${got//\\\"/\"}"
    got="${got//\\\\/\\}"
    args='^( -Check| -PcName [A-Za-z0-9_-]{1,24}| -Install [A-Za-z0-9._-]+(,[A-Za-z0-9._-]+)*)*$'
    if [ "${got:0:${#c}}" = "$c" ] && [[ ${got:${#c}} =~ $args ]]; then
        exit 0
    fi
fi
echo "Python غير مثبّت أو غير موجود في PATH: حتى يثبّته التجهيز لا يعمل هنا إلا أمر التجهيز نفسه: $c (ولا يُقبل بعده إلا -Check و-PcName و-Install) — Python is not installed or not on PATH: until the setup installs it, the only call that runs here is the setup itself: $c (followed only by -Check, -PcName <name> or -Install <keys>)" >&2
exit 2
