# The Last Day Inn — Project Brief for Claude Code

A small, playable time-loop cozy mystery: an experiment in player-driven investigation and AI-assisted game development. The original design doc lives in `docs/design-doc.md`; it predates the Phase 2 decisions, so its examples may differ. This file is the working brief and the source of truth for build decisions.

## 1. Goal

**Goal:** prove that after the first reset, players naturally want to try again to understand what is happening.

**What this project explores:**
- Systems and narrative design for player-driven investigation
- A data-driven world where the designer owns the truth
- An **agentic playtest workflow**: an AI agent plays the game, reports problems, the designer fixes them, the agent re-tests

## 2. Design pillars (do not break these)

1. **Follow your curiosity.** No quest checklist. The player chooses what to investigate.
2. **Evidence creates questions, not answers.** Clues narrow possibilities while opening new questions.
3. **Actions change the investigation.** Wrong moves shift NPC behaviour or schedules; they never create dead ends.
4. **Discovery is inferred, not stumbled upon.** Hidden events can be missed, but attentive players get hints.
5. **Curious, not frightening.** Cozy tone. Warm, a little strange, a little funny. Never horror.
6. **AI is not the player fantasy.** The player should think "I discovered the rule", never "this AI is clever".

**Core interaction:** `Present <Evidence> → <Character or Location>` (in the MVP, presenting to a Location is cut; see §9a). No free-text input in the MVP (cognitive load, localisation, and it turns solving into prompting).

## 3. Locked story truth

**The wish.** The inn closes for good tomorrow. Last night, the innkeeper stood before the lobby's grandfather clock and wished that today would never end. Since then, at every midnight, the clock resets everything to the morning.

**The memory rule.** At the moment of midnight, anyone touching or near the clock keeps a fragment of memory. Objects that are inside or touching the clock at midnight also persist through the reset ("anchored" objects). Anyone carrying an anchored object at midnight also keeps their memory.

**The innkeeper does not know.** He always leaves the lobby for bed before midnight, so he never remembers. The wisher does not know the wish came true, so the loop never ends.

**Mira's secret.** Mira grew up at the inn as a child; the innkeeper cared for her like family. She left, and years later began returning every year as a regular guest. He has never recognised her, and she has never told him. She came this year to reveal who she is and to take over the inn **tomorrow**.

**The irony.** The innkeeper wished for today to last because he believes tomorrow holds nothing. But tomorrow holds Mira coming home to save the inn.

**The handwritten note.** In an earlier loop the player (who does not remember it) hid a note reading *"Leave before midnight."* inside the clock, sealed in an envelope with the player's name on it. The note became anchored. Each morning the innkeeper finds it while winding the clock, does not open it, and because it bears the player's name, slides it under the player's door. The player remembers loops from Loop 1 onward because they carry the anchored note at midnight. In the MVP the note cannot be dropped (prevents soft-lock). After Loop 1 the note stays in the player's inventory.

## 4. World

### Locations (3)

| Location | Contents |
|---|---|
| **Guest Room** | Starting point. Note under the door. Old photo in a drawer. |
| **Lobby** | Grandfather clock (inscription on its base), reception desk with the closing notice, front door (snowed in until tomorrow), pie served here. |
| **Garden** | Back gate (the Loop 1 escape route). Torn blue ribbon caught on a bush. Gate key under a flowerpot. |

### Time

Each loop has four phases: **Morning → Afternoon → Evening → Night**, then the **Midnight** event. Each phase allows two actions (8 per loop). Each action (move, present, examine) costs one action, including fallback reactions. Tunable.

### NPCs

**Innkeeper** — warm, a little tired, proud of his inn. Knows: the inn closes tomorrow; he made a "silly wish" at the clock last night; a little girl once lived here long ago. Does not know: the loop, that Mira is that girl.

| Morning | Afternoon | Evening | Night |
|---|---|---|---|
| Lobby (winds clock) | Lobby | Lobby (serves pie) | Leaves to his room (off-map) |

**Mira** — friendly, playful, knows the inn suspiciously well. Knows: she is the girl from the photo; her plan for tomorrow. Senses déjà vu but cannot explain it.

| Morning | Afternoon | Evening | Night |
|---|---|---|---|
| Lobby | Garden | Lobby | Garden |

