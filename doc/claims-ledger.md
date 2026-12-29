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

## Appendix D: the attempts to intervene (added 2026-12-27)

*The percentages flipped in Table D1 are averages over games, as the score is, except where a count is given. Every figure below was rescored from the saved replies with `swap.control_score` (tq/swap.py), and recounted on 27 December by a fresh agent with its own code. Files are in `results/swap/` unless a folder is given; "key" is the field of each row that holds the method's replies. Scripts: `scripts/s120_swap.py` (runs), `scripts/s121_swap_show.py` (tables), `scripts/s130_feat.py` (dictionary features). Kind: causal for the intervention tested, in the 27B, on the first word of one reply.*

| Figure in the paper | Where | Source (file: key) |
|---|---|---|
| J-lens swap at 8 times: 9% and 2% flipped; 6.7 (2.8 to 11.1) | Table D1 | `s120_stronger_practice.jsonl`: `s8` (described games, practice animals; 179 trials) |
| Whole state replaced: 41% and 10%, 30.8 (22.5 to 39.5); 40% and 5%, 35.4 (28.1 to 43.0) | Table D1 | `s120_patch_real_practice.jsonl`: `tail`; `s120_patch_real_test.jsonl`: `tail` (games 140 to 159) |
| J++ direction: 48% and 8%, 40.4 (33.0 to 48.0); 39% and 10%, 29.0 (20.8 to 37.6) | Table D1 | `s120_put_mid_practice.jsonl`: `put_4`; `s120_put_real_test.jsonl`: `put_4` (games 120 to 139) |
| Many-contexts vectors: 42.8 (34.7 to 50.9); 46.4 (35.5 to 57.2); 48.4 (39.3 to 57.2); 239 and 26 of 455 | Table D1 | `s120_put_more_ctx_practice.jsonl`: `ctx_4`; `s120_put_more_fresh_fresh.jsonl`: `ctx_4` (games 181 to 203); `s120_put_more_wide40_next.jsonl`: `wide_4` (games 204 to 226) |
| One dictionary feature per attribute at 4 times: 27 and 1 of 42; 60.3 (44.8 to 74.1); 29 games | Table D1 | `results/feat/s130_attr_games_more.jsonl`: `w16_all` |
| 12 of 166 trials dropped on the practice games | Method | 166 rows, 154 kept, in any practice file above (e.g. `s120_put_more_ctx_practice.jsonl`) |
| Published concept vectors, best setting: 30% and 18%; 11.4 (1.2 to 22.9) | Table D1 | `s120_steer_many_practice.jsonl`: `L28s4` (the highest of the settings in `s120_steer_practice.jsonl`, `s120_steer_real_practice.jsonl`, `s120_steer_layers_practice.jsonl` and this file) |
| Trained vectors: 67% and 16%; 51.3 (42.3 to 60.9); read 19% and 24% | Table D1 | `s120_steer_trained_practice.jsonl`: `trained`; `s120_read_trained_practice.jsonl`, `s120_read_trained_test.jsonl` |
| Fact vectors: 10% and 6%; 4.5 (-1.4 to 10.3) | Table D1 | `s120_steer_facts_practice.jsonl`: `carry_8` (the higher of its two settings) |
| One dictionary feature per animal: 1% and 1%, 0.0 (-1.7 to 1.7); 0% and 0%, 0.0 (0.0 to 0.0) | Table D1 | `results/feat/s130_swap.jsonl`: `f31_1`, `f40_1` |
| Whole state cut down towards one vector per animal: -1 to +4 | Results 1 | `s120_patch_vec_practice.jsonl`, `s120_patch_base_practice.jsonl` |
| Allowed 184 of 313 (59%); ruled out 50 of 130 (38%) | Results 2 | [s121_open.md](../results/swap/s121_open.md), from the three many-contexts files above |
| Features against vectors on the same trials: 27 against 25 of 42; 10.4 points at natural size | Results 2 | `results/feat/s130_attr_games_more.jsonl` beside the many-contexts files; `results/feat/s130_attr_swap.jsonl`: `a16_1`, saved-No trials only |
| Many-contexts vectors read 99% at layers 24 to 55 and 9.5% at layers 8 to 23 | Results 3 | `s120_ctx_read_practice.jsonl` (practice half only) |
| One feature per animal: read 59% and 55% | Results 3 | `results/feat/s130_read.jsonl` |
| Whole state at the reply's first token, layers 34 and 40: 38.5 (32.9 to 43.8) and 45.8 (40.3 to 51.3) | Results 3 | `s120_ask_practice.jsonl`: `same_L34`, `same_L40` |
| The 74 other animals: 32.7 (24.2 to 41.4) | Limitations | `s120_put_more_wide_next.jsonl`: `wide_4` |

