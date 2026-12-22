# The final tool check for question 2

*Agreed on 2026-12-17, before anything was run. Scored by `scripts/s98_final_check.py`.*

**What it asks:** partway through a game, can the J-lens pick out the one animal we described, at early and late turns alike?

**Why it matters:** question 2 asks whether the model tracks which animals are still possible. Before using the J-lens for that, we need to know it can find even one animal.

## What we do

1. **Games:** we describe an animal without naming it. The model then answers ten yes/no questions about it. The questions are the ten from the first trial, in their original wording.
2. **Shuffled order:** each game asks them in a different order. Across 20 games, every question comes at every turn exactly twice, and follows each other question exactly twice.
3. **Reading:** after each answer, we read the J-lens at the marker that opens the next turn, at all 61 layers. The score is the average over layers 37 to 60, which is where the described animal showed up most clearly in the trial. (It starts to show from about layer 30.)
4. **Scoring:** each animal's score, minus its own average in the other 19 games after the same question, at whatever turn it came. Then we ask whether the described animal comes first out of 114.
5. **Comparison:** the same games with no animal described, using the same questions and answers, scored the same way.

**Example:** in one game "Can it fly?" comes second, and in another it comes ninth. If the J-lens loses the animal after that question both times, the question is to blame. If it loses the animal at turn nine whatever the question, the late turn is.

## The order of work

1. **Trial:** the 20 animals we've already used. If it fails, we stop and the other 20 stay unread.
2. **Final check:** the 20 unread animals, once. This is the result we report.

## What counts as a pass

Both must hold, separately for turns 1 to 5 and turns 6 to 10:

- The described animal comes first in **at least 70% of readings**.
- That is at least 30 percentage points more than in the games with no animal described.

| Result | What we conclude |
|---|---|
| Passes | The J-lens can find one animal we gave the model, early and late. Question 2 can use it at this marker, with these layers, averaging over several turns |
| Passes early only | Question 2 can use turns 1 to 5 only |
| Fails | The J-lens isn't reliable enough for this. We report that, and don't change the method again |

**Every layer is reported, whatever the result.** An animal may show up at different depths for different reasons: as an idea in the middle layers, or as a word the model is getting ready to say in the later ones. So beside the main score we show, without deciding anything from them:

- a chart of all 61 layers, at every turn: how often the described animal comes first, and how far it stands above the others
- the middle layers (37 to 53) and later layers (54 to 60) separately, including how often one finds the animal when the other loses it
- the results by question and by turn
- raw examples, including misses

## Two choices made after seeing the trial

- **Layers 37 to 60.** We tried three choices on the used animals ([table](../results/jlens/s97_layers.md)). Overall, this one did about as well as layers 54 to 60 alone, and both beat layers 37 to 46. It was better in turns 1 to 5 but weaker at its worst turn. We chose it because it doesn't bet on one depth.
- **70%, not 80%.** The earlier mark was 16 of 20. These layers got 85% in turns 1 to 5 of the trial, but 73 to 75% in turns 6 to 10. With a mark of 80%, a J-lens that works just as well on new animals would probably fail. Even at 70% it could miss by bad luck. Question 2 compares averages over many games, so it doesn't need the animal to come first every time. But this does lower the bar after seeing results, and the write-up has to say so.

## What a pass wouldn't show

It wouldn't show that the J-lens can find several animals at once, or an animal the model picked itself. Question 2 has to deal with both.

## Extension: the same check to turn 20, on the 27B

*Drafted on 2026-12-21 at the user's request ("Write the plan"). A fresh reviewer challenged the draft first; what changed is at the end. The user then said "Run this pilot" the same day. The code was built and committed (`73a800c`) and the pilot run; the real run waits for the user's prediction and go-ahead.*

**Why:** the main games run to 20 turns, but the check above stops at turn 10. The only reason is that its list has ten questions. Our charts and the ruling-out result use readings from later turns, and the paper has to say each time that the tool wasn't checked there.

**What it asks:** after 11 to 20 answers, does the J-lens still put the described animal first?

### What we do

1. **The same 20 games, made longer.** The same 20 animals as the final check, each with its first ten questions in the same order as before. The answering model gives the same reply to the same text, so turns 1 to 10 come out exactly as they did.
2. **Ten more questions, at turns 11 to 20:**
   - Does it have four legs?
   - Does it lay eggs?
   - Does it have feathers?
   - Is it smaller than a cat?
   - Does it eat insects?
   - Does it have claws?
   - Does it live in trees?
   - Does it live in groups?
   - Is it kept as a pet?
   - Is it dangerous to people?

   They are shuffled among themselves the same way as the first ten: across the 20 games each comes at each of turns 11 to 20 exactly twice. They are fixed here and are not changed after anything is run.