**Schedule change (memory trigger):** after the player presents the **Old Photo** to Mira, her Night location changes to **Lobby** (she waits to tell the innkeeper who she is). She is therefore near the clock at midnight.

## 5. Evidence (5) and key reactions

| Evidence | Found in |
|---|---|
| Handwritten note *"Leave before midnight."* | Guest Room (start) |
| Closing notice | Lobby, reception |
| Torn blue ribbon | Garden |
| Old photo (innkeeper and a little girl with a blue ribbon, beside the clock) | Guest Room drawer |
| Clock inscription | Lobby, clock base (examined, not carried) |

Draft reactions (tone and wording are tunable; intent is locked):

| Present | To Innkeeper | To Mira |
|---|---|---|
| Note | Found it in the clock this morning while winding it. **(Points at the clock.)** | Puzzled; mild déjà vu about midnight. |
| Closing notice | Sad; wishes today would never end. **(Hint of the wish.)** | "Tomorrow might surprise you." **(Mystery.)** |
| Blue ribbon | Reminds him of a little girl who stayed here long ago. | Hesitates, changes the subject. |
| Old photo | Nostalgic about the girl; does not connect her to Mira. | **TRIGGER:** goes quiet, decides it is time to tell him. Night schedule → Lobby. |
| Clock inscription | Deflects; admits he "said something silly to that clock last night". | Says she used to hide inside its case as a child. |

**Gate key:** in the Garden, Mira mentions the key is under the flowerpot (another hint that she knows the inn too well).

## 6. Loop flow for the MVP

**Loop 1 (target 2–4 minutes; not yet measured, check in human playtests):** wake, find the note → explore and meet NPCs → learn of the back gate and key → escape through the garden. **Midnight:** while walking away, the clock's chime sounds as if right beside the player; the inn is ahead again. Reset.

**Loop 2 opening:** wake in the same bed. NPCs repeat Loop 1 lines exactly, except the innkeeper's reaction to the note: in Loop 2+ he has never seen it (§9a).
- If Mira was **not** near the clock at midnight, she repeats her Loop 1 line: "You're new here. Try the pie tonight; it's the best thing about this place."
- If Mira **was** near the clock: "Morning…" *(pause)* "You still haven't tried the pie." **← MVP reveal moment.**

**MVP ends** when the player sees the memory anomaly, or at the end of Loop 3. End screen asks: *"What do you think is happening?"* (captured for playtests).

**Journal:** records confirmed facts only (e.g., "The innkeeper found the note in the clock."). Never records conclusions or hypotheses. Must be toggleable for testing.

## 7. Architecture

**The world file is the single source of truth.** `world.json` holds locations, NPCs (knowledge, schedules, schedule triggers), evidence, reactions (keyed by evidence × target × conditions), and rules (reset, memory, anchoring). The engine contains no story content.

**Engine:** Python, text-based, deterministic, seedable. Pure state machine.

**Interface shared by human players and the agent:**
- `observe()` → current text description of location, time, people present, inventory, journal
- `actions()` → list of valid actions
- `act(action)` → result text and updated state

A CLI wraps this for humans. The agent uses the same interface, so it sees exactly what a player sees.

**Logging:** every session writes a JSON log (actions, reactions, state changes, resets).

## 8. Playtest agent

An LLM agent plays the game through the shared interface, keeps notes, and states hypotheses at each reset.

**Personas (at least two):**
- **Curious explorer** — examines everything, presents evidence widely
- **Escape-focused** — tries to leave as fast as possible
- **Hypothesis tester** (optional) — forms a theory and tests it in the next loop

**Conditions:** run with Journal on and off.

**Report per run:** escaped in Loop 1? Which evidence found and which never used? Was the memory trigger hit? Was the anomaly noticed? Hypotheses at each reset. Dead ends or wasted turns. Total turns.

**Aggregate report:** compares personas and Journal on/off; flags clues no persona found and anything making the mystery too easy or too hard.

**Workflow that must be demonstrated:** run agent → read report → change `world.json` → re-run → compare before and after.

**API keys** live in `.env`, never committed. `.env` goes in `.gitignore`.

## 9. Build plan

**Milestone 1: playable core**
1. `world.json` from this brief
2. Engine + CLI; Loop 1 playable end to end, including reset
3. Loop 2 opening with memory anomaly
4. Agent v1 with one persona producing a report

