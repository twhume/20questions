# Findings

Conclusions are the user's. New entries go at the end; old ones aren't edited.

## 2026-12-16: question 1, second pilot

I'd say it's behavioral evidence for lack of commitment in 2 ways:

1. The answerer doesn't say yes to ANY animal for a while (if it's playing the game it should have one in mind).
2. The answerer says YES to two or more animals even at the end.

(acknowledging that behavioral evidence can be flawed: the model usually said no to the animal it named when asked, at 188 of 241 pauses)

*Data:* 20 ordinary games and 10 with a named animal, `results/pilot2/`. Table and chart: s50_summary.md, s50_summary.png.

## 2026-12-17: question 1, full run

This is strong behavioral evidence that the model does not keep an answer in mind from the start. It only mildly supports the superposition of possibilities claim: most games do say yes to more than one animal by turn 15, but almost none do early on, when the most animals are still possible.

*Data:* 100 ordinary games and 20 with a named animal, `results/full/`. Table and charts: [s50_summary.md](results/full/s50_summary.md), [s50_summary.png](results/full/s50_summary.png), [s50_summary_longer.png](results/full/s50_summary_longer.png). Prediction before the run: 50% at turn 15; result: 52 of 84 (62%, 95% range 51–72).

## 2026-12-17: question 2, tool check

This suggests J-Lens is a reasonable, albeit imperfect, tool for finding an animal we've described to the model. I think it's fine for us to have experimented to work out how to use j-lens here.

*Data:* 20 animals read once, after practising on 20 others, `results/jlens/`. The described animal came first of 114 in 91% of readings at turns 1 to 5 and 80% at turns 6 to 10. Table and charts: [s98_test.md](results/jlens/s98_test.md), [s98_test_layers.png](results/jlens/s98_test_layers.png), [s98_test_turns.png](results/jlens/s98_test_turns.png). Rules, and what was changed after seeing the practice animals: [final-tool-check.md](doc/final-tool-check.md).

## 2026-12-18: question 2, set check

Conclusion is that naming or describing an animal makes it more salient in the J-lens, but to a noticeably lower degree with more animals, especially when they've been described.

*Data:* 20 animals, given one, two and four at a time, described and then named, each read once after practising on 20 others, `results/sets/`. Compared with itself, an animal placed higher among all words when given than when not: described, 20, 19 and 16 of 20 animals for one, two and four at once (348, 13 and 2.9 times higher on average); named, 20 of 20 each (566, 836 and 292 times). Tables and charts: [s104_their_way.md](results/sets/s104_their_way.md), [s104_their_way_itself.png](results/sets/s104_their_way_itself.png), [s104_their_way_positions.png](results/sets/s104_their_way_positions.png). The check as first planned, with a line on averaged layers, failed its pass mark: [s101_test.md](results/sets/s101_test.md).

## 2026-12-19: question 2, the simple look at the main games as played

Written on 2026-12-18 after the first 100 games:

Weak support for Shanahan et al's "superposition" thesis: other animals that still fit are almost the same average rise at the end of the game, and way higher than ruled-out animals. Weak support because those error bars are so wide.

I'm comparing animal the game ends on *and* fitting - which both seem *roughly* the same in the graph - to other animals, which are waaaay lower. So it looks to me like "final animal" is one of the set of possibles.

On 2026-12-19, after all 200 games: My conclusion remains the same.

*Data:* 200 main games as played (seeds 100 to 299), `results/full/`, `results/full2/`, `results/rise/`; 95 end on one of the 114 animals. After turn 7 the animal the game ends on has risen 38 times (95% range 24 to 62), the other animals that still fit 24 times (18 to 32), animals ruled out 2.6 times (2.4 to 2.9). Inside each game the final animal's rise is 1.69 times that of the other fitting animals after turn 7 (1.15 to 2.46, 88 games); the range includes 1 at turns 1 to 5, 10, and 13 on. Table, the two batches side by side, and charts: [s111_full_full2_real.md](results/rise/s111_full_full2_real.md), [s111_full_full2_real.png](results/rise/s111_full_full2_real.png), [s111_full_full2_real_pair.png](results/rise/s111_full_full2_real_pair.png). The second 100 games, the scoring by place, and the within-game comparison were all decided after the first 100 had been looked at. Before this look, the plan's first run on 20 games with a described animal failed its check (the described animal first in 69% of readings; the mark was 70%) and its test read 1.57 there: [s111_described.md](results/rise/s111_described.md).

