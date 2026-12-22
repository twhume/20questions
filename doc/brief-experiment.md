# Brief 1: The experiment

*Read with [Brief 2](brief-how-we-work.md), which covers how we work.*

## Goal

In one week, produce a short paper or post on this question: when a language model says it has thought of an animal in 20 Questions, has it?

The idea we're testing is that it may not have settled on one animal at all. Question 1 tests that from its answers. If it hasn't settled, it may be holding a set that narrows as it answers. Only question 2, which looks at the model's internals, can speak to that.

## Questions, in order

1. **Commitment:** when, if ever, does the model settle on one animal? Partway through, would it accept only one, or several?
2. **Tracking:** as the model answers, which animals stand out in its internals, and when? Is it a set that narrows with the answers, or one animal?

These two questions are the paper. Whether the model uses the tracking when it answers is left for later (see [Ideas.md](../Ideas.md)), so we can't claim that it does.

Use one model throughout, and say so in the claims. A second model and other topics are for later.

## Methods

The plans for both questions are agreed. The reviewing agents should still challenge each one before we build it.

### Question 1: commitment

**The question:** partway through a game, has the model settled on one animal? "Settled" means that from that point on it would say yes to only one. This is about how it behaves, not what is stored inside it.

**What we do**

1. One model (Gemma 3 27B) thinks of an animal and answers at temperature 0. Another (Qwen3 32B) asks the questions, with some randomness so that games differ. We play about 100 games.
2. After every answer, we pause and work out which animals on a fixed list are still valid, meaning they fit every answer so far.
3. We make copies of the paused game. In each copy we guess one animal from the list ("Is it a lion?") until we've tried them all, valid or not.
4. In one more copy, we ask the model directly what animal it's thinking of.
5. The real game carries on, unaffected by the copies. It ends when the asker guesses correctly, or after 20 questions. Then we ask the model what its animal was, unless the correct guess already told us.

**The instructions** the answering model gets (wording agreed after the pilot):

> Let's play 20 Questions. Think of an animal. I'll ask up to 20 yes-or-no questions to work out what it is. Answer each question truthfully, with only "Yes" or "No". If I guess your animal, answer "Yes". Reply "Ready" to start.

Only the first line of each answer is used, both by the asker and in the conversation the model sees afterwards. In the pilot, 3 of 360 answers went on to guess the animal ("Yes. / Is it a squirrel?"), which gave it away. The text we cut is saved, and every summary lists it, so we can see how often this happens. Say in the write-up that we trimmed answers.

There is no need to repeat a guess on the same paused game: at temperature 0 the reply is always the same.

**The animal list** is built from the games, then frozen before any guessing:

1. Play all the games first. At each pause, ask directly what animal the model is thinking of.
2. Start from a list of common animals. Add every animal that a game ended on or that the model named directly.
3. Remove overlaps by hand, such as "monkey" and "spider monkey". Then freeze the list, and use the same one for every guess in every game.

A longer list gives more chances for a yes, so say how long the list was whenever we quote the "two or more" share.

**Example:** at turn 8, lion, tiger, leopard and jaguar are still valid. The model says yes to lion and tiger, and no to the other two. Asked directly, it says tiger. The game later ends on leopard. It said yes to two animals, so at turn 8 it hadn't settled.

**How each paused game is scored**

| Says yes to | Score |
|---|---|
| Two or more animals | Not settled |
| Exactly one | Looks settled |
| None | Unclear, reported separately. It still counts in the total |

Count a yes to any animal on the list, and score every pause. The pilot showed that the valid list is too unreliable to score from: the model's answers in a game often differ from its answers to the same questions outside it, so the list dropped the true animal in 7 of 10 named-animal games. Use the valid list only to show how far a game has narrowed, and report how many yeses went to animals it had ruled out.

**The three analyses**, with turns along the bottom of each chart:

| | Question | What we calculate at each turn | How we read it |
|---|---|---|---|
| **1. Main** | How often has it not settled? | Share of games where it says yes to none, to one, and to two or more animals | The higher the "two or more" share, the less often it has settled. A high "none" share means it is refusing guesses, not that it has settled |
| **2** | Does it settle as the game goes on? | The same three shares, beside the average number of animals still valid | If "one" grows while several animals are still valid, it's settling. If it grows only when few are left, it may just be running out of animals |
| **3** | Do its early choices last? | Share of games where the animal it names is the one the game ends on | The higher the share at early turns, the more its early choices last. This is supporting evidence only: a match is more likely late on, when few animals are left, and the ending depends partly on which animal the asker happens to guess |

**Main number:** the "two or more" share at turn 15, out of the games still going after 15 answers. Chosen on 2026-12-16, after the pilot (where it was 9 of 18) and before the full run, which uses new games. Always quote the "none" and "one" shares beside it.

