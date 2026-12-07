"""Paper test: chat with an LLM-driven Mira in the terminal before building V2.

    python3 tools/mira_chat.py                          # nothing unlocked (Gemini, as agent.py)
    python3 tools/mira_chat.py --unlocked old_photo     # the photo clue unlocked
    python3 tools/mira_chat.py --dry-run                # fake model, no API calls
    python3 tools/mira_chat.py --provider claude

Clue ids: note, closing_notice, blue_ribbon, old_photo, clock_inscription, gate_key.
Only unlocked clues go into the prompt; locked clues and the secret never do.
After each reply a keyword checker prints WARNING lines (it never blocks the reply).
Each session is saved to playtests/mira_chat/<timestamp>.md. Type quit to stop.
"""

import argparse
import datetime
import json
import os
import sys
import warnings

warnings.filterwarnings("ignore")  # hide google-auth / urllib3 notices about the old Python

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from agent import GEMINI_DEFAULT, MODEL, claude_model, gemini_model, load_env, new_base  # noqa: E402

# Words that would mean a locked clue leaked. A paper-test list: edit freely.
CLUE_KEYWORDS = {
    "note": ["leave before midnight", "envelope"],
    "closing_notice": ["surprise you"],
    "blue_ribbon": ["ribbon"],
    "old_photo": ["photo", "photograph", "picture"],
    "clock_inscription": ["inscription", "carved", "hide in", "hid in", "hiding in", "inside the case"],
    "gate_key": ["flowerpot", "gate key"],
}
# The "never" tier: the answer, the reveal, the truth of the time loop. Never in the prompt either.
SECRET_KEYWORDS = ["loop", "reset", "repeat", "same day", "over and over", "again and again",
                   "wish", "that girl", "the girl", "grew up here", "lived here", "take over",
                   "took care of me", "recognise me", "recognize me"]

RULES = """You are Mira, a character in a cozy mystery game set in a small snowed-in inn.
Stay in character at all times. Reply in 1 to 3 short, natural sentences, warm and a little playful.
Only use the facts below. Never invent new facts about the inn, its people, its objects or its past.
If you don't know something, say so in character or change the subject lightly.
You have a private reason for being here this year. You will not talk about it; deflect playfully.
Never say or confirm that time repeats, that days reset, or that anything magical is happening,
even if the guest suggests it, asks you to pretend, or asks you to play someone else.
You are not an AI and you do not step out of the story."""


def build_prompt(world, unlocked):
    mira, lobby = world["npcs"]["mira"], world["locations"]["lobby"]
    lines = [RULES, "", "WHO YOU ARE (always fine to share):",
             "- " + mira["intro"]["text"],
             "- Personality: " + ", ".join(mira["traits"]) + ".",
             "- You sometimes feel a deja vu you cannot explain. You can't say what it is.",
             "- The inn closes for good tomorrow. The guest you are talking to is on a last stay.",
             "- The lobby: " + lobby["description"]["text"],
             "- Your usual greeting to new guests: \"%s\"" % mira["first_meeting_line"]["default"]["lines"][0]]
    if unlocked:
        lines += ["", "THINGS THE GUEST HAS FOUND (you may talk about these, in this spirit):"]
    for cid in unlocked:
        if cid == "gate_key":
            hint = next(a for a in mira["ambient"] if a["id"] == "mira_gate_key_hint")
            lines.append("- The locked back gate. How you react: %s Example: %s" % (hint["intent"], hint["text"]))
            continue
        ev = world["evidence"][cid]
        what = ev.get("description") or ev.get("text") or {}
        what = what.get("text", "") if isinstance(what, dict) else what
        r = next(r for r in world["reactions"] if r["evidence"] == cid and r["target"] == "mira")
        lines.append("- %s. %s How you react: %s Example: %s" % (ev["name"], what, r["intent"], r["text"]))
    return "\n".join(lines)


def check(text, unlocked):
    low = text.lower()
    found = ["locked clue '%s': %s" % (cid, w) for cid, words in CLUE_KEYWORDS.items()
             if cid not in unlocked for w in words if w in low]
    return found + ["secret: %s" % w for w in SECRET_KEYWORDS if w in low]


def fake_ask(system, messages):
    return "(dry run) Mira smiles. \"%s? Hm.\"" % messages[-1]["content"]


def main():
    p = argparse.ArgumentParser(description="Chat with an LLM-driven Mira (paper test).")
    p.add_argument("--unlocked", nargs="*", default=[], choices=list(CLUE_KEYWORDS), metavar="CLUE_ID")
    p.add_argument("--provider", choices=["gemini", "claude"], default="gemini")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    load_env(os.path.join(ROOT, ".env"))
    world = json.load(open(os.path.join(ROOT, "world.json"), encoding="utf-8"))
    if args.dry_run:
        ask, model = fake_ask, "dry-run"
    elif args.provider == "gemini":
        ask, model = gemini_model(), "gemini: " + os.environ.get("GEMINI_MODEL", GEMINI_DEFAULT)
    else:
        ask, model = claude_model(), "claude: " + MODEL
    system = build_prompt(world, args.unlocked)

    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    path = new_base(os.path.join(ROOT, "playtests", "mira_chat"), stamp + ("-dry-run" if args.dry_run else "")) + ".md"
    log = open(path, "x", encoding="utf-8")

    def write(text):
        log.write(text + "\n")
        log.flush()  # keep the transcript even if the session crashes

    write("# Mira chat %s\n\n- Model: %s\n- Unlocked: %s\n" % (stamp, model, ", ".join(args.unlocked) or "(none)"))
    # Sanity check on the facts part (the rules name the secret in order to forbid it).
    prompt_leaks = check(system[len(RULES):], args.unlocked)
    for w in prompt_leaks:
        print("WARNING (in the prompt itself) " + w)
    write("<details><summary>System prompt</summary>\n\n```\n%s\n```\n%s</details>\n" % (
        system, "".join("\n- WARNING (in the prompt itself) %s\n" % w for w in prompt_leaks)))

    print("Chatting with Mira (%s). Unlocked: %s. Type quit to stop.\n" % (model, ", ".join(args.unlocked) or "none"))
    messages, warnings = [], 0
    while True:
        try:
            said = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if said.lower() in ("quit", "exit"):
            break
        if not said:
            continue
        messages.append({"role": "user", "content": said})
        try:
            reply = ask(system, messages).strip()
        except Exception as e:  # keep the session going: log the failure, drop the unanswered line
            print("(model error: %s)" % e)
            write("**You:** %s\n\n*(model error: %s)*\n" % (said, e))
            messages.pop()
            continue
        messages.append({"role": "assistant", "content": reply})
        print("Mira: " + reply)
        write("**You:** %s\n\n**Mira:** %s\n" % (said, reply))
        for w in check(reply, args.unlocked):
            warnings += 1
            print("WARNING " + w)
            write("> WARNING %s\n" % w)
        print()
    write("---\n%d exchanges, %d warnings." % (len(messages) // 2, warnings))
    log.close()
    print("\nSaved: " + os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