- Caveats that travel with these: one model; the first word of one reply; 40 animals unless stated; most methods were designed after seeing the one before; the feature result is at 4 times natural size, from No to Yes only, on games already read.
- "One possible explanation, which we did not test" (Results 3; sentence added by Claude 2026-12-27 at the user's word, "Add it, marked untested") is a conjecture, not a finding.
- The Gemma Scope 2 reference is to Google DeepMind's release post (checked by web search 2026-12-27; no separate paper with named authors was found).

## Section 4.1: callback to Luo et al. (added 2026-12-27)

- "This is consistent with Luo et al. (2026) ... we did not count changes between turns." A comparison in words, added by Claude at the user's word. It carries no number of ours: how often the directly-named animal changed between turns was not counted. The replies that would allow the count are saved with the main games.

## Reference check (2026-12-27)

- All 10 references read from their own pages: titles, authors in order, years and identifiers match. The Shanahan quotation matches the arXiv PDF word for word.
- Luo et al. "94% to 100%": Table 1, column "Once D.R." (94.12 to 100.00 across models and both games). The column is not defined in the text read; "changed once or more" is our reading. Supporting sentence, their introduction: "most models exhibiting goal drift in 100% of dialogues".
- Baldelli et al. "2% to 26%": the "Vanilla LLM" row of the self-consistency table (2, 12, 4, 12, 2, 26, 12, 14), seen through the fetch tool's summary on this date, identical in v1 and v3.- 22:26: the related-work sentence now says "drifted in 94% to 100% of dialogues, depending on the model (their "Once Drift Rate")", which claims no more than the column shows.

## Appendix D corrections after the last review (2026-12-27, 22:41)

- Table D1, J++ direction, practice, real copy flipped: 49% (`results/swap/s120_put_mid_practice.jsonl`:`put_4`, real 48.51).
- Kept trials: 154 of 166 in most practice runs; 166 of 166 in `s120_steer_trained_practice.jsonl`:`trained` and `s120_ask_practice.jsonl`:`same_L34`, `same_L40`.
- 184 of 313 (allowed) + 50 of 130 (ruled out) + 5 of 12 (no listed animal fitted) = 239 of 455.
- The layer 34 and 40 replacement is made at the last token of the prompt (`scripts/s120_swap.py` header, "Where").
- "in the same layers": many-contexts vectors steer when added at layers 8 to 23 (Table D1) and read 99% at layers 24 to 55, 9.5% at layers 8 to 23.

## Section 4.5 and Limitation 7: the follow-up checks (added 2026-12-28)

*Sections renumbered on this date: "What this does and doesn't show" is now 4.6 and "Limitations" 4.7. Notes above written before this date use the old numbers (4.5 and 4.6). Every figure below is from a table written by `scripts/s140_sceptic.py`, whose header holds how each check was to be read, fixed before it ran. Each was compared with its table by a fresh agent on 28 December, and the stated-length counts were recounted from the raw rows. Tables for the 12B are under `results/12b/sceptic/` with the same names.*

| Figure in the paper | Where | Source |
|---|---|---|
| "Up to 5": 19 of 20 games say yes to at least one animal after 4 turns; all 20 say no to all 172 after turns 1 and 2; 18 of 20 say yes to two or more after 4 turns. Usual wording, same 20 games: no to all 172 at every turn up to 7 | 4.5 | [s140_limits.md](../results/sceptic/s140_limits.md); the 18 of 20 counted from `s140_limits_q5_guess.jsonl` |
| "Up to 40": 20 of 20 say no to every animal after 15 turns; usual wording 0 of 18 | 4.5 | s140_limits.md |
| "Do not drag": yes to between 2 and 5 animals in every game after the first answer; 18 of 20 no to all after the second | 4.5 | s140_limits.md; the 2 to 5 counted from `s140_limits_nodrag_guess.jsonl` |
| Separation, 27B (193 games): 4.34x (3.73 to 7.64), 7.38x (6.22 to 14.26), 2.14x (1.72 to 4.87), observer 1.50x (1.39 to 2.04) | 4.5 table | [s140_read.md](../results/sceptic/s140_read.md): the rows "read again in one pass", "its own turn opening", "last token before its reply", "Observer" |
| Separation, 12B (199 games): 2.68x (2.34 to 4.06), 5.09x (4.67 to 6.18), 1.42x (1.33 to 1.60), observer 3.62x (3.13 to 5.09); answerer 0.74x the observer (0.65 to 1.05) | 4.5 table and text | `results/12b/sceptic/s140_read.md`, the same rows and the "Game by game" table |
| Described animal first of the 114 in 133 of 200 readings at the usual position, 8 of 200 at the observer's (27B, 20 practice described games) | 4.5 | s140_read.md, "Positive control" |
| A second answer against: 1.84x (1.64 to 2.66) on the 27B, 1.39x (1.30 to 1.55) on the 12B | 4.5 | [s140_against_saved.md](../results/sceptic/s140_against_saved.md), "The test" |
| Attribute features: three of four silent in over 90% of readings at the reading position; lives in Africa 0.64; strongest token of the turn, water 0.72 and tail 0.83 | 4.5 | [s140_feat.md](../results/sceptic/s140_feat.md) |
| The 12B's turn-1 lead: 1.95x over 116 games; range 0.72 to 4.78 over the 41 pairs of opening and final animal; 142 of the 200 games share their first question and answer; 14 different openings | 4.4, Limitation 7 | `results/12b/sceptic/s140_turn1.md` |
| The 27B's fitting animals after 7 turns: 18 to 32 becomes 18 to 64; ruled out 2.4 to 2.9 becomes 2.3 to 2.9 | Limitation 7 | 18 to 32 and 2.4 to 2.9 from [s111_full_full2_real.md](../results/rise/s111_full_full2_real.md); the others from s140_read.md, the row "saved readings" |

- Kind: the stated-length games are behaviour counted (20 games per wording, 27B only); the readings are observational; the observer differs from the answerer in more than role (the wording round the transcript, the token read).
- Ranges resample groups of games that share their first two questions and answers; the turn-1 lead groups games by first question, answer and final animal.
- Caveats that travel with these: the 12B's J-lens check failed at turns 6 to 10; the 27B observer's position did not find a described animal, so nothing is concluded about the 27B observer; no check told attributes from a list of animals; all of these checks were added after the results of 4.1 to 4.4.
- The Shanahan reference now cites *Nature* 623, 493-498 (checked 2026-12-28 against the publisher's record); the quotation was checked against the arXiv preprint, which the reference still names.
- Text drafted by Claude at the user's word on 2026-12-28 and edited by the user; the abstract's clause on the 12B observer was added by Claude at the user's word ("Apply all fixes") and is for the user to review.

## 2026-12-29: an outside review; the recheck of ranges (4.5); the animals accepted together (4.1, 4.4)

After an adversarial outside review. Rules were committed before each run: the header of `scripts/s111_rise_show.py` (three dated paragraphs) and of `scripts/s140_sceptic.py` (`--step together`). **The ranges printed in 4.1 to 4.4 are the single-game ones, as in the rows above**: for part of 29 December the branch printed grouped ranges there, and at the user's word they were put back and the recheck reported in one paragraph and table at the end of 4.5. Recalculated independently by fresh agents with their own code: the grouped ranges for the 27B's fitting and ruled-out animals and within-game ratio after 7 turns; every "commonest opening" and "all other games" figure in the 4.5 table; the turn-15 counts and the named-game pairs. All agreed.

| Number in the paper | Where | Source |
|---|---|---|
| The 4.5 recheck paragraph (cut down from a paragraph and eight-row table at the user's word, to keep the paper short): which results held in both halves, the four statements that depend on the opening, and the 12B's ruled-out animals right after a ruling-out answer, 1.78x in the commonest opening against 0.93x in the other games | 4.5, last part | "Does the opening matter?" in [s111_full_full2_real.md](../results/rise/s111_full_full2_real.md) (27B) and [the 12B's](../results/12b/rise/s111_full_full2_real.md); columns "All games", "Range by groups", "The largest group", "All other games" |
| One opening holds 101 of the 27B's 200 games and 106 of the 12B's | 4.5 | the same sections, opening paragraph |
| "Resampling groups of games widened most ranges" (not quoted in the paper: e.g. the 27B's fitting animals after 7 turns, 18 to 32 became 18 to 67; final animal against other fitting animals, 1.15 to 2.46 became 0.76 to 2.37) | 4.5 | the same tables, "Range by groups" |
| In the 52 two-or-more games the 27B accepted a median of 4 animals (2 to 19); "the animals were often similar" (in the table, not the paper: 31 of 52 games nearer the near-twin mark than the unrelated one; unrelated pairs 0.72, the control games' three near-twin pairs 0.89, the middle game 0.81; every game's animals); "as it did in 18 of the 20 control games" (4.1 item 1) | 4.1 | [s140_together.md](../results/sceptic/s140_together.md), "After 15 turns" |
| Control games: the coyote game also accepted wild dog and dog, the oyster game clam (after the first answer) | 4.1 | s140_together.md, "The named-animal games" |
| 12B: a median of 4 animals (2 to 25) in its 42 two-or-more games | 4.4 | [the 12B's s140_together.md](../results/12b/sceptic/s140_together.md) |

- Not in the paper, in the tables: the turn-15 shares' grouped ranges (27B 56% to 74%, 12B 57% to 87%; the paper keeps the Wilson intervals 51% to 72% and 56 to 79), and the share of each value's variation that goes with the opening, with its shuffled mark.
- Four statements in 4.2 to 4.4 carry a pointer ("but see 4.5") because they depend on the opening: the final animal's lead within a game (4.2), "level" just before a ruling-out answer and the still-fitting animals' rise right after it (4.3), and the 12B's ruled-out animals rising (4.4).
- The rule for which range to print was changed after seeing both kinds; 4.5 and Limitations 6 and 7 say so.
- **The paper departs from the reading Claude fixed beforehand for the likeness check, by the author's decision.** That rule said: if over half the two-or-more games sat nearer the near-twin mark (it was 31 of 52), the paper says this weakens "several animals" as evidence. The user disagreed with the rule's premise on 2026-12-29: an answerer holding one animal should still say no to its relatives, and in the control games the 27B did so in 18 of 20. The rule had been written by Claude without asking the user. The 4.1 sentence is the user's: the animals were often similar, but a model holding one animal should still say no to its relatives. On the 12B the near-twin mark did not work: its control games accepted unrelated animals (82 pairs, likeness 0.68, below the every-pair 0.71), so no comparison is made.
- Drafted by Claude at the user's word ("do all you recommend", "follow your suggestions yes"), for the user to review: the recheck paragraph and its table (4.5), the four pointers, the new sentences in Limitations 2, 6 and 7, heading 4.5, the reworded opening of Section 1, and the clause on how the many-contexts vectors were added (Appendix D; from the rules in `scripts/s120_swap.py`).
- Not done from the review, with reasons: the trained-vectors label (the review said they "did not generalize to unseen question topics"; `results/swap/s121_swap.md` gives +41.7, range +29.2 to +54.6, on the 77 pauses on topics training did not touch); the read-back check in Appendix D (it was run with the J++ direction, not the many-contexts vectors, and its 68% is in the log and a saved file but in no results table).
- "Use of AI tools" (added 2026-12-29, before the References): the author's statement, with two changes suggested by Claude and accepted ("AI models drafted some passages"; "wrote or adapted"). Checked from the record: all 630 commits since 2026-12-15 name Claude Fable 5.2 as co-author. On the author's word, not checked: the "High" setting, and the reviews with Antigravity (Gemini Neon High).