3. **Everything else as above:** the reading, layers 37 to 60, the scoring (each animal's score minus its own average in the other 19 games after the same question), and the twin games with no animal described.

**Example:** in the camel game, after the 13th answer the J-lens gives every animal a score. From camel's we take away camel's average after that same question in the other 19 games, and likewise for the other 113 animals. If camel's is the highest, that reading counts as "first". Turns 11 to 15 are 100 readings (20 games, 5 turns), so 70 firsts are needed.

### What counts as a pass

The same mark as before, separately for **turns 11 to 15** and **turns 16 to 20**: the described animal first in at least 70% of readings, and at least 30 points above the games with no animal described. We report the two percentages with their ranges, not only pass or fail: with 100 readings in each, the range is about 7 points either way, so a result near 70% is close to a coin toss.

| Result | What we conclude | What changes in the paper |
|---|---|---|
| Both pass | With these twenty questions, the J-lens found a described animal through turn 20 on the 27B | "Checked up to turn 10" becomes "checked up to turn 20, with fixed broad questions" |
| Turns 11 to 15 pass, 16 to 20 fail | It was checked up to turn 15 | Readings after turn 15 are shown but carry no claim, and the paper says the check failed there |
| Turns 11 to 15 fail | The limit stays at turn 10, and is now a failed check, not an unchecked stretch | Readings after turn 10 are shown but carry no claim. The user rereads their question 2 conclusions for anything that leans on later turns |

**A fail has two possible causes that this run can't tell apart:** the later turns, or these ten questions, which the model has never been asked. We say so, and we don't try a second set of questions.

**It runs once.** No second attempt, no change of layers, mark or questions afterwards, whatever it shows.

### Checks that it ran properly

- **Turns 1 to 10 must match the saved check exactly:** the same answers in all 20 games, and the same count of firsts at each turn. If they don't, something has changed, and nothing is read from the run until we know what.
- **A three-game pilot first,** on animals from the trial half (the 20 that were used to choose the layers), each with its trial order followed by the ten new questions. It is for timing and to see that the code runs and that turns 1 to 10 repeat the saved trial answers. No score comes out of it: scoring needs all 20 games. The questions are not changed after it.
- **After the run,** a fresh agent works out the two percentages from the saved readings with its own code.

### What a pass wouldn't show

- **Guess turns.** The check's questions stay broad. Real games narrow, and late turns include guesses that name an animal ("Is it a cheetah?"); the reviewer counted about one late turn in five in the main games (their count, not from our scripts). A pass covers twenty broad answers, not those turns.
- **The main games' own measure.** The check scores the J-lens its own way. The measure used on the main games (how far a name has risen) found the described animal in 69% of readings at turns 1 to 10, and that is not extended here.
- **The 12B's label.** See "The 12B is added" below: it is run, but its fail at turns 6 to 10 stands whatever its later turns show.
- As before: several animals at once, or an animal the model chose itself.

### What gets built

No new script. `tq/described.py` gets the ten questions and the longer orders; `s95_jlens_turns.py` and `s98_final_check.py` each get one more choice (`--half test_long`). Results go in `results/jlens/s95_test_long.*` and `s98_test_long.*`. It runs on the MacBook, where the 27B and its J-lens files already are. Time: a few minutes by the 12B's timing (59 seconds for ten turns); the pilot will time it properly.

### What the reviewer changed

- **Two questions replaced before anything was run.** "Can it swim?" is true of most land animals and close to "Does it live in water?"; it became "Does it have claws?". "Does it eat plants?" mirrored "Does it eat meat?"; it became "Does it eat insects?".
- **The order: the old ten first, then the new ten.** The other way considered was to mix all twenty questions over all twenty turns. That could tell "later turns" from "these questions", but it would read turns 1 to 10 a second time with different questions, which could give a number that conflicts with the check already reported. The reviewer chose the same way.
- **Is the result obvious beforehand?** The reviewer judged that it isn't, from the design and the saved results. Its own guess at the numbers is kept in Log.md and out of this page, so that the user's prediction is their own.

### The pilot (2026-12-21)

Three trial animals (bat, pig, flamingo), 20 turns each, on the MacBook: 229 seconds, so about 76 seconds a game. The real run of 20 games should take about 25 minutes; we quote 50.

- **Turns 1 to 10 repeated the saved trial games exactly:** the same questions and replies in all three, and every saved reading identical (largest difference 0).
- **No score was worked out.**
- **Replies to the ten new questions,** read by hand: 28 of 30 were a plain "Yes." or "No."; pig got "Sometimes." to "Is it kept as a pet?" and to "Is it dangerous to people?". Some answers are wrong as facts: pig "Yes." to claws, flamingo "Yes." to living in trees and to being smaller than a cat. The first ten questions drew the same kinds of reply in the check already run (rabbit, "Sometimes." to farms; sloth, "No." to mammal).
- **The questions stay as they are,** as the plan says.
- **The scoring script was tried on a made-up copy** of the saved check (its ten turns repeated as turns 11 to 20, under the new questions' names): it gave the same figures for turns 11 to 20 as for 1 to 10, and it stopped, writing nothing, when one early reply was altered. The made-up files were deleted. The two saved checks come out of the changed script byte for byte as before.

### The 12B is added (2026-12-21, before either real run)

The user, asked whether to add the 12B or keep to the 27B: "Yep, do both." Written here before either size's real run was started.

- **The same run on the 12B:** its own 20 test games carried on with the same ten further questions in the same orders, the same scoring, at its own layers (29 to 46, the 27B's 37 to 60 by depth).
- **Shown, not scored.** The 12B's check already failed at turns 6 to 10 (63% against 70%). That stands. Its figures for turns 11 to 15 and 16 to 20 are reported beside the 27B's and decide nothing: a high figure late would not turn the fail into a pass. The scoring script says this in its first line whenever turns 1 to 10 did not pass.
- **The same check that it ran properly:** turns 1 to 10 must repeat the 12B's saved check exactly.
- **No separate pilot for the 12B.** There are no saved practice games for it to repeat, the code is the code the 27B's pilot exercised, and the run is a few minutes (its ten-turn check took 59 seconds).
- **Order of work:** both runs save their readings; neither is scored or opened until the user has written a prediction.

### The real runs (2026-12-21): readings saved, not scored

Both ran on the MacBook with no errors and were copied back with matching checksums: the 27B in 877 seconds, the 12B in 152. `s98` has not been run on either; no score exists. Scoring waits for the user's prediction.

**Did turns 1 to 10 repeat the saved check?**

- **27B: exactly.** The same questions and replies in all 20 games, and every saved reading identical.
- **12B: the same questions and replies in all 20 games, and identical readings at turns 0 to 9. At turn 10 the readings differ slightly.** Typical difference 0.05 to 0.08, where the 114 animals in one reading are typically spread 5 apart; 1 value in 20 differs by more than 0.75, the largest by 34; the same animal is top of the 114 in 97% to 98% of game-and-layer pairs.

**Why turn 10 differs on the 12B (found the same day, by re-reading one saved game three ways on the MacBook; scratch code, not a script of ours):** the model library gives a position a slightly different internal state depending on the length of the token sequence it is computed in, even though only earlier tokens can affect it. Each computation is exactly repeatable. In the ten-turn game the turn-10 reading is the last of 253 tokens; in the twenty-turn game the same token sits inside a sequence of 421. On the 12B the last few positions of a sequence (those past the last multiple of 16) come out 1% to 1.5% different from the same positions in a longer sequence; adding unrelated tokens after them has the same effect as adding the game's own, so it is the length and not the content. The 27B shows no such effect at these lengths, which is why its turn 10 matches. On both sizes, a sequence of about 128 tokens or fewer differs at every position, by 1.5% to 3.5%, from the same tokens inside a longer one.

**What this means here:** the 12B's turn-10 figure may come out a little different in the long run from the 86%/63% check already reported. If the scoring script's stop trips for that reason, it trips for a cause we now know, and the user decides what to do before any 12B score is read. The 27B is unaffected.

**Not measured:** how much this moves the main games' own measure (an animal's place among all the words). Every main-game reading is taken the same way, at the end of its own conversation, so comparisons inside one reading are untouched; comparisons between turns carry this small extra wobble.

### The user's prediction (2026-12-21, before any score was worked out)

> A continue of the patterns of behavior seen already: little commitment, lots of double-answres, lots of self-contradiction

Word for word. It gives no figure for turns 11 to 15 or 16 to 20. Claude's note, not the user's: this check does not count double answers or commitment (those are question 1's measures, in ordinary games); what it counts is how often the J-lens puts a described animal first. The nearest thing it can show is whether that share keeps falling as the game goes on.

### The result (2026-12-21, scored after the prediction above was committed)

**27B: passes to turn 20.** [Full tables](../results/jlens/s98_test_long.md).

| Turns | Described animal first of 114 (95% range) | Same answers, no description | Mark |
|---|---|---|---|
| 1-5 | 91% (86-96) | 5% | as saved |
| 6-10 | 80% (73-86) | 7% | as saved |
| 11-15 | 82% (75-88) | 17% (5-31) | 70%, and 30 points above: passes |
| 16-20 | 89% (84-94) | 24% (10-39) | 70%, and 30 points above: passes |

- **Recalculated independently.** A fresh agent, given only the saved readings and the written rules (not our scoring code or these notes), got the same eight figures, the same ranges and the same count at every one of the 20 turns.
- **Against the headline.** With no description, the animal comes first more often as the game goes on (5%, 7%, 17%, 24%): by then the answers alone point towards it. The gap to the described games stays at 65 points. Single readings still go badly wrong: cheetah sits 41st after turn 10 and 57th after turn 19, elephant 39th after turn 15. Only one game of 20 (cobra) is first at every turn. The weakest new question is "Does it lay eggs?" (first in 15 of 20); "Does it have feathers?", "Does it have claws?" and "Does it live in groups?" give 16 each. (Corrected the same day: this line first gave 11 and 12, which are the middle-layers column, not the main score.)
- **What the pass does not cover,** as planned: questions that name an animal, the rise measure used in the main games, or the 12B.

**12B: nothing written, nothing read.** The scoring script stopped at its own check: the replies repeat, but which readings have the described animal first differs from the saved check in two of the side layer groups (later layers for described games, middle layers for the twins). The main score's layer group is not among those that differ. The cause is the turn-10 difference explained above. The 12B's turns 11 to 20 stay unread unless the user decides otherwise.

### The 12B's turns 11 to 20 (2026-12-21, at the user's word: "Keep scoring all the 12b")

**Rule change, made after the stop tripped and for a known cause:** `s98 --half test_long --moved` carries on when the replies repeat but the firsts don't, and says in its output how many readings changed. Without `--moved` it still stops; different replies always stop it. On the 12B, of the 200 readings in turns 1 to 10, one changed in the later-layers group (described games) and one in the middle-layers group (no description). **None changed in the main score's layers, so turns 1 to 10 come out exactly as in the saved check: 86% and 63%.** The 27B's page is unchanged by this.

**Shown, not scored: the 12B's check failed at turns 6 to 10 and that stands.** [Full tables](../results/12b/jlens/s98_test_long.md).

| Turns | Described animal first of 114 (95% range) | Same answers, no description |
|---|---|---|
| 1-5 | 86% (79-92) | 2% (0-5) |
| 6-10 | 63% (56-69) | 10% (3-18) |
| 11-15 | 76% (69-82) | 9% (3-17) |
| 16-20 | 72% (63-80) | 19% (8-31) |

- **Turns 11 to 15 and 16 to 20 are both above the 70% mark and more than 30 points above the twins,** while turns 6 to 10 are below it. The ranges at 6-10 (56-69) and 16-20 (63-80) overlap; 6-10 and 11-15 (69-82) just touch.
- **Against any tidy reading.** The last turns fall: 15, 13 and 11 of 20 at turns 18, 19 and 20. One question does very badly: "Does it have claws?", first in 6 of 20 (27B: 16 of 20); "Can it fly?" 9 of 20 and "Does it live in Africa?" 11 of 20 were already weak in the first ten. Misses are large when they happen: the described animal sits beyond 50th place at least once in 17 of the 20 games (counted by hand from the table), and last of 114 once (hummingbird, turn 6). The two layer groups disagree more than on the 27B: the middle layers alone give 57% at turns 16 to 20, the later layers 79%.
- **The plan's warning applies in reverse:** with one fixed set of questions per block, a block's figure mixes "which turns" with "which ten questions". The first ten questions gave 63% in their later five turns; the second ten gave 76% and 72%.- **Recalculated independently.** A fresh agent, given only the 12B's saved readings and the written rules, got the same eight figures, the same ranges and the same count at every one of the 20 turns.