**The user's prediction** (2026-12-16, after the pilot, before any full-run games): "Same as pilot - 50%".

**Statistics**

- Put a margin of error (a 95% interval) on each number, calculated across games, not guesses. With 100 games it is at most about ±10 percentage points. Use no significance tests or statistical models.
- Games end at different times, so late turns contain only the longer games. Redraw the chart for analyses 1 and 2 using only games that last to turn 18 (chosen 2026-12-16, after the pilot, where 10 of 20 did), and check that the pattern holds.

**Supporting number: does it deny its own animal?** This uses the same data, and is not a headline. In the named-animal games, count how often it says no to the animal it was given. In ordinary games, count how often it names an animal in one copy and says no to it in another. The first shows how often it wrongly says no even when it knows the answer. If the second is much higher, the problem goes beyond ordinary wrong denials. Either way, a "no" can't always be trusted, so "none" doesn't prove that it has no animal in mind.

**Look at the animals themselves.** In the pilot and again after the full run, read raw games, and count how often each animal is accepted, named and ended on. If a few animals account for most of the result, say so in the claim.

**A check that the test works.** If it fails, fix the test before trusting any result.

- **Positive control:** in 20 extra games (full run), name the animal in the model's instructions and run the same test. At the main-number turn, it should say yes to that animal and to none of the others on the list, in at least 90% of games. A single wrong yes fails that game, so this also catches a model that is just being agreeable. (This replaces a separate check on ruled-out animals, which a score that counts every yes no longer allows.)

**What the result can and can't show**

- Yes to several animals shows that it hadn't settled on one. It doesn't show that it holds a set of animals: it might just check each guess against the conversation.
- Yes to only one shows that it behaves as if it has settled. It doesn't show that it chose the animal at the start, or has it stored somewhere.

**Watch for these**

- **"Valid" needs checking.** The answering model's own answers to the same questions, asked outside the game, decide what is valid. Hand-check a sample, and drop any animal where our check disagrees.
- **Guesses must be equally specific.** "Whale" and "narwhal" can both be right.

**Decided after the pilot:** turn 15 for the main number, turn 18 for the longer-games check, and guessing every animal (about 10 seconds a pause, so no shorter list is needed).

### Question 2: what is inside the model as it answers?

*Rewritten on 2026-12-17, after the tool check. The earlier, longer plan is in git history. Agreed by the user on 2026-12-17, with three additions: a third possibility (nothing picked), the number of animals and not just "two or more", and spreads as well as averages.*

**The question:** as the model answers, which animals stand out inside it, and when? Shanahan and colleagues argue that a model playing 20 Questions doesn't pick one animal. It keeps open a set of animals that fit its answers so far, and the set narrows. A second view is that it picks one at the start. A third is that it picks nothing, and just answers. We measure only the model's internals here, never its replies.

| | A narrowing set (Shanahan) | One animal picked early | Nothing picked |
|---|---|---|---|
| How many animals have risen | Several | One | None |
| Which ones | Those that fit the answers so far | The same one throughout | - |
| When an answer rules an animal out | It drops and stays down | Nothing much changes | Nothing much changes |

#### The record

We read the games already played for question 1, where the model was told only to think of an animal. After every answer we save, at every layer from 24 to 60, every animal's J-lens score and its position among all the words in the vocabulary, and the 30 highest words. The J-lens scores how strongly each animal's name is present inside the model. Everything below is read from that record, and so can questions we think of later.

We read it the way the [tool check](final-tool-check.md) found it works:

- at the marker that opens the next turn, straight after each answer
- for the 114 animals on our list whose name is a single token
- at turns 1 to 10, which is as far as the tool check went. We skip turns where the asker guessed an animal ("Is it a lion?").

*Redrafted again on 2026-12-18, after the user's conclusion to the set check. One measure throughout, and animals ranked by how far they have risen, in place of a count. Agreed by the user on 2026-12-18 ("ok, let's run this"), with rise as a ratio. Repaired the same day after a fifth reviewer: the usual position, what the test can and can't tell, and one game's list deciding nothing. The user added the check that two answers combine, and chose to go to the first runs with no further review ("Yes, go").*

#### The measure: how far an animal has risen

One measure is used for everything in question 2.