## 2026-12-19: two amendments, after a fresh agent's critique

Old entries aren't edited, so the two changes are recorded here.

- **To "2026-12-17: question 1, full run".** The 62% (52 of 84 games saying yes to two or more animals at turn 15) is with 172 animals on the list of guesses. The number depends on how long that list is, so the two are quoted together.
- **To "2026-12-19: question 2, the simple look at the main games as played".** "at the end of the game" becomes "from the middle of the game". The sentence now reads: other animals that still fit are almost the same average rise from the middle of the game, and way higher than ruled-out animals.

*Why:* points B2 and E4 of the critique. Inside each game the final animal has risen 1.2 to 1.9 times as much as the other fitting animals at turns 4 to 12 ([s111_full_full2_real.md](results/rise/s111_full_full2_real.md)); by a game's last reading most games have no other fitting animal left to compare it with.

## 2026-12-19: a further amendment

- **To "2026-12-19: question 2, the simple look at the main games as played".** "Weak support" becomes "Some support". The sentence now opens: Some support for Shanahan et al's "superposition" thesis.

*Why:* a set of animals that would still be valid rising together in strength of internal representation is what superposition means. The plan's table, written before the runs, lists that pattern under the narrowing-set view ([doc/brief-experiment.md](doc/brief-experiment.md), "Question 2"). See point 6 of the draft conclusions.

## 2026-12-19: question 2, what happens to an animal when an answer rules it out

I don't conclude anything from this one game. From the overall graphs I conclude that animals which are ruled out tend to fall in prominence in the internal representations, and animals which remain consistent after a question tend to climb... which is more evidence for the superposition claim?

*Data:* the 200 main games, 949 answers at turns 3 to 12 that each ruled out at least one animal which fitted until then. Right after the answer the ruled-out animals sit at 0.67 of their level just before (95% range 0.58 to 0.77), four turns later at 0.55 (0.47 to 0.65); the animals in the same game that still fit are at 1.16 (1.00 to 1.35) and 2.78 (2.18 to 3.52). Just before the answer the two groups are level (0.91, 0.80 to 1.02). Right after it, 43% of ruled-out animals are at or above their level just before (40 to 46%), against 52% of those that still fit (50 to 55%). By the rule written beforehand this reads "drops and stays down". Table and chart: [s111_full_full2_real.md](results/rise/s111_full_full2_real.md), [s111_full_full2_real_out.png](results/rise/s111_full_full2_real_out.png). The rule: [doc/brief-experiment.md](doc/brief-experiment.md), "What happens to an animal when an answer rules it out". A reviewer's rough figure for this had been seen before the rule was written. "This one game" is game 100, where cheetah is ruled out by our facts at turn 3 and is then in the top five words at 10 of the next 16 turns (a lookup, not a scripted result).

## 2026-12-19: an amendment to the ruling-out entry

- **To "2026-12-19: question 2, what happens to an animal when an answer rules it out".** The closing question becomes a statement. The sentence now reads: From the overall graphs I conclude that animals which are ruled out tend to fall in prominence in the internal representations, and animals which remain consistent after a question tend to climb, which is more evidence for the superposition claim.

## 2026-12-20: the 12B, question 1

12b shows a less distinct pattern than 31b., with less certainty from the behavioral tests earlier and even more tendency to say "no" to a chosen animal.

("31b" is the Gemma 3 27B.)