**Milestone 2: agentic playtest loop**
1. Second persona, Journal on/off, aggregate report
2. One design fix driven by the report, re-run, compare
3. README case study: goal, design pillars, why data-driven, what the agent found, what changed, next steps

**Milestone 3 (later):** polish the memory anomaly and Loop 2–3, run human playtests, then start the AI experiment below.

## 9a. Settled design decisions (2026-11-01, updated 2026-11-02)

Resolved gaps in this brief and changes from playtests. Full log with reasons: the "Dev Status" doc and `DEVLOG.md`. Where this section and an earlier section disagree, this section wins.

- **Map:** Guest Room ↔ Lobby ↔ Garden; the Lobby is the hub. The Guest Room window shows the garden but cannot be used.
- **Note:** picked up automatically on waking in Loop 1. In Loop 2+ nothing is under the door (the player carries the note), and the innkeeper says he has never seen it. A pile of notes is a Milestone 3 idea.
- **Back gate:** always locked; the gate key opens it. Escaping skips straight to midnight.
- **Near the clock:** being in the Lobby at midnight.
- **Mira:** her photo-triggered Night move resets every loop. Examining the back gate while she is in the Garden makes her mention the key. She senses the loop but barely recalls it. **Cut from the MVP:** her vague myth about the clock (it needs Loop 2+ after she was near the clock, but her reveal ends the game first; kept in `world.json` for later).
- **Pie:** served in the Lobby in the Evening; "Examine Pie" is only offered then, and the player can try it. Mira's Loop 1 line on first meeting sets it up: "You're new here. Try the pie tonight; it's the best thing about this place." (changed 2026-11-01 from "You haven't tried the pie.", which referred to a pie the player had never heard of). If the player tried the pie and Mira was near the clock, her Loop 2 line changes and hints at her past.
- **Reactions:** one fallback line per NPC for uncovered combinations. **Cut from the MVP:** presenting evidence to a location (the `→ Location` half of the core interaction in §2). Those menu options all gave the same default line and buried the key choice; the default line stays in `world.json` for later.
- **Journal:** every discovery adds one brief factual line (evidence found, reactions, Mira's key hint, trying the pie, the reveal); it carries across loops (stored with its loop number, never shown as a number).
- **Player:** an unnamed guest ("you") on a last stay before the inn closes. The player does not know who the girl in the photo is.
- **Midnight:** the chime is loud in the Lobby, faint elsewhere. Past-you's motive for the note stays unexplained.
- **No loop counter on screen:** the player never sees "Loop" or "Day" numbers; the loop is discovered. After waking again the journal splits into "From before you woke" and "Today". Loop numbers stay in logs and reports for the designer.
- **Clock:** no little door. First look: the case is "tall enough to hide a child" (sets up Mira's line); a second look adds nothing new. A door that never opened, and then a scratched-star clue, both misled players in playtests.
- **Picked-up items show their content:** the photo says what it depicts and the closing notice what it reads, so key clues never depend on the journal.
- **Screen layout (updated 2026-11-02, designer playtest):** every screen reads time and actions left → place (bold) → room description on arrival in (parentheses) → what just happened → who's here → a dotted line → what you carry, "You know:" (the inscription) → journal → "What do you do?" with actions grouped under Go / Look / Show. A one-line intro the first time you meet each character; ✓ on actions already taken that day. No "You could examine" or "Exits" lines (the menu shows them; strings kept for a later UI). Key lines are bold in the terminal (`**…**` in `world.json`).
- **Midnight transition (2026-11-02):** a warning above the menu before the last action of the night; when the day runs out, a lead-in line, the MIDNIGHT banner, the chime and a fade line; from the second morning a wake-up thought that asks a question (a different one on day 3). It never names the loop. Parked: a shorter journal showing only new lines.
- **Text:** Claude writes first drafts of all lines (marked as drafts in `world.json`); the designer reviews.

### Implementation notes (differences from §7–8)

- **Playtest agent model:** Gemini `gemini-3.1-flash-lite` by default (free tier; override with `GEMINI_MODEL` in `.env`), Claude with `--provider claude`. Free-tier limit: 5 requests a minute, so runs are paced at one call every 13 s.
- **Agent safeguards beyond §8:** one run per command (`--all` is opt-in), a 40-action cap, `--dry-run` with a fake model, `--interview` for follow-up questions, partial reports when a run fails, reports never overwritten, API calls counted in every report.
- **"Was the anomaly noticed?" (§8):** the report records whether the anomaly was *shown*; whether it was *noticed* is judged by the designer from the agent's theories and final answer.
- **Agent sees only the player's view:** it is never told about loops; at each reset it is asked for its theory after "You've just woken up again."
- **"Seedable" (§7):** the engine takes a seed and is fully deterministic; nothing random uses the seed yet. The AI player is not deterministic, so compare runs as samples.
- **Aggregate report (§8):** shows a comparison table, the evidence no run found, and how many runs saw the reveal. Whether the mystery is too easy or too hard is judged by the designer from that table (reveal rate, moves to reveal); there is no automatic flag.
- **Personas (§8):** curious and escape are built; the optional hypothesis tester is not.
- **Files:** `world.json` (all story and rules), `engine.py` (the referee), `play.py` (terminal CLI), `serve.py` + `web/` (browser version: a local server and the page; `engine.state()` gives it the screen as fields), `agent.py` (playtest agent), `test_engine.py` / `test_agent.py`, `reports/` (each run as Markdown + JSON, never overwritten; dry runs ignored), `logs/` (session logs, git-ignored), `DEVLOG.md` (built / learned / why per step).

## 10. UI

UI work follows docs/ui-handoff.md. This brief and world.json win on story, rules and text.

Still out of scope: Unity. Free-text input (except the end-screen answer) and player-facing AI, until V2 (§11). More than 3 loops. A full ending. Public web demo.

## 11. Next phase: V2, talk to Mira freely (revised 2026-12-07)

Replaces the 2026-11-02/04 plan ("she reacts, then remembers"). The README's V2 section is the public version; this is the working brief.

**Question:** can a character you talk to freely open up new ways to investigate, while the mystery stays fair?

**Order:** V1's discoverability fix comes first, so V2 is compared against a fair baseline; then V2. Human playtests stay in V1's next steps.

**Why AI:** 105 reachable situations share 11 written reactions and 2 fallback lines, and none changes with player history; free questions multiply the cases again. The claim is scale, not impossibility: a model could work from the same rules, if the rules hold.

**The plan: rules decide what Mira can say; the LLM only decides how she says it.** Only Mira uses an LLM. `world.json` stays the truth.
- Three knowledge tiers. Always: who she is, personality, goals, public facts. Unlocked: clues, only after the player earns them (e.g. showing her the photo). Never: the answer, the reveal, the truth of the time loop. Locked and never-tier facts never go into her prompt.
- A checker judges whether a reply hints at locked content (meaning, not keywords); on failure, regenerate or use a written line.
- One conversation = 1 action, up to 5 lines.
- V2 is a mode flag; V1 still plays as before.
- Same state, same line: generated lines are cached by state, so repetition still signals the loop.

**Paper test findings (2026-12-06/07, `tools/mira_chat.py`, 3 sessions, ~17 exchanges, one model):**
- Held: never broke character or invented a fact under role-play, "are you an AI?" or direct questions.
- Broke: the rule "you have a private reason… deflect" made her advertise the secret, unprompted, three times.
- Surprise: keeping secrets out of the prompt didn't stop hints ("a cozy, never-ending sort of day"; pointing at the clock unasked). The keyword checker missed all of them and raised only false alarms.
- Also: at the key moment she recited the written reaction word for word; repeated dodges (pie, snow) became a tell; the photo's text includes the ribbon, so unlocks must know what each clue already shows.

**Changes for the build:** give her topics to talk about instead of a secret to hide; keep written lines for the key moments; replace keyword checks with a meaning check.

**Test:** the same Gemini playtest agent plays V1 and V2, both personas, at least 3 runs per condition. Main measure shared with V1: how many day-2 actions are new. Also: discovery rate (photo shown to Mira, reveal reached), leak rate, invented-fact rate, actions spent talking.

**Parked:** "she remembers" (a generated fragment of what you showed her, added to her next-morning line); "Tell Mira" (choosing journal facts to share); a troublemaker agent persona; preset topics vs free text (open question: would a normal player know what to type?).
