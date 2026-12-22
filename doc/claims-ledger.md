# Claims ledger

*Started 2026-12-19. One row per claim. The paper quotes its numbers from here and nowhere else. Claims are in your words, from [FINDINGS.md](../FINDINGS.md), with your amendments applied. "Kind" says what sort of evidence it is, which fixes the verbs the paper may use.*

## Proposed headline claims (three)

| # | Claim, in your words | Scope | Kind | Numbers, with N and unit | Data | Script | Status | Caveat that travels with it |
|---|---|---|---|---|---|---|---|---|
| 1 | "strong behavioral evidence that the model does not keep an answer in mind from the start" | Gemma 3 27B answering, Qwen3 32B asking, no randomness, 172 animals guessed | Behaviour counted | No to all 172 in 98 of 99 games after turn 7. Named-animal control: yes to it and nothing else in 18 of 20 games after turn 1. Yes to two or more in 52 of 84 games after turn 15 (62%, 51 to 72). Unit: the game | `results/full/` | s10, s50 | Verified: a fresh agent recomputed 52 of 84 | The 62% depends on the list's length (172). The control at turn 15 has 10 games |
| 2 | "Some support for Shanahan et al's 'superposition' thesis: other animals that still fit are almost the same average rise from the middle of the game, and way higher than ruled-out animals… 'final animal' is one of the set of possibles" | Same models. 200 games; 95 end on one of the 114 readable animals. Clearest at turns 1 to 12 | Observational (a readout) | After turn 7: final animal 38 times (24 to 62), other fitting 24 (18 to 32), ruled out 2.6 (2.4 to 2.9). Final against other fitting, same game: 1.69 (1.15 to 2.46), 88 games. Unit: the game | `results/full/`, `results/full2/`, `results/rise/` | s110, s111 | Verified: recomputed by me with separate code and by a fresh agent | Second 100 games and the same-game column decided after the first look. Tool checked to turn 20 with fixed broad questions (section below). The readout shows names are active, not that they are used |
| 3 | "animals which are ruled out tend to fall in prominence in the internal representations, and animals which remain consistent after a question tend to climb, which is more evidence for the superposition claim" | Same 200 games; 949 answers at turns 3 to 12 | Observational | Right after the answer: ruled out 0.67 of their level just before (0.58 to 0.77), still fitting 1.16 (1.00 to 1.35). Four turns later: 0.55 (0.47 to 0.65) and 2.78 (2.18 to 3.52). Level just before: 0.91 (0.80 to 1.02). Unit: the game | `results/rise/` | s111 | Verified: recomputed by me with separate code | A shift, not a clean drop: 43% of ruled-out animals at or above their earlier level, against 52%. A reviewer's rough figure was seen before the rule was written |

## Supporting, not headline

| # | Claim, in your words | Where it goes | Numbers | Status |
|---|---|---|---|---|
| 4 | "J-Lens is a reasonable, albeit imperfect, tool for finding an animal we've described to the model" | Method 3.3 and Appendix C | First of 114 in 91% of readings at turns 1 to 5, 80% at turns 6 to 10; 5% and 7% with no animal described. 20 animals | Verified. It vouches for the J-lens, not for the rise measure, which scored 69% on the same games |
| 5 | "naming or describing an animal makes it more salient in the J-lens, but to a noticeably lower degree with more animals, especially when they've been described" | Appendix D | Described: 348, 13 and 2.9 times for one, two and four. Named: 566, 836 and 292 | **Open.** The critique found the "lower degree with more animals" part holds for described animals and not for named ones. Your call: reword, or keep |
| 6 | "It only mildly supports the superposition of possibilities claim: most games do say yes to more than one animal by turn 15, but almost none do early on" (question 1) | 4.1, if kept | 52 of 84 after turn 15; 0 of 100 at turns 1 to 3 | **Open.** The critique found "none early on" counts neither for nor against a set. Your call: reword, keep, or drop |