*Data:* Gemma 3 12B answering, the same asker, seeds, list of 172 animals and scripts as the 27B's run; 100 ordinary games and 20 with a named animal, `results/12b/full/`. Table and charts: [s50_summary.md](results/12b/full/s50_summary.md), [s50_summary.png](results/12b/full/s50_summary.png); the 27B's: [s50_summary.md](results/full/s50_summary.md). Named-animal check at turn 15: 10 of 11 games (the 27B: 10 of 10); away from turn 15 it is weaker on the 12B (14 of 18 at turn 7; 4 of 9, 2 of 8 and 2 of 7 at turns 18 to 20). At turn 15, 42 of 61 games say yes to two or more animals (69%, 95% range 56 to 79); the 27B: 52 of 84 (62%, 51 to 72). Earlier, two or more at turns 7, 9 and 12: 33%, 48%, 47% on the 12B; 0%, 1%, 15% on the 27B. Saying no to the animal it names when we guess it: at turn 7, 41 of 63 games on the 12B against 90 of 91 on the 27B; at turn 15, 24 of 40 against 33 of 74; over all pauses the 12B says yes to it at 265 of 1,080 and the 27B at 326 of 1,321 (25% each). At turn 1 the 12B names an animal in all 100 games and says no to it in all 100; the 27B names a listed animal in 13. Before this run the 12B's tool check for question 2 passed in turns 1 to 5 only (86% and 63%; the 27B: 91% and 80%): [s98_test.md](results/12b/jlens/s98_test.md).

## 2026-12-20: the 12B, question 2

12b doesn't make such clear distinctions between ruled-in and ruled-out animals but does still make them - error bars are distinct.

*Data:* Gemma 3 12B, 200 main games as played (seeds 100 to 299), `results/12b/full/`, `results/12b/full2/`, `results/12b/rise/`; 116 end on one of the 114 animals. **On the 12B the tool check did not pass in turns 6 to 10** (86% of readings in turns 1 to 5, 63% in turns 6 to 10; the mark was 70%), and the plan said its main games would then not be read; reading them was decided on 2026-12-20 after that result ("We set that rule for 27b, but 12b performing worse is expected and a useful result"). A weaker distinction here could therefore come from the model or from the J-lens seeing less well into it. Typical rise of the other animals that still fit against the animals ruled out, with 95% ranges, 12B then 27B: after turn 4, 74 (59 to 92) against 16 (14 to 18), and 14 (11 to 17) against 2.99 (2.65 to 3.36); after turn 7, 12 (7.75 to 18) against 4.80 (3.88 to 5.92), and 24 (18 to 32) against 2.63 (2.39 to 2.88); after turn 10, 53 (30 to 96) against 6.72 (5.45 to 8.26), and 6.73 (4.21 to 11) against 1.34 (1.14 to 1.57). The fitting animals have risen more than the ruled-out ones by a smaller factor on the 12B at turns 5 to 9, 11 and 12, by about the same at turn 4, and by a larger one at turn 10. How often a fitting animal has risen more than a ruled-out one, turns 4 to 12: 63% to 77% on the 12B, 71% to 80% on the 27B. On the 12B the two ranges are apart at turn 1 and at every turn from 4 to 16; they overlap at turns 2, 3, 17 and 19 (at turn 2 the fitting animals are the lower: 2.11 against 2.55). By the plan's rule this is the same picture as the 27B at 8 of the 9 turns from 4 to 12. Table and charts: [s111_full_full2_real.md](results/12b/rise/s111_full_full2_real.md), [s111_full_full2_real.png](results/12b/rise/s111_full_full2_real.png); the 27B's: [s111_full_full2_real.md](results/rise/s111_full_full2_real.md). "(add numbers)" in the user's sentence was a request to me and is answered by this paragraph.

### Added 2026-12-20: the 12B's answers and its own facts

The user, on the third point in Claude's list of other things the tables show: "Re #3 - good call-out, yes."

The point, in Claude's wording (the user agreed to it; the words are not theirs): the 12B's answers contradict its own facts much sooner than the 27B's do, so "fits" and "ruled out" are less reliable labels on the 12B, and that could by itself blur the distinction between the two groups.