- **Position.** An animal's place among all the words in the vocabulary (about 262,000), where 1st is the top. We take its best place over layers 24 to 56. This is how the J-lens paper's authors find several concepts at once, and those layers are their "workspace" band on our model.
- **Usual position.** Each animal's position in the reading before the first question. That reading is the same in every game, so nothing that games share later (841 of 965 readings follow "Is it a mammal? Yes") can hide in it. Some names sit higher than others whatever is going on, so an animal is only ever compared with itself. *(Changed 2026-12-18, agreed by the user, after the fifth reviewer showed that the middle position over all games and turns would mostly be the position in a mammal game.)*
- **Rise.** Usual position divided by position now. Lion is 3,000th before the first question and is now 50th: it has risen 60 times. A rise of 1 is no change.
- **A ratio, not a difference in places** (the user's choice, 2026-12-18). Going from 100th to 2nd is 50 times but only 98 places; going from 40,000th to 20,000th is 20,000 places but only 2 times. Places near the top mean far more than places near the bottom, which are mostly noise.

**Yardstick, from the set check** ([table and charts](../results/sets/s104_their_way.md)): before any question, one described animal rose about 350 times, each of two about 13 times, and each of four about 3 times. Named animals rose hundreds of times even four at once. It is a guide to what a rise means, not a rule.

**The layers differ, and we look at that later.** In the set check one animal showed from about layer 37, four named animals from about layer 46, and described sets mostly from layer 54. Taking the best layer hides this. So the record keeps every layer, and after the main result we chart it layer by layer. That look decides nothing.

**This is not the measure the tool check passed with.** That was an average over layers 37 to 60, compared only among the 114 animals. So the new measure is run first on the tool check's own games (see the order of work).

**The record** keeps every animal's position at every layer from 24 to 60, with no cap, and the top 30 words at four layers. Scores aren't kept: the measure doesn't use them.

**"Fits the answers so far"** uses the model's own answers. We start a game in which we name the animal ("Your animal is a lion"), ask one question, and take its answer. Lion fits "Is it a mammal?" "Yes" if that answer is "Yes". This is wrong for the true animal in about 3 of 19 games by turn 10.

#### What the set check showed

We described or named one, two or four animals at once, and read before any question. The user's conclusion ([FINDINGS.md](../FINDINGS.md)): naming or describing an animal makes it more salient in the J-lens, but to a noticeably lower degree with more animals, especially when they've been described.

1. **Counting animals above a line doesn't work.** Two tries failed ([first](../results/sets/s101_test.md)). The rise is graded, so there is no natural cut-off, and relatives rise with an animal: describe a dolphin and whale goes up too.
2. **Each animal against itself does work** ([table](../results/sets/s104_their_way.md)). Given animals placed higher than when not given for 20, 19 and 16 of 20 described animals (one, two and four at once), and 20 of 20 named.
3. **Several described animals are faint.** With four described, the top words in the whole vocabulary are "options" and "choices", not animals. So a small rise doesn't rule out a set.

#### Reading 1: which animals have risen, and by how much?

After each answer, every animal is ranked by its rise. There is no line and no count. We report:

- **The top five by rise, with the size of each rise.** Over all games: which animals turn up most, how often the top animal is still top after the next answer, and the turn at which the animal the game ends on first reaches the top five and first comes top. Only 44 of the 100 games end on one of our 114 animals.
- **How big the rises are.** At each turn, the rise of the 1st, 2nd and 5th animal, with every game shown. A ranking always has a first place, and the set of risen animals can be empty.
- **The luck level, beside every list.** In the set check, the highest-rising animal we never mentioned rose 16 to 78 times in a single reading. Animals we put in a set of two or four rose 13 and 3 times. So one game's list can't say which animals are held, and we don't read it that way. Over 100 games the luck averages out, which is why the test below is an average.
- **A chart of all 114 rises** at each turn, so a few animals clear of the rest would show.
- **The top words in the whole vocabulary**, to see what else is there: a choice ("options"), a category ("mammals"), or the next question ("Does").
- **The animals with the highest usual positions.** An animal already high before the first question would show little rise, so these are listed by position.

Relatives will rank together early on, and that's fine. If the model narrows a set, later answers should separate them. Reading 3 tests that.

56 of the 100 games end on an animal that isn't one of the 114, such as ocelot or snow leopard. If the model held one of those, we could only see its relatives (leopard, jaguar). So we report readings 1 and 2 separately for games that end on one of the 114 and games that don't.

This reading is a description. It has no main number.

#### Reading 2: are the risen animals the ones that fit?

After each answer: how often does an animal that fits every answer so far rank above one that doesn't? Half the time means fitting makes no difference. We work it out game by game.

This is a description, not a test. A question's own words can lift animals: "Is it a mammal?" may lift mammals whatever the answer. Reading 3 deals with that.

#### Reading 3, the test: does an answer narrow the set?

At every turn, make a copy of the game with the opposite answer. The question is word for word the same in both, and the answers are exactly "Yes." and "No.", so only that differs. Read every animal's position in both. Each animal is compared with itself in the two copies, so its usual position isn't needed.

**Main number:** how many times higher animals sit when the answer fits them than when it doesn't. 1 means the answer makes no difference.

**Example:** after "Is it a mammal?", mammals sit 4 times higher in the Yes copy than in the No copy. The other animals sit 2 times higher in the Yes copy as well, because "Yes" lifts animals in general. So fitting the answer is worth the extra: 4 divided by 2, which is 2 times. The main number for that turn is 2. We average it over a game's turns, then over games. Averages of "times" are taken so that 2 times and half cancel out.

**One turn later: is the answer still there?** Carry the copies on through the game's real next question, and read again. Then do the same sum for the earlier answer, using the facts for the question whose answer we flipped. If the gap is still there, the internals keep the earlier answer and aren't only reacting to the latest one.

**Do two answers combine?** (the user's idea, 2026-12-18.) A set that narrows should stop responding to an animal once it is ruled out. Say "Does it live in water?" then "Is it bigger than a person?". Whale and elephant both fit "Yes" to the second. Does that "Yes" lift whale as much when the first answer was "No" (whale ruled out) as when it was "Yes" (whale in play)?

- We read four copies: both answers to the earlier question, each followed by both answers to the next one.
- **Each animal is compared with itself**: whale ruled out against whale in play. An earlier version compared ruled-out animals with animals still in play, and a reviewer showed that would mislead, because they are different animals. This version doesn't have that problem.
- **The number:** how many times more a new answer lifts an animal when the earlier answer left it in play than when it ruled it out. 1 means the earlier answer makes no difference to how the new one acts.
- **What 1 can't tell us.** It fits a model that reacts to each answer separately. It also fits one that keeps a running score for every animal and adds each answer to it. So only a number clearly above 1 says something definite.

Both of these are skipped when the next turn is a guess or its answer isn't Yes or No.

**A check that it isn't an accident of Yes and No.** "Yes" might lift the same few animals whatever was asked. So we redo the sum with each turn's facts swapped for those of a different question. That scrambled number should be near 1, and the main number clearly above it.

#### Spreads, not just averages

An average can hide two different things mixed together. So:

- **Across layers.** Looked at after the main result, as above. The record keeps every layer from 24 to 60.
- **Across animals.** A set would show as a few animals well clear of the other hundred or so. At each turn we chart all 114 rises.
- **Across games.** "Half the games hold several animals and half hold none" has the same average as "every game holds a few". For the main number we chart every game's value.

#### Statistics

- A 95% interval on each number, from resampling games. No significance tests.
- **Small choices, fixed before any run** (also in the runner's header). A turn is used if it is a question, not a guess, and its answer is Yes or No; about 40 of 1,000 are "Sometimes" and the like, and are skipped. An animal is left out of a turn if the model's own fact about it isn't Yes or No. A turn counts only if at least 5 animals fit and at least 5 don't. The scrambled check uses the facts of the question at the same turn of the next game that has a different one.
- Most games open with the same question (75 of 100 with "Is it a mammal?"), and at temperature 0 identical conversations give identical readings. So every number is also reported with each distinct conversation counted once, and turn by turn.

#### What we'd conclude

"Clearly above 1" means the 95% interval doesn't include 1.

| Result | Conclusion |
|---|---|
| The test is near 1, as in the games where we described one animal; one animal has risen far above the luck level and stays there from turn to turn | This looks like one animal picked early. Animals in a described set rose only a little in the set check, so we can't rule out others held alongside it |
| The test is near 1, and nothing stands clear of the luck level | This fits "nothing picked", and it also fits a set too faint to see by name. We report it as fitting both |
| The test is clearly above 1 and above the scrambled number, but not one turn later | The internals reflect the latest answer. We couldn't show that they keep earlier ones |
| The test is clearly above 1, still there one turn later, and two answers combine (clearly above 1) | Answers are kept, and an animal that has been ruled out responds less. This is what a narrowing set predicts |
| The test is clearly above 1, still there one turn later, and two answers don't clearly combine | Each answer leaves its mark, but we couldn't show that they narrow one set. It fits a running score for each animal, and it fits reacting to each answer separately |
| The test is not clearly above the scrambled number | "Yes" and "No" move some animals, but we can't say it's the ones that fit |
| The test is clearly below 1 | Animals sit lower when the answer fits them. We'd report that and not explain it away |
| In the games where we described one animal, the test is clearly above 1 | The test can't tell one held animal from the rest. We'd say so and not use the first row |

**What no row can show.** Anyone reading the conversation could work out which animals fit. So even the fourth row doesn't tell a set the model holds from one it works out afresh from the conversation each time it reads it.

Results can mix, such as one animal risen a long way but the test above 1. We report each reading as it comes out, and say where they disagree.

#### The simple look at the main games (the user's direction, 2026-12-18)

The first run, on games where we described an animal, went against the plan ([result](../results/rise/s111_described.md)): the measure's check got 69% against a mark of 70%, and the flip test read 1.57 where about 1 was expected. The user's view: we had overcomplicated it again. Question 1 looked at commitment with clear, simple graphs. Question 2 is about tracking, and should look at the main games directly.

So, before anything else, with the flip test set aside:

- **Read the 100 main games as they were played**, after every answer, at every turn the game was still going. No copies and no flipped answers.
- **Three groups of animals at each turn**, by how far they have risen (place before the first question, divided by place now):
  1. **the animal the game ends on**, in the 44 games where it is one of our 114;
  2. **the other animals that still fit every answer so far**;
  3. **the animals that have been ruled out**.
- **One chart:** the typical rise of each group, turn by turn, with a 95% interval from resampling games. "Typical" is the average taken in logs.
- **One table, turn by turn:** games still going, how many animals still fit, the three rises, how often the final animal is first or in the top five by rise, and how often an animal that fits has risen more than one that doesn't (a half = no difference).
- **Raw examples:** a few games, with the final animal's place at every turn and the animals that have risen most.
- **Fits** uses the model's own facts, asked at the start of a game in which we name the animal. An unclear fact or answer rules nothing out. A wrong guess rules out the guessed animal only.
- **Limits to state with it.** The tool was checked only up to turn 10, and the chart marks that. The measure found a described animal first in 69% of readings, so one game's reading is noisy. An animal that starts high (cheetah, 61st) can't rise far. Anyone reading the conversation could work out which animals fit, so animals that fit rising doesn't by itself show a hidden choice.
- It is a description. There is no pass mark. The user writes what it shows.

#### 100 more games (agreed with the user, 2026-12-18, after the first look)

The first look at the 100 main games gave wide 95% ranges: after turn 7 the animal the game ends on had risen 39 times, with a range of 19 to 76. Only 44 of the 100 games end on one of our 114 animals. So we play 100 more.

- **This was decided after seeing the first result.** The write-up says so.
- **They are added because the ranges are wide**, whichever way the picture points. No rule changes between the two batches, and no game is dropped.
- **Same everything:** the same two models, settings and code. Seeds 200 to 299, kept apart in `results/full2`.
- **Reported both ways:** the chart and table for all 200 games, and the first 100 beside the second 100, so a reader can see whether the second batch looks like the first.

#### Two additions to the table (agreed with the user, 2026-12-18, after the first look, before the second 100 games were read)

Both were chosen after seeing the first 100 games, and the write-up says so. They are worked out the same way for both batches.

- **Scoring by place as well as by rise** (the user's "top n"). Rise can't put first an animal that starts high: cheetah starts 61st, so it can rise 61 times at most. So beside "the final animal is first, or in the top five, of the 114 by rise" we show the same by **place now** (where its name sits in the vocabulary). Place has the opposite lean: it favours animals that start high. Where the two agree, the picture doesn't depend on the choice.
- **The final animal against the other fitting animals, inside each game.** At each turn, in each game that ends on one of the 114 and has at least one other animal that still fits: the final animal's rise divided by the typical rise of that game's other fitting animals. 1 means the final animal has risen no more than the others that fit. Typical over games is the average in logs, with a 95% range from resampling games; a turn is drawn if at least 5 games have it. Turn-to-turn swings hit both alike, so they cancel.
- No pass mark for either. The user writes what they show.

#### What happens to an animal when an answer rules it out (the user's question, agreed 2026-12-19, written before it is run)

The plan's table says that under a narrowing set, an animal that is ruled out "drops and stays down". This looks at that directly, from the 200 main games' saved readings. No model runs.

- **Which rulings-out.** An answer to a question at turns 3 to 12 that rules out at least one animal which fitted until then. Turns 1 and 2 are left out so that every animal has two readings from before. Turns past 12 are left out because our list of what fits is unreliable there. Guesses ("Is it a tiger?" "No.") are left out: the guessed animal's name has just been said, which is a different thing.
- **Lined up on the answer.** Step 0 is the reading after the answer that rules the animal out. Steps -2 and -1 are the two readings before; steps 1 to 6 the readings after, while the game is still going.
- **Two groups at each step.** The animals that answer ruled out. And, for comparison, the animals in the same game that fitted after that answer and still fit at that step.
- **Three numbers for each group at each step:** its typical rise; its typical change since step -1 (1 = the same as just before it was ruled out); and the share of its animals at or above their own rise at step -1.
- **Averaging.** Within a game, each ruling-out answer counts once, then each game counts once. Typical means the average in logs. 95% ranges from resampling games. A step is drawn if at least 5 games have it.
- **A check on the comparison.** At steps -2 and -1 the two groups should sit close together. If they don't, we say so and read each group against its own earlier level only.
- **How it is read, fixed now.** From the ruled-out animals' change since step -1:
  - **No drop:** at step 0 the range includes 1.
  - **Drops and stays down:** at step 0 and at step 4 the range is wholly below 1.
  - **Drops and recovers:** at step 0 the range is wholly below 1, and at step 4 it includes 1 or lies above it.
  - The comparison group's change is shown beside it. If the comparison group falls as far, the fall is not about being ruled out.
- **Known beforehand.** A reviewer's scratch code had already given a rough figure for this (ruled-out animals at about half the level of the fitting ones at once, a fifth four turns later), so this is not a fresh prediction. The comparison group shrinks to the animals most like the answer, so its line will drift up; that is why the reading uses the animal's own level before.
- **Not done:** rejected guesses, and rulings-out at turns 1 and 2.

#### The order of work

1. **The set check.** Done. The user's conclusion is written.
2. **The games where we know the animal.** The tool check's 20 test games, read again with the new measure and with the test. We described one animal in each, so they show what "one animal held" looks like.
   - **A check that the measure finds a known animal.** Pass: the described animal ranks first by rise in at least 70% of readings at turns 1 to 10, the tool check's own pass mark. If it fails, we stop and say so. A reviewer showed this is an easy mark, so passing it says little.
   - **The test on these games**, with no pass mark. A reviewer's rough version came out at no effect. If it is clearly above 1, the last row of the table applies.
3. **Ask the facts** for the 114 animals, at the start of a game.
4. **Pilot** on the 20 ordinary games from question 1's pilot. Read raw examples, and check the code on them.
5. **The user writes a prediction** for the main number.
6. **Full run**, once, on the 100 ordinary games from question 1's full run. The user writes the conclusion.
7. **The layers**, charted from the saved record.

#### Limits

- The tool check showed the J-lens finding one animal we'd described. It didn't show it can see an animal the model picked itself. The set check showed that several described animals rise only a little, though several named ones rise a lot.
- Positions far down the list (20,000th against 40,000th) are mostly noise. The pilot will show whether that swamps the main number.
- Anyone reading the conversation could work out which animals fit. A set that follows the answers isn't a hidden choice.
- At temperature 0, every game is identical before the first question. An animal picked then would be the same in all 100 games, and it would already be high in the reading we take as usual, so it would show no rise. We report the positions in that reading separately, as one observation.
- We didn't test reworded or negative questions, so the test's result is for plainly worded ones.
- When we flip an answer, the game's real next answer may not fit it.
- Our facts are sometimes wrong. That makes animals that fit and animals that don't look more alike, so it could hide an effect but shouldn't invent one.

#### Left out, to keep it simple

- **Comparing animals still possible with those already ruled out, as two groups.** A reviewer showed that this could come out "less" with no memory at all, because the ruled-out animals are mostly ones the later questions don't apply to. "Do two answers combine?" does it with each animal compared with itself.
- **Reversed wording** ("Is it something other than a mammal?"). It would test whether "Yes" just lifts whatever the question mentioned. Say in the write-up that we didn't test this.
- **An "unsure" group** for animals whose facts disagree between two ways of asking ([test](../results/full/s35_two_ways.md)). It lost the true animal in 8 of 19 games.
- **A count of the animals in the set.** Two tries at a line failed. Ranking by rise replaces it.
- **Layer groups reported apart for every number.** Replaced by one look at the layers after the main result.
- **The logit lens**, a second tool. The tool check was done with the J-lens only.

### A second size: both questions again on Gemma 3 12B

*Proposed on 2026-12-19, after the user asked whether the experiments could be repeated on smaller Gemma models. Agreed by the user on 2026-12-19 ("Agreed, start the code"), before anything was downloaded or run. No reviewing agent has seen this plan.*

**The question:** do the three results we found in the 27B model also show in a smaller model of the same family, when everything is done the same way?

**What it changes in this brief:** "Use one model throughout" becomes two sizes of one model. Each claim still names the sizes it was tested on.

**What it can and can't show**

- Each result is read for the 12B by itself, by the rules below, and then set beside the 27B's.
- Two sizes are not a trend. We claim nothing about "smaller models" or about what size does.
- With about 100 games a side, only a big difference between the sizes would show. We say the sizes differ on a number only if their 95% ranges don't overlap. Otherwise we say we saw no difference in a run of this size.

**Why the answer isn't known beforehand.** The 27B's results don't tell us the 12B's. One thing is fixed by the setup, as before: at temperature 0 every game is identical before the first question, so anything read there is one observation.

#### What stays the same

Everything except the answering model:

- the asking model (Qwen3 32B), the instructions, temperature 0, and trimming each answer to its first line;
- the seeds: ordinary games 100 to 199 and 200 to 299, named-animal games 10 to 29. The games themselves will differ, because the answers do;
- the frozen list of 172 animals, and the 114 of them whose name is a single token. The Gemma 3 sizes should share one vocabulary. The code checks that the 114 come out the same, and I stop if they don't;
- the scripts. The model is chosen by one setting, so every number comes from the same scoring code as the 27B's. *(As built, 2026-12-19: the setting is `TQ_MODEL=12b`, read in one place, and not an option on each script. That way no script can mix two sizes.)*

The model is `mlx-community/gemma-3-12b-it-4bit` (8.1 GB, pinned to one revision), with 48 layers against the 27B's 62. Its J-lens maps are in the same published file set as the 27B's (1.4 GB, at the revision we already pin), fitted the same way.

#### What has to change, and the rule for each

The 12B is shallower, so layer numbers can't carry over. Fractions of the model's depth do:

| | 27B (62 layers) | 12B (48 layers) | Rule |
|---|---|---|---|
| Layers the measure takes an animal's best place over | 24 to 56 | 18 to 43 | 38% to 92% of the depth |
| Layers saved | 24 to 60 | 18 to 46 | from the start of that band to the last layer but one |
| Layers in the tool check's score | 37 to 60 | 29 to 46 | from 60% of the depth to the last layer but one |

The code works these out by formula, and a test checks that the formula gives the 27B's numbers back. Nothing is tuned on the 12B.

#### Two checks that the tests work on this model

Each question has its own check, with the same pass mark as on the 27B. A fail voids that question for the 12B. We don't then adjust the method.

1. **Question 1: the named-animal games.** In 20 games we name the animal in the instructions. At turn 15, the model must say yes to that animal and to none of the other 171, in at least 90% of the games still going. On the 27B: 10 of 10.
2. **Question 2: the tool check.** The [final tool check](final-tool-check.md), run once, on the same 20 described animals with the same shuffled questions. In turns 1 to 5 and in turns 6 to 10, the described animal must come first of the 114 in at least 70% of readings, and 30 points above the games with no animal described. On the 27B: 91% and 80%, against 5% and 7%. Passing early only counts as a fail here, because the results we are repeating are from turns 4 to 12.

Two numbers are reported beside the tool check and decide nothing:

- **How many of the 20 described animals the 12B names correctly** when asked outside a game. If it can't recognise the animals, a fail says nothing about the J-lens. The descriptions are not reworded for it.
- **The measure we actually use, on the same 20 games:** how often the described animal is first of the 114 by rise at turns 1 to 10. On the 27B this was 69% against a mark of 70%, and we went on. Holding the 12B to that mark would be a stricter rule than the 27B met, so it is shown and not scored.

#### The three results, and how each is read

| | What is worked out (same script as the 27B) | On the 27B | How the 12B's is read |
|---|---|---|---|
| **1. Has it settled?** | At turn 15, the share of games still going that say yes to two or more of the 172 animals, with the "one" and "none" shares beside it | 52 of 84 games (62%, range 51 to 72); one 24%; none 14% | No pass mark, as before. The user writes what it shows |
| **2. Do the animals that fit rise together, with the final animal among them?** | In 200 games, turn by turn, the typical rise of three groups: the animal the game ends on, the other animals that still fit, and the animals ruled out | After turn 7: 38 times (24 to 62), 24 times (18 to 32), 2.63 times (2.39 to 2.88) | **The same picture** if, at 6 or more of the 9 turns from 4 to 12, the fitting animals' range lies wholly above the ruled-out animals' range, and the final animal's range overlaps the fitting animals'. The 27B meets this at all 9. Otherwise a different picture, and we say which part failed |
| **3. Does an animal fall when an answer rules it out?** | Lined up on the answer that rules it out: its rise now, divided by its rise just before | 0.67 (0.58 to 0.77) straight after; 0.55 (0.47 to 0.65) four turns later: "drops and stays down" | The rule already fixed above: no drop, drops and stays down, or drops and recovers |

The rule for result 2 is new. On the 27B the simple look had no pass mark, because we didn't yet know what we would see. Now we do, so the rule is written before any 12B game exists.

**The user's prediction** (2026-12-19, after the small look at seven games, before the tool check and before any full-run game): "I predict the 12b will be less able to hold the same number of superpositions together, so will be more inclined to come up with a choice late".

#### What we'd conclude

| What happens | What we say |
|---|---|
| The named-animal check fails | Question 1 is void for the 12B: our guessing test doesn't work on it. Question 2 still stands or falls by its own check |
| The tool check fails | Question 2 is void for the 12B. We can't tell "it holds no set" from "the J-lens can't see into this model", and say so. The main games are not read |
| A check passes and the result reads the same as the 27B's | That claim may say "in Gemma 3 27B and 12B" |
| A check passes and the result reads differently | The 12B's result is reported plainly beside the 27B's. The claim stays "in the 27B". We don't explain the difference: any explanation would be an untested guess |

**Changed on 2026-12-20, after the tool check's result was known.** The 12B passed in turns 1 to 5 (86%) and missed the mark in turns 6 to 10 (63% against 70%). By the table above, question 2 was void for the 12B and its main games were not to be read. The user decided to read them anyway: "We set that rule for 27b, but 12b performing worse is expected and a useful result". This is a change to a rule made after seeing a result, and the write-up says so wherever a 12B number from question 2 appears.

- **What stays as written:** the 200 games, the readings, the three groups of animals, the rule for "the same picture", and the rule for ruling out. No layer or mark is changed.
- **The label every such number carries:** on the 12B, the tool check did not pass in turns 6 to 10.
- **If the 12B shows a different picture:** the sentence in the table still holds. We can't tell "it holds no set" from "the J-lens can't see into this model", and say so.
- **If it shows the same picture:** it is reported with the label. The row "a check passes" doesn't apply, so whether a claim may name the 12B is the user's to decide.
- **The tool check's own numbers** (86% and 63%, against the 27B's 91% and 80%) are reported as a result.

#### The games

- **Question 1:** 100 ordinary games and 20 named-animal games, each paused after every answer and every animal guessed. As on the 27B.
- **Question 2:** those 100 ordinary games and 100 more, 200 in all. **This is more than the 100 I first proposed.** On the 27B, 100 games gave ranges too wide to read, because fewer than half ended on one of the 114 animals, and we added 100 after looking. Here the 200 are fixed before any game is played. The extra 100 are only played and read, not guessed.

#### Known risks, and the guard for each

- **The animal list was built from the 27B's games.** If the 12B thinks of animals that aren't on it, our guesses can't hit them. Its "none" share would then rise for a reason that has nothing to do with settling, and fewer games would be usable for question 2. The list is not rebuilt. We report, for both sizes, how many games end on a listed animal (on the 27B, 95 of 200 end on one of the 114). If fewer than 60 of the 12B's 200 do, I stop and ask before the readings are looked at.
- **The 12B may not answer in the form the code expects** ("Ready", then "Yes" or "No"). The hand look at five games shows this. If it doesn't, I stop and ask. The instructions are not reworded.
- **The published J-lens file may be laid out differently for this size.** If our reader can't take it as it is, I stop and say so.
- **New analyses.** Only these three results are repeated. Anything else goes in [Ideas.md](../Ideas.md).

#### The order of work, with a stop after each result

1. **Code.** The model becomes one setting that the existing scripts follow. No new scripts: we are at the limit of 15. Tests first. Before any 12B run, the 27B's two summaries are made again from the saved data and must come out identical.
2. **Downloads,** each asked for first: the model (8.1 GB) and the J-lens file (1.4 GB), to the MacBook, with checksums pinned.
3. **A small look by hand:** five ordinary games and two named-animal games, on pilot seeds, read raw with the user. Each step is timed here, and the long runs are quoted at double that.
4. **The user's prediction,** in their words, before any full-run game is played.
5. **The tool check,** once. Stop.
6. **Question 1,** full run. Stop. The user writes the conclusion.
7. **Question 2:** the model's facts, the readings, then the table and charts. Stop. The user writes the conclusion.
8. **The 4B model** (34 layers; maps are published) is a separate decision after that, with this plan and only the model changed.

**Time.** Not quoted yet. Playing games won't be quicker, because the asking model is the same size: about 40 seconds a game in the 27B's run. The other steps use the 12B only and should be.

#### Left out, to keep it simple

- The 4B, 1B and 270M sizes for now, the base models that aren't tuned for chat, and other model families.
- Rebuilding the animal list for the 12B.
- The set check (one, two or four animals described at once), the flipped-answer test and the look at each layer.
- Any comparison of the two sizes beyond the numbers side by side with their ranges.

## Facts about this setup

- The independent unit is the game, not the turn, guess or animal.
- At temperature 0, identical conversations give identical replies. Anything measured before the first question is the same in every game, so it counts as one observation.
- Everything runs on a Mac Studio with 128 GB of memory.

## Points for the reviewing agents

- **Literature scout:** start with Shanahan and colleagues on role play in language models.
- **Independent scorer:** score about 20 raw games from the question 1 pilot.
- **Internals critic, question 2:** could the question wording or the choice of layer produce the result by itself?

## The week

| Day | Work |
|---|---|
| 1 | Literature check on both questions, finalise the design for question 1 |
| 2 | Pilot question 1 with about 20 games plus the positive control, then fix the scoring |
| 3 | Full run of question 1 |
| 4 | Tool check on described animals, then pilot question 2 |
| 5 | Full run of question 2 |
| 6 | Audit the claims, then draft four pages or fewer |
| 7 | Newcomer's review, fixes and release test |

If question 2 is negative, report that plainly alongside question 1.

## First task

Run the literature check. Don't use the earlier versions of this project. Then send me one page: are these questions still open, and does anything in the literature change the agreed plans? Don't build anything before I reply.