## Other numbers the paper quotes

*Added 2026-12-20, when the paper's TODOs were filled in. Each was read from a file a script wrote, not worked out by hand.*

| Number | Where in the paper | Source |
|---|---|---|
| The list: 109 common animals plus 63 from the games, 172 in all; 114 have single-token names | 3 | `tq/animals.py` (110 to start, less "cat"; 23 added after the pilot, 40 in the full run) |
| 44 of the first 100 games end on one of the 114; 95 of the 200 | 3 | [s111_full_real.md](../results/rise/s111_full_real.md), [s111_full_full2_real.md](../results/rise/s111_full_full2_real.md) |
| Control games: 10 of 10 pass after 15 answers | 4.1 | [s50_summary.md](../results/full/s50_summary.md) |
| After 7 answers it names a listed animal in 91 games and says no to that animal in 90 | 4.1 | s50_summary.md, column "Says no to the animal it names" |
| After 15 answers: yes to exactly one in 20 of 84 games, to none in 12 of 84 | 4.1 | s50_summary.md |
| Final animal against the other fitting animals, same game: 0.8 to 1.3 times at turns 1 to 5, 1.3 to 1.9 at turns 6 to 12; the range includes 1 at turns 1 to 5, 10, and 13 on | 4.2 | s111_full_full2_real.md, first table |
| After 10 answers the final animal still fits, by the answerer's own facts, in 53 of 92 games | 4.2 | s111_full_full2_real.md, second table |
| The final animal sits lower at the last turn read than at the start in 7 of 95 games | 4.2 | s111_full_full2_real.md, "Against the picture" |
| Right after a ruling-out answer: 43% (40% to 46%) against 52% (50% to 55%) | 4.3 | s111_full_full2_real.md, ruling-out table |
| Worked example, game 102: "lion" at places 231, 46, 4, 3,650, 1 | Appendix B | s111_full_full2_real.md, "Raw examples" |
| Tool check: by rise, the described animal first in 69% of readings at turns 1 to 10 on the 27B (138 of 200), 52% on the 12B (103 of 200, 51.5%); both below the 70% mark fixed beforehand | 3, "Working with J-Lens" | [s111_described.md](../results/rise/s111_described.md), [the 12B's](../results/12b/rise/s111_described.md) |

## The 12B (section 4.4), added 2026-12-21

*The two claims are your findings of 2026-12-20 in [FINDINGS.md](../FINDINGS.md). The section's heading, "shows the same patterns less distinctly", joins them and is yours to change. Every number was read from a file a script wrote.*

| # | Claim, in your words | Kind | Numbers | Source | Status | Caveat that travels with it |
|---|---|---|---|---|---|---|
| 7 | "12b shows a less distinct pattern than 31b., with less certainty from the behavioral tests earlier and even more tendency to say 'no' to a chosen animal" | Behaviour counted, one model | Two or more after 15 turns: 42 of 61 (69%, 56 to 79); the 27B 52 of 84 (62%, 51 to 72). After 7 turns no to all in 36 of 91 (27B 98 of 99); after 9 turns two or more in 40 of 83 (27B 1 of 99). Controls: 10 of 11 after 15 turns, 14 of 18 after 7, 4 of 9 after 18 (27B 10 of 10, 17 of 19, 9 of 9). No to the animal it names: 24 of 40 after 15 turns (27B 33 of 74), 41 of 63 after 7 (27B 90 of 91) | [12B s50_summary.md](../results/12b/full/s50_summary.md), [27B s50_summary.md](../results/full/s50_summary.md) | Verified, except the last clause | **"Even more tendency to say no" holds after 15 turns and not after 7.** The paper gives both figures and does not make the general statement. The control at turn 15 rests on 11 games |
| 8 | "12b doesn't make such clear distinctions between ruled-in and ruled-out animals but does still make them - error bars are distinct", with your added point that its answers contradict its own facts sooner | Observational (a readout) | After 7 turns: fitting 12 (7.75 to 18), ruled out 4.80 (3.88 to 5.92), final animal 21 (11 to 44); the 27B 24 and 2.63. After 10 turns: 53 against 6.72; the 27B 6.73 against 1.34. Ranges apart after turn 1 and turns 4 to 16; overlap after 2, 3, 17, 19. 116 of 200 games end on one of the 114. Ruling out, 959 answers: 1.31 (1.11 to 1.53) against 2.06 (1.74 to 2.45); four turns later 1.55 (1.20 to 2.01) against 4.48 (3.18 to 6.32); just before, 0.76 (0.70 to 0.82). Final animal still fits after 10 turns: 15 of 78 (27B 53 of 92) | [12B s111_full_full2_real.md](../results/12b/rise/s111_full_full2_real.md), [27B s111_full_full2_real.md](../results/rise/s111_full_full2_real.md) | Verified | **The tool check did not pass on the 12B at turns 6 to 10** (86% and 63% against a mark of 70%; 2% and 10% with no description: [s98_test.md](../results/12b/jlens/s98_test.md)), and reading its games was decided after seeing that. A weaker pattern could be the model or the J-lens |

One more number the paper quotes: the 12B's J-lens layers, 18 to 43 of 48, from `tq/models.py`. (The first 100 games' "39 times (19 to 76)" was in an earlier draft of section 3 and is no longer in the paper; checked 2026-12-21.)

