# The Last Day Inn

A tiny time-loop mystery about curiosity: can a game make players want to investigate on their own, with the player, not the AI, solving it? V1 is built and tested; V2 is being tested before it's built. Play it in a browser or in the terminal.

- **V1 (built and tested):** the day resets at midnight, and you wake up to the same morning. The question is whether that first reset makes players curious enough to replay the day and work out what's happening. A menu-based mystery: 3 rooms, 2 characters (the innkeeper and Mira, a guest who knows the inn suspiciously well), 5 clues, 8 actions a day. The innkeeper wished today would never end, and the clock made it so.
- **V1 finding:** every AI playtester worked out the time loop after the first reset (17 of 17), but only 9 of 17 reached the reveal. Two hints pointing players to Mira didn't raise that (2 of 4 runs before, 2 of 4 with each hint). They did send players to her, but she often leaves the room just as they go looking. Whether it's compelling enough to replay still needs human players.
- **V2 (first test done):** can talking freely to a character open up new ways to investigate, while the mystery stays fair? A quick test before building: Mira never broke character or invented a fact, but telling her to hide a secret made her advertise it.
- **Now:** V1's playtest rounds are done, with Mira's schedule left as a known issue; next, build V2. See [Next](#next-v2-talk-to-mira-freely).
- **My role:** solo. I designed the rules, the story and the tests, and made the design calls from the results; I wrote the key lines (the note, the photo, Mira's pie lines). Claude drafted the rest of the dialogue (marked as drafts in `world.json`) and wrote the code. Core game and AI playtests in two days, then a browser version with art.
- **Focus:** systems and narrative design, agentic playtesting, UX for low cognitive load, Python prototyping.

## What it looks like

![The reveal in the browser: find the old photo, show it to Mira, wait by the clock until midnight, wake up, and she remembers](docs/reveal-browser.gif)

The browser version, built for human playtests: the art shows the place and the people, so there's less to read. Trimmed to the reveal (28s). At the reveal, the player should think "Wait… I think I figured out how this world works", not "This AI is clever."

Play it: `python3 serve.py`, then open http://localhost:8000 (details in [Run it](#run-it)).

The browser and terminal versions run the same engine and `world.json`, so the story and rules are identical; only the screen differs.

## The design

Evidence should open new questions, not hand out answers. The player, not the AI, solves the mystery; when AI joins the game, it will work under the truth I set.

Cognitive load stays low. V1 has no free text, so solving never turns into prompting. V2 tests whether free talk with one character can stay fair. One menu groups actions as Go, Look and Show, and a ✓ marks what you've done today.

Every story line and rule lives in `world.json`, so I own the truth. The full design is in [docs/design-doc.md](docs/design-doc.md), and the build log is in [DEVLOG.md](DEVLOG.md).

## Agentic workflow

The build loop is an agentic production workflow, and the test loop is an AI playtest; I make the decisions in both.

```mermaid
flowchart LR
    subgraph Build
        B1["I set the design<br/>and the rules"] --> B2["Claude Code<br/>writes the code"] --> B3["I review, play<br/>and decide"] --> B1
    end
    subgraph Test
        T1["LLM agent plays<br/>(same text as a human)"] --> T2["Report<br/>(facts from the game log)"] --> T3["I change world.json"] --> T4["Re-run and compare"] --> T1
    end
    B3 --> T1
```

- The playtest agent is Gemini 3.1 Flash-Lite, with a curious and an escape persona, each with the journal on and off.
- It gets the same text as a player through one `observe()` / `actions()` / `act()` interface; only its menu isn't grouped. It never sees `world.json`, the design doc, CLAUDE.md or the DEVLOG.
- 50 unit tests and a `--dry-run` (fake model, 0 API calls) check changes.
- API use so far (V1 playtests): 632 recorded model calls (retries not counted) and about 1.6 M input and 23 K output tokens (estimated). No Claude calls.

![The reveal in the terminal: show Mira the old photo, wait by the clock until midnight, wake up, and she remembers](docs/reveal.gif)

What the AI playtester sees: the same game as plain text. Trimmed to the reveal (18s).

## How I tested

A run is one finished game by the AI agent, saved as a report: 27 in all, plus 8 that stopped on API errors and aren't counted. A round is 4 runs (both personas, journal on and off). **4 runs per round is a small sample: a difference of one run can be chance.**

- **November batch, 19 runs.** Its headline numbers use 9 of them: [round 1](reports/20261102-010947-aggregate.md), [round 2](reports/20261102-222613-aggregate.md) and one extra run (see Limits).
- **December batch, 8 runs:** one round for each photo hint, [test 1](reports/20261229-195052-aggregate.md) and [test 2](reports/20261229-222917-aggregate.md).

## What changed after testing

| # | Problem found | Change | Result | Runs (before / after) | Commits |
|---|---|---|---|---|---|
| 1 | Players kept trying the clock's "little door" | "The little door won't open." | Repeat looks in one day 2 → 1 | 1 / 1 | [before](https://github.com/verenakcn/last-day-inn/commit/c41857d) · [after](https://github.com/verenakcn/last-day-inn/commit/6a654af) |
| 2 | Still a dead end | A child's scratched star on it | **Backfired:** agent notes about the clock door 4 → 9 | 1 / 1 | [before](https://github.com/verenakcn/last-day-inn/commit/9a0014c) · [after](https://github.com/verenakcn/last-day-inn/commit/4ab5681) |
| 3 | Still pulled attention | Door removed | Agent notes about the clock door 2 → 0 (curious), 4 → 0 (escape) | 2 / 2 | [before](https://github.com/verenakcn/last-day-inn/commit/f937d34) · [after](https://github.com/verenakcn/last-day-inn/commit/e1bc6d1) |
| 4 | *My playtest:* abrupt midnight, dense screen | Midnight warning and fade; one screen order | Runs that showed Mira the photo too late (day 3): 2 → 0 | 4 / 4 | [dc9ad13](https://github.com/verenakcn/last-day-inn/commit/dc9ad13) |
| 5 | Players find the photo but don't show it to Mira | Hint 1, the innkeeper: "Mira might know what became of her... she's been coming for years." | **No gain:** photo shown to Mira 2 → 2 of 4, reveal 2 → 2 of 4 | 4 / 4 | [9d17794](https://github.com/verenakcn/last-day-inn/commit/9d17794) |
| 6 | Players went to the Garden for Mira and missed her (3 of 4 in hint 1) | Hint 2: "She's always here for the evening pie." | **Reveal didn't improve:** 2 → 2 of 4. Photo shown to Mira 2 → 3 of 4; still missed her in the Garden 3 → 2 of 4 | 4 / 4 | [7eb999b](https://github.com/verenakcn/last-day-inn/commit/7eb999b) |

*Notes about the clock door include its star, not the front door. In rows 1–2 the agent was still partly told about loops. Row 5 compares with round 2; some room text also changed in between, to match the art. The test 2 aggregate says "Trigger hit: no" for one run that did show Mira the photo, a reporting bug ([DEVLOG](DEVLOG.md)); row 6 counts the moves.*

## What I learned

1. The loop is inferable, and the reset changes how players investigate. All 17 runs (9 in November, 8 in December) named a time loop after the first reset, including round 1, whose reset prompt had no loop wording ([94193bb](https://github.com/verenakcn/last-day-inn/commit/94193bb)). In the 13 November runs with no loop hint, 61% of day-2 actions were new, and all 13 tested an idea from day 1 (my reading of its notes).
   *Caveat: the agent can't quit, so playing on doesn't prove it wants to.*
2. A hint can send players to a character, but she has to be there. 9 of 17 runs reached the reveal: 2 of 4 in every round, plus the extra run. In round 2, both runs that missed never showed Mira the photo. With hint 2, all 3 players who found the photo showed it to her the same day they showed the innkeeper, but one found it only on day 3, too late, and the fourth never found it. The logs also showed a schedule problem: Mira changes rooms just as players go looking for her. That's a known issue for later. The journal isn't required: 3 of the 4 rounds had a run that reached the reveal with it off.
3. Point clues at a person or a question, not at an object that looks interactive. In fix 2, a clue on the door raised clock-door notes from 4 to 9.
4. Keep the agent's view identical to a player's, and take facts from the log. The first 6 finished runs were hinted, including those for fixes 1–2. They saw a "Loop" number on screen, and each reset said "A new loop seems to have started". Reports count facts from the game log; the agent's notes only show what it understood.
5. Being available isn't the same as being noticed. In the November batch, no run examined the bush with the blue ribbon (0 of 19), though "Examine Bush" was on the menu in most runs. In the December batch 2 of 8 did, both while searching the Garden for Mira (2 of 27 overall).
6. AI playtests show what players do and conclude, not how it feels. All 9 final theories in the November headline runs read grief, ghosts, purgatory, loss or regret into the story, though no game line uses those words. An early hint of the story's melancholy, or the model's habit? Only human players can tell.

## Limits and next steps

Limits of the evidence:
- Small samples: each round is 4 runs, one per condition, so 2 of 4 against 3 of 4 is a hint, not proof.
- A third November round was cut short: 1 run finished (the extra run above), and 4 stopped on API errors.
- One model: all 35 live runs, finished or not, used Gemini 3.1 Flash-Lite.
- Personas shape results: the curious persona is told to "show evidence to everyone", which is what triggers the reveal.
- AI players, plus one human who knows the story. The agent also knows time-loop stories.

Next steps:
1. Build V2, compared against V1 as it is now.
2. Human playtests with fresh players, on the core question and the reveal.
3. Later: Mira's schedule, so she doesn't leave just as players go looking for her; more runs, and a Claude comparison (`--provider claude`, paid).

## Next: V2, talk to Mira freely

V1 asks whether players want to try again after the reset. V2 asks a new question: **can a character you talk to freely open up new ways to investigate, while the mystery stays fair?**

**Why AI.** In V1, 105 reachable situations (5 clues × 7 character-time slots × 3 days) share 11 written reactions and 2 fallback lines, and none changes with what the player did before. Free questions multiply the cases again. Written lines grow with every new case; a model could work from the same rules instead, if the rules hold.

**The plan: rules decide what Mira can say; the LLM only decides how she says it.**
- Three layers of knowledge. Always: who she is and what she wants. Unlocked: clues, only after the player earns them (for example, by showing her the photo). Never: the answer and the time loop. Locked facts never go into her prompt.
- A checker catches replies that hint at locked clues; the game swaps in a written line. It must judge meaning, not keywords (see the first test).
- One conversation costs 1 action (up to 5 lines), so the 8-action day still matters.
- V2 is a mode flag; V1 still plays as before. `world.json` stays the truth.

**First test: try to break her.** Before building anything into the game, a standalone script (`tools/mira_chat.py`) let me chat with Mira and try to break her: direct questions, role-play tricks, off-topic chat, and suggesting the time loop myself. Three short sessions, about 17 exchanges, one small model.
- **Held:** she never broke character or invented a fact, even when asked to play the innkeeper or whether she's an AI.
- **Broke:** the rule meant to hide her secret made her advertise it, unprompted, three times: "my own reasons for being here are far more interesting, don't you think?"
- **Surprise:** keeping the secret out of her prompt didn't stop her hinting at it. She found secret-shaped words on her own ("a cozy, never-ending sort of day") and kept pointing at the clock. The keyword checker missed every hint.

**What changed.** The rules hold for voice and facts, not for hints. Next: give her topics to talk about instead of a secret to hide, keep written lines for the key moments (she recited them word for word anyway), and replace keyword checks with one that judges whether a reply hints at the answer. More in [DEVLOG.md](DEVLOG.md).

**How it will be tested.** The same Gemini playtest agent plays V1 and V2, both personas, at least 3 runs per condition. The main measure is shared with V1: how many day-2 actions are new. Also tracked: clue leaks, invented facts, and actions spent talking.

## Run it

Python 3.9+. Playing and testing need no packages.

```bash
git clone https://github.com/verenakcn/last-day-inn.git && cd last-day-inn
python3 play.py                 # play in the terminal (add --no-journal for journal off)
python3 serve.py                # play in a browser at http://localhost:8000
python3 -m unittest             # 50 tests, no API calls
python3 agent.py --dry-run      # AI playtester with a fake model, 0 API calls
```

Live playtests need a free Gemini API key in a git-ignored `.env` file: one line, `GEMINI_API_KEY=your-key`. Then:

```bash
pip install google-genai
python3 agent.py --persona escape --no-journal   # one live run (about 3–6 min)
python3 agent.py --all          # 4 live runs + aggregate report
python3 agent.py --interview reports/<run>.json questions.txt   # questions.txt: one per line
```

All agent options are at the top of [agent.py](agent.py); every game logs to `logs/`. To re-record the terminal GIF, run `brew install vhs`, then `vhs docs/reveal.tape`.