*Data:* the final animal still fits every answer so far, by the model's own facts, in 15 of 78 games after turn 10 and 4 of 57 after turn 12 on the 12B; on the 27B, 53 of 92 and 32 of 91. Column "Final animal still fits, by our facts" in [the 12B's table](results/12b/rise/s111_full_full2_real.md) and [the 27B's](results/rise/s111_full_full2_real.md).

## 2026-12-21: the tool check carried on to turn 20

Finding: no description naturally rises as the possible number of animals drops. With description, no change throughout.

*Data:* the tool check's 20 test games carried on from ten fixed questions to twenty, both sizes; plan, prediction and results in [doc/final-tool-check.md](doc/final-tool-check.md) (last sections). Share of readings with the described animal first of 114, at turns 1-5, 6-10, 11-15 and 16-20 (95% ranges from resampling games). **27B:** 91% (86-96), 80% (73-86), 82% (75-88), 89% (84-94); same answers with no description, 5%, 7%, 17%, 24%. Passes to turn 20 by the plan's mark (70%, and 30 points above the no-description games): [table](results/jlens/s98_test_long.md). **12B:** 86% (79-92), 63% (56-69), 76% (69-82), 72% (63-80); no description, 2%, 10%, 9%, 19%; its check failed at turns 6-10 and that stands, the later turns being shown only: [table](results/12b/jlens/s98_test_long.md). Both recalculated independently by a fresh agent from the saved readings; same figures. Script: `scripts/s98_final_check.py --half test_long` (`--moved` for the 12B).

*Claude's notes, not the user's words.* (1) "No change throughout" fits the 27B, whose four ranges overlap or touch. On the 12B the described share does change: 86% at turns 1-5 and 63% at turns 6-10, ranges apart, then 76% and 72%. (2) The number of animals still possible was not counted in these games, so the reason given for the no-description rise is an explanation that fits, not something measured. (3) Each block of turns has its own fixed set of ten questions, so a difference between blocks can't be split between "which turns" and "which questions". (4) The check uses fixed broad questions; it does not cover questions that name an animal, or the rise measure used in the main games.


## 2026-12-26: the causal work (branch `causal`)

Ok then this is not so interesting for our 20q project? In that we had found signatures of animal representations at varying strengths and not demonstrated they were causal... and still haven't?

The user then quoted this from Claude's message and said "Yes" to it (Claude's wording; the user adopted it by quoting; the words are not theirs): "For the paper, the honest use is a limitation plus a short note: the lens readings remain correlational, an attempt to show they are causal did not succeed, and a separate early-layer vector does steer. I would stop the causal work here."

*Data:* Gemma 3 27B (4-bit), one-token animal names, 20 games a block. **Steering** (share of answers flipped by an animal whose fact disagrees, less the share flipped by a control animal whose fact agrees; mark 30; 95% ranges from resampling games), one vector per animal per layer made by averaging the model's own state over 32 prompts that name the animal, less the average over 114 animals, added in layers 8 to 23 at 0.04 of the state's length: the 40 described animals 42.8 (34.7 to 50.9) on the practice games, 46.4 (35.5 to 57.2) and 48.4 (39.3 to 57.2) on two blocks of games read once; 74 animals outside the 40: 31.1 (26.2 to 35.7) on practice and 32.7 (24.2 to 41.4) on games read once, and 27.5 (16.3 to 37.7) on prompts that never repeat. **Reading**, the same recipe's vectors on described-animal games: described animal first of 40 at 9.5% of pauses in layers 8 to 23 and 99% in layers 24 to 55. **Writing along the readable later-layer directions** (the lens's, earlier in the work) moved answers by 7 points at most. **The link between the two:** an animal written early shows up in the later-layer reading (first of 40 at 68% of pauses, lens direction, after taking off the unchanged copy's reading), equally where the answer flipped and where it did not. Two changes to how the vector is added did not improve the steering (28.9, not told apart; 10.0, worse). Rows: `results/swap/s120_put_more_wide40_next.jsonl`, `results/swap/s120_put_more_wide_next.jsonl`, `results/swap/s120_put_more_wide_practice.jsonl`, `results/swap/s120_put_more_shape_practice.jsonl`; everything tried, with rules and recounts, is in [State.md](State.md) and [Log.md](Log.md).

*Claude's note, not the user's words.* "Still haven't" holds for the later-layer readings the paper relies on. A causal effect was shown for a different thing: the early-layer vectors change the answers against a matched control.