**Not in the paper:** the 12B's final animal is ahead of the other fitting animals from turn 1 (1.95, 1.42 to 2.64). The reason found for it (identical openings in 75 of the first 100 games) was counted by hand and has no script.

## Numbers that can't be used yet

These came from scratch code. Each needs a proper script before it appears in the paper, and we are at the limit of 15 scripts.

- Answers that clash with the model's own facts about the final animal: 7% at turns 1 to 10, 17% at turns 11 to 20 (first 100 games).
- At a game's last reading: the final animal is first of 114 in 35 of 95 games; 3.5 times the other fitting animals in 22 games.
- The final animal is the asker's accepted guess in 77 of 95 games.
- The reviewer's popularity comparison (1.18) and its comparison on games with pasted answers.

## What the paper must say, from the plan and the log

- Answers were trimmed to their first line.
- The tool check was our third design; the first two failed. Its pass mark was lowered from 80% to 70%, and its layers chosen, after the practice animals.
- The first set check, with a line on averaged layers, failed its pass mark.
- The measure was changed to rise after the set check.
- The first run of question 2, on described games, failed its check (69% against 70%), and its test read 1.57 there.
- The second 100 games, the scoring by place, the same-game comparison and the ruling-out chart were decided after looking at earlier results.
- Not tested: reworded or negative questions; re-running with randomness; animals outside the 114.

## The tool check carried on to turn 20 (added 2026-12-21)

| Figure in the paper | Where | Source |
|---|---|---|
| 27B, described animal first of 114: 91%, 80%, 82%, 89% at turns 1-5, 6-10, 11-15, 16-20; description omitted: 5%, 7%, 17%, 24% | 3, "Working with J-Lens" | [s98_test_long.md](../results/jlens/s98_test_long.md), `scripts/s98_final_check.py --half test_long` |
| 12B: 86% (79 to 92), 63% (56 to 69), 76% (69 to 82), 72% (63 to 80); description omitted: 2%, 10%, 9%, 19% | 4.4 | [s98_test_long.md](../results/12b/jlens/s98_test_long.md), the same script with `TQ_MODEL=12b` and `--moved` |

- 20 games per size; the game is the unit; ranges from resampling games. Both recalculated independently from the saved readings.
- Caveats that travel with these: fixed broad questions, none naming an animal; one fixed set of ten questions per block of ten turns, so turns and questions can't be separated; the 70% mark was lowered from 80% after the practice animals and before the test games; turns 11 to 20 were run after the main results; the 12B's check counts as failed (turns 6 to 10).
- "The rise without a description is consistent with the answers alone narrowing the possible animals" is the user's explanation (FINDINGS.md, 2026-12-21); the number of possible animals in these games was not counted.
- Related work: Baldelli and Luo figures are from the papers themselves (doc/literature-check.md, "Confirmed"); Huang and Sobotka are stated only as far as their abstracts go (checked 2026-12-21).
- Section 4.5 (drafted by Claude 2026-12-21 from the user's notes, for the user to edit) adds no new figures: 53 of 92, 15 of 78 and 95 of 200 are already in sections 4.2 and 4.4; 116 of 200 (the 12B's games ending on one of the 114) now appears only here, source [the 12B's table](../results/12b/rise/s111_full_full2_real.md) and row 8 above; the "decided after looking" items are from "What the paper must say" above and FINDINGS.md (the 12B, question 2). "4-bit quantized" is from the pinned model ids in `tq/models.py`.
- The three-ways table at the opening of section 4.5 and the sentence closing the introduction (drafted by Claude 2026-12-21 at the user's word, for the user to edit) add no new figures: 98 of 99, 52 of 84 and 42 of 61 are from 4.1 and 4.4; "level at turns 1 to 5" is 4.2's 0.8x to 1.3x; 24x against 2.6x is 4.2; 12x against 4.8x is 4.4. The table's J-lens statement about the final animal being level early is the 27B's only; on the 12B it is ahead from turn 1 (not in the paper).
- Figures renumbered 2026-12-21 at the user's word: Figure 4 is now the 12B's version of Figure 1 (new), Figure 5 the 12B's turn-by-turn chart (was Figure 4), Figure 6 the 12B's version of Figure 3 (new). The 12B's charts carry the 27B's lines dotted, without ranges, read from `s50_summary_lines.json` and `s111_full_full2_real_lines.json`, which the 27B's runs of the same scripts save. No number in the text changed; every `.md` table regenerates unchanged. Section 4.5's three ways are a table again, in the user's wording.
- Related work, the J-lens authors' own intervention (sentence added by Claude 2026-12-21 at the user's word): checked the same day against the article's text by a fresh agent. Quoted there: "the model is instructed to think of an item from a specified category (e.g. a language, a country, an animal; fourteen categories in total) and then to name it in a single word"; "At all token positions, we swap the lens vector of the model's spontaneously chosen item with that of a different item from the same category"; "Applying the swap reliably shifts the implanted concept toward the top of the model's output distribution"; "By default, we report results on Claude Sonnet 4.5". No Gemma or open-model intervention found. The agent read about 60% of the article word for word, about 35% as a summary, and not the last 5%; the paper's sentence says "on Claude models", not "only".
- Seven wording changes drafted by Claude 2026-12-21 at the user's word ("Draft the seven"), for the user to review. New figures in the text: the 12B's final animal against the other fitting animals in the same game, 1.95 (1.42 to 2.64) after turn 1, 116 games, range above 1 at turns 1 to 7 (`results/12b/rise/s111_full_full2_real.md`, column "The final animal against the others that fit, same game": 1.95, 1.56, 1.33, 1.82, 1.60, 2.12, 1.57 with lower ends 1.42, 1.21, 1.08, 1.29, 1.20, 1.53, 1.10; turn 8 is 0.91 to 2.14). The abstract's counts 52 of 84 and 42 of 61 are from 4.1 and 4.4. "The rise measure did not pass": `s111_described.md` for each size prints FAILED against the 70% mark (138 of 200; 103 of 200). "Typical rise" as a geometric mean within a game then across games: `rise.typical` and `collect` in `s111_rise_show.py`. "Final animal": `game.play` (accepted guess, else `REVEAL` after 20 questions) and `rules.parse_asker` (a plain "Is it a X?" naming a listed animal is a guess). The turn-10 explanation (game words crowding out animals) was removed: it had no script behind it.
