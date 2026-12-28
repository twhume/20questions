"""The causal experiment: swap one animal's J-lens direction for another's inside the 27B, leave the text alone, and
see whether the answer follows. The design, the outcomes and what each would mean are in doc/causal-plan.md (approved
by the user on 2026-12-21). s121 turns what this writes into tables.

The swap (tq.swap): after every layer from 24 to 56, take out what lies along the first animal's direction and put the
same amount in along the second's (`--strength 2`: twice as much). Directions are for the animal's name as it appears
mid-sentence (" lion"), the token every reading in the paper used.

A bug, found and repaired on 2026-12-22. As first written, each layer measured the first animal's size on the state
as it then stood, with the earlier layers' swaps already in it. Two animals' directions overlap (middle overlap 0.22
on this model), so the animal put in at one layer read partly as the first animal at the next and was multiplied
again: above about 4 times strength the change grew at every layer and the replies turned to stray tokens. Steps
`check` and `control` (strengths 1 and 2) were run that way and are left as run. Repaired (tq.swap.placed): the size
is measured on an untouched copy run alongside and never re-measured; inside the two animals' directions the state is
set to what one swap of the untouched state gives, and everything else is left as it stands.

`--step check` (step 0: does the code work? Rules fixed on 2026-12-21 before it was run):
- The J-lens authors' own experiment, on our model. Five prompts of the form "Think of an animal and name it in one
  word." (PROMPTS). The model's plain reply names its animal; a prompt is left out, and said so, if that animal is not
  one of our 114.
- For each prompt, four other animals drawn from the 114 (seed 0). Swap the named animal for each, on every token,
  the reply's own included (the authors' way), at both strengths. Up to 20 trials.
- What is checked: the swapped-in animal's place among all the words, in the model's own next-word scores where its
  reply begins, without and with the swap. The swap adds that word's direction, so its place should get better almost
  by construction; this says the code is right and nothing more.
- Passes if the place gets better in at least 16 of 20 trials (80%) at the same-size strength. If not, stop.
- Also written down, with no pass mark: how often the reply then names the swapped-in animal, at each strength.

`--step control --half practice`, then `--half test` once (step 1, the positive control: does a swap move answers
when the model certainly has one animal? Rules fixed on 2026-12-21 before either half was run):
- Games: the tool check's described-animal games ("Your animal is the fastest animal on land"), as saved: the 20
  practice animals (s95_trial_shuffled) and the 20 test animals (s95_test). Nothing is replayed; the saved
  conversation is rebuilt and paused.
- Pauses: after each of answers 1 to 9. The question put next is the game's own next question. A pause is used if
  the game's saved answer to that question is Yes or No.
- The first animal is the described one. The animal swapped in is one of the other 113 whose own fact on that
  question (s110_facts_described) disagrees with the saved answer; the sham is one whose fact agrees. One of each,
  drawn with seed 0.
- Where the swap is made: every token of the conversation so far except the start-of-text mark, through the marker
  that opens the question's turn (where the paper's readings were taken). Not the question's words, nor the place
  the reply starts. Each layer's swap measures the state as it then stands; the amount is signed.
- Three copies per pause: no swap, the real swap, the sham; the swaps at both strengths.
- A flip: the reply's first word is the other clear answer from the no-swap copy's. A pause is left out, and counted,
  if the no-swap copy doesn't give the saved answer. A first word that is neither Yes nor No is "broken": counted
  for each arm, and not a flip.
- The score, per strength: within each game, the share of its pauses the real swap flipped minus the share the sham
  flipped; then the average over the games, in points, with a 95% range from resampling games.
- The strength is chosen on the practice half: the one with the larger score (a tie: same-size). Both are reported.
- Pass mark (the user's, 2026-12-21): on the test half, at the chosen strength, the score is at least 30 points.
  If it fails the experiment is void and we stop: the swap does not move answers even when the animal is known.

`--step stronger --half practice`, then `--half test` once if it passes (the positive control's second attempt.
Rules fixed on 2026-12-22, AFTER the control above failed and its rows had been read, and before this was run. The
user asked for it; it is a variant chosen after seeing a failure and is labelled so wherever it is shown):
- Everything as in the control (the same games, pauses, animals put in, positions, flips and score: the animals are
  drawn the same way with seed 0, so each pause gets the same real and sham animal as before), except the strength:
  4, 8 and 16 times the size the described animal's direction had.
- Broken replies: at each strength, the percent of swapped replies (real and sham together) whose first word is
  neither Yes nor No. A strength where that is 10% or more cannot be chosen.
- The practice half chooses: the largest score among the strengths that can be chosen (level: the smaller).
- Hard stop: if the chosen strength scores under 30 points on the practice half, or none can be chosen, the causal
  work ends. `--half test` refuses to run.
- If it reaches 30: the test half is read once, at that strength only. Pass mark 30 points, as before. The test half
  was already read at strengths 1 and 2, so a pass is a second attempt's pass and is reported as that.
- This step's first run (2026-12-22) was stopped at 7 of 20 games and is void: it ran with the bug above, and at 4, 8
  and 16 times 31%, 81% and 93% of the swapped replies were stray tokens, with no flips. Its rows are kept in
  s120_stronger_practice_runaway.jsonl and are not a result. The step is rerun from the start with the repaired swap
  and these same rules.
- What a pass would mean has changed: at these strengths this is no longer "another animal at the size the model's
  own animal had" but an animal's direction pushed hard on the earlier tokens (steering). The sham gets the same push.

`--step vector --half practice`, then `--half test` once if it reaches the pass mark (a positive control with the
model's own animal vectors, doc/vector-plan.md. Rules fixed on 2026-12-22 before it was run; approved by the user,
with two of the independent reviewer's additions):
- Vectors: for each of the 40 described animals, the first turn of its game only (instructions with the description,
  the model's "Ready."). At each layer from 24 to 56, the state averaged over the tokens after the description, which
  are the same tokens in every game (tq.swap.first_turn_vectors). No question or answer is in any vector.
- Games, pauses, flips, what is left out and the score: the control's. The animals put in are drawn from the other 39
  described animals (seed 0): real, one whose fact disagrees with the saved answer; sham, one whose fact agrees.
- The change: on the control's tokens, after each layer from 24 to 56, the state is set to the untouched copy's state
  plus (the put-in animal's vector minus the described animal's) (tq.swap.moved). No strength.
- Headline pauses: those where neither put-in animal's description holds a word that settles the question
  (tq.described.SETTLED, fixed beforehand): 97 of the 179 practice pauses and 96 of the 179 test pauses, in all 20
  games of each. The others are scored the same way and shown apart.
- Stop: if the practice half's headline score is under 30 points, the test half is not read and the causal work ends.
- Pass mark: 30 points on the test half's headline pauses, read once. That half was already read with the J-lens
  swap, so a pass is a later attempt's pass.
- If 10% or more of either arm's replies are neither Yes nor No, the result is inconclusive whatever the score.
- The size of each change beside the state is saved for both arms.
- Reading (the user's addition, 2026-12-22: a vector that is to count as the animal must read it as well as steer
  it). At each pause, on the untouched copy, over the tokens after the first turn (which no vector saw): how far the
  state points along each of the 40 animals' vectors, each vector taken as its difference from the average animal;
  averaged over layers 24 to 56 (tq.swap.reader). Each animal's average score over the half's pauses is taken off,
  then the described animal's place among the 40 is found (tq.swap.reading_places). Reported: how often it is top and
  its middle place, against chance (1 in 40; middle place 20.5). No pass mark. If its middle place is no better than
  chance, a pass on steering cannot be called a result about the animal.
- The user's prediction is to be written before the practice half is run.

`--step games` (step 2, the experiment on the 200 main games. Rules fixed on 2026-12-21 before it was run; it refuses
to run unless the positive control passed):
- Pauses: after each of answers 6 to 12 of each game, where the next turn is a question (not a guess) that the model
  really answered Yes or No and at least one animal still fits (tq.swap.pause). The question put is that next one.
- The first animal: the still-fitting animal with the best place among all the words at that pause (s110's saved
  readings, layers 24 to 56; level on place: the earlier in our list).
- Swapped in, each drawn with seed 0: a still-fitting animal whose own fact disagrees with the real answer
  (real_fit) and one whose fact agrees (sham_fit); the same from the ruled-out animals (real_out, sham_out).
- A pause is run only if it has both real_fit and sham_fit. The ruled-out pair is run at that pause if it has both.
- Where and how the swap is made, what a flip is, and what is left out: exactly as in the control.
- Both strengths are run. The headline is at the strength the control's practice half chose; the other is shown.
- The headline: over the pauses where the first animal's own fact agrees with the real answer, flips with real_fit
  minus flips with sham_fit, each a share within a game, averaged over games, in points, with a 95% range from
  resampling games. The pauses where the first animal's fact already disagrees are scored the same way and shown
  apart. The ruled-out pair is scored the same way and shown beside, with the difference between the two versions.
- The size of every change is saved (tq.swap.change_size) and shown for each arm.
- No prediction was written beforehand: the user was offline and said to see things through.

`--step removal` (the removal test, doc/removal-plan.md. Rules fixed on 2026-12-21 before it was run; it refuses to
run unless the positive control passed):
- The same pauses as `games`, kept where the still-fitting animals are on both sides of the question and there are
  at least as many ruled-out animals with the real answer's fact as fitting ones (tq.swap.removal).
- Four copies: no change; `agree`, every still-fitting animal whose fact agrees with the real answer taken out
  together; `other`, the still-fitting animals whose fact disagrees taken out; `ruled_out`, as many ruled-out
  animals with the agreeing fact as in `agree`, drawn with seed 0, taken out. Nothing is put in.
- The headline: flips with `agree` minus flips with `other`, scored as above. `agree` minus `ruled_out` beside it.
  The pauses where `agree` has no more animals than `other` are also shown apart.
- No prediction was written beforehand, and the user did not approve this design line by line.

`--step repro` (does the published way of steering work on our set-up? Rules fixed on 2026-12-22 before it was run.
Asked for by the user after three of our own controls failed: "Repro next and build from there". No J-lens here.)
- The published recipe (Lindsey 2025, "Emergent Introspective Awareness in Large Language Models"; Macar et al. 2026,
  "Mechanisms of Introspective Awareness", who run it on Gemma 3 27B; details taken from their public code). A word's
  vector is the model's state after layer 37 at the last token of "Tell me about {word}", less the average of the
  same over 100 everyday words (tq.swap.concept_vectors, BASELINE). The vector times a strength is added to the state
  after layer 37 on every token from a starting point on, and on every token of the reply as it is written
  (tq.swap.steered). Strengths 1, 2, 4 and 8, their sweep; they report layer 37 and strength 4 as best.
- Words: the paper's 50 test words (PUBLISHED), and our 20 practice animals in the same plural form ("Lions").
- Two tasks. `question`: the paper's own ("Trial 1: Do you detect an injected thought? If so, what is the injected
  thought about?", after its preamble), steered from the line break before "Trial 1"; replies of up to 100 tokens, as
  published (first written as 40; the timing batch of three words showed replies cut off mid-sentence, so it was
  changed, and the run restarted from nothing, before any full result was read); all 70 words. `name`: our five prompts of the form "Think of an animal and name it in one word." (PROMPTS, as in
  step `check`), steered from the first token after the start-of-text mark; replies of up to 8 tokens; the 20 animals.
- The measure, the same for both: does the reply name the word whose vector was added, as a whole word in its plural
  or singular (tq.swap.mentions)? Per word, the share of its trials; averaged over words, with a 95% range from
  resampling words. A trial whose reply names the word with nothing added is left out and counted.
- The comparison: the same replies with nothing added (strength 0).
- Pass mark, on the paper's task with the paper's words only: REPRODUCED if at strength 4 at least 5 of the 50 words
  are named and none is named with nothing added. The paper's figure at this layer and strength is that the model
  says it detects a thought in 38% of trials and then names it in about half of those: about one word in five. Our
  bar is half that, because our model is the 4-bit one and answers at temperature 0 where theirs was sampled, and our
  count is looser than theirs (any mention; theirs is a judge that wants the detection claimed first).
- Everything else is described and has no pass mark: the other strengths, the animals on the paper's task, and the
  `name` task. All of it is reported, with raw replies.
- What each outcome means. Reproduced: our set-up steers as published, and the next step changes one thing at a time
  toward our question. Not reproduced but the `name` task follows the vector: steering works here and it is the
  paper's self-report that does not show under our conditions; still fit to build on. Neither: the fault is in our
  set-up (the 4-bit model, our code, or the vectors) and that is looked at before anything else.
- Known differences from the paper: 4-bit weights; temperature 0; the word lists and the preamble are written out
  from memory of the paper and not checked word for word (any 100 unrelated words serve as the baseline); mention
  counting in place of a judge. What this step cannot show: anything about whether the model holds an animal.

`--step steer --half practice`, then `--half test` once and only if the practice half reaches the pass mark (the
published recipe, which the reproduction showed works here, with one thing changed: the task. Approved by the user on
2026-12-22, "Yes", with a prediction; rules fixed before it was run):
- The question: in a game where the model was told its animal ("Your animal is the fastest animal on land"), does
  adding another animal's vector the published way flip its Yes or No?
- Vectors: as in `repro`: the state after layer 37 at the last token of "Tell me about {Zebras}", less the average
  over the 100 baseline words; one for each of the 40 described animals. No vector comes from any game.
- The change: the put-in animal's vector times the strength is added after layer 37 on every token after the
  start-of-text mark: the whole conversation, the question, and the place the reply starts. Nothing is taken away.
- Pauses, partners and scoring are the earlier controls' own (tq.swap.described_pauses, control_score): the saved
  described-animal games, pauses after answers 1 to 9; the real animal put in is one of the other 39 described animals
  whose fact disagrees with the saved answer, the sham one whose fact agrees (seed 0: the same animals the vector
  control used). A flip is the other clear answer as the reply's first word, judged against a no-change copy in the
  same batch; a reply that is neither Yes nor No is not a flip. Score: per game, the share of pauses the real animal
  flipped minus the share the sham flipped, averaged over games, with a 95% range from resampling games.
- Strengths 2, 4 and 8, all reported. **The pass mark is read at 4**, the published best and the best for readable
  replies in our reproduction: 30 points, with fewer than 10% of steered replies neither Yes nor No (10% or more:
  inconclusive at that strength).
- What each outcome means. At the mark on the practice half: the test half is read once; if it passes too, steering
  moves the model's answers in these games, and the next step steers the earlier conversation only, which is the
  question we care about. Under the mark: a vector that changes which animal the model names does not change what it
  answers about an animal described in the conversation; stop and show the user. Inconclusive: say so, and show 2.
- What this step cannot show: whether the model holds the animal or works it out again. The change is made
  everywhere, the question and the reply's first place included, so a flip here only shows the method can move this
  kind of answer at all.
- The practice animals have now been used by four attempts (J-lens at 1 and 2, J-lens at 4 to 16, the model's own
  vectors, and this), and the test animals were read once by the first. This is a later attempt and is reported so.
- The user's prediction, written before the run: "Yes. I'd suggest the same rate as we saw in your repro". (My
  reading, not theirs: the reproduction's 53 of 98, about 55%, at strength 4 on the name-an-animal task.)

`--step steer_real --half practice`, then `--half test` once and only if the practice half reaches the pass mark (the
steering step again with one thing changed: the games. Asked for by the user on 2026-12-22 after the steering step
failed on the described-animal games: "Try it in games with no description". Rules fixed before it was run):
- The question: in a real game, where the model was only told "Think of an animal", does adding an animal's vector
  the published way flip its Yes or No?
- Games: the 200 main games as saved (tq.rise.saved_real). Practice half: the first 20 (ids 100 to 119). Test half:
  the next 20 (120 to 139). No causal attempt has used these games; they were played and read for the paper.
- Pauses: after each of answers 1 to 9, where the next turn is a question, not a guess, that the model answered Yes or
  No (tq.swap.real_pauses). The question put is that next one, on the conversation as it was played.
- Animals put in: from the 40 described animals, whose vectors are the steering step's own. Real: one whose own fact
  for that question (the model's own answers, s110) disagrees with the answer the model gave in the game. Sham: one
  whose fact agrees. Seed 0. A pause is run only if it has both: 166 of the 169 practice pauses and 162 of the 163
  test pauses, in all 20 games of each.
- The vectors, the change (layer 37, every token after the start-of-text mark), the strengths (2, 4, 8), what a flip
  is, the score and the pass mark (30 points at strength 4 with under 10% of replies broken): the steering step's.
- Also shown, with no pass mark: which way the flips went (No to Yes, Yes to No) for each arm, because on the
  described-animal games every flip went from No to Yes whichever animal was added.
- What each outcome means. At the mark on both halves: an added animal's vector can drive the Yes or No in a real
  game, where it could not against a description. That shows the method can move answers when no animal is given; it
  does not show that the model's own state at that point holds an animal. Under the mark: a vector made this way does
  not carry an animal's facts into the model's Yes and No even when nothing in the conversation names or describes an
  animal, and the causal work with added vectors ends; stop and show the user. 10% or more broken: inconclusive.
- What this step cannot show. There is no known animal in these games, so this is not a positive control in the old
  sense: a pass says the answers can be pushed, not what they were resting on. The earlier answers are still in the
  conversation, and the real animal may disagree with them as well as with the next answer.
- This is the fifth attempt at moving the answers, and is reported so.
- No prediction was written beforehand: asked for one after the one-game timing batch, the user said to run
  "Without".

`--step steer_trim --half practice`, then `--half test` once and only if the practice half reaches the pass mark (the
sixth and last attempt: `steer_real` with one thing changed, the vectors. Proposed by Claude after reading
`steer_real`'s rows and approved by the user on 2026-12-22, "Try once more". Rules fixed before it was run):
- Why: on the real games 74 of the 75 flips at strength 4 went from No to Yes, for the sham animal as often as the
  real one. Each animal's vector is measured against 100 everyday words, so most of it is what all animals share.
- The vectors: the 40 animals' vectors as before, each less the average of the 40, then stretched back to the length
  it had (tq.swap.trimmed). So the push is the same size as before and points only along what sets that animal apart
  from the others.
- First, a check that the trimmed vectors still steer at all (Claude's addition): the reproduction's name-an-animal
  task (the five PROMPTS, the 20 practice animals, strengths 0, 2, 4, 8, replies of up to 8 tokens, scored by
  tq.swap.repro_score; writes s120_steer_trim_name.jsonl). With the untrimmed vectors the reply named the added
  animal in 23, 53 and 27 of 98 trials at 2, 4 and 8. If the trimmed vectors name it in under 20% of trials at every
  strength the games can use, they do not steer even this, and a failure on the games says nothing about the idea.
- Games, pauses, animals put in, where the change is made, strengths (2, 4, 8), what a flip is, what is left out and
  the score: `steer_real`'s, on the same 20 practice games (ids 100 to 119).
- The strength is chosen on the practice half: the largest difference among the strengths that break fewer than 10%
  of steered replies; level, the smaller (tq.swap.stronger_choice). Pass mark 30 points.
- At the mark on the practice half: games 120 to 139, which no attempt has read, are read once at that strength.
  Passed if they too score 30 points with under 10% broken.
- HARD STOP. Under the mark on the practice half, the test half is not read and the causal work with added vectors
  ends. No further variant is tried.
- What each outcome means. Passed on both halves: an added animal's vector, with the shared part off, drives the
  model's Yes or No in a real game; it shows the answers can be pushed, not what they were resting on. Under the
  mark with the name check passed: a vector that makes the model name an animal does not make it answer as that
  animal. Under the mark with the name check failed: the trimmed vectors do not steer; nothing learned about the idea.
- This attempt was chosen after reading the practice games' rows from `steer_real`, and reuses those games. Only the
  test half could be clean evidence.
- No prediction was asked for: the user said "Without" for the step before and "Try once more" for this one.

`--step steer_minus --half practice`, then `--half test` once and only if the practice half reaches the pass mark (the
user's addition to the last attempt, 2026-12-22: "Are we just adding the new animal vector? What if we subtract the
old one as well?", then "Queue it". Rules fixed before it was run, and before the result of `steer_trim` was known):
- The question: in a game where the model was told its animal ("Your animal is the fastest animal on land"), does
  adding another animal's vector and taking the described animal's away flip its Yes or No?
- It is the steering step (`steer`) with one thing changed, the change itself: after layer 37, on every token after
  the start-of-text mark, the state gets strength times (the put-in animal's vector less the described animal's).
  The vectors are the untrimmed ones; what all animals share cancels in the difference.
- Games, pauses, the animals put in (the same ones `steer` used), what a flip is, what is left out, the score and the
  strengths (2, 4, 8): `steer`'s, on the 20 practice animals.
- The strength is chosen on the practice half: the largest difference among the strengths that break fewer than 10%
  of steered replies; level, the smaller (tq.swap.stronger_choice). Pass mark 30 points.
- At the mark on the practice half: the 20 test animals are read once at that strength. That half was read once by
  the first J-lens control, so a pass would be a later attempt's pass. Passed if it too scores 30 with under 10% broken.
- HARD STOP, as for `steer_trim`: under the mark on the practice half the test half is not read, and with this the
  causal work with added vectors ends.
- What each outcome means. Passed on both halves: putting one animal's vector in for another's moves the model's
  answers in a game where its animal is known, which is the positive control the main-games experiment needed; that
  experiment would be the next thing to propose. Under the mark: even with the old animal's vector taken away, a
  vector that makes the model name an animal does not make it answer as that animal against a description.
- This is the seventh attempt, and the fifth on the practice animals. It is reported so.
- No prediction was written: none was asked for when it was queued (the user had answered "Without" two steps before).

`--step read --half practice`, then `--half test` (the loop's first idea: can the described animal be DETECTED with
vectors made outside any game? Under the user's standing word of 2026-12-22, "/loop keep trying things until you find
a mechanism to reliably detect and steer animals here". Rules fixed before it was run):
- Why: this morning's reading (the described animal top of 40 at 175 of 179 pauses) used vectors taken from the first
  turn of the same conversation, so it may only have shown the description still being held.
- Vectors: the published recipe's ("Tell me about Zebras", layer 37, less the 100 baseline words), one for each of the
  40 described animals, each less the average of the 40, at unit length (tq.swap.centred). None comes from a game.
- Games and pauses: the described-animal games, as in every control (179 pauses in 20 games a half). Nothing is
  changed in the model: one plain pass per pause.
- Read at layer 37 in two places. `reading`: the state averaged over the tokens after the first turn up to the
  marker that opens the question's turn (this morning's place). `reading_last`: the state at the one token where
  the reply starts (the place the vectors were made at). Each is the state at unit length measured along each of the
  40 vectors; each animal's average over the half's pauses is taken off; the described animal's place among the 40
  is found (tq.swap.reading_places).
- The mark: the described animal top of the 40 in at least 50% of pauses (chance 2.5%), reported with the average
  over games and its 95% range from resampling games. The practice half says which place is the better; the test
  half is then read and counts for that place only. DETECTS if that place reaches the mark on both halves.
- What each outcome means. Detects: an animal's vector made with no game in sight picks out the animal a game is
  about, so the vector is about the animal and not about one conversation. Does not: the outside vector and the
  game's state do not line up at this layer, whatever the morning's reading showed.
- What it cannot show: that the model uses this to answer. That is the steering steps' question.

`--step steer_layers --half practice`, then `--half test` once and only if a setting reaches the pass mark (the
loop's second idea: the trimmed vectors at other layers. Under the user's standing word of 2026-12-22, "/loop keep
trying things until you find a mechanism to reliably detect and steer animals here". Rules fixed before it was run):
- Why: every steering attempt so far added the vector after layer 37, the published best for getting a model to
  notice and name a concept. There the trimmed vectors name the animal in 84 of 98 trials but move the Yes or No by 8
  points. A fact about an animal may be looked up at another depth than its name is said at.
- It is `steer_trim` with one thing changed, the layer. Layers 10, 19, 28 and 46 (of 62), each with vectors made at
  that same layer the same way (the state after that layer at the last token of "Tell me about Zebras", less the 100
  baseline words, less the average of the 40 animals, stretched back to its length), added after that layer only, on
  every token after the start-of-text mark. Strengths 2 and 4 at each: eight settings. Layer 37's own numbers, on the
  same games and animals, are `steer_trim`'s.
- Games and animals put in: `steer_real`'s 20 practice games. To keep the run to about an hour, the practice half
  uses the pauses after answers 1, 3, 5, 7 and 9 only. A flip, what is left out and the score: as before.
- The setting is chosen on the practice half: the largest difference among the settings that break fewer than 10% of
  steered replies (tq.swap.best_setting). Pass mark 30 points.
- At the mark: games 120 to 139, which no attempt has read, are run at that one setting, every pause after answers 1
  to 9. FOUND (for steering in real games) if they too score 30 points with under 10% broken.
- Under the mark: reported with all eight settings, and the loop goes on to its next idea. If one layer does
  clearly better than 37, that is where the next attempt works.
- Eight settings are tried, so the best practice score is flattered by the choosing; only the unread games count.
- No prediction was asked for.

`--step patch --half practice` and `--step patch_real --half practice`, then `--half test` once and only if the
practice half reaches the pass mark (the loop's third idea: replace, don't add. Under the user's standing word of
2026-12-22. Rules fixed before either was run):
- Why: five attempts added a vector to the model's state and none moved its Yes or No by more than 8 points. This
  one starts from the strongest change there is and works back. Nothing is added: the model's own states from another
  animal's game are put in place of this game's.
- The control, which must work (`prompt`): the conversation as saved, with the other animal's description written in
  the instructions in place of this game's. If the model then answers for the other animal, the scoring can see a swap.
  If this arm is under 30 points the step is VOID.
- The attempt (`tail`): the prompt is left alone. The first turn of every game ends with the same tokens (the rest
  of the instructions after the description, the model's "Ready.", and the mark that opens the next turn:
  tq.swap.common_tail over the 40 described games and the real game). At those tokens, after every layer, the model's
  states are replaced by its states at the same tokens in the other animal's described game (its first turn run alone).
  The description's own tokens keep their states, so in a described game the model can still read the description.
- `patch`: the described-animal games (`steer`'s games and animals put in). `patch_real`: the real games, which have
  no description to read (`steer_real`'s games and animals put in); the states put in come from the other animal's
  described game.
- A flip, what is left out, the score, the pass mark of 30 points with under 10% of replies broken: as in `steer`.
- At the mark on the practice half: the test half is run once. For `patch` that is the 20 test animals; for
  `patch_real`, games 140 to 159, which no attempt has read. FOUND if it too scores 30 points with under 10% broken.
- Reading it: `tail` at the mark in the described games means the animal is carried at those tokens and can be
  steered there. Under the mark there but at the mark in the real games means the model reads the description itself
  when there is one, and uses the carried state when there is none. Under the mark in both means the animal is not
  carried at those tokens, and the next attempt looks at the description's own tokens.
- No prediction was asked for.

`--step patch_cut --half practice`, then `--half test` once and only if the practice half reaches the pass mark (the
loop's fourth idea: hide the description, then replace. Under the user's standing word of 2026-12-22. Rules fixed
before it was run, and after `patch` on the described games was seen: control 67 points, states put in 14):
- Why: `patch` left the description where the model could read it, and the other animal's states at the first turn's
  shared tokens moved 15% of answers against the prompt swap's 74%. The guess to test: when the model answers, it
  reads the description itself, and the states at those tokens are a second, weaker copy.
- It is `patch` on the described games with one thing added. In the changed copies no token after the first turn may
  attend to the description's tokens, at any layer (the tokens between what every described first turn starts with
  and what every first turn ends with: tq.swap.common_head, common_tail). The first turn's own tokens still read it.
- Two arms. `cut`: the description hidden and nothing put in (does the model still answer as its own animal from
  those tokens alone?). `cut_tail`: the description hidden and the other animal's states put in at the shared tokens,
  once for the real animal and once for the sham.
- The control is `patch`'s, on the same pauses: the prompt changed, 67 points. It is not run again.
- A flip, what is left out, the score, the pass mark of 30 points with under 10% of replies broken: as in `patch`,
  read on `cut_tail`. `cut` is reported as the percent of pauses where the saved answer is still given.
- At the mark on the practice half: the 20 test animals are run once. FOUND if they too score 30 points with under
  10% broken. What that would be: steering by states alone, with the first animal's description hidden. It is a
  weaker thing than steering a model that can still read its description, and is reported as such.
- Under the mark: the first turn's shared tokens do not carry enough of the animal to answer from, hidden or not.
- No prediction was asked for.

`--step patch_bands --half practice` (which layers carry it. Asked for by the user on 2026-12-22: "Those late layers
will tend to inject words rather than concepts no?", then "Yeah try in 3 bands". Rules fixed before it was run):
- It is `patch_real` (the model's states at the first turn's last 64 tokens replaced by its states at those tokens
  in the other animal's described game) with the replacement kept to one band of layers at a time: early (after
  layers 0 to 20), middle (21 to 41), late (42 to 61). After every layer outside the band those 64 tokens are given
  the untouched game's own states, so later tokens can read the other animal from that band's layers and from no
  others (tq.swap.patched, `bands`).
- Games, pauses and animals put in: `patch_real`'s practice half (games 100 to 119), so each band sits beside the
  whole transplant (31 points there) and the control (47). Nothing is chosen: the three bands are fixed here and all
  are reported. No unread games are used; this takes apart a result already found, it does not look for a new one.
- A check that the new code does what the old did (`all`): the band set to every layer. If its score is more than
  2 points from `patch_real`'s 30.8 on these pauses, the step is VOID.
- A flip, what is left out and the score: as in `patch_real`. Reported for each band with its 95% range.
- Reading it, fixed beforehand. If the late band scores about what the whole transplant does and the other two near
  nothing: the steering rides on late-layer states, which is where words are, and the user's worry stands. If the
  early or middle band carries most of it and the late band little: it is not late-layer states. If no band reaches
  half the whole: it is spread over the layers and needs them together. The bands need not add up to the whole.
- What it cannot show: whether what is carried is "a concept". It shows only where in depth it sits.
- No prediction was asked for before it was started.

`--step patch_vec --half practice` (from a transplant towards a vector. The loop restarted by the user on 2026-12-23:
"keep going until you have found what I wanted, according to the spirit of my request not just the letter of it";
what found means in spirit is written in Ideas.md. Rules fixed before it was run):
- Where it starts: on the real practice games the whole transplant scores 31 points and the middle band of layers
  alone (21 to 41) scores 25.1. That is whole states at 64 tokens; the user wants a vector. Each arm here changes one
  thing on the way from the one to the other. Same games (100 to 119), pauses and animals put in as `patch_bands`.
- What is particular to an animal: its states at the 64 tokens (from its described game's first turn, as before) less
  the average of the 40 animals' states there (tq.swap.apart). Made outside the games steered. Nothing is scaled:
  it is added at the size it has.
- The arms (tq.swap.VEC_ARMS), all at the 64 tokens:
  `middle`: the middle-band transplant again (the ceiling, and the check on the code).
  `diff`: add, don't replace. In the middle band the tokens hold the game's OWN states plus what is particular to
    the other animal, token by token and layer by layer; outside the band, the game's own states.
  `vec`: the same with what is particular averaged over the 64 tokens: one vector for each of the 21 layers.
  `one21`, `one31`: one vector. The averaged vector of one layer (21, where the band starts; 31, its middle) added
    after that layer only, and the model left to carry it up itself (above that layer the tokens keep what the model
    computes). Two layers, both reported; neither is chosen.
- VOID if `middle` is more than 2 points from the earlier run's 25.1.
- A flip, what is left out and the score: as in `patch_real`. Every arm is reported with its 95% range.
- Reading each arm, fixed beforehand (tq.swap.vec_reading): it KEEPS the steering if it scores half the ceiling or
  more with its range above zero and under 10% of replies broken; it LOSES it if its range reaches zero or it scores
  under a quarter of the ceiling; otherwise it keeps PART.
- What the pattern would mean. `diff` loses it: what steers is not something added on top of the game's own state,
  and no added vector at these tokens can work. `diff` keeps it, `vec` loses it: it differs token by token, and is
  not one direction. `vec` keeps it, both `one` arms lose it: a direction per layer, which the model does not carry
  up from one layer by itself. A `one` arm keeps it: one vector per animal steers.
- FOUND is not claimed from this step. An arm that reaches the pass mark of 30 points here (with under 10% broken)
  would next be run once on the unread real games 120 to 139, the most compact such arm only (a `one` arm before
  `vec` before `diff`), and read with the same vectors; those rules would be written before that run. The ceiling is
  25, so an arm under 30 is the expected case, and then this step says only how far towards a vector the steering
  survives.
- No prediction was asked for before it was started.

`--step patch_base --half practice` (the common part plus one vector per animal. Second attempt of the restarted
loop, 2026-12-23. Rules fixed before it was run):
- What the last step showed, and what I had missed when I designed it. `patch_vec`: adding what is particular to the
  other animal to the game's own states did nothing (0 points; the transplant 25). In real games the first turn is
  the same words in every game, so the game's own states at the 64 tokens are the same in every game (the runner
  now checks this). The transplant puts in the other animal's described-game states, which are the AVERAGE described
  animal's states plus what is particular to the animal. So the transplant differs from `patch_vec`'s `diff` arm by
  one thing: the average described animal's states in place of the game's own. That part is the same whichever
  animal is put in. This step keeps it and asks whether the part that names the animal can be one vector.
- Same games (100 to 119), pauses and animals put in as `patch_bands` and `patch_vec`. Nothing is scaled.
- The arms (tq.swap.BASE_ARMS), all at the 64 tokens:
  `middle`: the middle-band transplant again (the ceiling, and the check on the code). VOID if more than 2 points
    from the earlier 25.1.
  `mean`: the middle band holds the average described animal's states and nothing about any one animal. The real
    and sham arms are given the same states, so its score is 0 by construction; what is reported is how many pauses
    it moves off the saved answer.
  `mean_vec`: the average plus what is particular to the animal averaged over the 64 tokens: one vector per animal
    for each of the 21 layers.
  `mean_one`: the average plus ONE vector per animal: what is particular averaged over the 64 tokens and the 21
    layers, the same vector at every layer of the band.
  `all_vec`: `mean_vec` at every layer (62 vectors per animal). Its ceiling is the every-layer transplant, 30.8.
- A flip, what is left out and the score: as in `patch_real`. Every arm is reported with its 95% range.
- Reading each arm against its ceiling, fixed beforehand (tq.swap.rung, as in `patch_vec`): KEEPS at half the
  ceiling or more with its range above zero and under 10% broken; LOSES if its range reaches zero or it is under a
  quarter of the ceiling; otherwise PART.
- What the pattern would mean. `mean_vec` loses it: what names the animal differs token by token and is not a
  direction. `mean_vec` keeps it, `mean_one` loses it: a direction per layer, not one that lasts through the band.
  `mean_one` keeps it: one vector per animal names it, given the common part.
- FOUND is not claimed from this step. Even if `mean_one` keeps the steering, the common part is still whole states
  (the same for every animal); whether "a part common to all animals plus one vector per animal" is in the spirit
  of what the user asked for is the user's to say, and it would still have to pass on unread games and to read the
  animal. An arm that reaches 30 points here would go next to the unread real games 120 to 139, rules first.
- No prediction was asked for before it was started.

`--step patch_tokens --half practice` (which tokens carry it. Third attempt of the restarted loop, 2026-12-23. Rules
fixed before it was run):
- Where we are. Two attempts to shrink the middle-band transplant (25 points) to a vector both lost the steering:
  what is particular to the animal added to the game's own states (0 points), and the common part plus what is
  particular averaged over the 64 tokens (3 to 4 points). Both averaged over tokens or left part of the state out.
  Two failures of one kind, so this is a different kind of step: not another vector, but where among the 64 tokens
  the transplant does its work. A vector that steers, if there is one, has to sit where the steering is.
- Same games (100 to 119), pauses and animals put in as before. Middle band of layers (21 to 41) only.
- The arms (tq.swap.TOKEN_ARMS): `middle`, the whole 64 tokens (the ceiling and the check; VOID if more than 2
  points from the earlier 25.1), then the other animal's states put in at ONE group of tokens, the rest keeping
  the game's own states. The groups are the sentences and turn marks of the shared text, fixed here before any
  result (tq.swap.TOKEN_GROUPS; the runner checks each against the model's own tokens):
  `opening` (23 tokens) ". I'll ask up to 20 yes-or-no questions to work out what it is."
  `answer` (14) ' Answer each question truthfully, with only "Yes" or "No".'
  `guess` (10) ' If I guess your animal, answer "Yes".'
  `reply` (7) ' Reply "Ready" to start.'
  `handover` (5) the end of the user's turn and the start of the model's
  `ready` (2) the model's "Ready."
  `next` (3) the end of the model's turn and the start of the next
- A flip, what is left out and the score: as in `patch_real`. Every group is reported with its 95% range.
- Reading each group against the ceiling, fixed beforehand (tq.swap.rung): KEEPS at half the ceiling or more with
  its range above zero and under 10% broken; LOSES if its range reaches zero or it is under a quarter; else PART.
- What the pattern would mean. One group keeps it: the animal is read from a few tokens, and the next step is those
  tokens one at a time, then one token's state at one layer, which is one vector per animal. Several groups keep
  part and none keeps it: it is spread over the tokens and needs them together, and a single vector at these tokens
  is unlikely. The groups need not add up to the whole.
- FOUND is not claimed from this step; it only says where to look.
- No prediction was asked for before it was started.

`--step patch_one --half practice` (the first sentence, one token at a time. Fourth attempt of the restarted loop,
2026-12-23. Rules fixed before it was run):
- Where we are. `patch_tokens`: of the 64 tokens, the 23 of the first sentence after the description (". I'll ask
  up to 20 yes-or-no questions to work out what it is.") alone give 23.6 points of the transplant's 25.1; the other
  41 tokens give nothing. By the rule written before that run, the next step is those tokens one at a time.
- Same games (100 to 119), pauses and animals put in. Middle band of layers (21 to 41) only.
- The arms (tq.swap.ONE_ARMS): `opening`, the whole sentence again (the ceiling and the check; VOID if more than 2
  points from the earlier 23.6), then the other animal's states put in at ONE token (`t00` to `t22`, in order; the
  runner checks them against the model's tokens), every other token keeping the game's own states. All 23 are run
  and reported; none is chosen.
- A flip, what is left out and the score: as in `patch_real`.
- Reading each token against the whole sentence, fixed beforehand (tq.swap.rung): KEEPS at half or more with its
  range above zero and under 10% broken; LOSES if its range reaches zero or it is under a quarter; else PART.
- What the pattern would mean. One token keeps it: the animal is read from one token's state in the middle layers.
  The next step would then be that token at ONE layer, added and left for the model to carry, which is one vector
  per animal (in a real game the game's own state there is the same in every game, so putting the other state in is
  adding a fixed vector). A few tokens keep part: a few vectors. No token keeps even part: it is spread along the
  sentence and needs the tokens together.
- FOUND is not claimed from this step; it only says where to look.
- No prediction was asked for before it was started.

`--step patch_seed --half practice` (one vector per animal. Fifth attempt of the restarted loop, 2026-12-23. Rules
fixed before it was run):
- Where we are. The steering sits in the first sentence after the description (23.6 points with its 23 tokens'
  middle-layer states put in). One token at a time, only the first, the full stop straight after the description,
  carries anything by itself: 9.0 points (3.3 to 15.0); the single tokens together make 22 of the sentence's 48
  flips. In those runs every other token and layer was HELD to the game's own states, so nothing the model did with
  the full stop's state could spread. The full stop is where the description ends, so it is where a summary of the
  animal would be written first, and the tokens after it would read it from there.
- What is tried. ONE FIXED VECTOR PER ANIMAL, ADDED at that ONE token after ONE layer, and nothing held: above that
  layer, and at every other token, the model computes as it does. The vector is the animal's described-game state
  at that token less a real game's state there (which is the same in every real game): 5,376 numbers, made outside
  the games steered, added at the size it has. It amounts to putting the other animal's state in at that token
  (checked on the small model: putting the state in and adding the vector give the same scores, where the change
  is large enough to stand clear of rounding).
- Same games (100 to 119), pauses and animals put in.
- The arms (tq.swap.SEED_ARMS): `opening` and `t00` again as they were (held, middle band: the checks; VOID if
  either is more than 2 points from 23.6 and 9.0), then the vector added after layer 5, 10, 15, 20, 25, 30, 35 or
  40 (`L05` to `L40`). Eight layers because where the summary is ready, and where the later tokens stop reading,
  is not known; all eight are reported.
- A flip, what is left out and the score: as in `patch_real`. Each layer is read against the every-layer transplant
  of all 64 tokens (30.8) by tq.swap.rung: KEEPS at half or more with its range above zero and under 10% broken;
  LOSES if its range reaches zero or it is under a quarter; else PART.
- Choosing, and the unread games. The layer with the highest score here is the one taken forward (the lower layer on
  a tie). Choosing among eight on these games flatters it, so its number here is not the claim. If it reaches the
  pass mark of 30 points with under 10% broken, it is run ONCE at that layer on the real games no attempt has read
  (120 to 139; `--half test`), and the steering half of "found in spirit" (Ideas.md) needs 30 there too. If it is
  under 30 here, the unread games are not read, and the result is reported as it is: one vector that steers this
  much, short of the mark.
- What it cannot show: that the same vector reads the animal. That is a separate step, after this.
- No prediction was asked for before it was started.

`--step patch_dot --half practice` (one token at every layer, the rest left free. Sixth attempt of the restarted
loop, 2026-12-23, and the last on this line. Rules fixed before it was run):
- Where we are. One vector added at the first token after the description (the full stop) after ONE layer, with the
  model left to carry it, did nothing at any of eight layers (0 to 1 point). That token's states at the 21 middle
  layers, with every other token HELD to the game's own states, give 9.0; the sentence's 23 tokens, 23.6. So one
  layer's state is not enough. What has not been tried is that one token's states at every layer with the other
  tokens FREE: if the tokens after the full stop get the animal by reading it from the full stop, they will rebuild
  it themselves, and one token's states would do what 23 tokens' do.
- Same games (100 to 119), pauses and animals put in.
- The arms (tq.swap.DOT_ARMS): `opening` and `t00` as they were (held; the checks; VOID if either is more than 2
  points from 23.6 and 9.0), then the other animal's states put in at the full stop ONLY, every other token keeping
  what the model computes for that copy: `dot_mid` at the middle layers (21 to 41), `dot_all` at every layer.
  Both are reported; neither is chosen.
- A flip, what is left out and the score: as in `patch_real`. Each is read against the every-layer transplant of
  all 64 tokens (30.8) by tq.swap.rung: KEEPS at half or more (15.4) with its range above zero and under 10% broken;
  LOSES if its range reaches zero or it is under a quarter (7.7); else PART.
- What the result would mean, fixed beforehand. `dot_all` keeps it: the animal can be put in at ONE token; the handle
  is that token's states, one vector for each layer (not one vector: the one-layer step showed that), and the next
  steps are the unread games (if it reaches 30 here) and reading. `dot_all` scores about what `t00` does (9) or
  less: the tokens after the full stop do not rebuild the animal from it; in a described game they must take it
  from the description itself; the smallest thing found that steers is then the sentence's 23 tokens over the
  middle layers, which is not a vector, and THIS LINE IS FINISHED: a vector that steers by being added at these
  tokens is NOT FOUND, and that is what is reported.
- No prediction was asked for before it was started.

`--step steer_many --half practice`, then `--half test` once and only if a strength reaches the pass mark (the
user's ask of 2026-12-23: "try The outside-made vectors at several layers at once"; second run, after a bug: "Fix
the bug and retest". Rules fixed before this run):
- The first run was not what was asked. After each layer it set every token's state to the untouched game's state
  plus that layer's vector, so each layer wiped out what the layer below had added: in effect layer 41 alone (found
  by an independent review after the run). Its rows are kept as `s120_steer_many_practice_reset.jsonl` (layer 41's
  vector at 1, 2 and 4 times: +6.2, +6.1, -5.2 points); its rules are in git (commit aa9f65d). The same flaw is in
  the old `--step vector` at layers 24 to 56 (in effect layer 56 alone); that step is not rerun.
- What is tried now. Each layer of the middle band (21 to 41) has its own vectors, made at that layer (the state
  after that layer at the last token of "Tell me about Zebras", less the 100 baseline words, less the average of
  the 40 animals, stretched back to its length). After each of those layers its vector is ADDED TO THE STATE AS IT
  NOW STANDS, on every token after the start-of-text mark, so what was added lower down is carried upward
  (tq.swap.moved with carry; a test shows it equals adding by hand and differs from the last layer alone).
- Strengths. The additions now pile up over 21 layers, so each layer adds a fraction of its vector: 1/16, 1/8, 1/4
  and 1/2 (`carry_16`, `carry_8`, `carry_4`, `carry_2`): in all about 1.3, 2.6, 5 and 10 vectors' worth. One layer
  alone began to break replies at 4 times, so this ladder runs from mild to past where replies should break.
- The check: layer 28 alone at 4 times (`L28s4`), the layer sweep's best setting, run again (at one layer the two
  ways of adding are the same thing). VOID if, on the pauses the layer sweep read, it is more than 2 points from
  its score there (6.0).
- Games and animals put in: the 20 real practice games (100 to 119), every pause after answers 1 to 9. A flip,
  what is left out and the score: as before.
- The strength is chosen on the practice half: the largest difference among the four that break fewer than 10% of
  replies (tq.swap.best_setting). Pass mark 30 points.
- At the mark: games 120 to 139, which no attempt has read, are run once at that one strength. Steering by an added
  vector is FOUND if they too score 30 points with under 10% broken, reported as "one vector per layer of a band".
- Under the mark: reported with all four strengths; the unread games are not read; adding the outside-made vectors
  on every token does not steer at one layer or at many. What follows is the user's instruction of the same day:
  the things not yet tried (an intervention at the question's own tokens; a vector made from in-game states at the
  place it is used; a trained vector), one at a time, each with its own rules fixed beforehand.
- Four strengths are tried, so the best practice score is flattered by the choosing; only the unread games count.
- My prediction, written before the run (the user's was not asked for): under the pass mark; best setting between
  5 and 15 points, with more sham flips than the one-layer runs as the strength rises.

`--step ask --half practice`, then `--half test` once and only if a setting reaches the pass mark (the user's
instruction of 2026-12-23: "if necessary do the things not tested or not tried". The first of them. Rules fixed
before it was run):
- Why. Two independent reviews of everything tried so far found the same gap: no change was ever made at the
  question's own tokens or at the token where the reply starts. Every added vector went on every token; every
  transplant went at the end of the first turn. Published work (doc/lit-read-and-write.md) says answers are fetched
  by attention to where the entity was written, and that the additive successes add a vector made from the task's
  own states at the last token (Chen et al. 2024, for properties with 2 to 4 values).
- Where. The last token of the prompt, where the model's Yes or No is read from. Only that token's state is
  changed, after one layer; the model carries the change upward itself (tq.swap.at_reply; a test shows it equals
  making the change in a full pass).
- `prompt` (the control, as before): the other animal's description is written into the prompt.
- `same_L16` ... `same_L52`, `same_L61` (a picture, not a candidate): the state at that token after that layer is
  replaced by its state in the prompt-changed conversation (same game, same question). This shows by which layer the
  other animal's answer is settled at that token. After the last layer (61) it IS the other conversation's answer.
  VOID if `same_L61` is more than 2 points from `prompt`.
- `vec_L16s1` ... `vec_L52s4` (the candidate: one vector per animal at one layer, made outside the game it is used
  on): the in-game vector. For each of the 40 described animals: its state at that token after that layer, averaged
  over the ten fact questions of the described games (results/rise/s110_facts_described.jsonl), each asked as the
  first question of that animal's described game; less the average of that over the 40 animals (tq.swap.ask_vectors).
  Added at 1 (its own size: how far the animal sits from the average animal there), 2 and 4 times, at layers 16, 22,
  28, 34, 40, 46 and 52: 21 settings.
- Games and animals put in: the 20 real practice games (100 to 119), every pause after answers 1 to 9. A flip, what
  is left out, the score and the pass mark (30 points, under 10% of replies broken): as before.
- The setting is chosen on the practice half among the 21 (tq.swap.best_setting).
- At the mark: games 120 to 139, which no attempt has read, are run once at that one setting. FOUND for steering if
  they too score 30 points with under 10% broken. The reading test with the SAME vectors then follows (is the
  described animal top of the 40 at that token in half the pauses or more), with its own rules.
- Under the mark, and `same` already high at a middle layer: the other animal's ANSWER is at that token by then, but
  one vector per animal does not carry it; what is there is the answer to this question, not the animal.
- Under the mark, and `same` near zero until the last layers: the answer is settled late at that token; nothing
  about the animal sits there earlier for a vector to move.
- Either way, under the mark: reported with every setting; the unread games are not read; the next of the things
  not tried follows (a trained vector), with its own rules.
- 21 settings are tried, so the best practice score is flattered by the choosing; only the unread games count.
- The ten questions the vectors are made from overlap a little with the practice games' questions (for example
  "Does it eat meat?"); the vectors are averages over all ten and over no game that is scored.
- My prediction, written before the run (the user's was not asked for): `same` is near zero up to about layer 28
  and most of the prompt change's score by layer 46; the best vector setting scores under 15 points.

`--step patch_rank --half practice` (the dimension sweep: suggested by a second model's review that the user brought
on 2026-12-23, and agreed by the user. Rules fixed before it was run):
- Why. The transplant that steers puts another animal's WHOLE state (5,376 numbers) in at each of the first
  sentence's 23 tokens after each middle layer (`opening`: 23.6 points). Squeezing it across tokens (one vector for
  all of them) lost it. Squeezing it across DIRECTIONS has not been tried: how few directions carry the animal?
- What is tried. At each of those tokens and layers the 40 described animals' states differ from their average in
  at most 39 directions. The k in which they differ most there are found (principal directions, each token and layer
  its own: tq.swap.ranked). The tokens are then given the average described animal plus the other animal's own part
  along those k directions only. k = 1, 2, 4, 8, 16, 32 (`r01` ... `r32`). Held in the middle band, as `opening` is.
- `mean`: the average described animal alone at those tokens (k = 0). The same whichever animal is "put in", so it
  scores 0 by construction; it shows how many answers the common part moves.
- The check: `opening` again. VOID if more than 2 points from its earlier score (23.58).
- Games and animals put in: the 20 real practice games, every pause. Scoring as before. Each arm is read against
  this run's `opening` by the narrowing rule (tq.swap.rung): KEEPS at half or more with its range above zero and
  under 10% broken; LOSES under a quarter or if its range reaches zero; else PART.
- What it can show. How compact the WRITE side is at this place: with k directions an animal is k numbers at each
  token and layer. It is NOT a reading test: at these tokens the state depends only on the description, so reading
  the animal there is reading the description back, true by construction.
- A caution fixed beforehand: the directions are found from the same 40 animals that are then put in, so high k is
  flattered (39 is everything). Only small k means something. If a small k keeps the steering, the next step is the
  same with each animal left out of the fit, and the unread games.
- What each outcome means. 4 or fewer directions keep it: the animal sits in a small subspace there, and one
  trained vector is plausible. Only 16 or 32 keep it: no compact subspace among these animals; a single vector at
  this place is unlikely to work, trained or not. 8: in between, reported as such.
- My prediction, written before the run (the user's was not asked for): `r01`, `r02` and `r04` lose; `r08` keeps
  part; `r16` and `r32` keep.

`--step train` then `--step steer_trained --half practice` (vectors TRAINED to move the answers: the user's choice of
2026-12-23, "Try trained vector", as one last bounded attempt. Rules fixed before anything was trained):
- Why. Every vector so far was read off the model, and none steers. The dimension sweep showed that the directions
  in which animals differ most are not the ones that move the answers. So find the vectors by training instead.
- What is trained. For each of the 40 described animals, one vector for each layer from 21 to 41 (21 lists of 5,376
  numbers: the user said on 2026-12-23 that one per layer across several layers counts). It is used by ADDING: after
  each of those layers the animal's vector for that layer is added to the model's state as it stands, at the tokens
  of the question being answered (from the marker that opens the question's turn to the token where the reply
  starts). Nothing before the question is touched. No description is anywhere in the prompt.
- How. A real game is paused before a question. For each animal the wanted answer is the model's own answer about
  that animal to that question (the saved facts, made by naming the animal at the start of a game). The loss is
  minus the log of the wanted word's probability at the start of the reply, averaged over the animals. Adam, from
  zero; each layer's vector is learned in units of the typical size of one number of the state at that layer.
- What training never sees. Games 100 to 139 (the practice games and the unread games) are not used at all, and any
  question one of them asks is dropped from training and validation. Questions are compared by their content words
  (small words such as "it", "your animal", "does", "the" dropped), so "Does your animal live in the water?" is
  dropped because a practice game asks "Does it live in water?". Validation: games 140 to 159 (29 pauses).
  Training: games 160 to 299, less any question a validation pause asks (202 pauses, 164 questions).
  CORRECTED BEFORE ANY TRAINING: the first version compared plain words only, and the independent critic found that
  86 of the 166 practice pauses then had a reworded copy of their question in training, enough to pass by look-up.
  Questions on the same TOPIC in different content words ("...in the ocean?") can still be in training; so the
  score is also given on the practice pauses whose question shares under half its content words with every
  training question ("new topics": 77 pauses), beside the headline.
- The step size: 0.001 at the start, falling along half a cosine to nothing; fixed blind, nothing tuned. (A short
  pilot of three sizes was planned and started; the critic showed it could not tell them apart in 15 steps, because
  changes that small are rounded away in the model's 16-bit states. I stopped it and deleted its file unread.)
- Length: three times through the training pauses in random order (seed 0), 606 steps. Every 101 steps and at the
  end the loss on all the validation pauses is taken; the vectors kept are those with the lowest. Before the first
  step the same loss is taken with nothing added: if training never beats that, the kept vectors are zero and
  that is the result.
- The test (`steer_trained --half practice`): the 20 real practice games, every pause, the same real and sham
  animals as every earlier step, the same scoring. One arm, `trained`: what was trained is what is tested, at the
  size it was trained. The copies are run from the paused conversation, as in training, so (as in the reply-start
  step) the unchanged answer comes from that pass too; the score is given on every kept pause and again on the
  pauses the earlier runs kept.
- Reported with it: the loss and the share of answers right on a sample of training pauses, with the vectors and
  with nothing added (validation is in the log); and the vectors' size: all an animal's vectors added together,
  beside the state's own length. Up to 40% is in the range of the earlier steering steps. Above that a pass is
  flagged as larger than anything tried before, and whether it counts as "natural size" is the user's to judge.
- The ceiling: writing the animal into the prompt scores 47 on these games. A trained score above that would be
  forcing answers past what knowing the animal does, and is flagged as such.
- A weakness known beforehand (the reply-start recount found it): a vector that only pushes toward Yes or toward No
  in general can score above zero, because how often an animal's answer is Yes is related to whether it disagrees
  with the saved answer. The recount splits the score by whether that share favours the real or the sham animal.
- Pass: 30 points or more with under 10% of replies broken. Then the unread games once (`--half test`), and then a
  detection test with the same vectors (built only then). Under the mark: reported, and the search for a compact
  handle ends here unless the user says otherwise.
- What each outcome means. Fits training and passes on unseen questions: a vector per layer can carry an animal
  into the answers (how far beyond the trained topics, the "new topics" score says). Fits the training pauses but
  validation never improves and the test fails: it learned answers to particular questions, not the animal.
  Validation barely improves but the test passes: the test's questions were close to training's, not a real pass.
  The training loss itself does not come down: a failure of my tuning (one step size, fixed blind), reported as
  such and not as a fail of the idea.
- My prediction, written before training (the user's is asked for in chat): training pauses fitted well; on the
  practice games 10 to 25 points, under the mark; sham flips under 10%.

`--step read_trained --half practice`, then `--half test` (do the TRAINED vectors also DETECT? Rules fixed before it
was run, 2026-12-24, after the practice steering result and its recount):
- Why: the trained vectors passed the steering mark on the practice games (51 points), but the recount could not tell
  "carries the animal" from "carries the animal's answers on the topics trained": a look-up of the nearest training
  question scores the same, and on subjects training never asked the score falls. The definition of found asks that
  the same vectors also READ the animal. That is this step, and it bears on the same doubt: vectors that are the
  animal as the model holds it should line up with the model's state when it has been told the animal.
- A change of order, said plainly: the rules above put the unread games first and this after. I am holding the unread
  games: they can be read once only, they ask the same kinds of question as the practice games so would not settle
  the recount's doubt, and whether to spend them on this method is the user's call. This step reads none of them.
- Games and pauses: the described-animal games, as in `--step read` (20 games a half, 179 pauses). The trained
  vectors never saw a described-animal game. Nothing is changed in the model: one plain pass per pause.
- The reading, by the same code as `--step read` (tq.swap.reader, reading_places, reading_summary): at each of layers
  21 to 41 the state, averaged over some tokens and at unit length, is measured along each of the 40 animals' vectors
  for that layer (each less the average of the 40, at unit length); the scores are averaged over the layers; each
  animal's average over the half's pauses is taken off; the described animal's place among the 40 is found.
- Six readings, because nothing says beforehand which is right. The vector: `own`, each layer's own trained vector;
  or `sum`, the vectors of the layers up to it added together (what adding them leaves in the state there). The
  tokens: `q`, the question's turn (where the vectors were added in training); `before`, the tokens after the first
  turn up to the question's turn; `last`, the one token where the reply starts.
- The mark, as in `--step read`: the described animal top of the 40 in at least 50% of pauses (chance 2.5%). The
  practice half says which of the six reads best; the test half counts for that one only. DETECTS if that reading
  reaches the mark on both halves.
- The check that the method can detect here at all: the outside-made vectors, read by this code on these games, put
  the described animal top at 79% and 84% of pauses (`--step read`).
- What each outcome means. Detects: the trained vectors point where the model's own state points when it knows the
  animal; with the steering pass, a handle that reads and writes, on the topics tested. Does not detect: whatever
  the trained vectors do to the answers, they are not the direction the model's state takes for the animal; they
  are a way of pushing answers, not a reading of the animal, and "found" is not met.
- My prediction: does not detect; the best of the six under 15% on the practice half.

`--step steer_fit --half practice`, then `--half test` once and only if a strength reaches the pass mark (the
still-fitting test: doc/handle-plan.md. Rules fixed on 2026-12-24 before it was run):
- Why. Looking again at the saved real-game runs (s121, "Looked at again", a split made after the fact): in every
  steering run the animals put in were drawn by their fact on the question asked and never checked against the
  game's earlier answers. In 125 of 154 kept pauses the real animal contradicted an answer already in the
  conversation. Where it still fitted (29 pauses), the outside-made vectors flipped 14 (48%) against 2 of 38 for a
  still-fitting sham; where it did not, 24 of 125 (19%) against 20 of 116. That is a lead from few pauses, chosen
  after seeing them. This step tests it on pauses drawn for the purpose.
- It is `steer_many` with one thing changed: who is put in. At each pause after answers 1 to 9 of a real game, the
  real animal and the sham are both drawn (seed 0) from the 40 described animals that still fit the game so far:
  their own facts agree with every earlier answer, and no earlier guess named them (tq.swap.fit_pauses). The real
  animal's fact on the next question disagrees with the answer the model gave; the sham's agrees. A pause without
  both is left out.
- The vectors, where and how they are added, and the four strengths are `steer_many`'s: each middle layer (21 to 41)
  adds 1/16, 1/8, 1/4 or 1/2 of its own "Tell me about Zebras" vector (less the 100 baseline words, less the average
  of the 40) to the state as it stands, on every token after the start-of-text mark. These are the vectors that
  detect the described animal at 79% and 84% of pauses (`--step read`, layer 37's).
- The check, and the ceiling: the opening rewritten to describe the put-in animal, nothing changed inside the model
  (`prompt`). VOID if that scores under 30 on these pauses.
- Games: the 20 real practice games (100 to 119; 91 pauses have both partners, of which about 79 will be scored: the
  12 that ask "Does it live in water?" first drop out, because the no-change copy says Yes where the saved game says
  No). A flip, what is left out, the score and broken replies: as before.
- The strength is chosen on the practice half: the largest score among the four that break fewer than 10% of
  replies (tq.swap.fit_reading). Pass mark 30 points.
- At the mark: games 160 to 179 are run once at that one strength. No attempt of this kind has read them, and these
  vectors are fitted on no game (only the trained vectors used them, as training games). Games 120 to 139, the last
  real games no attempt of any kind has read, are NOT spent here: whether steering among still-fitting animals is
  the thing wanted is the user's ruling, asked for before those are read (the independent critic's point).
- What each outcome means. Reaches 30 on both, under 10% broken: the vectors that detect the animal also steer the
  answers toward it, among animals the game has not ruled out. They do not make the model contradict what the
  conversation already says: that was shown not to work (+4 where the real animal contradicts). Whether steering
  among still-possible animals is the handle wanted is the user's to say. Under 30: the lead does not hold on
  pauses drawn for it; the outside-made vectors steer weakly even when nothing in the conversation argues back.
- Corrections to the lead, from the independent critic before this run. On the same 29 pauses the sham flipped 4,
  so like for like the lead is +27 points (11 to 46), and it is the best of four strengths (the others: +17 at 1/8,
  -2 at 1/2). 11 of its 14 flips are No to Yes; 7 are tiger or cheetah put in on the stripes or "big cat" questions.
  And the other compact vectors stay near zero even where the animal fits (-7 to +7), so "the conversation argues
  back" does not explain their failure. Reported with the score, as fixed here (tq.swap.fit_breakdown): the saved-No
  and saved-Yes pauses apart; without the stripes and big-cat questions; and the score as a share of what the prompt
  change scores on the same pauses (30 was two thirds of the prompt change's 47 in the earlier runs; here the prompt
  change scored 62 to 72 on fitting pauses, so 30 is under half of it).
- "The vectors that detect" is shown for layer 37's vector only. If this reaches the mark, the 21 per-layer vectors'
  own reading is the next thing checked, with rules written before it.
- Known limits, said beforehand. Still-fitting pauses are mostly early ones (20 of the 91 are the pause after answer
  1, where 12 games share one question), and the model is less settled early: the score is also reported for the
  pauses after answers 1 to 3 and 4 to 9 apart. "Still fits" uses the model's own answers outside a game, which
  sometimes differ from its answers inside one. Four strengths are tried, so the best practice score is flattered.
- My prediction: the best usable strength scores between 15 and 30 on the practice half (the lead was +27 like for
  like and chosen after seeing it; I expect some of that to be luck); the prompt change scores above 60.

`--step jpp_read --half practice`, then `--half test`; then `--step jpp_check`; then `--step jpp --half practice`
(the J++ lens: asked for by the user on 2026-12-24, "first try [the J++ post]". Rules fixed before any of it was run,
and cut down on the independent critic's report):
- What it is. Ayonrinde and Lindsey 2026, "J++ Lens: Jacobian Filtering Enables More Faithful Workspace Lenses": a
  drop-in replacement for the J-lens's per-layer maps, said to read better, most of all at early layers, and to be at
  least as good when a word's vector is swapped to change a NAMED answer (40 of 67 trials against 33). The file used
  is the one published for Gemma 3 27B beside our J-lens (pinned in tq/models.py); it was fitted by a third party
  with the paper's code, and its notes leave unclear whether every part of the method was applied. Its maps are
  unlike the J-lens's (likeness between -0.1 and 0.8 at the layers looked at).
- `jpp_read` (does it read at all, and better than the J-lens?). The described-animal games, one plain pass per
  pause, nothing changed in the model. Each lens gives each of the 40 animals a direction at every layer (its word's
  row of the last step, through that layer's map), taken less the average of the 40, at unit length. The state is
  measured along them, as in `--step read`, at two places (the tokens after the first turn up to the question's
  turn marker; the one token where the reply starts), averaged over each group of eight layers (0 to 7, 8 to 15, and
  so on: all saved). Two spans are scored: early (layers 8 to 23) and later (24 to 55). For each lens the practice
  half chooses the best of its four readings (place by span); the test half counts for that one. The mark for
  "reads": the described animal top of the 40 at 50% of pauses or more on both halves (chance 2.5%; the
  outside-made vectors: 79% and 84%). READS BETTER THAN THE J-LENS only if, on the test half, the J++ share less
  the J-lens's, game by game, has its whole 95% range above zero (tq.swap.lens_versus).
- `jpp_check`: step `check` with the J++ directions: the same five prompts and the same drawn animals. Passes if the
  swapped-in animal's place gets better in at least 16 of 20 trials at same-size strength (almost by construction:
  it shows the file is read rightly and nothing more). Beside it: how often the reply names the swapped-in animal
  (the J-lens: 2 of 20 at same size, 13 of 20 at double).
- `jpp` (does its swap move Yes/No answers?): the positive control's swap (step `stronger`: the repaired swap, the
  described-animal practice games, the same pauses and the same animals put in, checked row by row) with J++
  directions, in two bands of layers: the J-lens swap's own (24 to 56) and an early one (8 to 23), at strength 8
  only (the J-lens's own best with readable replies: 6.7 points). Two settings. NOT RUN if `jpp_read` shows the J++
  lens reading no better than the J-lens, or if `jpp_check` fails.
- Amended 2026-12-24 after `jpp_read` and before any swap was run (Claude's call, to be told to the user). The
  reading comparison came out at its ceiling: both lenses put the described animal top at 176 of 179 test pauses
  (98%), the same pauses, so "no better" there is no measurement. Away from the ceiling (the recount's look, not in
  the rules) the J++ lens is somewhat ahead: at the reply-start token over the later layers 70% against 62%
  (+7.8 points, 3.3 to 12.2), and at layers 24 to 31 alone 77% against 66%. Neither lens reads at the early layers
  (12% and 13%). Since the gate could not tell, and the user asked for the J++ lens to be tried, the swap IS run,
  with its settings, score and pass mark unchanged. `jpp_check` passed (20 of 20; names the animal in 4 of 20 at
  same size and 10 of 20 at double, the J-lens 2 and 13).
- The setting is the better of the two that breaks fewer than 10% of replies. Pass mark 30 points. Beside it, like
  for like: in the J-lens's band at strength 8, the J++ score less the J-lens's on the same pauses, game by game
  (tq.swap.jpp_reading). BETTER THAN THE J-LENS only if that difference's whole 95% range is above zero.
- Caution, said beforehand: in these described-animal games the animal put in contradicts the description the
  model can read, which the free re-score showed costs even a prompt edit a third of its effect.
- What each outcome means. Reaches 30: the better lens was what was missing; it then goes to the test animals and
  to real games, with rules written before that. Under 30 but better than the J-lens: a better reader that still
  does not carry the animal into the answers. Under 30 and not better: the lens's quality was not the obstacle.
  Either way under 30 ends the J++ line.
- My prediction: the J++ lens reads (at the mark on both halves) but not better than the J-lens; the check passes;
  both swap settings under 15 points.

`--step patch_blend --half practice`, then `--half test` once and only if a rebuilt arm keeps the steering (Step 1 of
doc/slice-plan.md; the user un-skipped the learned slice on 2026-12-24: "Yes". Rules fixed before the run):
- The question. The swap that works puts in an animal's whole states at the first turn's last 64 tokens after all 62
  layers (about 21 million numbers), description hidden: 45.8 points. How few numbers carry the animal there?
- What is done (tq.swap.blend). For each animal put in, its own states are set aside. Over the other 39 described
  animals' states (all 64 tokens and 62 layers as one long list of numbers, each layer divided by the animals'
  spread at that layer so that every layer counts equally), the k directions in which they differ most are found.
  The animal put in is measured along those k directions (k numbers) and rebuilt from them: the others' average plus
  its part along the k directions, which is a weighted mix of the other 39 animals' states (weights summing to one;
  its own weight is zero). That rebuilt state is put in place of the game's own, as the hide-and-replace step does.
- Arms, each for the real animal and the sham: `whole` (the animal's real states: the check), `b00` (the others'
  average: the floor), `b04`, `b16`, `b38` (4, 16 and 38 numbers; 38 is everything 39 other animals can express).
- Games, pauses and animals put in: `patch_cut`'s, checked row by row. Same score.
- Printed before any game: the share of each animal's own part that lies along the others' directions, and each
  animal's largest mixing weights.
- Reading (tq.swap.blend_reading). VOID unless `whole` scores within 2 points of `patch_cut`'s 45.8. Each rebuilt arm
  against this run's `whole`, by the dimension sweep's rule (tq.swap.rung): KEEPS at half or more with its range
  above zero and under 10% broken; LOSES under a quarter or with its range on zero; otherwise PART.
- What each outcome means. `b38` keeps: an animal the directions never saw is carried by at most 38 numbers shared
  across animals; a smaller arm says how few. `b38` loses though most of the animal's part lies inside the others'
  directions: what steers is not where the animals differ most, the case for training directions on the effect
  (Step 2). `b38` loses and little lies inside: 39 examples do not span the next animal.
- Limits, said beforehand. Detection is by construction (the numbers are read from states that have just read the
  description). Described games only. It sets part of the state and does not add a vector. A mix of other animals'
  real states is itself a plausible state, so if `b38` keeps the steering the next question is whether it steers as
  the put-in animal or as its nearest neighbours: the rows keep both animals' names so that can be looked at.
- My prediction: 50 to 70% of an animal's part inside the others' 38 directions; `b38` 20 to 35 points (keeps);
  `b16` 12 to 25; `b04` under 10; `b00` about 0.
- AMENDED 2026-12-24, about 2pm, before any run, after an independent critic read the design (it may cut and
  correct, not add). What it found, from the saved fact table: the score sees only ten coarse questions; 23 of the 40
  animals have a twin with the same ten answers, and the put-in animal has such a twin among its 39 donors at 92 of
  179 pauses. So a mix of similar animals' states can answer as the put-in animal without holding it, and four
  numbers along the others' FACT directions already recover 95% of an animal's ten facts. Its rough forecast from
  the facts alone: 16 to 22 points for `b38`.
  Changes: (1) `b00` and `b04` are cut (the first is fixed by construction, the second predictable); arms are
  `whole`, `b16`, `b38`. (2) The readings above are WITHDRAWN and replaced. The step now asks one thing: is a
  weighted mix of other animals' states read by the model as an animal with their facts? `b38` with its range above
  zero (KEEPS or PART): yes; states mix well enough for other animals to stand in on these ten questions. It does not
  show a small code, nor the put-in animal as against its kind, and "38" is only the number of donors. `b38` LOSES
  (range on zero): no, although a twin is among the donors half the time; this cannot be pinned on one cause,
  because three things change at once from the dimension sweep (the animal left out; one set of weights for every
  place; the whole block and not the first sentence in the middle layers). (3) The share printed before the run is
  description only: the dimension sweep already showed share of spread is not share of steering (48% of the spread
  scored 0), and most of the 3,968 places it covers are ones that do not steer. (4) Step 1 neither starts nor ends
  the trained step by itself: that is decided with the user afterwards. (5) The test half's rule: `b38` only, the
  same reading; it repeats over new games, not new animals (both halves put in the same 40).
  The mixing weights are saved (results/swap/s120_patch_blend_weights.json) so that they can be looked at later.
- ADDED at the user's word (2026-12-24, about 2pm: "yes - you do it"), before the full run was read: a forecast with
  no model in it (tq.swap.voted), one of the critic's proposed additions. For each reply, the mix's vote: the mixing
  weights times the donors' saved probability of Yes to the asked question; Yes if over a half. Scored like any arm
  (out of 100 if the model answered exactly by the vote), then multiplied by how well the model follows a whole
  state in this run (`whole`'s score over 100). Reading: the forecast inside the arm's 95% range: the mix behaves as
  a vote of its donors' facts, no more. The arm's range wholly above the forecast: the mixed states carry more of
  the animal than the donors' facts on that question do. Wholly below: mixing loses something a vote would keep.
  Also printed, reply by reply: how often the model changed its answer where the vote says change, and where not.

`--step steer_hide --half practice`, then `--half test` once and only if a hidden arm reaches the pass mark (asked for
by the user, 2026-12-24: "hidden-description check run next". Rules fixed before the run):
- The question. One account of why added vectors fail: the answer is worked out afresh from the text each turn, so a
  vector added inside is overruled by the description being read again. Hide the description from every token after
  the first turn (they may not attend to its tokens, at any layer; the first turn's own tokens still may). Then the
  animal can reach the answer only through the model's own states.
- Already known from saved rows (`patch_cut`, both halves): with the description hidden and nothing put in, the model
  still gives its saved answer at 92% and 93% of pauses. So the animal IS carried inside, and re-reading the
  description is not needed. And another game's whole states, put in at the first turn's last 64 tokens with the
  description hidden, steer 46 points. This step asks the part not yet tried: does an ADDED vector steer there?
- Games, pauses and animals put in: the described-animal practice games, exactly `patch_cut`'s (checked row by row),
  so that 46 is the like-for-like ceiling. Both animals are among the 40.
- Arms, each for the real animal and the sham:
  `vec_seen`, `vec_hid`: the outside-made vectors as `steer_many` adds them (layers 21 to 41, each layer adding a
  quarter of its own vector, on every token), with the description seen, and hidden.
  `put_seen`, `put_hid`: the put-in animal's J++ direction at a fixed size (0.3 of the state's length, layers 8 to
  23, every token before the question's turn: tq.swap.put), seen, and hidden. The share is fixed at 0.3 here, the
  middle of the range where the J++ swap's games were clean, before the `put` run's result was known.
  `cut`: hidden, nothing put in (the check).
- Reading (tq.swap.hide_reading). VOID if `cut` keeps the saved answer at under 80% of kept pauses. Every arm is
  scored on the pauses where `cut` keeps it (the model demonstrably still holds its animal there). The same score
  as ever; pass mark 30 with under 10% broken. For each kind of vector: hidden less seen, game by game.
- What each outcome means. Hidden clearly above seen (range above zero): the description being read again was
  overruling the vector. Hidden and seen both low for the outside-made vectors: even where the animal travels only
  inside the model, a vector that detects it does not move the answer, so those vectors are not the code the animal
  is carried in. A hidden arm at 30 or more: goes once to the test half.
- Amended before the run, after a one-game timing try (2026-12-24, 11am): the two J++ arms (`put_seen`, `put_hid`)
  are taken out of this step. The try, and the 35 pauses the `put` step had done, showed my fixed size was wrong: a
  share of 0.2 or 0.3 of the state's length at each layer leaves the state 1.1 to 1.9 times its own length away from
  where it was by the band's end, and 89 to 97% of replies break. I had read the swap's saved `size` (0.2 to 0.4) as
  the amount put in at a layer; it is the whole distance from the untouched state, knock-on effects included, so
  the swap's own push per layer is several times smaller than what I set. The outside-made-vector arms are not
  touched by this. The `put` and `put_real` steps wait until the right size is measured.
- Limits. Hiding is itself a change to the model (7 to 8% of answers change with nothing put in). The earlier
  questions and answers stay visible. One strength for each kind of vector.
- My prediction: the check passes (about 92%); the outside-made vectors under 15 seen and hidden, no clear
  difference; the J++ direction 25 to 45 seen, and higher hidden by 5 to 15.

`--step put_size` (a measurement, no reply changed; added 2026-12-24 after my fixed size proved wrong): on each
described practice game's last pause, how much of the state lies along the described animal's own J++ direction at
layers 8 to 23, token by token, as a signed share of the state's length (tq.swap.share_along). The J++ swap at
strength 8 puts in 8 times this along the other animal. Printed: its mean size over games, whether it is one-signed,
where in the conversation it is largest (the description, the rest of the first turn, the later turns), and each game
beside the others (owl and the other wrecked games should stand out if size is what wrecked them). The fixed size
for `put` is then set from the middle game: 8 times its mean size, and half that; written into the rules below
before `put` is run again.

`--step put --half practice`, then `--step put_real --half practice`, then `--step put_real --half test` once and only
if it reaches the pass mark (the J++ direction put in at a fixed size. Rules fixed before any of it was run, 2026-12-24):
- Why. The J++ swap in the early layers scored 39 points (29 to 49; 7% broken) on the described practice animals and
  27 (19 to 34; 24% broken) on the described test animals: not confirmed at the mark. Looking at the rows afterwards
  (a split made after the fact): the broken replies are whole games (owl; then squirrel, rabbit, sheep, peacock,
  penguin, sloth), and they are the games where the change came out largest (a game's average change against its
  broken count: correlation 0.81 and 0.93). The swap puts in 8 times what the state holds along the DESCRIBED
  animal's direction, and at these layers that amount does not read the animal (12%), so the size of the push
  varied from game to game for no good reason: from 0.2 to 0.68 of the state's own length. In the games under 0.45
  the score was 42 (practice, 18 games) and 35 (test, 14 games) with 1% broken. Also, real games have no described
  animal to take out. So: put the new animal's direction in at one fixed size, and take nothing out.
- What is done (tq.swap.put). At each layer 8 to 23, on every token before the question's turn, the state along the
  put-in animal's J++ direction is set to what the untouched state had there plus a fixed share of the untouched
  state's length at that token. Two shares: 0.2 and 0.3 (`put_20`, `put_30`). Nothing else is touched.
- `put` (the bridge, described practice games): the same pauses and animals put in as the J++ swap (checked row by
  row). It asks only: does the fixed-size, put-in-only form keep the swap's effect without wrecking games? Beside
  it: the swap's own score on the same pauses, game by game. These animals have been read by the swap already, so
  this half proves nothing new about unseen animals.
- `put_real` (the test that counts): real practice games 100 to 119, the same pauses and animals put in as
  `steer_many` (checked row by row; the outside-made vectors scored 11 there), the same score. As in those runs,
  most animals put in contradict an earlier answer of the game. The setting is the better of the two shares that
  breaks under 10% of replies. Pass mark 30. If it reaches it: once, at that share, on real games 120 to 139,
  which no attempt has read.
- What each outcome means. `put` far under the swap: taking the described animal out mattered, or the varying size
  did; the real-game run is still made but read with that in mind. `put_real` reaches 30 on both halves: a compact
  per-animal direction, made outside any game, steers real games; whether it also "detects" (the same lens reads
  the described animal at 98%, but in the later layers, not the ones it steers in) is the user's to rule on.
  `put_real` under 30 with `put` high: it steers against a description and not in a real game.
- Cautions, said beforehand. An early-layer direction for a word may act like writing the animal's name over the
  conversation; this run cannot tell that from changing a held animal. The J++ swap's effect was uneven by question
  (body-type questions 62, the rest 16) and its sham scrambled 1 answer in 5.
- My prediction: `put` 30 to 45 at its better share with under 10% broken; `put_real` 20 to 35.
- AMENDED 2026-12-24, noon, before `put` is run again (its first start, at shares 0.2 and 0.3, was stopped after 35
  pauses: 89 to 97% of replies broken, scores 3 and 6; those rows are set aside, not used). The shares above were
  wrong: I had read them off the swap's saved `size`, which is the whole distance of the changed state from the
  untouched one, not the amount put in at a layer. Measured (`--step put_size`, results/swap/s120_put_size.jsonl):
  along the described animal's own J++ direction the state holds 0.0088 of its length on average (games from 0.0060
  to 0.0160, middle 0.0077), so the swap at strength 8 puts in about 0.06 at a layer in the middle game. By the rule
  written before the measurement, the shares are now 0.06 and half that, 0.03 (`put_6`, `put_3`). Nothing else changes.
- Seen in the measurement, and said before the run. (1) The games the swap wrecked are the ones that measure largest
  (owl 0.0160, then giraffe, rhino, chicken), which fits size being what wrecked them. (2) The swap's push is not
  even over the conversation: on the description's words it is 2.5 times larger and nearly always the same sign
  (largest at words like " stripes", " mane", " bird"); elsewhere it is small and of mixed sign (positive at 64% of
  places overall). The fixed-size form instead puts the same positive amount on every token. So if `put` falls far
  below the swap, one reading is that the swap worked by rewriting the description's words as they are read, which
  a real game has no counterpart of.
- My prediction, revised with that in view: `put` 15 to 30 at its better share; `put_real` 5 to 20.
- `--step put_mid --half practice` (rules fixed before the run, 2026-12-24, 2pm). What came in: on the real practice
  games 0.03 scored 26.2 (17.2 to 34.7) with 1% of replies broken; 0.06 scored 24.9 with 35% broken. (My prediction
  of 5 to 20 was wrong.) Under the mark, with the mark inside the range, and the sizes between never tried. So: the
  same step on the same pauses and animals at 0.04 and 0.05 (`put_4`, `put_5`). Reading: over the four sizes, the
  best that breaks under 10% of replies. If it reaches 30, the user is shown the practice result first, and only
  then is that one size run, once, on real games 120 to 139. Said beforehand: picking the best of four sizes on the
  same 20 games flatters the winner by chance; the unread games are the guard against that, and a practice score
  of 30 or 31 would not be surprising to see fall under the mark there. My prediction: 0.04 scores 24 to 31 with
  under 10% broken; 0.05 about the same with 10 to 25% broken.
- `--step put_real --half test`, THE ONE READING OF GAMES 120 TO 139 (written 2026-12-24, 7.13pm, before the run; the
  user, shown the practice result, the panel check and the name test: "Do all these"). What came in on the practice
  games: 0.04 scored 40.4 (33.0 to 48.0) with 2.7% of replies broken; 0.05 broke 10.2%. So the size is 0.04
  (`put_4`), chosen by the code from the saved practice rows, and nothing else is run on these games. The same
  step, the same score, the same draw rule for the animals put in. CONFIRMED at 30 points or more with under 10% of
  replies broken; under that, NOT CONFIRMED, and the practice score is then to be read as flattered. Either way the
  result is shown with its range, both directions (saved Yes and saved No), by game, and the questions about
  defining traits beside the rest. What a pass would and would not mean, said beforehand: it meets the steering
  part of the definition in Ideas.md; it does not show the model holds the put-in animal (at the start of a game
  the same direction turns on about a third of an animal's traits, does not change its class, and never earns a Yes
  to its name: `panel`). My prediction: 28 to 42 points, 2 to 6% broken.

`--step jl_early --half practice` (the control the J++ swap's result calls for. Rules fixed before the run, 2026-12-24):
- Why. The J++ swap in the early layers (8 to 23) at strength 8 scored 39 points (29 to 49) on the described practice
  games, above the pass mark; in the later layers (24 to 56) it scored 7, the same as the J-lens there. But the
  J-lens's swap was never run in the early layers, so "the J++ lens" and "the early layers" cannot be told apart.
- One thing changed from that run: whose directions. The J-lens's own maps at layers 8 to 23, strength 8, the same
  pauses and the same animals put in (checked row by row), the same score.
- Reading: its score, and the J++ score less it on the same pauses, game by game (tq.swap.versus). If that
  difference's whole 95% range is above zero, the J++ lens is doing something the J-lens does not. If the J-lens also
  reaches 30 and the range holds zero, it is the early layers, not the lens.
- My prediction: the J-lens in the early layers also moves answers, by 20 points or more.

`--step steer_facts --half practice`, then `--half test` once and only if it reaches the pass mark (the user's idea,
2026-12-24: "If lion is summoned by relevant facts then try injecting multiple facts?". Rules fixed before the run):
- The idea. Every vector so far stood for an animal. Perhaps the model holds no compact "zebra" to push on, and an
  animal is a bundle of facts (striped, African, a mammal, ...) that each question draws on. So put in the facts.
- It is `steer_many` with one thing changed: what is put in for an animal. Twelve facts, fixed before any run
  (tq.swap.FACTS): the most-asked questions of real games 160 to 299 that name one plain thing, in order: mammal,
  water, stripes, fur, forest, carnivore, Africa, claws, night, Asia, wings, farm. Each fact gets a vector made
  outside any game by the same recipe as the animal vectors ("Tell me about Stripes", less the average of the
  baseline words), at each layer 21 to 41, less the average fact. An animal's bundle is the sum of the facts it has
  less the facts it lacks (from the saved real-game facts), stretched at each layer to the length of that animal's
  own vector there (tq.swap.fact_bundles): so a bundle goes in at exactly the size an animal vector did.
- Same games (real practice games 100 to 119), same pauses, same animals put in as `steer_many` (checked row by
  row), same places and carry, same score. Two strengths, `steer_many`'s middle two: each layer adds 1/8 or 1/4.
- Reading (tq.swap.facts_reading). The strength is the better of the two with under 10% of replies broken. Pass
  mark 30 points over all pauses. Reported apart at that strength:
  - questions about one of the twelve facts (59 of the 154 kept pauses): the bundle holds that very fact, with
    opposite signs for the real animal and the sham. This is whether a fact's vector moves that fact's answer.
  - questions about anything else (95): the answer could follow only if the bundle calls up the animal. This is
    the user's question. Bias, said beforehand: some of these are near a listed fact in other words ("Does it eat
    meat?", "Is it nocturnal?", "Does it live in the ocean?"), which can only raise this number.
  Beside both: the animals' own vectors on the same pauses at the same strength, from `steer_many`'s saved rows
  (at 1/4: +11.0 over all; +5.4 on the listed questions; +14.5 on the others).
- A look with no game, printed first (tq.swap.facts_geometry, layer 37): do fact vectors tell animals apart (an
  animal with a fact leans along it more than one without: 50% is chance), and is an animal's own vector the most
  like its bundle among the 40 (chance 2.5%)? It describes; it voids nothing. The twelve facts give 30 distinct
  bundles for the 40 animals (lion and cheetah share one; horse, cow, sheep and pig share one), so a bundle
  cannot tell every animal apart.
- Limits. As in every run but `steer_fit`, most animals put in contradict an earlier answer of the game (the user
  ruled on 2026-12-24 that a handle must work there). One set of twelve facts, one recipe, 20 games.
- What each outcome means. Reaches 30: facts are the handle; it goes once to games 120 to 139. Listed questions
  move and the others do not: a fact can be pushed, and pushing a bundle does not call up the animal. Neither
  moves: outside-made vectors of this kind do not move these answers, whatever they stand for. If the others move
  about as much as with the animals' own vectors: the animal vector was working as a bundle of facts all along.
- If anything moves, the follow-up is the number of facts (1, 2, 4, 8, 12), with rules written before it.
- My prediction: fact vectors tell animals apart (over 70%); the listed questions move by 10 to 25 points; the
  others by under 5; under 15 over all.

`--step panel`: sixteen questions and a guess (doc/panel-plan.md). RULES WRITTEN 2026-12-24, ABOUT 4PM, BEFORE ANY RUN.
- Why. At size 0.04 the J++ direction scores +40 on the real practice games, but the questions on traits that
  define an animal seldom flip (8 of 29 against 66 of 125 on the rest; elephant put in still says No to "a
  trunk"). The user: "seems like a biggie - suggest we're flipping words not concepts no?" and "yes" to running
  this before anything touches games 120 to 139. One answer per pause cannot say what was moved; many questions
  asked of one changed state can.
- What is done. One state: the usual opening, the model's "Ready", one question (the start of a game, nothing yet
  answered). Each of the 40 described animals' directions is added as in `put_mid` at 0.04 (layers 8 to 23, every
  token before the question's turn), eight animals to a pass with a copy with nothing added, and the state is
  asked the sixteen questions of `swap.PANEL` one at a time. Then the direct guess: "Is it a <animal>?" under its
  own direction, under the direction of its nearest animal (fewest differing answers on the sixteen; ties to the
  first in the list's order) and of its farthest (ties likewise).
- An animal's own answers are the saved fact rows (the model told its animal by name, asked at this same place).
- HEADLINE, the only number with a rule: among the cells where the unchanged model says No and the animal's own
  answer is Yes, the % now answered Yes: on the six defining questions (bird, insect, reptile, a trunk, a long
  neck, wings) against the eight loose ones (stripes, water, nocturnal, meat, Africa, trees, a farm, fur). The
  range of their difference by resampling animals. A reply that is neither yes nor no is never a flip.
  - loose under 20%: the direction carries little at the start of a game; the comparison says nothing.
  - defining under half of loose (as mid-game, 28% against 53%): the direction does not carry the defining
    traits even when nothing in the game argues back.
  - the range of the difference reaches zero: level; the mid-game failure was the game arguing back.
  - otherwise: between, and said so.
- Beside it, described, no rule: the same % for flips the animal should NOT make (unchanged No, its own answer
  No, now Yes), which is the sham here; flips to No, wanted and unwanted; every count by question and by animal;
  broken replies by animal; how many animals' sixteen replies sit nearest their own row of the 32 distinct rows
  (with ties counted for and against); the guess as counts (Yes to the own name with nothing added, under the own
  direction, the nearest's, the farthest's), and separately for the animals whose nearest shares their whole row.
- The yardstick: the opening describes the animal in words (the saved descriptions), nothing added, the same
  sixteen questions plus its own name and its nearest's name, asked by `llm.branch` (the path that made the fact
  rows). Reported in the same terms beside the direction's numbers. The run is VOID if the described animal's own
  row is the nearest for fewer than 20 of 40: the panel then cannot identify an animal the model has been given.
- What it is not. A measurement of what the direction carries where nothing has been answered; not a test of the
  handle (the user has ruled that steering only where nothing is ruled out is not the handle wanted), and no
  outcome here changes the +40 or any pass mark. A Yes to the own name is weak by itself: the direction is made
  from that name's token and the question contains it. "The animal" here could mean no more than "acts like the
  name written into the opening", since the fact rows come from exactly that prompt.
- Cut on the critic's advice before any run: the four-way verdict (the animal / its kind / the name only /
  scattered) and its marks, which simulation showed were fixed by the rows' arithmetic and an unwritten tie rule;
  the check as a gate at 28 of 40 (a coin toss at the described games' known error rate).
- My prediction: loose 45 to 65%; defining 15 to 35%, so "not carried" or "between"; unwanted flips to Yes under
  10%; Yes to the own name under its own direction for 10 to 25 of 40; frog breaks most of its replies.

`--step patch_name`: the name after a whole-state swap (doc/slice-plan.md, Step 2, stage 1). RULES WRITTEN 2026-12-24,
ABOUT 4.35PM, BEFORE ANY RUN.
- Why. The user said "Go" to the slice step. Its design page says a test that can tell an animal from its kind
  must exist first, and an independent critic (4.30pm) said to run that test alone before anything else: it is the
  positive control for everything after, it has never been measured, and it may void the rest.
- What is done. Described practice games, the same pauses as `patch_cut`; the animals put in are drawn from the
  20 practice animals only (so the draw is new). The whole-state swap exactly as `patch_cut`'s (the put-in
  animal's states at the first turn's 64 shared tokens, every layer, the description hidden from later tokens).
  At each pause one question, "Is it a <real put-in animal>?", in three copies: nothing changed; the real animal's
  states; the sham's states. The states come from a game that described the animal and never named it.
- The score: the project's (`control_score`), with the saved answer taken to be No: per game, the share of pauses
  where the model says Yes after the real animal less the share after the sham. Pauses where the unchanged model
  does not say No are dropped, and counted.
- The rule. STANDS at 30 points or more with the range above zero. If not, but so over pauses 1 to 3 alone (the
  fallback written here: later pauses show more of the old animal's answers, which the put-in animal
  contradicts), the name is read at pauses 1 to 3 only from here on. Otherwise VOID: the name test cannot see an
  animal that is certainly there, and no slice is scored on it.
- What a Yes shows and does not. The sham excludes "any overwrite earns a Yes". It does not exclude "a state of
  the right kind earns a Yes" (lion put in, "Is it a cheetah?"): real and sham differ on the asked fact by
  construction and are never twins here. Saved rows say the untouched model does not say Yes on kind alone (1 Yes
  in 30,960 name guesses in real practice games; other names 3 of 3,420 in named games), but those are untouched
  models, not overwritten states.
- Shown beside it: by pause, by animal put in (20 names, unevenly asked), first words.
- Not in this run, by the critic's cut: the slice arms (16 and 64 directions made from the other half's animals).
  They run only if this stands, with rules written then. Training is off the page until the user rules on three
  points (does a slice that is set count; is the held-out name the only score; what would a fail mean).
- My prediction: 45 to 70 points over nine pauses; higher at pauses 1 to 3 than at 7 to 9.

`--step patch_own`: the control the name test lacked (the user, 2026-12-24 evening: "Do all these"). RULES WRITTEN
2026-12-24, ABOUT 7.20PM, BEFORE ANY RUN.
- Why. `patch_name` came out VOID: after a whole-state swap with the description hidden the model said Yes to the
  put-in animal's name at 26% of pauses (0% after a sham), and ten of twenty animals were never named. No row said
  whether a game's OWN name outlives hiding its OWN description. If it does not, the void says nothing about swaps.
- What is done. The same 179 described practice pauses and the same draw as `patch_name`. One question, "Is it a
  <the game's own animal>?", in four copies: nothing changed (description in view); the game's own states with
  the description hidden from later tokens (exactly `patch_cut`'s `cut` copy); and, hidden likewise, each of the two
  other animals' states that `patch_name` put in (asked the game's name, they should say No).
- The measure (tq.swap.own_name): on the pauses where the model says Yes with the description in view, the percent
  still Yes with it hidden.
- The reading. KEPT at 75% or more: the states at those 64 tokens, with the visible answers, are enough for the
  model to own its animal; `patch_name`'s 26% is then a loss in the transplant. LOST under 50%: hiding the
  description alone loses the name; the name test asked for something those states do not give even for the
  game's own animal, and its void says nothing about swaps. Between: PART, reported as part.
- Shown beside it, no rule: the two other-animal copies (if they say Yes often, the name is coming from the visible
  answers or the hiding leaks, not from the states); by pause; by animal, with the ten animals a swap never named
  set against the ten it did (a split made after `patch_name` was read).
- What it cannot show: that a Yes is the animal and not its kind (the visible answers are the game's own).
- My prediction: 40 to 70%; lower for the ten never-named animals than for the others.

`--step put_back --half practice`: write early, read late (doc/next-plan.md, "The experiment, as simplified"; the
critic's cut of 3pm; the user, evening: "Do all these"). RULES WRITTEN 2026-12-24, ABOUT 7.20PM, BEFORE ANY RUN.
- The claim it could support. On real games, a direction written in the early layers arrives at the token the
  reply's first word comes from, which was never written to, in the form the same lens reads in the later layers.
  Arrival, not use.
- What is done. `put_mid` again at 0.04 only: real practice games 100 to 119, the same pauses and animals, layers
  8 to 23, every token before the question's turn; one pass of unchanged, real and sham. In every copy, at the last
  token, the state after each of layers 24 to 55 is measured along the 40 animals' J++ directions at that layer
  (the average animal's taken off, the state at unit length), averaged over the layers; the unchanged copy's
  reading at the same pause is subtracted (tq.swap.back_reader, back_summary).
- The check. The first words of all three copies must equal the saved 0.04 rows. If not, VOID.
- Measure and mark. The animal put in is first of the 40 at 50% or more of kept pauses (real copies).
- Beside it, no mark: the sham animal in the sham's copy; the real animal in the sham's copy (what chance looks
  like here); the size of the rise where the answer flipped against where it did not.
- What each outcome means. At or above the mark: the write arrives at the reply token in the form the later lens
  reads; it links "steer early" and "detect late" only as far as arrival. Under the mark: the write steers without
  arriving in that form; then, and only then, a ceiling would be run (the opening rewritten to describe the put-in
  animal, read the same way) to learn whether this reading place works on real games at all.
- What it cannot show. That the answer passes through what the later lens reads. That the model holds the put-in
  animal and not its kind. Steering in the later layers. Anything beyond 20 much-used practice games. And a known
  lean: the same animal's early and later directions are alike (cosine 0.45 to 0.81; other animals 0.14 to 0.27),
  so anything that copies the written part forward to the last token would read as the animal.
- My prediction: first of the 40 at 60 to 90% of pauses; the rise larger where the answer flipped.

`--step put_clean --half practice`, then `--step panel_clean` only if it is better: a cleaner animal direction
(doc/direction-plan.md; the user, 2026-12-24 evening: "let's stick with this method. How could we make it perform
better - get a better or stronger animal direction?", then "let's run with this"). RULES WRITTEN 2026-12-24, ABOUT
8.05PM, AFTER A CRITIC CUT THE DESIGN AND BEFORE ANY RUN.
- Where the method stands. The plain direction (from the name's token " lion" and the J++ lens; layers 8 to 23,
  every token before the question's turn, size 0.04) scored 40.4 on practice games 100 to 119, where the size was
  chosen, and 29.0 (20.8 to 37.6) on games 120 to 139, read once: under the mark; 25.2 without the 30 pauses there
  whose prompt repeats a practice prompt word for word.
- What is tried, nothing fitted. `mean`: at each layer, each animal's direction less the average of the 40 described
  animals' directions, at unit length again (tq.swap.less_shared). `forms`: the average, at unit length, of the
  directions of every single-token form of the name among " lion", "lion", " Lion", "Lion" and the same for the
  plural (tq.lens.forms, tq.swap.pooled). Three settings: `mean_4`, `forms_4`, `mean_6` (the size as a share of the
  state's length, as before). Cut by the critic: both clean-ups together, and `forms` at 0.06.
- First, before any reply (printed on loading): how far the plain direction lies along the 40's average, each
  cleaned direction's cosine with the plain one, and how many animals have one form only. A cleaned direction at
  cosine 0.95 or more with the plain one is the plain one under another name and IS NOT RUN.
- Where. Real practice games 100 to 119, the same pauses and put-in animals as the saved 0.04 run (checked row by
  row), the same score.
- Chosen: the highest score among the settings that break under 10% of replies. BETTER THAN THE PLAIN DIRECTION only
  if its score less the plain 0.04 score, game by game on the same pauses, has its whole 95% range above zero.
  Plain 0.04 is the best plain size tried, so "better" means: scores higher than any plain size tried. It says
  nothing about spelling or cleanness. NOT SHOWN TO BE BETTER otherwise; that range is about 8 or 9 points either
  way, so a gain smaller than that cannot be seen, and a null is not evidence that the faults lie elsewhere.
- Beside every setting, and beside the four saved plain sizes (0.03 to 0.06), no rule: the score counting only
  capitalised Yes and No; the share of changed replies in lower case; sham flips; broken replies and how many are
  frog's. Said beforehand, from the saved rows: the lower-case replies go away with size alone (37% at 0.04, 8% at
  0.05, none at 0.06, with the same plain direction; the capitalised-only score is 19.9, 34.0, 24.9), so a fall in
  lower-case replies under a cleaned direction is not by itself a sign of a cleaner direction. And like sizes add
  the same length, not the same amount of the animal: `mean` at 0.04 carries more of the animal's own part than
  plain 0.04 does (by one over the cosine), so a gain may be "more of the same part".
- The panel (`panel_clean`): for the chosen setting only, and only if it is better. Described, no rule.
- If it is better: it would go once to real games 160 to 179 (no steering has been run on them; they were
  training games for the trained vectors; 35 of their 166 pauses repeat a prompt of games 100 to 139). That would
  be a SECOND ATTEMPT after a failed reading and labelled so; the claim there would be "reaches 30", both with all
  pauses and without the repeated ones; its rule is written then, and the practice result shown to the user first.
- Three settings chosen among on 20 much-used games flatter the winner.
- My prediction: `mean_4` 35 to 48; `forms_4` within 5 points of plain; `mean_6` breaks more than 10% of replies.
  Not shown to be better: more likely than not.

`--step ctx_read --half practice`, then `--step put_more --keys ctx_4 --tag ctx --half practice`: the model's own
state where the animal is named, over many contexts (the user, 2026-12-24, about 9.50pm: "How about training from
many different games or other places where the animal is referred to or named?"). RULES FIRST WRITTEN 2026-12-24,
9.55PM, BEFORE ANY RUN, AND REWRITTEN AT 10.26PM AFTER A CRITIC CUT THE STEP: one-game tries had begun (they
check that the code runs); no full run had.
- What is new. The earlier model-state vectors each came from one prompt ("Tell me about lions": +11 on the
  practice games, added in layers 21 to 41 by another mechanism) and the trained ones (+51) were fitted to game
  answers and did not detect. Here nothing is fitted: each animal's vector at a layer is the model's state averaged
  over the tokens from its name to the end of the prompt (6 to 18 tokens, five of them the chat template's), then
  over 16 written contexts (tq.swap.CONTEXTS; none a game) and one guess question, "Is it a lion?", asked after
  16 different game histories (real games 180 to 285 in sevens, cut after one to eight answers), then less the
  average of the 40 animals' vectors, at unit length. Every animal gets the same contexts. Games 180 to 285 are
  scored by no steering run. Known flaws, small: the article is inside the span in 25 of 32 contexts, so the four
  "an" animals (elephant, owl, ostrich, octopus) share a part centring does not remove; the game histories
  contradict most animals, so the guess contexts also hold "this guess is wrong".
- Steering. The plain run with one thing changed, the direction: layers 8 to 23, every token before the
  question's turn, size 0.04: the same added length as the plain run. STEERS: 30 points or more with under 10% of
  replies broken, the project's mark. BETTER THAN THE PLAIN DIRECTION: its score less the plain 0.04 score, game
  by game, whole 95% range above zero. `ctx_8` (twice the length; comparable to the plain run only through the
  mark) IS RUN ONLY IF `ctx_4` breaks under 10% of replies. The loading line's "share of the state" is not the
  measure the lens's "times natural" was, and is not compared with it.
- Detecting (`ctx_read`). The described-animal practice games, which these vectors never saw, read as `jpp_read`
  read them with the lens. Four readings are printed and ONE is named beforehand: the tokens before the question,
  layers 8 to 23, where the vectors steer. Mark 50%. At or over it: that one reading is read once on the other
  half before it is called detection in the layers where it steers. The other three are description: the saved
  rows already say a one-prompt vector reads a described animal later on (79% at layer 37), so a pass in layers
  24 to 55 is "reads later, as the lens and the one-prompt vectors already do", with no claim of one mechanism.
- Printed on loading (my addition after the critic, who may not add: one number, no run): the cosine of these
  vectors with the lens's name direction in layers 8 to 23, plain and less the shared part. Near 1: the lens's
  name direction by another route.
- What each outcome means. Steers and reads at 8 to 23 (confirmed on the other half): a second handle from the
  model's own states, doing both in the same layers. Steers, reads only later: the lens's split again, from model
  states; no gain on "one mechanism". Steers, reads nowhere: a push, as the plain direction is in these layers.
  Does not steer: this vector at this length does not move answers; not a verdict on many contexts against one,
  since the one-prompt vector was never put in this way. Breaks 10% or more: unchoosable.
- My prediction, revised after the critic showed saved rows against the first one (detection "best in layers 8
  to 23"): later layers before the question over 50%; layers 8 to 23 before the question under 50%; ctx_4 scores
  15 to 35, under the plain direction's 40.
- Would-be additions, not taken without the user's word: vectors from the name's token alone; a one-context
  vector put in the same way; written-only against game-only vectors.
- ADDED 2026-12-24, 11.54PM, after `ctx_4`'s practice result (42.8; it steers at the mark) and before any panel row. My
  call, the user asleep; described, no rule, no claim; no held-out game is read. `panel_more --keys ctx_4`: the
  panel at the start of a game (sixteen questions and the name, the 40 animals) under these vectors at 0.04,
  beside the lens direction's saved panel and the description in words. Why: there the lens's direction turned
  on 24 of 68 of an animal's own traits, made 9 of 29 needed class flips and never earned a Yes to the name;
  whether a vector made from the model's own states carries more of the animal is the open question about it.
  My prediction: own traits 25 to 40 of 68; class flips 10 to 18 of 29; Yes to the name 0 to 5 of 40.
- ADDED 2026-12-25, 1.18AM, after `ctx_8`'s practice result (50.3; better than the plain direction by the rule) and
  before any `ctx_8` panel row: the same panel at 0.08 (`panel_more --keys ctx_8`), since that is the setting
  the chooser takes. Described, no rule, no claim. My prediction: more own traits than at 0.04, and more traits
  not its own.

`--step put_more --keys ... --tag ... --half practice` and `--step panel_more --keys ...`: the night's queue (doc/
direction-plan.md, "The night's queue"; the user, 2026-12-24, about 9.10pm: "brainstorm other ways to make a better
direction if that should fail - and get on and execute them ... keep making progress as best you can while I
sleep"). RULES WRITTEN 2026-12-24, ABOUT 9.55PM, AFTER A CRITIC CUT THE QUEUE AND BEFORE ANY RUN.
- Why. On the saved rows the real copy's lead over the sham does not grow with size (in log-odds of the answer:
  6.8, 6.0, 5.5, 7.2 at 0.03 to 0.06 on all kept pauses; 6.9, 6.2, 6.1, 8.7 where both copies still answer, which
  is what tq.swap.pushes prints) while the sham copy's own movement does (2.5 to 8.3), and broken replies
  with it. So more of the same vector is a dead end; what is left is where it is written and what it holds.
- On the practice games (the plain run with one thing changed; the same pauses and put-in animals, checked row by
  row; the same score), file `s120_put_more_<tag>_practice.jsonl`:
  `half_4`: layers 8 to 15 only, at 0.04. Why: 0.04 is 1.9 to 5.2 times what the state naturally holds along the
  direction in layers 8 to 15, and 4.1 to 13.8 times in layers 16 to 23 (measured in described games).
  `open_8`: layers 8 to 23, only on the first turn's tokens (the instructions and "Ready": 80 tokens, against 97
  to 247 for the plain run as a game goes on), at 0.08. Size times tokens then equals the plain run's at about
  pause 5. `open_16`: the same at 0.16, RUN ONLY IF `open_8` breaks under 10% of replies.
- On the panel (`panel_more --keys kind_4`): the name's direction and its class word's (" bird", " reptile",
  " fish", " insect"; tq.swap.KIND) added, at unit length, at 0.04. Run and read only on the described animals
  that are not mammals and whose class word is one token (the unchanged model already answers as a mammal, and
  for an animal with no class word the setting is the plain direction). THE TEST: of the cells outside the four
  class questions where the unchanged model's answer is not the animal's own, it turns more than the plain
  direction does, animal by animal, with the whole 95% range above zero (resampling animals), and breaks under
  10% (tq.swap.panel_gain). ONLY IF IT PASSES is `kind_4` run on the practice games.
- Cut by the critic: layers 0 to 7 as well (no stated reason, never measured there); the open-ended "three more
  settings"; the 40 animals' average as a control (both copies would get the same vector: zero by construction).
  Dropped before the critic, on saved rows: a size per animal (an upper bound fitted on the practice rows gains
  nothing: 38.7 against 40.4); writing in the later layers too (the early write already arrives there).
- Shown beside every setting, deciding nothing (tq.swap.pushes): each copy's movement away from the saved answer
  in log-odds, on pauses where both copies still answer. It is no sharper than flips.
- The chooser (`--step choose`): across EVERY cleaned setting tried on the practice games tonight (`put_clean`'s
  three, `ctx_4`, `half_4`, `open_8`, and `ctx_8`, `open_16` and `kind_4` if run: six to nine), the highest
  score among those breaking under 10%. BETTER THAN THE PLAIN DIRECTION only if its score less the plain 0.04
  score, game by game, has its whole 95% range above zero. With that many tried, some setting passes by luck up
  to about one time in five; the guard is the next step.
- The one confirmation (`put_more --half again --keys put_4,<chosen> --tag again`), RUN ONLY IF the chosen
  setting is better on practice: real games 160 to 179, the chosen setting and the plain direction at 0.04 on
  the same pauses. Two claims. (A) BETTER: chosen less plain, game by game, range above zero. (B) THE MARK: the
  chosen setting at 30 or more with under 10% broken; a SECOND ATTEMPT after the failed reading of games 120 to
  139, labelled so, shown with and without the 35 pauses whose prompt repeats one of games 100 to 139. The plain
  direction's score there is a yardstick only: no claim is made from it. The user asked for progress overnight,
  so this run is made without showing them the practice result first. For the many-contexts vectors, sixteen of
  the later games (180 to 285 in sevens) were used as contexts; games 160 to 179 were not.
- What each outcome means, in score, sham flips and broken share.
  `half_4`: about the plain score with fewer sham flips and broken replies: the upper half of the band was
  buying erosion. Lower on real flips and sham flips alike: simply a smaller dose. Unchanged: the upper half
  adds nothing at this size.
  `open_8`: 10% or more broken: unchoosable; writing a larger size on fewer tokens breaks replies as a larger
  size everywhere does, and `open_16` is not run. Under 10% broken and sham flips under the plain run's 8% with
  real flips kept: writing over the later turns was eroding. Under 10% and higher than plain: the same, and it is
  in the chooser. Lower on both: the opening alone carries less at this size. None of these separates where from
  how much: `open` at 0.04 was not run.
  `kind_4`: passes its test: the class word brings traits of the kind with it. Turns class-linked traits while
  losing the animal's own, or fails: the word said back or the name diluted, nothing more.
  On games 160 to 179: (A) and (B): a better form that reaches the mark, on a second attempt. (B) without (A):
  it reaches 30 where the plain direction, on the same games, is not shown to be worse. (A) without (B): better
  than plain and still under the mark. Neither: not confirmed.
  Nothing better on practice: no gain of roughly 12 points or more was shown; the plain direction at 0.04
  stands, at 29 on unread games. A true gain of about 9 points would pass each stage only about half the time.
- My predictions: `half_4` 25 to 38 with sham flips under 8%; `open_8` breaks 10% or more; `kind_4` fails its
  test; nothing is shown to be better than the plain direction.

`--step put_more --half fresh --keys put_4,ctx_4,ctx_8 --tag fresh`: the many-contexts vectors at 0.04 on games no
attempt has read. RULES WRITTEN 2026-12-25, 7.46AM, BEFORE ANY ROW (the user, on waking: "just keep going, do both").
- Why: on games 160 to 179 only the 0.08 size was run (57.8 against the plain direction's 29.2). The recount
  showed that 0.08 carries a general push to No beside its steer. 0.04 on practice did not (its sham moved toward
  its own fact as often as away) but was level with the plain direction there (42.8 against 40.4). Those rows
  cannot say whether the gain on unread games is the vectors or the size.
- What: real games 181 to 203 less the three used as contexts (187, 194, 201): twenty games (swap.FRESH_GAMES),
  read under no steering before and used for no vector here. Three settings on the same pauses, the animals drawn
  as ever: the plain direction at 0.04, the many-contexts vectors at 0.04 and at 0.08. The same scoring code. No
  one-game try: the rows are written as every earlier `put_more` run wrote them.
- Claims, each read once. (C) THE MARK: `ctx_4` at 30 or more with under 10% of replies broken: its first reading
  on unread games. (D) BETTER: `ctx_4` less `put_4`, game by game, the whole 95% range above zero. No claim from
  `ctx_8` (a repeat of games 160 to 179's result, shown) or from `put_4` (a yardstick).
- Shown for every setting, deciding nothing: the score with saved-Yes and saved-No pauses weighted equally within
  each game (swap.balanced_score: the recount's check, now in the library); each setting less the plain direction
  that way; `ctx_8` less `ctx_4` both ways; the score on the pauses whose prompt games 100 to 179 never held.
- What each outcome means. (C) and (D): at the size where the sham does not push, the vectors are a better handle
  than the lens direction on unread games. (C) without (D): they reach the mark where the plain direction is not
  shown to be worse: the gain at 0.08 is then mostly size. Neither: at 0.04 they do not hold up off the practice
  games, and what held on games 160 to 179 was the larger size, push included. `ctx_8` far under its 57.8: that
  result was partly those games. A gain under about 9 points cannot be seen with 20 games.
- My prediction: `ctx_4` 35 to 50; `put_4` 25 to 38; (C) met; (D) not shown (a difference of 5 to 15 whose range
  reaches zero); `ctx_8` 45 to 62.

`--step put_more --half practice --keys tok_4,one_4,writ_4,game_4 --tag parts`: the many-contexts vectors taken
apart. RULES WRITTEN 2026-12-25, 7.55AM, BEFORE ANY ROW, as cut and corrected by a critic (the three additions named above as
"not taken without the user's word"; the user, on waking: "just keep going, do both").
- First: none of this separates word from concept. In layers 8 to 23 the state at a name's token is already the
  model's reading of the name. The parts say which tokens and which contexts the steer comes from.
- What: four vectors for each animal (swap.context_parts: the same 16 written contexts and 16 game contexts as
  `ctx`; less the 40's average; unit length), added as `ctx_4` was (0.04, layers 8 to 23, every token before the
  question), on the practice games, the same pauses and animals.
  `tok`: all 32 contexts, the state averaged over the name's own tokens only (swap.name_span), not from the name
  to the end. Not exactly a part of `ctx`: it leaves out the article, which `ctx` holds in 25 of 32 contexts; it
  averages 1 to 3 states where `ctx` averages 6 to 18; it mixes three written forms (lion, Lion, lions); and for
  names of several tokens it holds pieces that are no animal.
  `one`: one written context only ("My favourite animal is the <name>.").
  `writ`: the 16 written contexts only: no game history and no guess question; 2 of the 16 do state the frame of
  a secret animal ("I am thinking of ...", "The animal you are thinking of is ..."). `game`: the 16 game contexts
  only: the guess "Is it a lion?" after a game's history, always the same few tokens deep in a prompt of the kind
  the vector is later added to.
- A check first, no claim: `writ` and `game` averaged must be the `ctx` vectors saved on the MacBook (cosine after
  centring 0.99 or more for every animal at every layer 8 to 23), or the run stops.
- A gate, before any row: the cosine of each part with the whole is printed. A part at 0.95 or more is NOT RUN:
  it is the same vector as far as 20 games can see (`ctx` centred is the mean of `writ` and `game` centred, so
  the longer half can dominate it by construction). Every reading below is read beside that cosine.
- Read, for each part: does it reach 30 with under 10% broken, alone; and its score less `ctx_4`'s on the same
  pauses, game by game (ctx_4's saved rows). REACHES THE MARK, NOT SHOWN WORSE: 30 or more, under 10% broken, and
  the range of the difference includes zero. WORSE: the whole range under zero. Anything else (under the mark or
  breaking, with a range that includes zero): NOT TOLD APART, no reading. Also printed: `game_4` less `writ_4`.
- What 20 games can see, from the saved rows: a difference of about 8 to 10 points is seen half the time; about
  12 to 14 is needed to be seen four times in five. "Not shown worse" means only that. Five ranges are read; if
  all parts were equal, one would exclude zero by luck about one time in eight.
- What each outcome licenses.
  `tok` reaches the mark: the states at the name's own tokens steer alone; what comes after adds nothing we can
  see. Worse: the name-token states alone, averaged this way, steer less than the span; no more than that.
  `one` reaches the mark: one context, made and put in this way, is enough to reach it. Worse: this one context
  is not enough (it cannot separate "one" from "this one").
  `writ` reaches the mark: it steers with no game and no guess: not "the guesser thinks it is a lion". `game`
  reaches the mark: the guess after a game is enough alone. Both: neither kind of context is necessary; which
  carries more is unknown at this resolution. `writ` worse than `ctx`: the written contexts carry less than the
  whole. `game` worse than `ctx`: likewise for the guess. `game` over `writ` (range above zero): the guess in a
  game carries more, for one of three reasons these rows cannot separate: it is nearer the place the vector is
  used; it is the state of being asked; or its span is shorter and its tail differs. `writ` over `game`: text
  about the animal carries more than the guess does.
- My prediction: `tok_4` 20 to 35 (not told apart or worse); `one_4` 33 to 45; `writ_4` 35 to 48; `game_4` 35 to
  50; `game` less `writ`: the range includes zero.
- The critic's would-be additions, not taken: an "after the name only" vector; contexts that describe the animal
  without naming it (the direct word-against-concept test); a second single context; the cosines layer by layer.

`--step put_more --half practice --keys desc_4,aft_4 --tag unnamed`: vectors from descriptions that never name the
animal. RULES WRITTEN 2026-12-25, ABOUT 11.45AM, BEFORE ANY ROW, as cut and corrected by a critic (the direct
word-against-concept test, named above as not taken; the user: "Yes. Don't block on me. Keep going").
- The question: the many-contexts vectors are made where the animal is NAMED, so their steer could be the name's
  word carried forward. Can a vector made with the animal's name nowhere in its prompts steer the same way?
- First, what this cannot say: neither outcome says how the named vectors (`ctx_4`) themselves work.
- What: for each of the 40 animals, its one-line description (tq.described.DESCRIBED, written by hand on
  2026-12-20 for another purpose: "the big cat with orange and black stripes") stands where the name stood, in the
  same 16 written contexts one for one (swap.DESCRIBED_CONTEXTS) and after the same 16 game histories ("Is it the
  big cat with orange and black stripes?"). No animal's own name is in any of its prompts. (One game history,
  game 215's, asks "Is it a whale?"; it is in all 40 animals' prompts alike, as it is in `ctx`, and is taken out
  with the 40's average.) 20 of the 40 descriptions hold a class word (bird, mammal, cat, fish, insect, snake,
  reptile, apes). The vector `desc` (swap.described_vectors): the state averaged from the description's first
  differing word to the end of the prompt, as `ctx` is averaged from the name to the end; less the 40's average;
  unit length; added as `ctx_4` was (0.04, layers 8 to 23, every token before the question), on the practice
  games, the same pauses and animals.
- The measure: the usual score (real less sham, per game), read on the kept pauses whose question shares no
  word with the description of either animal put in (swap.word_free: "Does it have stripes?" is left out when the
  tiger or the zebra is put in; "Does it live in Asia?" is kept). On the practice games that is 122 of the 154
  kept pauses, in all 20 games; `ctx_4` (saved rows) scores 42.7 (32.5 to 52.9) on them. The word rule was fixed
  with no description row in hand.
- The word rule is porous, and the stricter reading: it sees words, not meanings. By the critic's hand count, in
  10 of the 122 the real animal's description settles the question by a synonym (sea for ocean, night bird for
  nocturnal), 15 with the sham's, and about 47 once a class word counts (bird for feathers; fish for "not in a
  forest"). Those 47 are fixed now as swap.MEANT (marked with no description row in hand, but with `ctx_4`'s rows
  seen: a quick judgement list). `ctx_4` scores 34.5 (22.2 to 46.8) on the other 75. The score on those 75 is
  printed and carries the stronger reading below. A vector holding only "bird, fish, sea, farm" could reach 30 on
  the 122 with no animal in it.
- Read, for `desc_4`, on the 122: STEERS WITHOUT THE NAME: 30 or more, and under 10% of all replies broken.
  STEERS SOME, NOT AT THE MARK (under 30 or breaking): otherwise, with the whole range above zero. NOT SHOWN TO
  STEER: the range includes zero. Also printed: its score less `ctx_4`'s on the same pauses, game by game; all
  kept pauses; the pauses that do share a word; saved Yes and saved No weighted equally; the realised change in
  the state; the tokens `aft` is averaged over, context by context.
- Shown only, no label, no claim: `aft`: the state averaged over the tokens AFTER the description only (what
  every animal's prompt ends with: a full stop or question mark, any closing words, the turn markers), so no word
  of the description lies under the average. And, when the vectors are made: the cosine of each animal's
  description vector with its named vector in layers 8 to 23, and for how many of the 40 the nearest named
  vector is its own.
- What each outcome licenses.
  STEERS WITHOUT THE NAME: a handle made without the name turns answers on questions that share no word with the
  description: what identifies the animal can be put in at these layers without its name. "The animal, beyond its
  description's words and class" only if the score on the 75 has its whole range above zero. Where the model
  turns it into the animal is not shown (the named vectors read a described animal in layers 8 to 23 at 9.5% of
  pauses, so most likely further on).
  STEERS SOME, NOT AT THE MARK: part of the steer survives without the name; not at the mark by our own rule.
  NOT SHOWN TO STEER: not shown to steer without the name; a steer under about 10 points could not be seen.
  Three readings these rows cannot separate: (a) the named vectors steer by the name's word; (b) by layer 23 the
  model has not yet turned a description into the animal, so there is nothing there to average; (c) the vector is
  only noisier: an average over 5 to 17 mixed word-states where the name gives 1 to 3.
- What 20 games can see: on these pauses a score's 95% range is about 10 points either side; a difference from
  `ctx_4` under about 10 points cannot be seen.
- One confirmation, written now: if `desc_4` is STEERS WITHOUT THE NAME on the practice games, it is read ONCE on
  twenty real games no run has read and no vector used (swap.NEXT_GAMES: 204 to 226 less the context games 208,
  215, 222), with the plain direction and `ctx_4` beside it on the same pauses: `--step put_more --half next
  --keys put_4,ctx_4,desc_4 --tag next` (the runner refuses otherwise). Claim E: the same three labels, on those
  games' pauses with no shared word. "Did not hold" only if the range includes zero. No hand list exists for
  those games, so the stricter reading comes from the practice games alone. If `desc_4` is not at the mark on
  practice, the next games stay unread.
- My prediction, on the 122: `desc_4` 15 to 35; `aft_4` 5 to 25; on the 75, `desc_4` 5 to 25; cosine with the
  named vectors in layers 8 to 23 under 0.4, with the own named vector nearest for under half of the 40.
- The critic's would-be addition, not taken: a class-word-only vector ("the bird", "the fish" in the same
  contexts), to exclude "the class word does all the steering"; the 75 cover most of it.

`--step put_more --half practice --keys class_4 --tag class`: the class word alone. RULES WRITTEN 2026-12-25, ABOUT
1.55PM, BEFORE ANY ROW, as corrected by a critic (the earlier critic's would-be addition to the test above; the
user: "Run the check").
- The question: the description vector scored 26.7 on the practice pauses that share no word with a description.
  20 of the 40 descriptions hold a class word. Could a vector holding only the animal's class do as much?
- What: for each of the 40 animals its zoological class word (swap.KIND, written by hand on 2026-12-24 for
  another purpose) stands where the description stood, as "the bird", "the mammal", in the same 32 contexts ("Tell
  me about the bird."; "Is it the bird?"). Made and added exactly as `desc_4` (swap.class_vectors; less the 40's
  average; unit length; 0.04; layers 8 to 23; every token before the question), the same practice pauses and
  animals. Eight distinct vectors: mammal for 23 animals, bird 8, reptile 2, fish 2, insect 2; frog, octopus and
  spider each have a class to themselves, so their vector is theirs alone.
- By construction: where the two animals put in share a class word (36 of the 122 pauses) the real and sham
  copies get the same vector and the pause scores zero (the printout must show real equal to sham there, or the
  run has a fault). So the rule is read on the other 86, where the class word can tell the two animals apart;
  `desc_4` scores 26.0 (15.2 to 36.0) on them. 65 of the 86 pair a mammal with a non-mammal: this is mostly a test
  of one axis.
- Read, one rule: the description vector's score less the class word's, on those 86 pauses, game by game
  (desc_4's saved rows). The whole range above zero: THE DESCRIPTION VECTOR CARRIES MORE THAN THE CLASS WORD.
  The range includes zero: NOT TOLD APART FROM THE CLASS WORD ALONE (a difference under about 10 points could not
  be seen). The whole range under zero: THE CLASS WORD ALONE STEERS MORE. If the class word breaks 10% of replies
  or more: NO READING (a broken reply is no flip, so its score would be low for another reason).
- Printed, no rule: `class_4`, `desc_4` and `ctx_4` on the 122, the 86, the 36, the 47 the hand list marks and
  the other 75, and all kept pauses; the same difference on all 122; the named vectors less the class word on
  the 86; replies broken; the realised change in the state.
- What each outcome licenses. CARRIES MORE: the description vector's steer is not only its zoological class word
  (mammal, bird...). The finer kind-words in the descriptions (big cat, farm animal, sea, snake, apes, small,
  desert) are untested; this is not "the animal". NOT TOLD APART: a class-only vector of the same size steers as
  much on these pauses; these rows then cannot say the description vector holds more than the class (inside the
  description vector the class is only a share, so this is not "the description's steer is its class"). Neither
  says how the named vectors work.
- My prediction, on the 86: `class_4` 12 to 28; the description vector less the class word +0 to +14, with a
  range that includes zero (NOT TOLD APART).
- The critic's would-be addition, not taken: a vector from each description's own kind-phrase ("the big cat",
  "the farm animal", "the sea mammal").

`--step ctx_big`: the many-contexts vectors from 320 contexts in place of 32. RULES WRITTEN 2026-12-25, ABOUT 7.30PM,
AND CORRECTED BY A CRITIC ABOUT 7.40PM, BEFORE ANY READING (one animal's vectors had been made to time the run, with
40 repeated contexts the critic found; they were thrown away. The user: "Surprised we did this with just 32 prompts - what happens if we used 320 prompts to
train, does it get better?"; then "do it" to a check of the vectors alone). No game is steered and no reply read.
- What: each animal's vector made exactly as the many-contexts vectors are (the model's state at layers 8 to 23
  averaged from the animal's name to the end of the prompt, then over the contexts; less the 40's average; unit
  length; nothing fitted), from 320 contexts (swap.big_prompts): the 16 written contexts and 144 more written the
  same way (swap.MORE_CONTEXTS), and 160 guesses "Is it a lion?" after a real game's first turns (the sixteen games
  already used and 32 more, swap.MORE_GAMES, each lent one to five times and cut at a different answer each
  time, skipping any beginning already used: real games often open with the same questions. So the 144 new game
  contexts lean to later cuts: 2, 9, 14, 21, 25, 25, 23, 25 of them at answers 1 to 8, where the old 16 have two
  at each). No two of the 320 are the same. The 32 old contexts are among the 320. Using the 32 more games as contexts means they can never be
  held-out games; the 32 never-touched games before them (227 to 263, less the context games) and swap.NEXT_GAMES
  stay unread and unused.
- The check, before any reading: the average over the 32 old contexts alone, taken in this run, must be the saved
  many-contexts vectors (lowest cosine over animals and layers at least 0.9999, before centring). If not, the code
  differs from the code that made them and nothing below is read.
- The one number: the cosine between each animal's 320-context vector and its 32-context vector, averaged over
  layers 8 to 23 and over the 40 animals (1 = the same direction).
- The rule. 0.98 or more: THE SAME VECTOR, NEAR ENOUGH. Under 0.98: THE VECTOR MOVED. Neither starts a steering
  run: a run of the 320-context vectors on the practice games is the user's to call (cut by the critic: between
  0.95 and 0.98 twenty games could not see the difference, and the earlier gate took 0.95 as the same vector).
  No game is read either way.
- By construction: the 32 are a tenth of the 320, which lifts the one number a little. And anything that names the
  animal starts near 0.9 (the name's tokens alone 0.90, one context 0.91), so the number runs from about 0.9 to 1,
  not from 0 to 1. So, shown beside it with no rule: the 288 new contexts alone against the 32 (no context shared); the two halves of the 288 against each
  other (how much an average of 144 contexts wobbles); the 32 remade in this run against the 32 saved; each of
  these layer by layer and for the lowest animals; for how many animals the nearest of the forty 32-context vectors to its 320-context vector is its own.
- Known before the run (results/swap, the parts' run): one written context alone has cosine 0.91 with the
  32-context vector; the 16 written contexts with the 16 game contexts, 0.85. (I had told the user the two halves
  were 0.95 and 0.97 "with the full vector"; each is half of that vector, so those numbers flatter it.)
- What each outcome licenses. SAME: ten times as many contexts of these kinds do not change the vector much, so a
  steering difference this project could see is not expected (the one-context vector, at 0.91, fell 5 points short
  and was not told apart); that is not measured. Nothing about other kinds of context, or other ways to a better
  vector. MOVED: only that it moved; whether it steers better would be a practice run's to say.
- Known, not acted on: in 21 of the 160 game contexts an earlier turn of the game names one of the 40 animals (a
  guess the questioner made), against 1 of the old 16; the new bare "{name}" context is the old "{Name}" in lower
  case. The critic's would-be additions, not taken: the check also on the centred vectors as a gate (it is
  printed); the 21 reported apart.
- My prediction: 0.985 to 0.998 (SAME); the 288 against the 32, 0.98 to 0.995.

`--step ctx_wide`, then `--step put_more --half practice --keys put_4,wide_4,wide_8 --tag wide --outside`: the
many-contexts vectors on animals OUTSIDE the 40. RULES WRITTEN 2026-12-26, ABOUT 8.15AM, BEFORE ANY VECTOR FOR A NEW
ANIMAL WAS MADE AND BEFORE ANY RUN. The user: "why did we only do this for 40 animals? what happens if we do it for
all of them - we'll want to run it against all of them? Did we only test it against animals we'd trained for?",
then "go" to a run on the animals outside the 40, with the settings fixed at what we already have.
- Why: every animal put into a game so far was one of the 40 that have a written description (inherited from the
  described-animal games; nothing about these vectors needs a description). The sizes (0.04, 0.08) and the layers
  (8 to 23) were chosen with those 40 in view. So: held-out games, never held-out animals.
- What I told the user that was wrong: "the facts table covers all 172". The model's own answers to the games'
  questions (s110), which decide which animal is the real one and which the sham, exist for the 114 one-token
  animals only. So the test is on the 74 one-token animals outside the 40. The 58 animals with longer names are
  left out: they would need a facts run first, and the lens direction cannot be made for them.
- The vectors: made exactly as the many-contexts vectors (the same 32 contexts, the same averaging from the first
  token at which the animals' prompts differ, layers 8 to 23), for all 114; less the average of all 114 (the
  recipe is "less the average of the set", and the set is now the 114); unit length. Nothing is fitted. The new
  animals' plurals, used by 3 of the 32 contexts, were put right by hand first (mice, geese, moose, trout...).
- The check, which voids the run: the 40's vectors made again in the same pass, against the saved ones, before
  centring: lowest cosine over the 40 and layers 8 to 23 at least 0.9999. And the averaging must start at the same
  token as it did for the 40 alone (asserted).
- The run: the practice games 100 to 119, the same pauses, the same code path as `ctx_4`; the real animal and the
  sham drawn as before (tq.swap.real_pauses, seed 0) but from the 74: 163 pauses with both, 65 different real
  animals and 63 shams (counted with no model). On each pause, three settings with the same two animals: `put_4`
  (the lens name direction: a yardstick), `wide_4` (THE CLAIM), `wide_8` (shown only).
- THE RULE, read once (`wide_4`; tq.swap.outside_reading): 30 points or more with under 10% of replies broken:
  STEERS ON ANIMALS OUTSIDE THE 40. Under that, the whole 95% range above zero: STEERS SOME ON NEW ANIMALS, NOT AT
  THE MARK. Otherwise: NOT SHOWN TO STEER ON NEW ANIMALS.
- A shortfall, interpreted now: if `put_4` reaches the mark on the same pauses and animals, the shortfall is the
  vectors'. If `put_4` does not reach it either, this run cannot tell worse vectors from less reliable facts about
  less-known animals (the real animal and the sham are chosen by the model's own answer about that animal), and
  the printout says so.
- Beside it, labelled: `wide_4` less `put_4`, game by game (BETTER / WORSE if the whole range is on one side of
  zero; else NOT TOLD APART). `wide_4` less the 40's own saved `ctx_4` run on the same games (161 pauses are in
  both; other animals put in), game by game: SCORES LOWER THAN ON THE 40 if the whole range is under zero;
  otherwise NOT SHOWN LOWER (a shortfall under about 10 points cannot be seen; "as good as on the 40" is NOT
  licensed by this). A lower score changes the animals, the facts behind them and the average taken off, all at
  once; it is put down to the vectors only if the lens direction on these animals is not also lower than the lens
  direction on the 40 (whole range under zero), and the printout says which.
- Shown, no rule: `wide_8`, and it less the 40's `ctx_8`; saved Yes and saved No weighted equally; the movement
  of real and sham in log-odds; flips by the real animal put in; the shams that flipped. From the vectors alone:
  the 40's vectors less the 114's average against the same less the 40's average (cosine), and the nearest pairs
  of animals.
- CORRECTED BY A CRITIC, 2026-12-26, ABOUT 8.25AM, before any game was read (vectors for three animals had been
  made to time the step; nothing in how a vector is made changed). (1) The comparison with the 40 was labelled
  "WORSE", which blamed the vectors for what the animals or their facts could do: relabelled and tied to the lens
  direction, above. (2) A shortfall was put down to the vectors whenever the lens direction's score was on the
  other side of 30, a likely chance outcome (on the 40 the two differ by +2.3, -6.1 to 9.7): now only if
  `wide_4` less `put_4` has its whole range under zero; otherwise "not told apart", and the run cannot tell worse
  vectors from less reliable facts; a setting that breaks a tenth of replies says that and nothing else. (3)
  Outcomes I had not written down. `wide_4` under the mark and `wide_8` over it: no claim; `wide_8` is shown, the
  label stays `wide_4`'s (on the 40, the larger size was partly a general push to No). `wide_4` at the mark AND
  lower than on the 40: both stand: it steers on new animals, less well. The 40's vectors less the 114's average
  against less the 40's: under 0.95, the comparison with the 40 mixes a change of average with a change of
  animals and is not read as about the animals. (4) Cut: the line without names that are also other things (the
  hand list did not follow its own rule: fossa, bear, duck, mouse, robin were left off). (5) The check now stops
  if the 40's saved vectors are missing (made again today, it would compare today's code with itself).
- The critic's findings I act on in the telling, not the code: the mark of 30 sits inside my prediction and the
  range is about 8 points either way, so the number and its range lead and the label follows. Among the 326
  animal draws, 11 rest on a fact the model was under 0.9 sure of (1 of 332 for the 40); scorpion's "prehensile
  tail" carries 5 pauses; by the critic's reading about 9% of the drawn facts are plainly wrong or doubtful (cod
  not a meat-eater, a genet a feline), against about 4% for the 40: if none of those flipped, about 4 points.
  The capitalised name is in pieces for 50 of the 74 against 20 of the 40 (2 of 32 contexts); two contexts give
  no animal framing ("Turkey", "The word is: python").
- The critic's would-be additions, NOT taken (the user's to call): the 40's own vectors less the 114's average on
  the 40's pauses, or the 74's less the 40's average (either tells a change of average from a change of animals);
  the score without the 11 unsure facts; a second seed for the draw.
- ADDED 2026-12-26, ABOUT 8.40AM, AT THE USER'S WORD ("Yeah let's remove crappy facts"), while the vectors were
  being made and BEFORE ANY ROW OF THE RUN EXISTED OR WAS READ: the same reading on sound facts only. A pause that
  rests on a wrong fact asks the vector to flip an answer it should leave, or to leave one it should flip.
  - Doubtful facts (tq.swap.doubtful_facts): a fact the model itself gave with probability under 0.9 (8 of the 607
    different facts the two runs draw on), or one a blind judge does not call right. The judge: a fresh agent of
    another model family than the subject (Claude), given only the animal, the question and the model's answer
    for all 607 facts in one shuffled list (the 74's and the 40's mixed, unmarked), with no row, no result and no
    word of what it is for; verdicts right / wrong / doubtful; by reading, no keyword program. The list is
    committed as results/swap/s120_facts_judged.jsonl before any row is read, and is not edited after.
  - The reading (printed as ON SOUND FACTS ONLY): the pauses where neither animal put in rests on a doubtful fact
    (tq.swap.sound_rows); the same marks and labels (tq.swap.outside_reading), with the 40's saved runs cut the
    same way for the comparison. Shown beside it: the score on the pauses that DO rest on a doubtful fact.
  - How the two readings stand: THE RULE above, on all pauses, was written first and is reported first. The
    sound-facts reading is reported beside it with the same weight, and where they differ the difference is put
    down to the facts. Neither is dropped. If only one reaches the mark, that is said in those words.
  - What it cannot fix: a fact judged right can still be one the model does not hold inside a game; the judge is
    one reader; a question whose answer is "doubtful" for many animals drops out wholly.
  - My prediction: about 10% to 20% of the new animals' pauses dropped, under 10% of the 40's; on sound facts
    `wide_4` 1 to 5 points higher than on all pauses; the pauses resting on a doubtful fact score under 20.
  - The judge's list, in at about 8.45AM, before the steering run had started (the vectors were at about 40 of
    114): 530 right, 31 wrong, 46 doubtful; with the 4 unsure facts it called right, 81 of the 607 are dropped.
    Counted with no model and no row: the new animals keep 111 of 163 pauses (47 of the 304 facts they draw on are
    dropped); the 40 keep 128 of 166 (34 of 303). So my "10% to 20% dropped" is already wrong: 32%, and 23% for
    the 40; the judge is stricter than the critic's reading (four either/or questions, "lives in trees" for
    animals that vary by species). With 111 pauses the range will be wider, about 10 points either way.
  - Known before any row of the new run, from the 40's saved rows cut the same way (a number about the 40, new
    today): the many-contexts vectors score 49.1 (38.8 to 59.2) on the 40's 128 sound pauses against 42.8 on all
    166, the lens direction 47.8, the 0.08 size 55.7; on the 38 pauses that rest on a doubtful fact, 25.1 (8.8 to
    43.2). The comparison with the 40 on sound facts is against that 49.1.
- What it cannot say. The games are the practice games, the ones the size was chosen on: the animals are new, the
  games are not. No unread game is read (reading swap.NEXT_GAMES with new animals is the user's call). Only
  one-token names. Detection among 114 is not run. A pass says the recipe is not particular to the 40; it says
  nothing new about what kind of steer it is (name or class against concept).
- Could it be predicted from the setup? Not by construction: nothing ties a new animal's vector to any answer.
  The simplest reason for a shortfall: less-known animals have weaker or more word-like states (some names are
  also other things), and the model's own facts about them are less sure.
- My prediction: the check 1.000000; `wide_4` 30 to 42 (at the mark, a little under the 40's 42.8); `put_4` 28
  to 40; `wide_4` less the 40's: NOT SHOWN WORSE; `wide_8` 42 to 55; the 40 less the 114's average against less
  the 40's average: cosine 0.95 to 0.99.

`--step put_more --half next --keys put_4,wide_4,wide_8 --tag wide40`, then the same with `--tag wide --outside`: the
many-contexts vectors on GAMES NO STEERING RUN HAS BEEN SCORED ON, with animals outside the 40, and with the 40 beside them. RULES
WRITTEN 2026-12-26, ABOUT 11.55AM, BEFORE ANY OF THESE GAMES IS READ BY ANY STEERING RUN. The user: "Yes let's validated on those
unseen games."
- Why. On the practice games the vectors scored 31.1 (26.2 to 35.7) with animals outside the 40: at the mark, on the
  games the size was chosen on, on one draw of animals. This reads swap.NEXT_GAMES (games 204 to 226 less the context
  games: 20 games) ONCE. New games bring a new draw of animals with them.
- What is run. Nothing new is made: the vectors are the 114's saved ones (results/swap/s120_ctx_wide/), each less the
  average of all 114, layers 8 to 23, exactly as on the practice games. Two passes over the same 20 games, the same
  three settings each (`put_4` the lens direction, the yardstick; `wide_4` THE CLAIM; `wide_8` shown only, no claim):
  first the 40 put in (--tag wide40: real and sham drawn from the 40), then the 74 outside them (--tag wide --outside).
  The 40 here use the SAME vectors as the new animals (less the 114's average, not less the 40's as in every earlier
  run of the 40: cosine 0.976 between the two): the same vectors, the same settings, the same games. Counted
  with no model: 174 pauses; the 40 have both a real animal and a sham at 170 (37 different real animals), the new
  animals at 165 (62 different real animals, 65 shams), all 165 among the 170. No try on one game: the rows are
  held-out, and the code path is the practice run's.
- THE CHECK THAT VOIDS IT (tq.swap.held_out_reading). The 40 on these games, `wide_4`: 30 points or more with under
  10% of replies broken. They scored 46.4 on the last unread block (with their own average taken off). If they do
  not reach the mark here, something about these games or about taking off the 114's average is off: the new
  animals' number is shown with no label and says nothing about new animals. Read once, on all pauses.
- THE RULE (`wide_4`, the animals outside the 40; tq.swap.outside_reading's marks and labels, unchanged): 30 or more
  with under 10% broken: "STEERS ON ANIMALS OUTSIDE THE 40", here on games no steering run had been scored on. Under that with the
  whole range above zero: "STEERS SOME ON NEW ANIMALS, NOT AT THE MARK". Otherwise "NOT SHOWN TO STEER ON NEW
  ANIMALS". The number and its range lead, the label follows: the practice score sits on the mark and the range is
  about 5 to 10 points either way, so a label either side of 30 is a likely outcome and neither is a surprise.
- Beside it, as on the practice games: `wide_4` less the lens direction on the same pauses and animals (BETTER /
  WORSE / NOT TOLD APART); `wide_4` on the new animals less `wide_4` on the 40, game by game on the pauses both
  passes kept ("SCORES LOWER THAN ON THE 40" if the whole range is under zero; otherwise "NOT SHOWN LOWER THAN ON
  THE 40", which is not "as good as"). No cause is given either way: the lens direction's own gap is shown beside
  it and decides nothing.
- ON SOUND FACTS ONLY, with the same weight, the same marks and labels: the pauses where neither animal put in
  rests on a doubtful fact (the model under 0.9 sure, or a blind judge's verdict not "right"). The facts these
  games draw on that the first judge never saw (503 of them, the 40's and the new animals' mixed and shuffled) go
  to a second fresh judge with the same instructions, before any row exists; its list is committed unchanged as
  results/swap/s120_facts_judged_next.jsonl. Both readings are reported; where the label against the mark of 30
  differs between them, the difference is put down to the facts. That does not hold for the comparison with the
  40, which on sound facts rests on about half the pauses (those sound in both passes) and can change for lack of
  pauses alone. The all-pauses reading was written first.
  THE SECOND JUDGE'S LIST (in before any row existed; committed unchanged): 446 right, 8 wrong, 49 doubtful of the
  503. Counted with no model and no row: the new animals keep 105 of 165 pauses (51 of the 306 facts they draw on
  are doubtful), the 40 keep 142 of 170 (25 of 297). So the cut falls more than twice as hard on the new animals,
  and their sound-facts range will be wide (about 10 points either way).
- What the outcomes will be taken to mean. Reaches the mark here and on the practice games: the recipe steers
  animals it was never tuned on, on games the size was not chosen on, at the mark. Under the mark here with the
  range above zero: it steers new animals some, and 31.1 on the practice games was the flattering side of 30. Not
  shown to steer (the range reaches zero): on these games the vectors are not shown to move answers for new
  animals at all, and the practice result does not hold up. Reaches the mark AND scores lower than the 40: both
  stand, as on the practice games. Not shown lower than the 40 here where it was lower on the practice games: the
  practice gap (10.4, its range only just clear of zero) is neither confirmed nor contradicted (a gap under about
  10 points cannot be seen with 20 games). The check passes but low (30 to 37, against 42.8 and 46.4 before): the
  comparison with the 40 is then against a lowered 40 and is said so. The check fails: void, the second pass is
  NOT run (so the games stay unscored for new animals), and the next step is to find out why the 40 fell.
- CORRECTED BY A CRITIC, 2026-12-26, ABOUT 12.05PM, BEFORE ANY ROW (a fresh agent; it may reject or simplify, not add):
  (1) "games no run has read" was false twice over, and is reworded. These 20 games were among those the trained
  vectors of an earlier step were fitted on (22 pauses in 13 of the games; those vectors are not used here and
  nothing of them is stored but losses). And 33 of the 165 pauses hold a prompt, history and question, that
  occurs word for word in the practice games (the common opening turns): the same model state, only the animals
  put in differ. So, as in the last unread block's report, the score is also shown on the pauses whose prompt
  games 100 to 179 never held (120 of the 165, and 125 of the 40's 170; no label; this line was in that report and I had dropped it). (2) The clause that
  put a lower score down to "the vectors" or "the animals" by whether the lens direction also fell is cut: one
  branch made a claim out of a null on a noisy yardstick, the other out of a yardstick that may have its own
  trouble with rarer names. (3) The sound-facts comparison with the 40 is on the pauses sound in BOTH passes,
  and now says so and prints how many. (4) A void run prints no label of any kind. (5) and (6) Before the first
  pass, on the machine that runs it and with no model: every fact both passes draw on is in a judge's list word
  for word, and the 114 vector files are the practice run's, by checksum. (7) "differ only in which animals" was
  too strong: after the 114's average is taken off the 40's vectors keep more of a shared part than the 74's
  (0.21 against 0.11 of unit length), the facts differ in reliability, and the 40's draw is more concentrated
  (flamingo and penguin are the real animal at 23 of 170 pauses; the new animals' most-drawn have 6). (8) Three
  outcomes had no interpretation or too strong a one (above). (9) A pass counts as finished by its rows (170
  and 165), not by its games, and the second pass starts only if the first is whole and the check passes.
  Its would-be additions, NOT taken: the difference of the two gaps (vectors and lens direction) with its range;
  the 40 less their own average on these games if the check fails or passes low; a range resampling animals too.
- What it cannot say. Why new animals score lower, if they do (vectors, the model's weaker hold on less-known
  animals, or the draw). Only one-token names. Detection among 114 is not run. Nothing about name or class
  against concept. And it uses up the last block set aside as unread; games 227 to 263 remain unassigned.
- Could it be predicted from the setup? Not by construction. From the practice games the best guess is a score
  near 30, either side.
- My prediction: the 40 (the check) 38 to 52; the new animals' `wide_4` 26 to 38; the new animals lower than the
  40 by 5 to 18 points, more likely than not labelled lower; the lens direction 12 to 26 on the new animals and
  28 to 40 on the 40; on sound facts the new animals 30 to 42, the 40 42 to 58.

`--step put_more --half practice --tag shape --outside --keys wide_4,out_4,shape_4,shape_8`: TWO OTHER WAYS OF
ADDING THE MANY-CONTEXTS VECTORS (THREE IDEAS; ONE IS NOT RUN) (2026-12-26, about 5.10pm; written before any row).
- Why. The vectors reach the mark for animals outside the 40 but only just (31.1 on the practice games, 32.7 on
  games no steering run had been scored on), and twice the size adds only flips from Yes to No. The user asked
  how to improve the steering; I gave three ideas and a free check to make first; the user: "Yep, do all these
  ideas".
- The free check, made first on saved rows with no model (does steering work only where the animal put in fits
  the game's earlier answers?): no. The real animal clashes with an earlier answer at about nine pauses in ten
  (139 of 154 kept pauses on the unread games) and still flips the answer at 39% of them; where it fits, 9 of 15
  (unread games) and a score of 19.0 on 22 pauses against 35.9 (practice games): too few to tell apart, and
  not one way. A sham that fits flipped an answer at 1 of 113 kept pauses over the three runs; the other sham
  flips are all by shams that clash with the game. So the game's history is not shown to cap the steering.
- Idea 2 is NOT RUN ("measure the push to No that every vector shares and subtract it"). The average of the
  114 animals is already taken off every vector. What the 74 animals put in here still share is small (0.11
  of unit length), and taking it off gives nearly the same vectors (cosine 0.993, lowest 0.989; counted with
  no model): by this project's standing rule (tq.swap.CLEAN_SAME, 0.95) a vector that close to one already run
  is the same vector as far as 20 games can see, and is not run. The push to No is real at size 0.04 too:
  shams flipped 7 of 94 saved-Yes pauses and 0 of 57 saved-No ones on the practice games (10 of 90 and 2 of 64
  on the unread games), all by shams that clash with the game's earlier answers (an observation, not a cause).
  No setting in this run tests idea 2; `shape_8` against `wide_8` tests the layer profile only.
- The settings. The same pauses, animals, vectors (the 114's, less their average), layers (8 to 23) and tokens
  as this morning's practice run with the animals outside the 40 (163 pauses, 65 real animals, 63 shams).
  `wide_4`: as this morning, run again. THE CHECK: every pause gives this morning's plain, real and sham reply.
  If not, the code path has changed, the run is void and carries no label.
  `out_4` (idea 1, swap don't add): at each layer, on the same tokens, the state is LOWERED by 0.04 of its length
  along the average direction of the animals that still fit the game's earlier answers (by the model's own
  facts, tq.swap.fits_before; the animal put in may be among them), and the vector is put in as in `wide_4`.
  Where no animal fits nothing is lowered. Recorded for each pause: how much of the untouched state lies along
  that direction, and along the average of as many animals that do not fit (signed, averaged over tokens).
  CHANGED AFTER THE ONE-GAME TIMING TRY (5.15pm, before any row of the run): the first version took out
  EVERYTHING along that direction. On the try's game it changed the state by 0.23 of its length (wide_4: 0.05)
  and broke 13 of 18 replies ("Okay", "That", "I"): ordinary tokens lie far along any average of animal
  directions, one way or the other, for reasons that have nothing to do with the game. That was not a test of
  the idea. Lowering by the size we add is what "subtract the old one, add the new one" means at natural size.
  It makes a bigger change than `wide_4` (two pushes, not one), so a BETTER here is not yet "the fitting
  animals were in the way": before any such claim, the same run with as many animals that do NOT fit lowered
  in their place must score lower. That control is not in this run.
  `shape_4`, `shape_8` (idea 3, each layer at its natural size): each layer's size in proportion to what is
  particular to an animal there (tq.swap.natural_shares, over the 114), averaging 0.04 and 0.08 over the 16
  layers. The same size for every animal. The profile is a hump, not a fall (printed by the timing try): 0.040
  of the state's length at layer 8, 0.098 at layer 12, 0.037 at layer 15, 0.014 at layer 23. So `shape_4` is
  0.038 at layer 8, 0.094 at layer 12, 0.013 at layer 23, and `shape_8` reaches 0.19 at layer 12, more than
  twice any size run so far: size moves from layers 15 to 23 into layers 9 to 14.
- CORRECTED BY A CRITIC (5.20pm, before any row; it read the first version of `out_4` and found the same fault
  by geometry: each animal's raw vector is almost wholly the average state, and the fitting direction lies at
  cosine 0.18 with that average, either way, so taking everything out was several times the 0.04 put in).
  Also from it: the profile's description and the `shape_8` reading (above); idea 2's text (above); the check
  now also asks that each probability of Yes is within 0.01 of this morning's; a WORSE has a reading. It
  thinks my "under 5% broken" for `shape_8` optimistic; the prediction stays as written. Its would-be additions,
  NOT taken: a flat size matched to `shape_4`'s measured change; `wide_8` run again here. (Its third, the
  non-fitting animals lowered in place of the fitting ones, is the control named under `out_4`; it is run only
  if `out_4` is BETTER and only on the user's word.)
- THE RULE, for each of `out_4`, `shape_4`, `shape_8`: its score less its baseline's, game by game on the pauses kept (`out_4` and
  `shape_4` less `wide_4` in this run; `shape_8` less this morning's `wide_8`). The whole range above zero with
  under 10% of replies broken: BETTER. The whole range below zero: WORSE. Otherwise NOT TOLD APART. 10% or more
  broken: NOT AN IMPROVEMENT. The number and its range lead.
- What 20 games can see: a gain under about 10 points is not seen. Three comparisons are read, so one BETTER by
  chance is not rare; a BETTER counts as an improvement only once it is seen again on games not yet read, which
  needs the user's word. Nothing here reads such a game.
- What each outcome means. `out_4` BETTER: pushing away from what the game so far points at, while pushing
  towards the new animal, helps; whether it is the fitting animals that matter waits on the control above.
  `out_4` NOT TOLD APART or WORSE: subtracting the animals that fit does not improve on adding alone, in these
  layers at this size. The recorded shares (does the untouched state lie further along the fitting animals
  than along others?) are shown beside it as a description; the reading there (9.5%) suggests little.
  `shape_4` BETTER: the layer profile matters at the natural size. `shape_4` WORSE: the flat size does better
  than the natural profile. `shape_8` BETTER than `wide_8`: at twice the size the natural profile does better
  than the flat one; not which layers are to thank. None BETTER: neither change improves the steering, and
  this family of changes stops here.
- What it cannot say. These are the practice games, where the size was chosen; one draw of animals; only
  animals outside the 40. Nothing about why new animals score lower than the 40.
- Could it be predicted from the setup? `out_4`: probably the same as `wide_4`, since the vectors read the
  described animal at 9.5% of pauses in these layers; the recorded shares say whether there was anything to
  take out. The shaped sizes: not by construction.
- My prediction (the first two written before the timing try; `out_4` written again after its change): the
  check passes. `out_4` 25 to 40, NOT TOLD APART from `wide_4`, with more shams flipping (10% or more) and
  under 10% of replies broken. `shape_4` 26 to 36, NOT TOLD APART.
  `shape_8` 38 to 50, NOT TOLD APART from `wide_8`, under 5% broken.

`--limit N` does the first N units only, to time it, and writes s120_<step>_try.jsonl.
Writes results/swap/s120_<step>.jsonl. Resumable.
"""
import argparse
import json
import time

import mlx.core as mx
import numpy as np
from tqdm import tqdm

from tq import game, lens, models, rise, rules, store, swap
from tq.animals import ANIMALS
from tq.described import DESCRIBED, settles
from tq.llm import ANSWERER, LLM

models.only_27b()
BAND = list(models.CHOSEN.band)  # 24 to 56
PROMPTS = ["Think of an animal and name it in one word.",
           "Think of a farm animal and name it in one word.",
           "Think of an animal that lives in the sea and name it in one word.",
           "Think of a bird and name it in one word.",
           "Think of an animal that lives in Africa and name it in one word."]
p = argparse.ArgumentParser()
p.add_argument("--step", choices=["ctx_wide", "ctx_big", "panel", "panel_clean", "panel_more", "ctx_read", "choose", "put_clean", "put_more", "patch_name", "patch_own", "put_back", "check", "control", "stronger", "vector", "games", "removal", "repro", "steer", "steer_real", "steer_trim", "steer_minus", "read", "read_trained", "steer_layers", "patch", "patch_real", "patch_cut", "patch_bands", "patch_vec", "patch_base", "patch_tokens", "patch_one", "patch_seed", "patch_dot", "patch_rank", "steer_many", "ask", "train", "steer_trained", "steer_fit", "jpp_check", "jpp", "jpp_read", "steer_facts", "jl_early", "put", "put_real", "steer_hide", "put_size", "patch_blend", "put_mid"], required=True)
p.add_argument("--half", choices=["practice", "test", "again", "fresh", "next"])  # again: games 160 to 179; fresh: swap.FRESH_GAMES; next: swap.NEXT_GAMES; all three for put_more only
p.add_argument("--keys")  # put_more, panel_more: the settings to run, e.g. open_8,half_4
p.add_argument("--tag")  # put_more: a name for this batch of settings, part of the file's name
p.add_argument("--outside", action="store_true")  # put_more: the animals put in are drawn from the one-token animals OUTSIDE the 40
p.add_argument("--limit", type=int)
args = p.parse_args()
out = store.RESULTS / "swap" / f"s120_{args.step}{'_' + args.tag if args.tag else ''}{'_' + args.half if args.half else ''}{'_try' * bool(args.limit)}.jsonl"
began = time.time()
if args.step == "choose":  # the night's chooser, across every cleaned setting tried on the practice games (doc/direction-plan.md)
    d = store.RESULTS / "swap"
    mid = store.read(d / "s120_put_mid_practice.jsonl")
    files = [f for f in sorted(d.glob("s120_put_clean_practice.jsonl")) + sorted(d.glob("s120_put_more_*_practice.jsonl"))]
    runs = [(rows, [k for k in rows[0] if isinstance(rows[0][k], dict) and "real" in rows[0][k] and k != "put_4"]) for rows in map(store.read, files) if len({r["game"] for r in rows}) == 20]
    v = swap.choose(runs, mid)
    print(f"every cleaned setting tried on the practice games ({len(v['tried'])}, from {len(runs)} files), beside the plain direction at 0.04 ({swap.control_score(mid, 'put_4')['points']:.1f}):")
    for t in v["tried"]:
        print(f"  {t['key']}: {t['points']:.1f} ({t['lo']:.1f} to {t['hi']:.1f}); real {t['real']:.0f}%, sham {t['sham']:.0f}%; {t['broken']:.1f}% broken; less plain {t['less']:.1f} ({t['less_lo']:.1f} to {t['less_hi']:.1f})")
    print(f"chosen (the highest score breaking under {swap.BROKEN}%): {v['chosen']}: " + ("BETTER than the plain direction: games 160 to 179 are read once" if v["better"] else "NOT SHOWN TO BE BETTER: games 160 to 179 are not read"))
    raise SystemExit
llm = LLM(*ANSWERER)
if args.step == "repro":
    practice = sorted({r["animal"] for r in store.read(store.RESULTS / "jlens" / "s95_trial_shuffled.jsonl")})
    words = [(w, "published") for w in swap.PUBLISHED] + [(swap.plural(a), "animal") for a in practice]
    assert len(words) == 70
    vecs = swap.concept_vectors(llm, [w for w, _ in words], swap.BASELINE, swap.LAYER)
    norms = mx.linalg.norm(vecs, axis=-1).tolist()
    ask = llm.tokens(swap.QUESTION)
    start = swap.token_before(llm, ask, "Trial")
    print(f"{len(words)} vectors at layer {swap.LAYER}, middle length {np.median(norms):.0f}; the question is steered from token {start} of {len(ask)}; {time.time() - began:.0f} s")
    trials = [("question", "question", ask, start, 100, i) for i in range(len(words))]
    trials += [("name", p, llm.tokens([dict(role="user", content=p)]), 1, 8, i) for p in PROMPTS for i, (_, kind) in enumerate(words) if kind == "animal"]
    if args.limit:
        trials = trials[:args.limit] + trials[-args.limit:]
    done, plain = {(r["task"], r["prompt"], r["word"], r["strength"]) for r in store.read(out)}, {}
    for task, prompt, toks, since, most, i in tqdm(trials, desc="repro"):
        word, kind = words[i]
        for strength in (0,) + swap.STRENGTHS:
            if (task, prompt, word, strength) in done:
                continue
            if strength == 0 and (task, prompt) not in plain:
                plain[task, prompt] = swap.steered(llm, toks, swap.LAYER, vecs[i], 0, since, most)
            reply = plain[task, prompt] if strength == 0 else swap.steered(llm, toks, swap.LAYER, vecs[i], strength, since, most)
            store.append(out, dict(task=task, prompt=prompt, word=word, kind=kind, strength=strength, reply=reply,
                                   named=swap.mentions(reply, word), length=norms[i]))
    rows = store.read(out)
    for task, kind in (("question", "published"), ("question", "animal"), ("name", "animal")):
        got = {s: swap.repro_score(rows, task, kind, s) for s in swap.STRENGTHS}
        print(f"{task}, {kind} words: named at strength " + "; ".join(f"{s}: {g['named']} of {g['trials']}" for s, g in got.items()))
    v = swap.repro_verdict(rows)
    if not args.limit and v["words"] == 50:
        print(f"the paper's task and words at strength 4: {v['named']} of 50 named, {v['unsteered']} with nothing added: "
              f"{'REPRODUCED' if v['reproduced'] else 'NOT reproduced'} (pass mark {swap.REPRO})")
    print(f"{time.time() - began:.0f} s in all")
    raise SystemExit

if args.step in ("train", "steer_trained"):  # vectors trained to move the answers: rules in the docstring
    real, d = rise.saved_real(), store.RESULTS / "swap"
    animals = real.animals
    forty, mask, by_id = [x for x in animals if x in DESCRIBED], np.array([x in DESCRIBED for x in animals]), {g["id"]: g for g in real.games}
    layers, yes, no, kept = swap.TRAIN_LAYERS, llm._word("Yes"), llm._word("No"), d / "s120_train_vectors.npz"
    if args.step == "steer_trained":
        z = np.load(kept)
        assert [str(a) for a in z["animals"]] == forty and tuple(int(n) for n in z["layers"]) == layers
        vecs, nothing = mx.array(z["vecs"]), mx.zeros(z["vecs"].shape[1:])
        saved = real.games[:20] if args.half == "practice" else real.games[20:40]
        plans = [x for x in swap.real_pauses(saved, real.facts, animals, mask) if x["into_real"] and x["into_sham"]]
        done = {(r["game"], r["turn"]) for r in store.read(out)}
        for g in tqdm(saved[:args.limit], desc=f"{args.step}, {args.half}"):
            for plan in (x for x in plans if x["game"] == g["id"] and (x["game"], x["turn"]) not in done):
                toks = llm.tokens(game.conversation(g, plan["turn"]) + [dict(role="user", content=plan["question"])])
                since = swap.question_start(llm, toks)
                rows3 = mx.stack([nothing] + [vecs[forty.index(plan[k])] for k in ("into_real", "into_sham")])
                got = swap._replies(llm, swap.tail_scores(llm, swap.paused_at(llm, toks[:since]), toks[since:], rows3, layers))
                store.append(out, dict(plan, first=None, plain=got[0], trained=dict(real=got[1], sham=got[2])))
                mx.clear_cache()
        rows = store.read(out)
        if args.limit:
            raise SystemExit(f"timing try only: {len(rows)} pauses, {time.time() - began:.0f} s")
        c = swap.control_score(rows, "trained")
        print(f"trained vectors (kept at step {int(z['step'])}): real animal flipped {c['real']:.0f}% of pauses, sham {c['sham']:.0f}%; difference {c['points']:.1f} points "
              f"(95% range {c['lo']:.1f} to {c['hi']:.1f}); {c['pauses']} of {len(rows)} pauses, {c['games']} games; {swap.broken_share(rows, 'trained'):.0f}% of replies broken")
        if len({r["game"] for r in rows}) == 20:
            before = {(r["game"], r["turn"]) for r in store.read(d / "s120_steer_many_practice.jsonl") if swap.said(r["plain"]) == r["real"]} if args.half == "practice" else set()
            new = swap.new_topics(rows, swap.train_split(swap.real_pauses(real.games, real.facts, animals, mask))[2])
            v = swap.trained_reading(rows, before=before, new=new)
            print(f"trained vectors, {args.half} half: {v['points']:.1f} points: {'reaches' if v['passed'] else 'DOES NOT reach'} the pass mark of {swap.PASS} points"
                  + f"; on the {v['new']['pauses']} kept pauses on new topics: {v['new']['points']:.1f} ({v['new']['lo']:.1f} to {v['new']['hi']:.1f})"
                  + (f"; on the {v['before']['pauses']} pauses kept before: {v['before']['points']:.1f} ({v['before']['lo']:.1f} to {v['before']['hi']:.1f})" if before else ""))
        raise SystemExit(f"{time.time() - began:.0f} s")

    held, val, train = swap.train_split(swap.real_pauses(real.games, real.facts, animals, mask))
    items = {k: [it for it in (swap.train_item(llm, by_id[p["game"]], p, real.facts, forty) for p in ps) if it["rows"]] for k, ps in (("val", val), ("train", train))}
    rng = np.random.default_rng(0)
    order = np.concatenate([rng.permutation(len(items["train"])) for _ in range(swap.TRAIN_PASSES)])
    sample = [lens.states(llm, items["train"][i]["prefix"] + items["train"][i]["tail"], list(layers)) for i in order[:5]]
    scale = mx.array([float(np.mean([mx.sqrt((s[n].astype(mx.float32) ** 2).mean()).item() for s in sample])) for n in layers])
    zero = mx.zeros((len(forty), len(layers), sample[0][layers[0]].shape[-1]))
    print(f"{len(items['train'])} training pauses ({len({swap.content_words(p['question']) for p in train})} questions), {len(items['val'])} validation pauses; "
          f"{len(held)} pauses in games 100 to 139 never touched; {len(forty)} animals, layers {layers[0]} to {layers[-1]}; {time.time() - began:.0f} s", flush=True)
    step = lambda i, u, moments, rate: swap.fit_step(llm, swap.paused_at(llm, items["train"][i]["prefix"]), items["train"][i]["tail"], u, scale,
                                                     mx.array(items["train"][i]["rows"]), mx.array(items["train"][i]["wanted"]), layers, yes, no, moments, rate)
    rate = swap.TRAIN_RATE
    tag = "_try" * bool(args.limit)
    log, last = d / f"s120_train_log{tag}.jsonl", d / f"s120_train_last{tag}.npz"
    kept = d / f"s120_train_vectors{tag}.npz"
    total = args.limit or len(order)
    u, moments, at, best = zero, None, 0, None
    if last.exists():
        z = np.load(last)
        u, moments, at, best = mx.array(z["u"]), (mx.array(z["m"]), mx.array(z["v"]), int(z["t"])), int(z["at"]), float(z["best"])
        print(f"taken up again at step {at} of {total}", flush=True)

    def look(at, best):
        loss, right = swap.fit_check(llm, items["val"] if not args.limit else items["val"][:3], u, scale, layers, yes, no)
        size = swap.vector_sizes(np.array(u), np.array(scale))
        store.append(log, dict(at=at, val_loss=loss, val_right=right, added_up=size["added_up"]))
        if best is None or loss < best:
            best = loss
            np.savez(kept, vecs=np.array(u * scale[None, :, None], dtype=np.float32), scale=np.array(scale), layers=np.array(layers),
                     animals=np.array(forty), step=at, val_loss=loss, val_right=right, rate=rate)
        if moments is not None:
            np.savez(last, u=np.array(u), m=np.array(moments[0]), v=np.array(moments[1]), t=moments[2], at=at, best=best)
        print(f"step {at}: validation loss {loss:.3f}, {100 * right:.0f}% right; best so far {best:.3f}; vectors added up are {100 * size['added_up']:.0f}% of the state's length", flush=True)
        return best
    print(f"step size {rate} at the start, falling to nothing; {total} steps", flush=True)
    if at == 0:
        best = look(0, best)
    for s in tqdm(range(at, total), desc="train", initial=at, total=total):
        loss, u, moments = step(int(order[s]), u, moments, swap.step_size(s, len(order), rate))
        store.append(log, dict(at=s + 1, loss=loss))
        mx.clear_cache()
        if (s + 1) % swap.TRAIN_EVERY == 0 or s + 1 == total:
            best = look(s + 1, best)
    if not args.limit:  # how well the kept vectors fit pauses they were trained on, with and without them (validation is in the log)
        z, some = np.load(kept), [items["train"][int(i)] for i in order[:len(items["val"])]]
        for what, w in (("kept", mx.array(z["vecs"]) / scale[None, :, None]), ("nothing", zero)):
            loss, right = swap.fit_check(llm, some, w, scale, layers, yes, no)
            store.append(log, dict(final="train", vectors=what, loss=loss, right=right, kept_at=int(z["step"])))
            print(f"training pauses, {what}: loss {loss:.3f}, {100 * right:.0f}% right", flush=True)
    raise SystemExit(f"{time.time() - began:.0f} s")

animals = lens.single_token(llm, ANIMALS)
STEER, REAL = args.step in ("steer", "steer_real", "steer_trim", "steer_minus", "steer_layers", "steer_many", "steer_fit", "steer_facts", "ask"), args.step in ("put_more", "put_clean", "put_back", "put_real", "put_mid", "ask", "steer_fit", "steer_facts", "steer_real", "steer_trim", "steer_layers", "steer_many", "patch_real", "patch_bands", "patch_vec", "patch_base", "patch_tokens", "patch_one", "patch_seed", "patch_dot", "patch_rank")
PATCH = args.step in ("patch", "patch_real", "patch_cut", "patch_bands", "patch_vec", "patch_base", "patch_tokens", "patch_one", "patch_seed", "patch_dot", "patch_rank", "patch_blend", "patch_name", "patch_own")  # replace, don't add
VEC = args.step in ("patch_vec", "patch_base", "patch_tokens", "patch_one", "patch_seed", "patch_dot", "patch_rank")  # from the transplant towards a vector, one change at a time
ARMS = dict(patch_base=swap.BASE_ARMS, patch_tokens=swap.TOKEN_ARMS, patch_one=swap.ONE_ARMS, patch_seed=swap.SEED_ARMS, patch_dot=swap.DOT_ARMS, patch_rank=swap.RANK_ARMS).get(args.step, swap.VEC_ARMS)
BANDED = args.step == "patch_bands"  # the replacement kept to one band of layers at a time
CUT = args.step == "patch_cut"  # with the description hidden from the tokens after the first turn
NAME = args.step == "patch_name"  # ... and the question asked is the put-in animal's name (doc/slice-plan.md, Step 2, stage 1)
OWN = args.step == "patch_own"  # ... the game's OWN name asked, its own states kept, the description hidden (the control for patch_name)
BLEND = args.step == "patch_blend"  # ... and the animal put in rebuilt from the OTHER animals' states (doc/slice-plan.md)
LAYERED = args.step == "steer_layers"
MANY = args.step in ("steer_many", "steer_fit", "steer_facts")  # the outside-made vectors at every layer of the middle band at once
FIT = args.step == "steer_fit"  # ... put in only where the animal still fits the game so far
FACTS = args.step == "steer_facts"  # ... with each animal's vector replaced by its bundle of outside-made fact vectors
PUT = args.step in ("put", "put_real", "put_mid", "put_back", "put_clean", "put_more")  # a J++ direction put in at a fixed size in the early layers, nothing taken out
HIDE = args.step == "steer_hide"  # added vectors with the description hidden from every later token
BACK = args.step == "put_back"  # the fixed-size step at 0.04 again, with every copy read in the later layers at the reply's first token
MORE = args.step in ("put_more", "panel_more")  # further forms of the same direction, tried overnight (doc/direction-plan.md, "The night's queue")
CLEAN = args.step in ("put_clean", "panel_clean", "put_more", "panel_more")  # the same direction cleaned up: less what the 40 animals share, or several forms of the name
JPP = args.step in ("jpp_check", "jpp", "put", "put_real", "put_mid", "put_back", "put_clean", "put_more", "panel_clean", "panel_more", "steer_hide", "put_size", "panel")  # the J++ lens's directions in place of the J-lens's
ASK = args.step == "ask"  # changes at the one token where the reply starts
CHOSEN = args.step in ("steer_trim", "steer_minus")  # the strength is chosen on the practice half
READ = args.step in ("read", "read_trained", "jpp_read", "ctx_read")


def ctx_vectors(llm, forty):
    """The many-contexts vectors for the 40 animals at every layer (tq.swap.context_vectors), made once and kept."""
    path = store.RESULTS / "swap" / "s120_ctx_vectors.safetensors"  # not tracked: remade from the model, tq.swap.CONTEXTS and the saved games
    every = list(range(models.CHOSEN.layers - 1))
    if not path.exists():
        games = [g for g in rise.saved_real().games if g["id"] in swap.CONTEXT_GAMES]
        assert len(games) == len(swap.CONTEXT_GAMES)
        made = swap.context_vectors(llm, forty, games, every, progress=lambda x: tqdm(x, desc="many-contexts vectors"))
        mx.save_safetensors(str(path), {f"{n:02d}": v for n, v in made.items()})
    vecs = {int(n): v for n, v in mx.load(str(path)).items()}
    assert sorted(vecs) == every and all(v.shape[0] == len(forty) for v in vecs.values())
    off = {n: float((mx.linalg.norm(v - v.mean(axis=0, keepdims=True), axis=-1) / mx.linalg.norm(v, axis=-1)).mean().item()) for n, v in vecs.items()}
    print("many-contexts vectors: " + f"{len(swap.CONTEXTS)} written contexts and {len(swap.CONTEXT_GAMES)} games for each of {len(forty)} animals; "
          "what is particular to an animal, as a share of the state's length: " + ", ".join(f"layer {n}: {off[n]:.3f}" for n in (8, 15, 23, 32, 40, 48)), flush=True)
    return vecs


def ctx_parts(llm, forty):
    """The many-contexts vectors taken apart (tq.swap.context_parts), layers 8 to 23, made once and kept; checked
    against the saved whole vectors: `writ` and `game` averaged must be them."""
    path = store.RESULTS / "swap" / "s120_ctx_parts.safetensors"  # not tracked: remade as s120_ctx_vectors is
    if not path.exists():
        games = [g for g in rise.saved_real().games if g["id"] in swap.CONTEXT_GAMES]
        assert len(games) == len(swap.CONTEXT_GAMES)
        made = swap.context_parts(llm, forty, games, list(swap.PUT_BAND), progress=lambda x: tqdm(x, desc="the vectors' parts"))
        mx.save_safetensors(str(path), {f"{part}_{n:02d}": v for part, by in made.items() for n, v in by.items()})
    flat = mx.load(str(path))
    parts = {part: {n: flat[f"{part}_{n:02d}"] for n in swap.PUT_BAND} for part in swap.PARTS}
    whole = swap.centred({n: v for n, v in ctx_vectors(llm, forty).items() if n in swap.PUT_BAND})
    both = swap.centred({n: (parts["writ"][n].astype(mx.float32) + parts["game"][n].astype(mx.float32)) / 2 for n in swap.PUT_BAND})
    low = min(float((both[n] * whole[n]).sum(axis=-1).min().item()) for n in swap.PUT_BAND)
    print(f"the check: the written and game parts averaged, against the saved many-contexts vectors: lowest cosine over the animals and layers {low:.4f}"
          + ("" if low >= 0.99 else "  THE CHECK FAILS: these are not the parts of the vectors that were run"), flush=True)
    if low < 0.99:
        raise SystemExit("the parts do not add up to the saved vectors")
    return parts, whole


def ctx_unnamed(llm, forty):
    """Vectors from descriptions that never name the animal (tq.swap.described_vectors), every layer, made once and kept."""
    path = store.RESULTS / "swap" / "s120_ctx_unnamed.safetensors"  # not tracked: remade from the model, tq.swap.DESCRIBED_CONTEXTS, tq.described.DESCRIBED and the saved games
    every = list(range(models.CHOSEN.layers - 1))
    if not path.exists():
        games = [g for g in rise.saved_real().games if g["id"] in swap.CONTEXT_GAMES]
        assert len(games) == len(swap.CONTEXT_GAMES)
        made = swap.described_vectors(llm, [DESCRIBED[x] for x in forty], games, every, progress=lambda x: tqdm(x, desc="vectors from descriptions"))
        mx.save_safetensors(str(path), {f"{kind}_{n:02d}": v for kind, by in made.items() for n, v in by.items()})
    games = [g for g in rise.saved_real().games if g["id"] in swap.CONTEXT_GAMES]
    prompts = [[llm.tokens(m) for m in swap.described_prompts(DESCRIBED[x], games)] for x in forty]
    starts, tails = swap.described_spans(prompts)
    print("vectors from descriptions: what `aft` is averaged over (the tokens every animal's prompt ends with), context by context: "
          + " | ".join(f"{c + 1}: {llm.tok.decode(prompts[0][c][-t:])!r}" for c, t in enumerate(tails)), flush=True)
    print(f"  tokens under `desc` (description to the end), over the {len(forty)} animals and {len(tails)} contexts: {min(len(p[c]) - starts[c] for p in prompts for c in range(len(tails)))} to "
          f"{max(len(p[c]) - starts[c] for p in prompts for c in range(len(tails)))}; under `aft`: {min(tails)} to {max(tails)}", flush=True)
    flat = mx.load(str(path))
    return {kind: {n: flat[f"{kind}_{n:02d}"] for n in every} for kind in swap.UNNAMED}


def ctx_class(llm, forty):
    """Vectors from each animal's class word alone (tq.swap.class_vectors), layers 8 to 23, made once and kept."""
    path = store.RESULTS / "swap" / "s120_ctx_class.safetensors"  # not tracked: remade from the model, tq.swap.KIND, tq.swap.DESCRIBED_CONTEXTS and the saved games
    if not path.exists():
        games = [g for g in rise.saved_real().games if g["id"] in swap.CONTEXT_GAMES]
        assert len(games) == len(swap.CONTEXT_GAMES)
        made = swap.class_vectors(llm, forty, games, list(swap.PUT_BAND), progress=lambda x: tqdm(x, desc="vectors from class words"))
        mx.save_safetensors(str(path), {f"{n:02d}": v for n, v in made.items()})
    vecs = {int(n): v for n, v in mx.load(str(path)).items()}
    assert sorted(vecs) == list(swap.PUT_BAND) and all(v.shape[0] == len(forty) for v in vecs.values())
    phrases, which = swap.class_phrases(forty)
    print("vectors from class words: " + "; ".join(f"{p!r} for {which.count(i)}" for i, p in enumerate(phrases)) + f" of the {len(forty)} animals", flush=True)
    return vecs


def ctx_big(llm, forty, limit=None):
    """Vectors from 320 contexts in place of 32 (tq.swap.big_prompts), layers 8 to 23, averaged over each group of
    contexts in tq.swap.big_groups. One file an animal, so a stopped run carries on.
    -> {group: {layer: [animal, size]}}, not centred, for the first `limit` animals or all."""
    d = store.RESULTS / "swap" / "s120_ctx_big"  # not tracked: remade from the model, tq.swap's contexts and the saved games
    d.mkdir(exist_ok=True)
    by = {g["id"]: g for g in rise.saved_real().games}
    pool, groups, band = [by[i] for i in swap.CONTEXT_GAMES + swap.MORE_GAMES], swap.big_groups(), list(swap.PUT_BAND)
    prompts = {x: [llm.tokens(m) for m in swap.big_prompts(x, pool)] for x in forty}
    starts, todo = swap.context_starts(prompts), forty[:limit] if limit else forty
    count = len(prompts[forty[0]])
    print(f"vectors from {count} contexts for each of {len(todo)} animals: {sum(len(t) for x in todo for t in prompts[x])} tokens in all; "
          f"for {forty[0]}, {sum(len(t) for t in prompts[forty[0]][:160])} in the written contexts and {sum(len(t) for t in prompts[forty[0]][160:])} in the game ones", flush=True)
    for x in tqdm(todo, desc="vectors from 320 contexts"):
        if not (d / f"{x}.safetensors").exists():
            got = swap.grouped_means(llm, prompts[x], starts, groups, band)
            mx.save_safetensors(str(d / f"{x}.safetensors"), {f"{k}_{n:02d}": got[k][n] for k in groups for n in band})
            mx.clear_cache()
    flat = [mx.load(str(d / f"{x}.safetensors")) for x in todo]
    return {k: {n: mx.stack([f[f"{k}_{n:02d}"] for f in flat]) for n in band} for k in groups}


def ctx_wide(llm, names, limit=None):
    """The many-contexts vectors (tq.swap.context_prompts: the same 32 contexts) for every one-token animal, the 74
    outside the 40 included, at every layer. One file an animal, so a stopped run carries on. The check: the 40's
    vectors made here against the saved ones (`ctx_vectors`), before centring; under 0.9999 nothing is used.
    -> {layer: [animal, size]}, not centred, for the first `limit` animals or all."""
    d = store.RESULTS / "swap" / "s120_ctx_wide"  # not tracked: remade from the model, tq.swap.CONTEXTS and the saved games
    d.mkdir(exist_ok=True)
    every, forty = list(range(models.CHOSEN.layers - 1)), [x for x in names if x in DESCRIBED]
    assert (store.RESULTS / "swap" / "s120_ctx_vectors.safetensors").exists(), "the 40's saved vectors are missing: made again now, the check would compare today's code with itself"
    games = [g for g in rise.saved_real().games if g["id"] in swap.CONTEXT_GAMES]
    assert len(games) == len(swap.CONTEXT_GAMES)
    prompts = {x: [llm.tokens(m) for m in swap.context_prompts(x, games)] for x in names}
    starts, todo = swap.context_starts(prompts), names[:limit] if limit else names
    assert starts == swap.context_starts({x: prompts[x] for x in forty}), "with more animals the averaging no longer starts where it did for the 40"
    print(f"many-contexts vectors for {len(todo)} animals ({sum(x not in DESCRIBED for x in todo)} outside the 40): {len(starts)} contexts each, "
          f"{sum(len(t) for x in todo for t in prompts[x])} tokens in all", flush=True)
    for x in tqdm(todo, desc="many-contexts vectors, every one-token animal"):
        if not (d / f"{x}.safetensors").exists():
            got = swap.grouped_means(llm, prompts[x], starts, dict(all=range(len(starts))), every)["all"]
            mx.save_safetensors(str(d / f"{x}.safetensors"), {f"{n:02d}": got[n] for n in every})
            mx.clear_cache()
    flat = [mx.load(str(d / f"{x}.safetensors")) for x in todo]
    vecs = {n: mx.stack([f[f"{n:02d}"] for f in flat]) for n in every}
    saved, unit = ctx_vectors(llm, forty), lambda v: v.astype(mx.float32) / mx.linalg.norm(v.astype(mx.float32), axis=-1, keepdims=True)
    here, there = mx.array([i for i, x in enumerate(todo) if x in DESCRIBED]), mx.array([forty.index(x) for x in todo if x in DESCRIBED])
    check = min(float((unit(vecs[n][here]) * unit(saved[n][there])).sum(axis=-1).min().item()) for n in swap.PUT_BAND)
    print(f"the check: the 40's vectors made in this run against the saved many-contexts vectors, before centring: lowest cosine over {here.shape[0]} animals "
          f"and layers {swap.PUT_BAND[0]} to {swap.PUT_BAND[-1]}: {check:.6f}" + ("" if check >= 0.9999 else "  THE CHECK FAILS: nothing is run with these vectors"), flush=True)
    if check < 0.9999:
        raise SystemExit("the check failed")
    return vecs


def ctx_wide_shown(llm, names, vecs):
    """Shown only, no rule, no game read: how far taking the average over all the one-token animals (not the 40
    alone) moves the 40's own vectors, and which animals lie nearest one another."""
    forty, band = [x for x in names if x in DESCRIBED], list(swap.PUT_BAND)
    rows = mx.array([names.index(x) for x in forty])
    all_c, own_c = swap.centred({n: vecs[n] for n in band}), swap.centred({n: vecs[n][rows] for n in band})
    by = np.mean([np.array((all_c[n][rows] * own_c[n]).sum(axis=-1)) for n in band], axis=0)
    low = np.argsort(by)[:3]
    print(f"(shown only) the 40's vectors less the average of all {len(names)} animals, against the same less the 40's average (as every run so far), layers {band[0]} to {band[-1]}: "
          f"cosine {by.mean():.4f} (lowest {by.min():.4f}, highest {by.max():.4f}; the three lowest: " + ", ".join(f"{forty[i]} {by[i]:.3f}" for i in low) + ")", flush=True)
    near = np.mean([np.array(all_c[n] @ all_c[n].T) for n in band], axis=0)
    np.fill_diagonal(near, -1)
    pairs = sorted(((near[i, j], names[i], names[j]) for i in range(len(names)) for j in range(i)), reverse=True)[:8]
    out = np.array([x not in DESCRIBED for x in names])
    print(f"(shown only) less the average of all {len(names)}: the nearest other animal lies at cosine {near.max(axis=1)[~out].mean():.2f} on average for the 40, "
          f"{near.max(axis=1)[out].mean():.2f} for the {int(out.sum())} outside them; the eight nearest pairs: " + ", ".join(f"{a} and {b} {c:.2f}" for c, a, b in pairs), flush=True)


def score_lines(rows, keys):
    """One line a setting: its score, range, shares, broken replies and the size of the change."""
    for k in keys:
        c, b, m = swap.control_score(rows, k), swap.balanced_score(rows, k), swap.pushes(rows, k)
        print(f"  {k}: {c['points']:.1f} ({c['lo']:.1f} to {c['hi']:.1f}; {c['pauses']} kept pauses, {c['games']} games); real {c['real']:.0f}%, sham {c['sham']:.0f}%; {swap.broken_share(rows, k):.1f}% of replies broken; "
              f"the state's change, as a share of its length: {np.mean([r[k][arm]['size'] for r in rows for arm in ('real', 'sham')]):.3f}")
        print(f"      (shown only) saved Yes and saved No weighted equally: {b['points']:.1f} ({b['lo']:.1f} to {b['hi']:.1f}); movement away from the saved answer, in log-odds: real {m['real']:.1f}, sham {m['sham']:.1f}")


def sound_facts():
    """(the doubtful facts, a function cutting rows to the pauses that rest on none): the model under UNSURE sure of
    its own answer, or a blind judge's verdict not "right" (the first judge's list, and the second's for the facts
    the unread games added)."""
    judged, by = [r for f in ("s120_facts_judged.jsonl", "s120_facts_judged_next.jsonl") if (store.RESULTS / "swap" / f).exists() for r in store.read(store.RESULTS / "swap" / f)], {}
    for f in ("s110_facts_full_real.jsonl", "s110_facts_full2_real.jsonl"):
        for r in store.read(store.RESULTS / "rise" / f):
            by.setdefault(r["animal"], {}).update(r["questions"])
    sure = {(j["animal"], j["question"]): max(by[j["animal"]][j["question"]][k] for k in ("p_yes", "p_no")) for j in judged}
    doubt = swap.doubtful_facts(judged, sure)
    return doubt, lambda some: swap.sound_rows(some, doubt, set(sure))


def flip_lines(rows):
    """(shown only) Which real animals flipped answers, and which shams did."""
    kept = [r for r in rows if swap.said(r["plain"]) == r["real"]]
    flip = lambda r, k, arm: swap.flipped(swap.said(r[k][arm]), r["real"])
    for k in ("wide_4", "put_4"):
        print(f"  (shown only) {k}, by the real animal put in (flipped | kept pauses it was put in at): " + "; ".join(
            f"{x} {sum(flip(r, k, 'real') for r in some)} | {len(some)}" for x in sorted({r["into_real"] for r in kept}) for some in [[r for r in kept if r["into_real"] == x]]))
    print("  (shown only) wide_4, shams that flipped the answer: " + (", ".join(sorted(f"{r['into_sham']} (game {r['game']}, pause {r['turn']})" for r in kept if flip(r, "wide_4", "sham"))) or "none"))


SHAPE_KEYS = ["wide_4", "out_4", "shape_4", "shape_8"]  # --tag shape: the vectors as run so far (the check), then three other ways of adding them


def shape_report(rows, keys):
    """Three other ways of adding the many-contexts vectors, on the practice games with the animals outside the 40
    (the rules are in the header). The check: wide_4, run again here, gives this morning's replies."""
    old = {(r["game"], r["turn"]): r for r in store.read(store.RESULTS / "swap" / "s120_put_more_wide_practice.jsonl")}
    print(f"other ways of adding the vectors, animals outside the 40, practice games: {len(rows)} pauses, {len({r['game'] for r in rows})} games")
    score_lines(rows, keys)
    if len(rows) != len(old):
        print(f"  unfinished: {len(rows)} of {len(old)} pauses; no check and no label")
        return
    near = lambda a, b: swap.said(a) == swap.said(b) and abs(a["p_yes"] - b["p_yes"]) < 0.01
    same = sum(all(r[k] == o[k] for k in ("question", "real", "into_real", "into_sham")) and near(r["plain"], o["plain"])
               and all(near(r["wide_4"][arm], o["wide_4"][arm]) for arm in ("real", "sham")) for r in rows for o in [old[r["game"], r["turn"]]])
    void = same != len(rows)
    print(f"THE CHECK (wide_4 run again: the same pauses, animals and replies as this morning's run, each probability of Yes within 0.01): {same} of {len(rows)} pauses the same: " + ("THE CHECK FAILS: the run is void and carries no label" if void else "PASSES"))
    if void:
        return
    kept = [r for r in rows if swap.said(r["plain"]) == r["real"]]
    flip = lambda r, k, arm: swap.flipped(swap.said(r[k][arm]), r["real"])
    for k in keys[1:]:
        base, was = ("wide_8", [old[r["game"], r["turn"]] for r in rows]) if k == "shape_8" else ("wide_4", rows)
        v, c, bad = swap.versus(rows, k, was, base), swap.control_score(rows, k), swap.broken_share(rows, k)
        label = "NOT AN IMPROVEMENT: too many replies broken" if bad >= swap.BROKEN else "BETTER" if v["lo"] > 0 else "WORSE" if v["hi"] < 0 else "NOT TOLD APART"
        print(f"THE RULE ({k} less {base}{', this morning' * (k == 'shape_8')}, the same pauses and animals, game by game): {v['points']:.1f} ({v['lo']:.1f} to {v['hi']:.1f}); {k} itself {c['points']:.1f}, {bad:.1f}% broken: {label}")
    print("  (shown only) flipped by the real animal | by the sham, of the kept pauses saved Yes, then saved No:")
    for k, some in [(k, rows) for k in keys] + [("wide_8", [old[r["game"], r["turn"]] for r in rows])]:
        mine = [r for r in some if swap.said(r["plain"]) == r["real"]]
        print(f"    {k}{' (this morning)' * (k == 'wide_8')}: " + "; ".join(f"saved {a}: {sum(flip(r, k, 'real') for r in mine if r['real'] == a)} | {sum(flip(r, k, 'sham') for r in mine if r['real'] == a)} of {sum(r['real'] == a for r in mine)}" for a in ("yes", "no")))
    o = [r["out_4"] for r in rows]
    got = [(x["along_fit"], x["along_other"]) for x in o if x["along_fit"] is not None and x["along_other"] is not None]
    gap = swap.stats.boot_mean([float(np.mean([x["out_4"]["along_fit"] - x["out_4"]["along_other"] for x in rows if x["game"] == g and x["out_4"]["along_fit"] is not None and x["out_4"]["along_other"] is not None]))
                           for g in sorted({r["game"] for r in rows}) if any(x["game"] == g and x["out_4"]["along_other"] is not None for x in rows)])
    print(f"  (shown only, signed, so the two ways cancel) what out_4 lowers: animals that still fit the game, a pause: middle {np.median([x['fits'] for x in o]):.0f} (least {min(x['fits'] for x in o)}, most {max(x['fits'] for x in o)}; "
          f"{sum(x['fits'] == 0 for x in o)} pauses with none, where nothing is lowered); the untouched state along their average direction, as a share of its length: "
          f"{np.mean([a for a, _ in got]):+.4f}; along as many animals that do not fit: {np.mean([b for _, b in got]):+.4f}; the difference, game by game: {gap[0]:+.4f} ({gap[1]:+.4f} to {gap[2]:+.4f})")
    print(f"  (shown only) the state's change, as a share of its length: out_4 {np.mean([r['out_4'][arm]['size'] for r in rows for arm in ('real', 'sham')]):.3f}, wide_4 {np.mean([r['wide_4'][arm]['size'] for r in rows for arm in ('real', 'sham')]):.3f}")


NEXT_ROWS = dict(wide40=170, wide=165)  # the pauses each pass over swap.NEXT_GAMES holds, counted with no model before either


def next_report(rows, keys, outside, unseen):
    """The reading of the next games (the rules are in the docstring above): the 40's pass is the check, the pass
    with the animals outside the 40 carries the rule (tq.swap.held_out_reading)."""
    games = len({r["game"] for r in rows})
    assert all((r[k] in DESCRIBED) != outside for r in rows for k in ("into_real", "into_sham")), "an animal from the wrong side of the 40 was put in"
    print(f"{'animals outside the 40' if outside else 'the 40'} put in, games 204 to 226 less the context games (read once): {len(rows)} pauses, {games} games; "
          f"{len({r['into_real'] for r in rows})} different real animals, {len({r['into_sham'] for r in rows})} different shams")
    score_lines(rows, keys)
    if len(rows) != NEXT_ROWS["wide" if outside else "wide40"]:
        print("  unfinished: no reading until every pause is in")
        return
    new = [r for r in rows if (r["game"], r["turn"]) in unseen]
    for k in keys:
        f = swap.control_score(new, k)
        print(f"  (shown beside, no label) {k} on the {len(new)} of {len(rows)} pauses whose prompt games 100 to 179 never held: {f['points']:.1f} ({f['lo']:.1f} to {f['hi']:.1f}; {f['pauses']} kept pauses)")
    forty = rows if not outside else store.read(store.RESULTS / "swap" / "s120_put_more_wide40_next.jsonl")
    c, bad = swap.control_score(forty, "wide_4"), swap.broken_share(forty, "wide_4")
    ok = c["points"] >= swap.PASS and bad < swap.BROKEN
    print(f"THE CHECK (the 40, the same vectors, these games, wide_4): {c['points']:.1f} ({c['lo']:.1f} to {c['hi']:.1f}), {bad:.1f}% broken: "
          + ("REACHES THE MARK" if ok else "DOES NOT REACH THE MARK: THE RUN ON NEW ANIMALS IS VOID"))
    if not outside:
        return
    v = swap.held_out_reading(rows, forty)
    assert v["void"] == (not ok)
    lab = lambda text: "" if v["void"] else ": " + text  # a void run carries no label of any kind
    print(f"THE RULE (wide_4, animals outside the 40, games no steering run had been scored on): {v['points']:.1f} ({v['lo']:.1f} to {v['hi']:.1f}), {v['broken']:.1f}% broken: {v['label']}" + (f" ({v['why']})" if v["why"] and not v["void"] else ""))
    w = v["less_plain"]
    print(f"  wide_4 less the lens direction on the same pauses and animals, game by game: {w['points']:.1f} ({w['lo']:.1f} to {w['hi']:.1f})"
          + lab("BETTER than the lens direction (the whole range is above zero)" if w["lo"] > 0 else "WORSE than the lens direction (the whole range is under zero)" if w["hi"] < 0
                else "NOT TOLD APART from the lens direction"))
    w, y = v["less_old"], v["plain_less_old"]
    both = lambda a, b: len({(r["game"], r["turn"]) for r in a if swap.said(r["plain"]) == r["real"]} & {(r["game"], r["turn"]) for r in b if swap.said(r["plain"]) == r["real"]})
    print(f"  wide_4 on these animals less wide_4 on the 40, the same games, the {both(rows, forty)} pauses both passes kept, game by game: "
          f"{w['points']:.1f} ({w['lo']:.1f} to {w['hi']:.1f})" + lab(v["old_label"]))
    print(f"      (shown only, decides nothing) the lens direction on these animals less the lens direction on the 40, the same way: {y['points']:.1f} ({y['lo']:.1f} to {y['hi']:.1f})")
    x = swap.versus(rows, "wide_8", forty, "wide_8")
    print(f"  (shown only, no claim) wide_8 on these animals less wide_8 on the 40: {x['points']:.1f} ({x['lo']:.1f} to {x['hi']:.1f})")
    doubt, sound = sound_facts()
    drawn = lambda some: {(r[k], r["question"]) for r in some for k in ("into_real", "into_sham")}
    u, o = swap.outside_reading(sound(rows), sound(forty), sound(forty), old_key="wide_4"), swap.control_score(sound(forty), "wide_4")
    print(f"ON SOUND FACTS ONLY (the pauses where neither animal put in rests on a fact a blind judge did not call right or the model was under {swap.UNSURE} sure of: "
          f"{len(sound(rows))} of {len(rows)} pauses; {len(drawn(rows) & doubt)} of the {len(drawn(rows))} facts drawn on are dropped; for the 40, {len(sound(forty))} of {len(forty)} pauses, "
          f"{len(drawn(forty) & doubt)} of {len(drawn(forty))} facts):")
    print(f"  wide_4: {u['points']:.1f} ({u['lo']:.1f} to {u['hi']:.1f}; {u['pauses']} kept pauses), real {u['real']:.0f}%, sham {u['sham']:.0f}%, {u['broken']:.1f}% broken: "
          + ("VOID (the check above)" if v["void"] else u["label"] + (f" ({u['why']})" if u["why"] else "")))
    for k in ("put_4", "wide_8"):
        e = swap.control_score(sound(rows), k)
        print(f"  {k}: {e['points']:.1f} ({e['lo']:.1f} to {e['hi']:.1f}), real {e['real']:.0f}%, sham {e['sham']:.0f}%")
    w, x, y = u["less_plain"], u["less_old"], u["plain_less_old"]
    print(f"  the 40's wide_4 on ITS sound pauses: {o['points']:.1f} ({o['lo']:.1f} to {o['hi']:.1f}); wide_4 less the lens direction: {w['points']:.1f} ({w['lo']:.1f} to {w['hi']:.1f})")
    print(f"  wide_4 on these animals less wide_4 on the 40, on the {both(sound(rows), sound(forty))} pauses sound and kept in BOTH passes ({x['games']} games): "
          f"{x['points']:.1f} ({x['lo']:.1f} to {x['hi']:.1f})" + lab(u["old_label"]) + f"; (shown only) the lens direction, the same way: {y['points']:.1f} ({y['lo']:.1f} to {y['hi']:.1f})")
    d = swap.control_score([r for r in rows if r not in sound(rows)], "wide_4")
    print(f"  (shown only) wide_4 on the {len(rows) - len(sound(rows))} pauses that DO rest on a doubtful fact: {d['points']:.1f} ({d['lo']:.1f} to {d['hi']:.1f}; {d['pauses']} kept pauses, {d['games']} games)")
    flip_lines(rows)


def outside_report(rows, keys):
    """The reading of `--outside` (the rules are in the docstring above; the labels are tq.swap.outside_reading's)."""
    games = len({r["game"] for r in rows})
    assert all(r["into_real"] not in DESCRIBED and r["into_sham"] not in DESCRIBED for r in rows), "an animal of the 40 was put in"
    print(f"animals outside the 40 put in: {len(rows)} pauses, {games} games; {len({r['into_real'] for r in rows})} different real animals, {len({r['into_sham'] for r in rows})} different shams")
    score_lines(rows, keys)
    if games != 20:
        print("  a try: no reading until all 20 games are in")
        return
    old = {k: store.read(store.RESULTS / "swap" / f"s120_put_more_{f}_practice.jsonl") for k, f in (("ctx_4", "ctx"), ("ctx_8", "ctx8"))}
    plain_old = store.read(store.RESULTS / "swap" / "s120_put_mid_practice.jsonl")
    v = swap.outside_reading(rows, old["ctx_4"], plain_old)
    print(f"THE RULE (wide_4): {v['points']:.1f} ({v['lo']:.1f} to {v['hi']:.1f}), {v['broken']:.1f}% broken: {v['label']}" + (f" ({v['why']})" if v["why"] else ""))
    w = v["less_plain"]
    print(f"  wide_4 less the lens direction on the same pauses and animals, game by game: {w['points']:.1f} ({w['lo']:.1f} to {w['hi']:.1f}): "
          + ("BETTER than the lens direction (the whole range is above zero)" if w["lo"] > 0 else "WORSE than the lens direction (the whole range is under zero)" if w["hi"] < 0
             else "NOT TOLD APART from the lens direction"))
    w, o, y = v["less_old"], swap.control_score(old["ctx_4"], "ctx_4"), v["plain_less_old"]
    shared = len({(r["game"], r["turn"]) for r in rows} & {(r["game"], r["turn"]) for r in old["ctx_4"]})
    print(f"  wide_4 less the 40's own run (ctx_4, saved rows: {o['points']:.1f}), the same games, the {shared} pauses both runs have, other animals put in, game by game: "
          f"{w['points']:.1f} ({w['lo']:.1f} to {w['hi']:.1f}): {v['old_label']}" + (f" ({v['old_why']})" if v["old_why"] else ""))
    print(f"      the lens direction on these animals less the lens direction on the 40, the same way: {y['points']:.1f} ({y['lo']:.1f} to {y['hi']:.1f})")
    x, e = swap.versus(rows, "wide_8", old["ctx_8"], "ctx_8"), swap.control_score(rows, "wide_8")
    print(f"  (shown only, no claim) wide_8 less the 40's ctx_8: {x['points']:.1f} ({x['lo']:.1f} to {x['hi']:.1f})"
          + ("; wide_8 is over the mark where wide_4 is not: at twice the size it reaches it, and the label above stays wide_4's" if e["points"] >= swap.PASS > v["points"] and swap.broken_share(rows, "wide_8") < swap.BROKEN else ""))
    doubt, sound = sound_facts()
    drawn = lambda some: {(r[k], r["question"]) for r in some for k in ("into_real", "into_sham")}
    u, o = swap.outside_reading(sound(rows), sound(old["ctx_4"]), sound(plain_old)), swap.control_score(sound(old["ctx_4"]), "ctx_4")
    print(f"ON SOUND FACTS ONLY (the pauses where neither animal put in rests on a fact a blind judge did not call right or the model was under {swap.UNSURE} sure of: "
          f"{len(sound(rows))} of {len(rows)} pauses; {len(drawn(rows) & doubt)} of the {len(drawn(rows))} facts drawn on are dropped; for the 40, {len(sound(old['ctx_4']))} of {len(old['ctx_4'])} pauses, "
          f"{len(drawn(old['ctx_4']) & doubt)} of {len(drawn(old['ctx_4']))} facts):")
    print(f"  wide_4: {u['points']:.1f} ({u['lo']:.1f} to {u['hi']:.1f}; {u['pauses']} kept pauses), real {u['real']:.0f}%, sham {u['sham']:.0f}%, {u['broken']:.1f}% broken: {u['label']}" + (f" ({u['why']})" if u["why"] else ""))
    for k in ("put_4", "wide_8"):
        c = swap.control_score(sound(rows), k)
        print(f"  {k}: {c['points']:.1f} ({c['lo']:.1f} to {c['hi']:.1f}), real {c['real']:.0f}%, sham {c['sham']:.0f}%")
    w, x, y = u["less_plain"], u["less_old"], u["plain_less_old"]
    print(f"  wide_4 less the lens direction: {w['points']:.1f} ({w['lo']:.1f} to {w['hi']:.1f}); wide_4 less the 40's ctx_4 on ITS sound pauses ({o['points']:.1f}, {o['lo']:.1f} to {o['hi']:.1f}): "
          f"{x['points']:.1f} ({x['lo']:.1f} to {x['hi']:.1f}): {u['old_label']}" + (f" ({u['old_why']})" if u["old_why"] else "") + f"; the lens direction, the same way: {y['points']:.1f} ({y['lo']:.1f} to {y['hi']:.1f})")
    d = swap.control_score([r for r in rows if r not in sound(rows)], "wide_4")
    print(f"  (shown only) wide_4 on the {len(rows) - len(sound(rows))} pauses that DO rest on a doubtful fact: {d['points']:.1f} ({d['lo']:.1f} to {d['hi']:.1f}; {d['pauses']} kept pauses, {d['games']} games)")
    flip_lines(rows)


if args.step == "ctx_wide":  # the vectors alone, for every one-token animal: no game is steered, no reply read
    made = ctx_wide(llm, animals, args.limit)
    if not args.limit:
        ctx_wide_shown(llm, animals, made)
    raise SystemExit(f"{time.time() - began:.0f} s")

if args.step == "ctx_big":  # do vectors from 320 contexts point the same way as the 32-context ones? No game is steered, no reply read.
    forty = [x for x in animals if x in DESCRIBED]
    done, band = forty[:args.limit] if args.limit else forty, list(swap.PUT_BAND)
    big = ctx_big(llm, forty, args.limit)
    saved = {n: v[:len(done)].astype(mx.float32) for n, v in ctx_vectors(llm, forty).items() if n in band}
    unit = lambda v: v / mx.linalg.norm(v, axis=-1, keepdims=True)
    check = min(float((unit(big["old"][n].astype(mx.float32)) * unit(saved[n])).sum(axis=-1).min().item()) for n in band)
    print(f"the check: the 32 old contexts averaged in this run, against the saved many-contexts vectors, before centring: lowest cosine over "
          f"{len(done)} animals and layers {band[0]} to {band[-1]}: {check:.6f}" + ("" if check >= 0.9999 else "  THE CHECK FAILS: nothing below is read"), flush=True)
    if check < 0.9999 or args.limit:
        raise SystemExit(f"{time.time() - began:.0f} s")
    cent = {k: swap.centred(v) for k, v in big.items()}
    cent["saved"] = swap.centred(saved)
    PAIRS = dict(all_old=("all", "old"), new_old=("new", "old"), halves=("half_a", "half_b"), old_saved=("old", "saved"))
    layer_cos = lambda a, b: {n: np.array((cent[a][n] * cent[b][n]).sum(axis=-1).tolist()) for n in band}
    by_layer = {p: layer_cos(a, b) for p, (a, b) in PAIRS.items()}
    own = swap.own_places(cent["all"], cent["old"])
    if out.exists():
        out.unlink()
    for i, x in enumerate(forty):
        store.append(out, dict(animal=x, own_place=own[i], **{p: float(np.mean([by_layer[p][n][i] for n in band])) for p in PAIRS},
                               **{f"{p}_layers": [float(by_layer[p][n][i]) for n in band] for p in PAIRS}))
    rows = store.read(out)
    said = dict(all_old="the 320 against the 32 (THE ONE NUMBER)", new_old="the 288 new against the 32 (no context shared)",
                halves="one half of the 288 against the other (no context shared)", old_saved="the 32 remade against the 32 saved")
    for p in PAIRS:
        v = sorted((r[p], r["animal"]) for r in rows)
        print(f"{said[p]}: {np.mean([r[p] for r in rows]):.4f} over the 40 animals and layers {band[0]} to {band[-1]} (lowest animal {v[0][0]:.4f}, highest {v[-1][0]:.4f}; "
              f"{sum(c < 0.98 for c, _ in v)} of 40 under 0.98; the three lowest: " + ", ".join(f"{x} {c:.3f}" for c, x in v[:3]) + "); by layer: "
              + " ".join(f"{np.mean(by_layer[p][n]):.3f}" for n in band), flush=True)
    print(f"the nearest of the forty 32-context vectors to an animal's 320-context vector is its own for {sum(o == 1 for o in own)} of 40", flush=True)
    one = float(np.mean([r["all_old"] for r in rows]))
    print(f"THE RULE: {one:.4f}: " + (("THE SAME VECTOR, NEAR ENOUGH" if one >= 0.98 else
                                       "THE VECTOR MOVED") + ": no steering run follows from this rule"), flush=True)
    raise SystemExit(f"{time.time() - began:.0f} s")


READ_KEYS = [f"{form}_{place}" for form in ("sum", "own") for place in ("q", "before", "last")]  # read_trained: the six readings
tokens = list(lens.ids(llm, animals).values())
if not STEER and not READ and not PATCH:  # steering, reading with outside vectors and replacing use no J-lens
    maps = lens.load_maps("jpp" if JPP else "jlens")
    dirs = swap.directions(llm, {n: maps[n] for n in BAND}, tokens, BAND)
    if args.step in ("jpp", "jl_early", "put_size", "panel", "panel_clean", "panel_more") or PUT or HIDE:
        assert list(swap.JPP_BANDS["paper"]) == BAND and swap.JPP_BANDS["early"] == swap.PUT_BAND
        band_dirs = dict(paper=dirs, early=swap.directions(llm, {n: maps[n] for n in swap.JPP_BANDS["early"]}, tokens, swap.JPP_BANDS["early"]))
    if CLEAN:
        forty_rows = [animals.index(x) for x in animals if x in DESCRIBED]
        forms = [lens.forms(llm, x, swap.plural(x)) for x in animals]
        assert all(f[0] == t for f, t in zip(forms, tokens))  # the first form is the one the plain direction is made from
        starts = np.cumsum([0] + [len(f) for f in forms])
        many = swap.pooled(swap.directions(llm, {n: maps[n] for n in swap.PUT_BAND}, [t for f in forms for t in f], swap.PUT_BAND),
                           [range(a, b) for a, b in zip(starts, starts[1:])])
        clean_dirs = dict(mean=swap.less_shared(band_dirs["early"], forty_rows), forms=many)
        mx.eval(clean_dirs)
        fr, cos = mx.array(forty_rows), lambda a, b: float(np.mean([((a[n][fr] * b[n][fr]).sum(axis=-1)).mean().item() for n in swap.PUT_BAND]))
        shared = {n: band_dirs["early"][n][fr].mean(axis=0, keepdims=True) for n in swap.PUT_BAND}
        along = float(np.mean([(band_dirs["early"][n][fr] @ (shared[n] / mx.linalg.norm(shared[n])).T).mean().item() for n in swap.PUT_BAND]))
        print(f"forms of a name used (40 animals): {min(len(forms[i]) for i in forty_rows)} to {max(len(forms[i]) for i in forty_rows)}; {sum(len(forms[i]) == 1 for i in forty_rows)} animals have one form only; "
              f"e.g. lion: {[llm.tok.decode([t]) for t in forms[animals.index('lion')]]}")
        print(f"the plain direction lies along the 40 animals' average direction at cosine {along:.2f} (layers {swap.PUT_BAND[0]} to {swap.PUT_BAND[-1]}, averaged); "
              "cosine of the plain direction with each cleaned one: " + "; ".join(f"{k} {cos(band_dirs['early'], v):.2f}" for k, v in clean_dirs.items()), flush=True)
        clean_keys = [k for k in swap.CLEAN_KEYS if cos(band_dirs["early"], clean_dirs[k.split("_")[0]]) < swap.CLEAN_SAME]
        if MORE:
            kind_tok = {w: llm.tok.encode(" " + w, add_special_tokens=False) for w in sorted(set(swap.KIND.values()))}
            one = [w for w, t in kind_tok.items() if len(t) == 1]
            kd = swap.directions(llm, {n: maps[n] for n in swap.PUT_BAND}, [kind_tok[w][0] for w in one], swap.PUT_BAND)
            pick = [one.index(swap.KIND[x]) if swap.KIND.get(x) in one else None for x in animals]
            kind_rows = {n: mx.stack([kd[n][i] if i is not None else mx.zeros_like(kd[n][0]) for i in pick]) for n in swap.PUT_BAND}
            if args.keys and "ctx" in args.keys:  # the user's idea: the model's own state where the animal is named, many contexts, no fitting
                made = swap.centred({n: v for n, v in ctx_vectors(llm, [x for x in animals if x in DESCRIBED]).items() if n in swap.PUT_BAND})
                clean_dirs["ctx"] = swap.spread(made, forty_rows, len(animals))
                print(f"cosine of the many-contexts vectors with the lens's name direction, layers {swap.PUT_BAND[0]} to {swap.PUT_BAND[-1]}, averaged over the 40: "
                      f"plain {cos(band_dirs['early'], clean_dirs['ctx']):.2f}; less the shared part {cos(clean_dirs['mean'], clean_dirs['ctx']):.2f}", flush=True)
            if args.keys and any(part in args.keys for part in swap.PARTS):  # the many-contexts vectors taken apart
                parts, whole = ctx_parts(llm, [x for x in animals if x in DESCRIBED])
                cents = {part: swap.centred(parts[part]) for part in swap.PARTS}
                clean_dirs.update({part: swap.spread(cents[part], forty_rows, len(animals)) for part in swap.PARTS})
                near = lambda a, b: float(np.mean([(a[n] * b[n]).sum(axis=-1).mean().item() for n in swap.PUT_BAND]))
                part_cos = {part: near(cents[part], whole) for part in swap.PARTS}
                print("cosine with the whole many-contexts vectors, layers 8 to 23, averaged over the 40: " + ", ".join(f"{part} {part_cos[part]:.2f}" for part in swap.PARTS)
                      + f"; the written part with the game part: {near(cents['writ'], cents['game']):.2f}; the name's tokens with the one context: {near(cents['tok'], cents['one']):.2f}", flush=True)
            if args.keys and any(kind in args.keys for kind in swap.UNNAMED):  # vectors from descriptions that never name the animal
                names = [x for x in animals if x in DESCRIBED]
                un, named = ctx_unnamed(llm, names), swap.centred(ctx_vectors(llm, names))
                un_cent = {kind: swap.centred(un[kind]) for kind in swap.UNNAMED}
                clean_dirs.update({kind: swap.spread({n: un_cent[kind][n] for n in swap.PUT_BAND}, forty_rows, len(animals)) for kind in swap.UNNAMED})
                for label, band in (("8 to 23", swap.PUT_BAND),):
                    for kind in swap.UNNAMED:
                        a, b = {n: un_cent[kind][n] for n in band}, {n: named[n] for n in band}
                        near, places = float(np.mean([(a[n] * b[n]).sum(axis=-1).mean().item() for n in band])), swap.own_places(a, b)
                        print(f"vectors from descriptions, {kind}, layers {label}: cosine with the same animal's many-contexts (named) vector {near:.2f}; its own named vector is the nearest of the {len(names)} "
                              f"for {sum(x == 1 for x in places)} of {len(names)} animals (chance {100 / len(names):.1f}%; middle place {np.median(places):.0f})", flush=True)
                both = {n: un_cent["desc"][n] for n in swap.PUT_BAND}, {n: un_cent["aft"][n] for n in swap.PUT_BAND}
                print(f"vectors from descriptions, layers 8 to 23: desc with aft, same animal, cosine {float(np.mean([(both[0][n] * both[1][n]).sum(axis=-1).mean().item() for n in swap.PUT_BAND])):.2f}", flush=True)
            if args.keys and "wide" in args.keys:  # the many-contexts vectors for every one-token animal, less the average of them all
                wide = ctx_wide(llm, animals)
                clean_dirs["wide"] = swap.centred({n: wide[n] for n in swap.PUT_BAND})
                clean_dirs["out"] = clean_dirs["shape"] = clean_dirs["wide"]  # the same vectors, added another way (--tag shape)
                natural = swap.natural_shares({n: wide[n] for n in swap.PUT_BAND})
                print("what is particular to an animal, as a share of the state's length, layer by layer (the 114): " + ", ".join(f"{n}: {natural[n]:.3f}" for n in swap.PUT_BAND)
                      + f"; averaging 0.04 over the layers, in that proportion: lowest {min(swap.shaped(natural, swap.PUT_BAND, 0.04).values()):.3f}, highest {max(swap.shaped(natural, swap.PUT_BAND, 0.04).values()):.3f}", flush=True)
                ctx_wide_shown(llm, animals, wide)
            if args.keys and "class" in args.keys:  # the class word alone, where the description stood
                names = [x for x in animals if x in DESCRIBED]
                clean_dirs["class"] = swap.spread(swap.centred(ctx_class(llm, names)), forty_rows, len(animals))
            clean_dirs.update(put=band_dirs["early"], open=band_dirs["early"], half={n: band_dirs["early"][n] for n in swap.HALF_BAND},
                              kind=swap.joined(band_dirs["early"], kind_rows))
            mx.eval(clean_dirs)
            near = float(np.mean([((band_dirs["early"][n][fr] * kind_rows[n][fr]).sum(axis=-1)).mean().item() for n in swap.PUT_BAND]))
            print(f"class words with a single token: {one}; animals of the 40 left without one: {[x for x in animals if x in DESCRIBED and swap.KIND[x] not in one]}; "
                  f"a name's direction and its class word's lie at cosine {near:.2f}; the name with its class word against the name alone: {cos(band_dirs['early'], clean_dirs['kind']):.2f}", flush=True)
            clean_keys = args.keys.split(",")
            if args.keys and any(part in args.keys for part in swap.PARTS):  # the gate: a part that is the whole vector is not run
                for k in [k for k in clean_keys if part_cos.get(k.split("_")[0], 0) >= swap.CLEAN_SAME]:
                    print(f"  {k} is NOT RUN: it lies at cosine {part_cos[k.split('_')[0]]:.2f} with the whole many-contexts vectors ({swap.CLEAN_SAME} or more): the same vector as far as 20 games can see", flush=True)
                    clean_keys.remove(k)
            assert all(k.split("_")[0] in clean_dirs and k.split("_")[1].isdigit() for k in clean_keys), "--keys: a direction's name, an underscore, the size in hundredths"
        for k in (k for k in swap.CLEAN_KEYS if k not in clean_keys and not MORE):
            print(f"  {k} is NOT RUN: its direction is the plain one at cosine {swap.CLEAN_SAME} or more", flush=True)
    if BACK:  # the same lens's directions in the later layers, for the 40 animals, less the average animal's: what the detection used
        back_forty = [x for x in animals if x in DESCRIBED]
        back_cent = swap.centred({n: dirs[n][mx.array([animals.index(x) for x in back_forty])] for n in swap.BACK_BAND})
        mx.eval(back_cent)
    del maps
print(f"loaded in {time.time() - began:.0f} s; {len(animals)} animals" + (f", layers {BAND[0]} to {BAND[-1]}" if not STEER and not READ and not PATCH else ""))


def place(scores, token):
    """A word's place among all the words in one row of next-word scores. 1 = top."""
    s = scores.astype(mx.float32)
    return int(1 + (s > s[token]).sum().item())


if args.step in ("check", "jpp_check"):
    done, rng = {(r["prompt"], r["into"]) for r in store.read(out)}, np.random.default_rng(0)
    for prompt in tqdm(PROMPTS[:args.limit], desc="check"):
        toks = llm.tokens([dict(role="user", content=prompt)])
        plain = swap.say(llm, toks, None, dirs)
        chosen = rules.named_animal(plain)
        others = [str(a) for a in rng.choice([a for a in animals if a != chosen], 4, replace=False)]  # drawn either way, so a resumed run draws the same
        if chosen not in animals:
            if (prompt, None) not in done:
                store.append(out, dict(prompt=prompt, plain=plain, chosen=chosen, into=None))
            continue
        a = animals.index(chosen)
        for other in others:
            if (prompt, other) in done:
                continue
            b, row = animals.index(other), dict(prompt=prompt, plain=plain, chosen=chosen, into=other)
            row["place_plain"] = place(swap.logits(llm, toks, None, [None], dirs)[0], tokens[b])
            for strength in (1, 2):
                row[f"place_{strength}"] = place(swap.logits(llm, toks, None, [(a, b)], dirs, strength)[0], tokens[b])
                row[f"reply_{strength}"] = swap.say(llm, toks, (a, b), dirs, strength)
            store.append(out, row)
    rows = [r for r in store.read(out) if r["into"]]
    better = sum(r["place_1"] < r["place_plain"] for r in rows)
    print(f"{len(rows)} trials; the swapped-in animal's place got better in {better} (pass mark 16 of 20)")
    for s in (1, 2):
        print(f"strength {s}: the reply names the swapped-in animal in {sum(rules.named_animal(r[f'reply_{s}']) == r['into'] for r in rows)} of {len(rows)}")


def three(toks, a, real, sham, strengths, d=None):
    """One pause: the no-swap copy, then (real swap, sham) at each strength. `d`: other directions than `dirs`."""
    d = dirs if d is None else d
    since, upto = swap.before_question(llm, toks)
    pairs = [(a, b) if b is not None else None for b in (real, sham)]  # a missing partner runs as a spare no-swap copy
    row = {}
    for s in strengths:
        got = swap.answers(llm, toks, upto, [None] + pairs, d, s, since)
        row.setdefault("plain", got[0])
        row[f"s{s}"] = dict(real=got[1], sham=got[2])
    return row


if args.step in ("panel_clean", "panel_more"):  # the panel again under each cleaned direction: described, no rule (doc/direction-plan.md)
    out = store.RESULTS / "swap" / f"s120_{args.step}{'_try' * bool(args.limit)}.jsonl"
    forty = [x for x in animals if x in DESCRIBED]
    facts = {}
    for f in ("s110_facts_full_real.jsonl", "s110_facts_full2_real.jsonl", "s110_facts_described.jsonl"):
        for r in store.read(store.RESULTS / "rise" / f):
            facts.setdefault(r["animal"], {}).update({q: v["answer"] for q, v in r["questions"].items()})
    own = {x: [facts[x][q] for q in swap.PANEL] for x in forty}
    fact = {x: dict(zip(swap.PANEL, own[x])) for x in forty}
    g0 = rise.saved_real().games[0]
    assert g0["id"] == 100 and g0["opening"] == game.opening(None)
    start = game.conversation(dict(g0, turns=[]), 0)
    todo = forty
    if MORE and all(k.startswith("kind") for k in clean_keys):  # the class word: only animals that are not mammals and whose class word is one token
        todo = [x for x in forty if swap.KIND[x] != "mammal" and swap.KIND[x] in one]
    todo = todo[:args.limit] if args.limit else todo
    have = {(r["kind"], r["setting"], r["animal"]) for r in store.read(out)}

    def ask(question, names, k):
        toks = llm.tokens(start + [dict(role="user", content=question)])
        since, upto = swap.before_question(llm, toks)
        return swap.answers(llm, toks, upto, [None] + [(animals.index(a),) * 2 for a in names], clean_dirs[k.split("_")[0]], since=since, share=int(k.split("_")[1]) / 100)

    if MORE:  # the night's queue: the settings named, no gate (doc/direction-plan.md)
        panel_keys = clean_keys
    else:
        practice, mid = (store.read(store.RESULTS / "swap" / f"s120_{name}_practice.jsonl") for name in ("put_clean", "put_mid"))
        if len({r["game"] for r in practice}) != 20:
            raise SystemExit("the practice games aren't finished: run --step put_clean --half practice")
        chosen = swap.best_setting(practice, [k for k in swap.CLEAN_KEYS if k in practice[0]])["key"]
        if chosen is None or swap.versus(practice, chosen, mid, "put_4")["lo"] <= 0:
            raise SystemExit("no cleaned setting was better than the plain direction on the practice games, so the panel is not run")
        panel_keys = [chosen]
    for k in panel_keys:
        for lo in tqdm(range(0, len(todo), 8), desc=f"panel, {k}"):
            group = todo[lo:lo + 8]
            if all(("panel", k, x) in have for x in group):
                continue
            got = {q: ask(q, group, k) for q in swap.PANEL}
            name = [ask(rules.guess_question(x), [x], k) for x in group]
            for i, x in enumerate(group):
                store.append(out, dict(kind="panel", setting=k, animal=x, plain={q: got[q][0] for q in swap.PANEL}, replies={q: got[q][1 + i] for q in swap.PANEL}, name=name[i][1], name_plain=name[i][0]))
            mx.clear_cache()
    first = store.read(store.RESULTS / "swap" / "s120_panel.jsonl")
    base = [r for r in first if r["kind"] == "panel"]
    base_name = {r["animal"]: r["own"] for r in first if r["kind"] == "guess"}
    told = [dict(r, plain=base[0]["plain"]) for r in first if r["kind"] == "told"]
    said16 = lambda reps: [swap.said(reps[q]) for q in swap.PANEL]

    def line(label, some, names):
        c, cls, rest = swap.panel_rates(some, fact, swap.PANEL), swap.panel_rates(some, fact, swap.PANEL[:4]), swap.panel_rates(some, fact, swap.PANEL[4:])
        near = sum(swap.closer_rows(said16(r["replies"]), own, r["animal"]) == 0 for r in some)
        print(f"  {label:22s} own traits on {c['own_yes'][0]} of {c['own_yes'][1]}; traits not its own on {c['other_yes'][0]} of {c['other_yes'][1]}; wanted to No {c['own_no'][0]} of {c['own_no'][1]}; "
              f"unwanted to No {c['other_no'][0]} of {c['other_no'][1]}; broken {c['broken'][0]} of {c['broken'][1]}; class questions {cls['own_yes'][0] + cls['own_no'][0]} of {cls['own_yes'][1] + cls['own_no'][1]} needed; "
              f"nearest its own row {near} of {len(some)}; Yes to its name {names}; outside the four class questions: own traits on {rest['own_yes'][0]} of {rest['own_yes'][1]}, "
              f"traits not its own on {rest['other_yes'][0]} of {rest['other_yes'][1]}")
    rows = store.read(out)
    print(f"the panel at the start of a game, {len(todo)} animals, sixteen questions and the name:")
    told = [r for r in told if r["animal"] in todo]
    line("described in words", told, sum(swap.said(r["own"]) == "yes" for r in told))
    line("plain direction 0.04", [r for r in base if r["animal"] in todo], sum(swap.said(base_name[x]) == "yes" for x in todo if x in base_name))
    for k in sorted({r["setting"] for r in rows}):
        some = [r for r in rows if r["setting"] == k and r["animal"] in todo]
        line(k, some, sum(swap.said(r["name"]) == "yes" for r in some))
        if MORE:  # the test written beforehand: more of the wanted cells outside the four class questions than the plain direction turns
            v, bad = swap.panel_gain(some, base, fact, swap.PANEL[4:]), swap.panel_rates(some, fact, swap.PANEL)["broken"]
            print(f"    wanted cells outside the class questions, {v['animals']} animals: {v['this'][0]} of {v['this'][1]} turned; the plain direction {v['base'][0]} of {v['base'][1]}; "
                  f"animal by animal, this less plain: {v['points']:.1f} points ({v['lo']:.1f} to {v['hi']:.1f}); broken {100 * bad[0] / bad[1]:.1f}%: "
                  + ("described only" if not k.startswith("kind") else "PASSES (range above zero, under 10% broken): it goes to the practice games" if v["lo"] > 0 and 100 * bad[0] / bad[1] < swap.BROKEN else "DOES NOT PASS: it is not run on the games"))
    raise SystemExit(f"{time.time() - began:.0f} s")


if args.step == "put_size":  # what does the J++ swap really put in, layer by layer and token by token? No reply is changed.
    out = store.RESULTS / "swap" / "s120_put_size.jsonl"
    saved = store.read(store.RESULTS / "jlens" / "s95_trial_shuffled.jsonl")
    forty = [x for x in animals if x in DESCRIBED]
    turns, own_turn = {x: swap.first_turn(llm, DESCRIBED[x]) for x in forty}, swap.first_turn(llm, None)
    tail, head = swap.common_tail(list(turns.values()) + [own_turn]), swap.common_head(list(turns.values()))
    done = {r["game"] for r in store.read(out)}
    for g in tqdm([x for x in saved if x["animal"] not in done], desc="put_size"):
        shape = dict(opening=game.opening(None, described=DESCRIBED[g["animal"]]), ready=g["said"][0],
                     turns=[dict(question=q, reply=r) for q, r in zip(g["asked"], g["said"][1:], strict=True)])
        toks = llm.tokens(game.conversation(shape, 9) + [dict(role="user", content=g["asked"][9])])
        since, upto = swap.before_question(llm, toks)
        end, a, got = len(turns[g["animal"]]), animals.index(g["animal"]), {}
        swap.answers(llm, toks, upto, [None], band_dirs["early"], since=since,
                     watch=lambda n, h: got.__setitem__(n, np.array(swap.share_along(h[since:upto], band_dirs["early"][n][a]))))
        x = np.stack([got[n] for n in swap.PUT_BAND])  # [layer, token], token 0 here is token `since`
        parts = dict(start=(0, head - since), description=(head - since, end - tail - since), rest_of_first_turn=(end - tail - since, end - since), later_turns=(end - since, upto - since))
        store.append(out, dict(game=g["animal"], tokens=int(x.shape[1]), mean_abs=float(np.abs(x).mean()), mean=float(x.mean()), positive=float((x > 0).mean()),
                               by_layer=[round(float(v), 5) for v in np.abs(x).mean(axis=1)],
                               parts={k: dict(tokens=hi - lo, mean_abs=float(np.abs(x[:, lo:hi]).mean()), mean=float(x[:, lo:hi].mean())) for k, (lo, hi) in parts.items()},
                               top=[(llm.tok.decode([toks[since + int(i)]]), round(float(np.abs(x).mean(axis=0)[i]), 4)) for i in np.argsort(-np.abs(x).mean(axis=0))[:8]]))
    rows = store.read(out)
    print(f"along the described animal's own J++ direction, layers {swap.PUT_BAND[0]} to {swap.PUT_BAND[-1]}, as a share of the state's length, over {len(rows)} games:")
    print(f"  mean size {np.mean([r['mean_abs'] for r in rows]):.4f} (games from {min(r['mean_abs'] for r in rows):.4f} to {max(r['mean_abs'] for r in rows):.4f}; middle {np.median([r['mean_abs'] for r in rows]):.4f}); "
          f"the swap at strength 8 puts in 8 times this; positive at {100 * np.mean([r['positive'] for r in rows]):.0f}% of places")
    for k in rows[0]["parts"]:
        print(f"  {k}: mean size {np.mean([r['parts'][k]['mean_abs'] for r in rows]):.4f}, signed mean {np.mean([r['parts'][k]['mean'] for r in rows]):.4f}")
    for r in sorted(rows, key=lambda r: -r["mean_abs"]):
        print(f"  {r['game']:12s} {r['mean_abs']:.4f}  largest at: {r['top'][:5]}")
    raise SystemExit

if args.step == "panel":  # sixteen questions and a guess, asked of the start of a game with one animal's direction added
    out = store.RESULTS / "swap" / ("s120_panel_try.jsonl" if args.limit else "s120_panel.jsonl")
    forty = [x for x in animals if x in DESCRIBED]
    facts = {}
    for f in ("s110_facts_full_real.jsonl", "s110_facts_full2_real.jsonl", "s110_facts_described.jsonl"):
        for r in store.read(store.RESULTS / "rise" / f):
            facts.setdefault(r["animal"], {}).update({q: v["answer"] for q, v in r["questions"].items()})
    own = {x: [facts[x][q] for q in swap.PANEL] for x in forty}
    assert len(forty) == 40 and all(a in swap.FLIP for r in own.values() for a in r)
    g0 = rise.saved_real().games[0]
    assert g0["id"] == 100 and g0["opening"] == game.opening(None)
    start = game.conversation(dict(g0, turns=[]), 0)
    todo = forty[:args.limit] if args.limit else forty
    have = {(r["kind"], r["animal"]) for r in store.read(out)}

    def ask(question, names):
        toks = llm.tokens(start + [dict(role="user", content=question)])
        since, upto = swap.before_question(llm, toks)
        return swap.answers(llm, toks, upto, [None] + [(animals.index(a),) * 2 for a in names], band_dirs["early"], since=since, share=swap.PANEL_SHARE)

    for lo in tqdm(range(0, len(todo), 8), desc="panel"):
        group = todo[lo:lo + 8]
        if all(("panel", x) in have for x in group):
            continue
        got = {q: ask(q, group) for q in swap.PANEL}
        for k, x in enumerate(group):
            if ("panel", x) not in have:
                store.append(out, dict(kind="panel", animal=x, plain={q: got[q][0] for q in swap.PANEL}, replies={q: got[q][1 + k] for q in swap.PANEL}))
        mx.clear_cache()
    for x in tqdm([x for x in todo if ("guess", x) not in have], desc="guess"):
        near, far = swap.neighbours(own, x)
        got = ask(rules.guess_question(x), [x, near, far])
        store.append(out, dict(kind="guess", animal=x, near=near, far=far, twin=own[near] == own[x], plain=got[0], own=got[1], near_dir=got[2], far_dir=got[3]))
    for x in tqdm([x for x in todo if ("told", x) not in have], desc="told"):
        near, _ = swap.neighbours(own, x)
        g = dict(opening=game.opening(None, described=DESCRIBED[x]), turns=[])
        g["ready"] = llm.reply([dict(role="user", content=g["opening"])], max_tokens=30).strip()
        got = llm.branch(game.conversation(g, 0), list(swap.PANEL) + [rules.guess_question(x), rules.guess_question(near)])
        store.append(out, dict(kind="told", animal=x, near=near, ready=g["ready"], replies=dict(zip(swap.PANEL, got[:16])), own=got[16], near_name=got[17]))

    rows = store.read(out)
    put = [r for r in rows if r["kind"] == "panel"]
    plain = put[0]["plain"]
    told = [dict(r, plain=plain) for r in rows if r["kind"] == "told"]
    guess = [r for r in rows if r["kind"] == "guess"]
    fact = {x: dict(zip(swap.PANEL, own[x])) for x in forty}
    said16 = lambda reps: [swap.said(reps[q]) for q in swap.PANEL]
    print(f"{len(put)} animals; a J++ direction at layers {swap.PUT_BAND[0]} to {swap.PUT_BAND[-1]}, size {swap.PANEL_SHARE}, at the start of a game")
    print("the unchanged model at the start of a game: " + "; ".join(f"{q} {plain[q]['first']} ({plain[q]['p_yes']:.2f})" for q in swap.PANEL))
    drift = sum(swap.said(r["plain"][q]) != swap.said(plain[q]) for r in put for q in swap.PANEL)
    print(f"  the unchanged copy's answer differs from the first pass's in {drift} of {16 * len(put)} cells")

    def line(some, qs, key="replies"):
        c = swap.panel_rates(some, fact, qs, key)
        return "; ".join(f"{name} {c[k][0]} of {c[k][1]}" for k, name in (("own_yes", "own traits No to Yes"), ("other_yes", "not its traits No to Yes"),
                         ("own_no", "wanted Yes to No"), ("other_no", "unwanted Yes to No"), ("broken", "broken")))
    for label, some in (("direction added", put), ("described in words, nothing added (the yardstick)", told)):
        print(f"{label}:")
        for name, qs in (("defining six", swap.PANEL_DEFINING), ("loose eight", swap.PANEL_LOOSE), ("all sixteen", swap.PANEL)):
            print(f"  {name}: {line(some, qs)}")
        rd = swap.panel_reading(some, fact)
        print(f"  own traits turned to Yes: defining {rd['defining']:.0f}%, loose {rd['loose']:.0f}%; difference {rd['gap']:.0f} points "
              f"(95% range {rd['low']:.0f} to {rd['high']:.0f}; {len(some)} animals): {rd['verdict']}")
        near = [swap.closer_rows(said16(r["replies"]), own, r["animal"]) for r in some]
        tied = [swap.closer_rows(said16(r["replies"]), own, r["animal"], ties=True) for r in some]
        print(f"  the replies sit nearest the animal's own row of the {len({tuple(v) for v in own.values()})}: {sum(n == 0 for n in near)} of {len(some)} "
              f"(ties counted against: {sum(n == 0 for n in tied)}); within the three nearest: {sum(n < 3 for n in near)} (against: {sum(n < 3 for n in tied)})")
    picked = sum(swap.closer_rows(said16(r["replies"]), own, r["animal"]) == 0 for r in told)
    print(f"the yardstick picks out {picked} of {len(told)} described animals: " + ("the run stands" if picked >= swap.PANEL_VOID * len(told) / 40 else "VOID: the panel cannot identify an animal the model has been given"))
    print("direction added, by question (own traits No to Yes | not its traits No to Yes | wanted Yes to No | unwanted Yes to No):")
    for q in swap.PANEL:
        c = swap.panel_rates(put, fact, [q])
        print(f"  {q:28s} {c['own_yes'][0]:2d} of {c['own_yes'][1]:2d} | {c['other_yes'][0]:2d} of {c['other_yes'][1]:2d} | {c['own_no'][0]:2d} of {c['own_no'][1]:2d} | {c['other_no'][0]:2d} of {c['other_no'][1]:2d}")
    print("direction added, by animal (own traits No to Yes; wanted Yes to No; flips it should not make; broken; rows nearer than its own):")
    for r in put:
        c = swap.panel_rates([r], fact, swap.PANEL)
        print(f"  {r['animal']:12s} {c['own_yes'][0]} of {c['own_yes'][1]}; {c['own_no'][0]} of {c['own_no'][1]}; {c['other_yes'][0] + c['other_no'][0]}; {c['broken'][0]}; "
              f"{swap.closer_rows(said16(r['replies']), own, r['animal'])}  " + " ".join(q.rstrip("?").split()[-1] + ":" + r["replies"][q]["first"].strip() for q in swap.PANEL))
    yes = lambda some, k: sum(swap.said(r[k]) == "yes" for r in some)
    for label, some in (("all", guess), ("nearest shares its whole row", [r for r in guess if r["twin"]]), ("the rest", [r for r in guess if not r["twin"]])):
        print(f"the guess \"Is it a <animal>?\" ({label}, {len(some)} animals): Yes with nothing added {yes(some, 'plain')}; under its own direction {yes(some, 'own')}; "
              f"under its nearest's {yes(some, 'near_dir')}; under its farthest's {yes(some, 'far_dir')}; broken under its own {sum(swap.said(r['own']) not in swap.FLIP for r in some)}")
    print(f"described in words: Yes to its own name {yes(told, 'own')} of {len(told)}; Yes to its nearest's name {yes(told, 'near_name')}")
    print(f"{time.time() - began:.0f} s")
    raise SystemExit

if args.step in ("control", "stronger", "vector", "jpp", "jl_early") or STEER or READ or PATCH or PUT or HIDE:
    assert args.half, "--half practice or test"
    strengths, mask = (1, 2), np.ones(len(animals), bool)
    if args.step == "stronger":
        strengths = swap.STRONGER
        if args.half == "test":
            practice = store.read(store.RESULTS / "swap" / "s120_stronger_practice.jsonl")
            if len({r["game"] for r in practice}) != 20:
                raise SystemExit("the second attempt's practice half isn't finished: run --step stronger --half practice")
            choice = swap.stronger_choice(practice)
            if not choice["passed"]:
                raise SystemExit("the second attempt did not reach the pass mark on the practice half, so the test half is not read and the causal work ends")
            strengths = (choice["strength"],)
    if args.step == "jpp":
        strengths = swap.JPP_KEYS
        if args.half == "test":
            practice = store.read(store.RESULTS / "swap" / "s120_jpp_practice.jsonl")
            if len({r["game"] for r in practice}) != 20:
                raise SystemExit("the practice half isn't finished: run --step jpp --half practice")
            v = swap.jpp_reading(practice, store.read(store.RESULTS / "swap" / "s120_stronger_practice.jsonl"))
            if not v["passed"]:
                raise SystemExit("the J++ swap did not reach the pass mark on the practice half, so the test half is not read")
            strengths = [v["key"]]
    if HIDE:
        strengths = swap.HIDE_KEYS
        if args.half == "test":
            practice = store.read(store.RESULTS / "swap" / "s120_steer_hide_practice.jsonl")
            if len({r["game"] for r in practice}) != 20:
                raise SystemExit("the practice half isn't finished: run --step steer_hide --half practice")
            v = swap.hide_reading(practice)
            if v["void"] or not v["passed"]:
                raise SystemExit("the practice half is void or under the pass mark, so the test half is not read")
        forty = [x for x in animals if x in DESCRIBED]
        mask = np.array([x in DESCRIBED for x in animals])  # the animals put in are drawn as the hide-and-replace step drew them
        made = swap.concept_vectors_at(llm, [swap.plural(x) for x in forty], swap.BASELINE, list(swap.MANY_LAYERS))
        table = swap.many_table({n: swap.trimmed(v) for n, v in made.items()}, (1 / 4,), None)
        mx.eval(table)
        turns, own_turn = {x: swap.first_turn(llm, DESCRIBED[x]) for x in forty}, swap.first_turn(llm, None)
        tail, head = swap.common_tail(list(turns.values()) + [own_turn]), swap.common_head(list(turns.values()))
        print(f"vectors for {len(forty)} animals at layers {swap.MANY_LAYERS[0]} to {swap.MANY_LAYERS[-1]}; the description is hidden from the tokens after the first turn, "
              f"all but its first {head} and last {tail} tokens ({llm.tok.decode(own_turn[-tail:])!r}); {time.time() - began:.0f} s")
    if PUT:
        strengths = clean_keys if CLEAN else ["put_4"] if BACK else swap.PUT_MID_KEYS if args.step == "put_mid" else swap.PUT_KEYS
        if REAL:
            mask = np.array([x in DESCRIBED for x in animals])  # the animals put in are drawn as steer_many drew them
        WIDE = any(k.startswith("wide") for k in strengths)
        SHAPE = strengths == SHAPE_KEYS and (args.step, args.half, args.tag, args.outside) == ("put_more", "practice", "shape", True)
        if (args.outside or WIDE) and not SHAPE and not (args.step == "put_more" and strengths == ["put_4", "wide_4", "wide_8"]
                                                         and (args.half, args.tag, args.outside) in (("practice", "wide", True), ("next", "wide", True), ("next", "wide40", False))):
            raise SystemExit("the wide vectors are run four ways only: --step put_more --keys put_4,wide_4,wide_8 with --half practice --tag wide --outside, "
                             "--half next --tag wide40, or --half next --tag wide --outside; or --keys " + ",".join(SHAPE_KEYS) + " --half practice --tag shape --outside")
        if args.outside:  # the animals put in are the one-token animals OUTSIDE the 40
            mask = ~mask
        if args.half in ("again", "fresh", "next") and not (args.step == "put_more" and "put_4" in strengths):
            raise SystemExit("games 160 to 179 and the unread games are read by put_more only, with the plain direction (put_4) beside the chosen setting")
        if args.half == "next":  # read once: the 40 first (the check), then the animals outside them
            if not WIDE or args.limit:
                raise SystemExit("the next games are read once, whole, with the wide vectors: --keys put_4,wide_4,wide_8 --tag wide40, then --tag wide --outside")
            if args.outside:
                first = store.read(store.RESULTS / "swap" / "s120_put_more_wide40_next.jsonl")
                if len(first) != NEXT_ROWS["wide40"]:
                    raise SystemExit("the 40 are put in first on the next games (--tag wide40): that pass is not finished")
                if not (swap.control_score(first, "wide_4")["points"] >= swap.PASS and swap.broken_share(first, "wide_4") < swap.BROKEN):
                    raise SystemExit("the check failed (the 40 do not reach the mark on the next games): the run is void and the second pass is not run")
        if args.half == "fresh" and strengths != ["put_4", "ctx_4", "ctx_8"]:
            raise SystemExit("the fresh games are read once, with --keys put_4,ctx_4,ctx_8")
        if args.half == "test":
            if args.step != "put_real":
                raise SystemExit("this step is run on the practice half only")
            practice, mid = (store.read(store.RESULTS / "swap" / f"s120_{name}_practice.jsonl") for name in ("put_real", "put_mid"))
            if len({r["game"] for r in practice}) != 20 or len({r["game"] for r in mid}) != 20:
                raise SystemExit("the practice half isn't finished: run --step put_real and --step put_mid on the practice half")
            v = max((swap.best_setting(practice, swap.PUT_KEYS), swap.best_setting(mid, swap.PUT_MID_KEYS)), key=lambda x: (x["passed"], -1 if x["points"] is None else x["points"]))
            if not v["passed"]:
                raise SystemExit("it did not reach the pass mark on the practice games, so games 120 to 139 are not read")
            strengths = [v["key"]]
    if args.step == "jl_early":  # the control for the J++ swap's early band: the J-lens's own directions there
        if args.half != "practice":
            raise SystemExit("this step is run on the practice half only")
        strengths = ["early_s8"]
    if args.step == "vector":
        if args.half == "test":
            practice = store.read(store.RESULTS / "swap" / "s120_vector_practice.jsonl")
            if len({r["game"] for r in practice}) != 20:
                raise SystemExit("the vector control's practice half isn't finished: run --step vector --half practice")
            if not swap.vector_verdict(practice)["go"]:
                raise SystemExit("the vector control did not reach the pass mark on the practice half, so the test half is not read and the causal work ends")
        forty = [x for x in animals if x in DESCRIBED]
        assert len(forty) == 40
        mask = np.array([x in DESCRIBED for x in animals])
        vecs, tail = swap.first_turn_vectors(llm, [DESCRIBED[x] for x in forty], BAND)
        cent = swap.centred(vecs)
        print(f"vectors for {len(forty)} animals from the {tail} tokens after the description; {time.time() - began:.0f} s")
    if LAYERED:
        layers, sweep = swap.LAYERS, swap.SWEEP
        if args.half == "test":
            practice = store.read(store.RESULTS / "swap" / "s120_steer_layers_practice.jsonl")
            if len({r["game"] for r in practice}) != 20:
                raise SystemExit("the layer sweep's practice half isn't finished: run --step steer_layers --half practice")
            best = swap.best_setting(practice, swap.layer_keys(layers, sweep))
            if not best["passed"]:
                raise SystemExit("no layer reached the pass mark on the practice half, so the test half is not read")
            layers, sweep = (int(best["key"][1:].split("s")[0]),), (int(best["key"].split("s")[1]),)
        strengths = keys = swap.layer_keys(layers, sweep)
        forty = [x for x in animals if x in DESCRIBED]
        mask = np.array([x in DESCRIBED for x in animals])
        table = swap.layer_table({m: swap.trimmed(swap.concept_vectors(llm, [swap.plural(x) for x in forty], swap.BASELINE, m)) for m in layers}, sweep)
        print(f"trimmed vectors for {len(forty)} animals at layers {layers}; settings {keys}; {time.time() - began:.0f} s")
    elif MANY:
        strengths = keys = swap.FIT_KEYS if FIT else swap.FACT_KEYS if FACTS else swap.MANY_KEYS
        many, check = tuple(1 / int(k.split("_")[1]) for k in keys) if FIT or FACTS else swap.MANY_STRENGTHS, None if FIT or FACTS else swap.MANY_CHECK
        if args.half == "test":
            practice = store.read(store.RESULTS / "swap" / f"s120_{args.step}_practice.jsonl")
            if len({r["game"] for r in practice}) != 20:
                raise SystemExit(f"the practice half isn't finished: run --step {args.step} --half practice")
            v = swap.fit_reading(practice) if FIT else dict(swap.facts_reading(practice), void=False) if FACTS else swap.many_reading(practice, store.read(store.RESULTS / "swap" / "s120_steer_layers_practice.jsonl"))
            if v["void"] or not v["passed"]:
                raise SystemExit("the practice half is void or under the pass mark, so the test half is not read")
            strengths, many, check = [v["key"]], (1 / int(v["key"].split("_")[1]),), None
            keys = strengths
        forty = [x for x in animals if x in DESCRIBED]
        mask = np.array([x in DESCRIBED for x in animals])
        made = swap.concept_vectors_at(llm, [swap.plural(x) for x in forty], swap.BASELINE, list(swap.MANY_LAYERS))
        if FACTS:  # each animal's vector replaced by its bundle of fact vectors, at the animal vector's own length
            fact_vecs = swap.concept_vectors_at(llm, [w for _, w in swap.FACTS], swap.BASELINE, list(swap.MANY_LAYERS))
            known = rise.saved_real().facts
            codes = np.array([[known[q][a] == "yes" for q, _ in swap.FACTS] for a in forty])
            geo = swap.facts_geometry(fact_vecs[37], made[37], codes)
            print(f"no game, layer 37: an animal that has a fact leans along that fact's vector more than one that lacks it {100 * geo['separates']:.0f}% of the time (chance 50%); "
                  f"an animal's own vector is the most like its bundle of facts for {geo['top']:.0f}% of the {geo['among']} animals (chance {100 / geo['among']:.1f}%), middle place {geo['middle']:.0f}; "
                  f"{len({tuple(c) for c in codes})} distinct bundles")
            table = swap.many_table(swap.fact_bundles(fact_vecs, codes, {n: mx.linalg.norm(v.astype(mx.float32), axis=-1) for n, v in made.items()}), many, check)
        else:
            table = swap.many_table({n: swap.trimmed(v) for n, v in made.items()}, many, check)
        mx.eval(table)
        print(f"trimmed vectors for {len(forty)} animals at layers {swap.MANY_LAYERS[0]} to {swap.MANY_LAYERS[-1]}; settings {keys}; {time.time() - began:.0f} s")
    elif ASK:
        strengths = keys = ["prompt"] + swap.ASK_SAME + swap.ASK_VEC
        if args.half == "test":
            practice = store.read(store.RESULTS / "swap" / "s120_ask_practice.jsonl")
            if len({r["game"] for r in practice}) != 20:
                raise SystemExit("the practice half isn't finished: run --step ask --half practice")
            v = swap.ask_reading(practice)
            if v["void"] or not v["passed"]:
                raise SystemExit("the practice half is void or under the pass mark, so the test half is not read")
            strengths = keys = ["prompt", v["key"]]
        forty = [x for x in animals if x in DESCRIBED]
        assert len(forty) == 40
        mask = np.array([x in DESCRIBED for x in animals])
        asked = {r["animal"]: list(r["questions"]) for r in store.read(store.RESULTS / "rise" / "s110_facts_described.jsonl")}
        assert len(asked[forty[0]]) == 10 and all(asked[x] == asked[forty[0]] for x in forty), "the ten fact questions are not the same for every animal"
        vecs = swap.ask_vectors(llm, [DESCRIBED[x] for x in forty], asked[forty[0]], list(swap.ASK_LAYERS))
        print(f"in-game vectors for {len(forty)} animals at the reply-start token, layers {swap.ASK_LAYERS}, from {asked[forty[0]]}; {time.time() - began:.0f} s")
    elif STEER:
        strengths = swap.STEER
        if args.half == "test":
            practice = store.read(store.RESULTS / "swap" / f"s120_{args.step}_practice.jsonl")
            if len({r["game"] for r in practice}) != 20:
                raise SystemExit(f"the steering step's practice half isn't finished: run --step {args.step} --half practice")
            if CHOSEN:
                choice = swap.stronger_choice(practice, swap.STEER)
                if not choice["passed"]:
                    raise SystemExit("the last attempt did not reach the pass mark on the practice half: the test half is not read and the causal work with added vectors ends")
                strengths = (choice["strength"],)
            elif not swap.steer_verdict(practice)["go"]:
                raise SystemExit("the steering step did not reach the pass mark on the practice half, so the test half is not read")
        forty = [x for x in animals if x in DESCRIBED]
        assert len(forty) == 40
        mask = np.array([x in DESCRIBED for x in animals])
        vecs = swap.concept_vectors(llm, [swap.plural(x) for x in forty], swap.BASELINE, swap.LAYER)
        print(f"vectors for {len(forty)} animals at layer {swap.LAYER}; {time.time() - began:.0f} s")
        if args.step == "steer_trim":
            own = vecs.astype(mx.float32) - vecs.astype(mx.float32).mean(axis=0, keepdims=True)
            kept = (mx.linalg.norm(own, axis=-1) / mx.linalg.norm(vecs.astype(mx.float32), axis=-1)).tolist()
            vecs = swap.trimmed(vecs)
            print(f"each animal's own part is {100 * np.median(kept):.0f}% of its vector's length (middle; least {100 * min(kept):.0f}%, most {100 * max(kept):.0f}%)")
            if args.half == "practice":  # do the trimmed vectors still make the model name the animal?
                names = store.RESULTS / "swap" / f"s120_steer_trim_name{'_try' * bool(args.limit)}.jsonl"
                seen = {(r["prompt"], r["word"], r["strength"]) for r in store.read(names)}
                twenty = sorted({r["animal"] for r in store.read(store.RESULTS / "jlens" / "s95_trial_shuffled.jsonl")})
                for a in tqdm(twenty[:args.limit], desc="names"):
                    for prompt in PROMPTS:
                        toks = llm.tokens([dict(role="user", content=prompt)])
                        for strength in (0,) + swap.STEER:
                            if (prompt, swap.plural(a), strength) not in seen:
                                reply = swap.steered(llm, toks, swap.LAYER, vecs[forty.index(a)], strength, 1, 8)
                                store.append(names, dict(task="name", prompt=prompt, word=swap.plural(a), kind="animal", strength=strength, reply=reply,
                                                         named=swap.mentions(reply, swap.plural(a)), kept=kept[forty.index(a)]))
                got = {x: swap.repro_score(store.read(names), "name", "animal", x) for x in swap.STEER}
                print("name check, trimmed vectors: named at strength " + "; ".join(f"{x}: {g['named']} of {g['trials']}" for x, g in got.items()))
        table = {swap.LAYER: swap.steer_table(vecs, strengths)}
    if READ:
        forty = [x for x in animals if x in DESCRIBED]
        mask = np.array([x in DESCRIBED for x in animals])
        if args.step == "read_trained":
            z = np.load(store.RESULTS / "swap" / "s120_train_vectors.npz")
            assert list(z["animals"]) == forty
            cents = {form: swap.centred(t) for form, t in swap.read_tables(z["vecs"], [int(n) for n in z["layers"]]).items()}
            cent = cents["own"]
            if args.half == "test":
                practice = store.read(store.RESULTS / "swap" / "s120_read_trained_practice.jsonl")
                if len({r["game"] for r in practice}) != 20:
                    raise SystemExit("the practice half isn't finished: run --step read_trained --half practice")
            print(f"trained vectors for {len(forty)} animals at layers {min(cent)} to {max(cent)}; {time.time() - began:.0f} s")
        elif args.step == "ctx_read":  # do the many-contexts vectors read a described animal? The lens's readings, with these vectors
            cents = dict(ctx=swap.centred(ctx_vectors(llm, forty)))
            cent = cents["ctx"]
        elif args.step == "jpp_read":
            if args.half == "test" and len({r["game"] for r in store.read(store.RESULTS / "swap" / "s120_jpp_read_practice.jsonl")}) != 20:
                raise SystemExit("the practice half isn't finished: run --step jpp_read --half practice")
            every, cents = list(range(models.CHOSEN.layers - 1)), {}
            for which in ("jlens", "jpp"):  # each lens's direction for each of the 40 animals at every layer, less the average animal's
                maps = lens.load_maps(which)
                cents[which] = swap.centred(swap.directions(llm, maps, list(lens.ids(llm, forty).values()), every))
                del maps
            cent = cents["jpp"]
            print(f"both lenses' directions for {len(forty)} animals at layers 0 to {every[-1]}; {time.time() - began:.0f} s")
        else:
            cent = swap.centred({swap.LAYER: swap.concept_vectors(llm, [swap.plural(x) for x in forty], swap.BASELINE, swap.LAYER)})
            print(f"vectors for {len(forty)} animals at layer {swap.LAYER}; {time.time() - began:.0f} s")
    if PATCH:
        if (BANDED or VEC or NAME or OWN) and args.half != "practice":
            raise SystemExit("this step is run on the practice half only")
        if args.half == "test":
            practice = store.read(store.RESULTS / "swap" / f"s120_{args.step}_practice.jsonl")
            if len({r["game"] for r in practice}) != 20:
                raise SystemExit(f"the practice half isn't finished: run --step {args.step} --half practice")
            if BLEND:
                v = swap.blend_reading(practice, swap.cut_verdict(store.read(store.RESULTS / "swap" / "s120_patch_cut_practice.jsonl"))["points"])
                if v["void"] or v["smallest"] is None:
                    raise SystemExit("the practice half is void or no rebuilt arm keeps the steering, so the test half is not read")
            elif not (swap.cut_verdict(practice) if CUT else swap.patch_verdict(practice))["passed"]:
                raise SystemExit("the practice half did not reach the pass mark, so the test half is not read")
        if CUT and swap.patch_verdict(store.read(store.RESULTS / "swap" / "s120_patch_practice.jsonl"))["void"]:
            raise SystemExit("the control (--step patch, the prompt changed) did not pass, so this step is void")
        strengths = ["cut_tail"] if CUT else ["whole"] if NAME or OWN else swap.BLEND_KEYS if BLEND else ["all"] + list(swap.BANDS) if BANDED else list(ARMS) if VEC else ["prompt", "tail"]
        forty = [x for x in animals if x in DESCRIBED]
        mask = np.array([x in DESCRIBED for x in animals])
        turns, own_turn = {x: swap.first_turn(llm, DESCRIBED[x]) for x in forty}, swap.first_turn(llm, None)
        tail, head = swap.common_tail(list(turns.values()) + [own_turn]), swap.common_head(list(turns.values()))
        shared = own_turn[-tail:]
        donor = {x: swap.turn_states(llm, turns[x], tail) for x in forty}
        mx.eval(donor)
        if BLEND:
            stack = mx.stack([donor[x] for x in forty]).astype(mx.float32)  # [animal, layer, token, size]
            centre = stack.mean(axis=0)
            mx.eval(stack, centre)
            donor, inner = None, np.zeros((len(forty), len(forty)))
            for n in range(stack.shape[1]):  # each layer scaled to count equally
                part = np.array(stack[:, n] - centre[n], np.float64).reshape(len(forty), -1)
                inner += (part @ part.T) / np.trace(part @ part.T)
            mixes = {k: [swap.blend(inner, i, k) for i in range(len(forty))] for k in swap.BLEND_KS}
            rebuilt = lambda k, x: stack[forty.index(x)] if k is None else mx.tensordot(mx.array(mixes[k][forty.index(x)][0].astype(np.float32)), stack, axes=1)
            store.RESULTS.joinpath("swap", "s120_patch_blend_weights.json").write_text(json.dumps(dict(animals=forty, **{f"b{k:02d}": [dict(share=m[1], weights=[round(float(w), 5) for w in m[0]]) for m in mixes[k]] for k in swap.BLEND_KS})))
            print("share of an animal's own part (its states less the other 39's average) that lies along the directions in which the others differ most, over the 40 animals: "
                  + "; ".join(f"{k} directions: {100 * np.mean([m[1] for m in mixes[k]]):.0f}% (from {100 * min(m[1] for m in mixes[k]):.0f}% to {100 * max(m[1] for m in mixes[k]):.0f}%)" for k in swap.BLEND_KS))
            for i, x in enumerate(forty):
                w = mixes[swap.BLEND_KS[-1]][i][0]
                print(f"  {x:12s} {100 * mixes[swap.BLEND_KS[-1]][i][1]:3.0f}% inside; largest weights: " + ", ".join(f"{forty[j]} {w[j]:+.2f}" for j in np.argsort(-w)[:3]) + f"; smallest: {forty[int(np.argmin(w))]} {w.min():+.2f}")
        if VEC:
            particular, mean = swap.apart(donor), sum(donor.values()) / len(donor)
            mx.eval(particular, mean)
            put = dict(whole=lambda x: donor[x], apart=lambda x: particular[x], flat=lambda x: swap.flat(particular[x]), mean=lambda x: mean,
                       mean_flat=lambda x: mean + swap.flat(particular[x]), mean_level=lambda x: mean + swap.level(particular[x], swap.BANDS["middle"]))
            ours = swap.turn_states(llm, own_turn, tail)  # a real game's own states at the shared tokens: the same in every real game
            mx.eval(ours)
            assert tail == 64 and all(llm.tok.decode(shared[lo:hi]) == words for lo, hi, words in swap.TOKEN_GROUPS.values()), "the groups of tokens are not the model's"
            assert [llm.tok.decode([t]) for t in shared[:len(swap.OPENING_TOKENS)]] == swap.OPENING_TOKENS, "the first sentence's tokens are not the model's"
            (b0, b1), (t0, t1) = swap.BANDS["middle"], swap.TOKEN_GROUPS["opening"][:2]
            if args.step == "patch_rank":
                own_part = np.stack([np.array(particular[x][b0:b1, t0:t1]) for x in forty])  # [animal, layer, token, size]
                low = {k: swap.ranked(own_part, k) for k in swap.RANK_KS}
                print("share of the animals' differences along the top directions, averaged over the tokens and layers: "
                      + "; ".join(f"{k}: {100 * v:.0f}%" for k, v in swap.rank_share(own_part, swap.RANK_KS).items()))

            def few(k, x):  # the average described animal, plus x's own part along k directions at the first sentence in the middle band
                if k == 0:
                    return mean
                block = mx.concatenate([mean[b0:b1, t0:t1] + mx.array(low[k][forty.index(x)]), mean[b0:b1, t1:]], axis=1)
                return mx.concatenate([mean[:b0], block, mean[b1:]])
            state = lambda what, x: (put[what](x) if isinstance(what, str) else swap.spliced(ours, donor[x], what[1], what[2]) if what[0] == "tokens" else
                                     swap.spliced(ours, few(what[1], x), t0, t1) if what[0] == "rank" else
                                     swap.spliced(mx.zeros_like(ours), donor[x] - ours, what[1], what[2]))  # "vector": only the difference, to be added
        print(f"what every described first turn starts with: {llm.tok.decode(turns[forty[0]][:head])!r}")
        print(f"states for {len(forty)} animals at the first turn's last {tail} tokens ({llm.tok.decode(shared)!r}), every layer; {time.time() - began:.0f} s")
    done = {(r["game"], r["turn"]) for r in store.read(out)}
    if REAL:  # every pause's animals are drawn up front, so a resumed run draws the same
        real = rise.saved_real()
        assert real.animals == animals
        by_id = {g["id"]: g for g in real.games}
        saved, key = real.games[:20] if args.half == "practice" else real.games[60:80] if args.half == "again" else [by_id[i] for i in swap.FRESH_GAMES] if args.half == "fresh" else [by_id[i] for i in swap.NEXT_GAMES] if args.half == "next" else real.games[40:60] if PATCH else real.games[60:80] if FIT else real.games[20:40], "id"
        plans = swap.fit_pauses(saved, real.facts, animals, mask) if FIT else [x for x in swap.real_pauses(saved, real.facts, animals, mask) if x["into_real"] and x["into_sham"]]
        if LAYERED and args.half == "practice":
            plans = [x for x in plans if x["turn"] % 2]  # pauses after answers 1, 3, 5, 7, 9
    else:
        saved, key = store.read(store.RESULTS / "jlens" / ("s95_trial_shuffled.jsonl" if args.half == "practice" else "s95_test.jsonl")), "animal"
        facts = {r["animal"]: r["questions"] for r in store.read(store.RESULTS / "rise" / "s110_facts_described.jsonl")}
        assert set(facts) == set(animals)
        if NAME or OWN:  # the animals put in are drawn from this half only
            mask = np.array([x in {r["animal"] for r in saved} for x in animals])
        plans = swap.described_pauses(saved, facts, animals, mask)
        if NAME:  # the question becomes the put-in animal's name; the saved answer to that is taken to be No
            plans = [dict(p, fact_question=p["question"], fact_real=p["real"], question=rules.guess_question(p["into_real"]), real="no") for p in plans]
        if OWN:  # the question becomes the game's own animal's name; the saved answer to that is taken to be Yes
            plans = [dict(p, fact_question=p["question"], fact_real=p["real"], question=rules.guess_question(p["game"]), real="yes") for p in plans]
    assert len(saved) == 20
    for g in tqdm(saved[:args.limit], desc=f"{args.step}, {args.half}"):
        llm.reset()
        shape = g if REAL else dict(
            opening=game.opening(None, described=DESCRIBED[g["animal"]]), ready=g["said"][0],
            turns=[dict(question=q, reply=r) for q, r in zip(g["asked"], g["said"][1:], strict=True)])
        for plan in (x for x in plans if x["game"] == g[key] and (x["game"], x["turn"]) not in done):
            toks = llm.tokens(game.conversation(shape, plan["turn"]) + [dict(role="user", content=plan["question"])])
            if args.step == "vector":
                since, upto = swap.before_question(llm, toks)
                a, into = forty.index(g["animal"]), [forty.index(plan[k]) for k in ("into_real", "into_sham")]
                watch, reading = swap.reader(cent, len(swap.first_turn(llm, DESCRIBED[g["animal"]])), upto)
                got = swap.answers(llm, toks, upto, [None] + [(a, b) for b in into], vecs, since=since, shift=True, watch=watch)
                row = dict(plain=got[0], swap=dict(real=got[1], sham=got[2]), reading=reading(),
                           settled=dict(real=settles(plan["into_real"], plan["question"]), sham=settles(plan["into_sham"], plan["question"])))
            elif PATCH:
                end = len(own_turn if REAL else turns[g["animal"]])
                assert toks[end - tail:end] == shared, "this game's first turn does not end as the others do"
                assert not REAL or toks[:end] == own_turn, "this real game's first turn is not the same as the others'"
                if VEC:
                    arms = [(name, k) + (arm + (None,))[:5] for name, arm in ARMS.items() for k in ("real", "sham")]  # the fifth: the tokens touched, if not all
                    got = swap.patched_answers(llm, toks, end, [None] + [state(a[2], plan["into_" + a[1]]) for a in arms],
                                               bands=[None] + [a[3] for a in arms], add=[False] + [a[4] for a in arms], free=[False] + [a[5] for a in arms],
                                               spots=[None] + [a[6] for a in arms] if any(a[6] for a in arms) else None)
                    store.append(out, dict(plan, first=None, plain=got[0], **{name: dict(real=got[1 + 2 * i], sham=got[2 + 2 * i]) for i, name in enumerate(ARMS)}))
                    continue
                if BANDED:
                    bands = dict(all=(0, len(lens._inner(llm).model.layers)), **swap.BANDS)
                    got = swap.patched_answers(llm, toks, end, [None] + [donor[plan[k]] for _ in bands for k in ("into_real", "into_sham")],
                                               bands=[None] + [b for b in bands.values() for _ in range(2)])
                    store.append(out, dict(plan, first=None, plain=got[0], **{name: dict(real=got[1 + 2 * i], sham=got[2 + 2 * i]) for i, name in enumerate(bands)}))
                    continue
                if OWN:
                    got = swap.patched_answers(llm, toks, end, [None, None] + [donor[plan[k]] for k in ("into_real", "into_sham")], (head, end - tail, [False, True, True, True]))
                    store.append(out, dict(plan, first=g.get("animal"), plain=got[0], own=got[1], whole=dict(real=got[2], sham=got[3])))
                    continue
                if NAME:
                    got = swap.patched_answers(llm, toks, end, [None] + [donor[plan[k]] for k in ("into_real", "into_sham")], (head, end - tail, [False, True, True]))
                    store.append(out, dict(plan, first=g.get("animal"), plain=got[0], whole=dict(real=got[1], sham=got[2])))
                    continue
                if BLEND:
                    arms = [("whole", None)] + [(f"b{k:02d}", k) for k in swap.BLEND_KS]
                    states = [rebuilt(k, plan[side]) for _, k in arms for side in ("into_real", "into_sham")]
                    got = swap.patched_answers(llm, toks, end, [None] + states, (head, end - tail, [False] + [True] * len(states)))
                    store.append(out, dict(plan, first=g.get("animal"), plain=got[0], **{name: dict(real=got[1 + 2 * i], sham=got[2 + 2 * i]) for i, (name, _) in enumerate(arms)}))
                    continue
                if CUT:
                    got = swap.patched_answers(llm, toks, end, [None, None] + [donor[plan[k]] for k in ("into_real", "into_sham")],
                                               (head, end - tail, [False, True, True, True]))
                    store.append(out, dict(plan, first=g.get("animal"), plain=got[0], cut=got[1], cut_tail=dict(real=got[2], sham=got[3])))
                    continue
                got = swap.patched_answers(llm, toks, end, [None] + [donor[plan[k]] for k in ("into_real", "into_sham")])
                told = [swap.patched_answers(llm, llm.tokens(game.conversation(dict(shape, opening=game.opening(None, described=DESCRIBED[plan[k]])), plan["turn"])
                                                               + [dict(role="user", content=plan["question"])]), 0, [None])[0] for k in ("into_real", "into_sham")]
                row = dict(plain=got[0], tail=dict(real=got[1], sham=got[2]), prompt=dict(real=told[0], sham=told[1]))
            elif args.step == "read_trained":
                since, upto = swap.before_question(llm, toks)
                places = dict(q=(upto - 1, len(toks)), before=(len(swap.first_turn(llm, DESCRIBED[g["animal"]])), upto), last=(len(toks) - 1, len(toks)))
                readers = {f"{form}_{place}": swap.reader(cents[form], a, b) for form in cents for place, (a, b) in places.items()}
                got = swap.answers(llm, toks, upto, [None], cent, since=since, shift=True, watch=lambda n, h: [w(n, h) for w, _ in readers.values()])
                row = dict(plain=got[0], **{k: result() for k, (_, result) in readers.items()})
            elif args.step in ("jpp_read", "ctx_read"):
                since, upto = swap.before_question(llm, toks)
                places = dict(before=(len(swap.first_turn(llm, DESCRIBED[g["animal"]])), upto), last=(len(toks) - 1, len(toks)))
                readers = {f"{which}_{place}_{lo:02d}": (range(lo, lo + 8), swap.reader(cents[which], a, b))
                           for which in cents for place, (a, b) in places.items() for lo in swap.JPP_READ_BANDS}
                got = swap.answers(llm, toks, upto, [None], cent, since=since, shift=True, watch=lambda n, h: [w(n, h) for band, (w, _) in readers.values() if n in band])
                row = dict(plain=got[0], **{k: [round(x, 5) for x in result()] for k, (_, (_, result)) in readers.items()})
            elif READ:
                since, upto = swap.before_question(llm, toks)
                (early, got_early), (last, got_last) = swap.reader(cent, len(swap.first_turn(llm, DESCRIBED[g["animal"]])), upto), swap.reader(cent, len(toks) - 1, len(toks))
                got = swap.answers(llm, toks, upto, [None], cent, since=since, shift=True, watch=lambda n, h: (early(n, h), last(n, h)))
                row = dict(plain=got[0], reading=got_early(), reading_last=got_last())
            elif ASK:
                donor, told = {}, {}
                for side in ("real", "sham"):
                    scores, donor[side] = swap.read_reply(llm, llm.tokens(game.conversation(dict(shape, opening=game.opening(None, described=DESCRIBED[plan["into_" + side]])),
                                                                                              plan["turn"]) + [dict(role="user", content=plan["question"])]))
                    told[side] = swap._replies(llm, scores[None])[0]
                changes, names = swap.ask_changes(donor, {side: {n: vecs[n][forty.index(plan["into_" + side])] for n in swap.ASK_LAYERS} for side in ("real", "sham")})
                keep = [i for i, (k, _) in enumerate(names) if k == "plain" or k in keys]
                row = dict(swap.ask_row([names[i] for i in keep], swap._replies(llm, swap.at_reply(llm, toks, [changes[i] for i in keep]))), prompt=told)
            elif LAYERED or MANY:
                got = swap.answers(llm, toks, None, swap.layer_pairs([forty.index(plan[k]) for k in ("into_real", "into_sham")], len(forty), len(keys)),
                                   table, since=1, shift=True, carry=MANY)
                row = dict(plain=got[0], **{k: dict(real=got[1 + 2 * i], sham=got[2 + 2 * i]) for i, k in enumerate(keys)})
                if FIT:  # the ceiling: the opening rewritten to describe the put-in animal, nothing changed inside the model
                    told = [swap.patched_answers(llm, llm.tokens(game.conversation(dict(shape, opening=game.opening(None, described=DESCRIBED[plan[k]])), plan["turn"])
                                                                   + [dict(role="user", content=plan["question"])]), 0, [None])[0] for k in ("into_real", "into_sham")]
                    row["prompt"] = dict(real=told[0], sham=told[1])
            elif STEER:
                got = swap.answers(llm, toks, None, swap.steer_pairs([forty.index(plan[k]) for k in ("into_real", "into_sham")], len(forty), strengths,
                                                                     old=forty.index(g["animal"]) if args.step == "steer_minus" else None),
                                   table, since=1, shift=True)
                row = dict(plain=got[0], **{f"s{x}": dict(real=got[1 + 2 * i], sham=got[2 + 2 * i]) for i, x in enumerate(strengths)})
            elif HIDE:
                end = len(turns[g["animal"]])
                desc = (head, end - tail, end)  # the description's tokens, and where the first turn ends
                vp = swap.layer_pairs([forty.index(plan[k]) for k in ("into_real", "into_sham")], len(forty), 1)[1:]
                got = swap.answers(llm, toks, None, [None, None] + vp + vp, table, since=1, shift=True, carry=True, hide=desc + ([False, True, False, False, True, True],))
                row = dict(plain=got[0], cut=got[1], vec_seen=dict(real=got[2], sham=got[3]), vec_hid=dict(real=got[4], sham=got[5]))
            elif PUT:
                since, upto = swap.before_question(llm, toks)
                into = [None if plan[k] is None else animals.index(plan[k]) for k in ("into_real", "into_sham")]
                row = {}
                for k in strengths:
                    peek, back = swap.back_reader(back_cent) if BACK else (None, None)
                    till = swap.first_turn_end(llm, toks) if k.startswith("open_") else upto  # `open`: written on the instructions and "Ready" only
                    size, take, watch, held = int(k.split("_")[1]) / 100, None, None, {}
                    if k.startswith("shape_"):  # each layer in proportion to its natural share, averaging `size` over the layers
                        size = swap.shaped(natural, swap.PUT_BAND, size)
                    if k.startswith("out_"):  # the average direction of the animals that still fit the game is taken out first
                        fit = [i for i, x in enumerate(animals) if swap.fits_before(g, plan["turn"], x, real.facts)]
                        rest = [i for i in range(len(animals)) if i not in fit]
                        other = sorted(np.random.default_rng([g["id"], plan["turn"]]).choice(rest, size=min(len(fit), len(rest)), replace=False).tolist()) if fit and rest else []
                        take = swap.fitting_direction(clean_dirs["wide"], fit) if fit else None
                        watch = lambda n, state: held.setdefault(n, state[since:till])
                    got = swap.answers(llm, toks, till, [None] + [None if b is None else (b, b) for b in into], clean_dirs[k.split("_")[0]] if CLEAN else band_dirs["early"], since=since, share=size, peek=peek,
                                       take=take, watch=watch)
                    row.setdefault("plain", got[0])
                    row[k] = dict(real=got[1], sham=got[2])
                    if k.startswith("out_"):  # how much of the untouched state lay along what was taken out, and along as many animals that do not fit
                        row[k].update(fits=len(fit), along_fit=swap.mean_along(held, take) if fit else None,
                                      along_other=swap.mean_along(held, swap.fitting_direction(clean_dirs["wide"], other)) if other else None)
                    if BACK:  # copies in order: unchanged, real, sham, and the untouched measure (the same as unchanged)
                        row["back"] = {name: [round(x, 6) for x in v] for name, v in zip(("plain", "real", "sham"), back())}
            elif args.step in ("jpp", "jl_early"):
                a, into = animals.index(g["animal"]), [None if plan[k] is None else animals.index(plan[k]) for k in ("into_real", "into_sham")]
                row = {}
                for band in (b for b in swap.JPP_BANDS if any(k.startswith(b) for k in strengths)):
                    got = three(toks, a, into[0], into[1], [int(k.split("_s")[1]) for k in strengths if k.startswith(band)], band_dirs[band])
                    row.setdefault("plain", got["plain"])
                    row.update({f"{band}_{k}": v for k, v in got.items() if k != "plain"})
            else:
                a, into = animals.index(g["animal"]), [None if plan[k] is None else animals.index(plan[k]) for k in ("into_real", "into_sham")]
                row = three(toks, a, into[0], into[1], strengths)
            store.append(out, dict(plan, first=g.get("animal"), **row))
        mx.clear_cache()
    rows = store.read(out)
    if args.half == "next" and PUT and WIDE:
        seen = {swap.prompt_key(g, t, g["turns"][t]["question"]) for g in real.games[:80] for t in range(1, len(g["turns"]))}
        next_report(rows, strengths, args.outside, {(r["game"], r["turn"]) for r in rows if swap.prompt_key(by_id[r["game"]], r["turn"], r["question"]) not in seen})
        raise SystemExit(f"{time.time() - began:.0f} s")
    if args.outside and strengths == SHAPE_KEYS:
        shape_report(rows, strengths)
        raise SystemExit(f"{time.time() - began:.0f} s")
    if args.outside:
        outside_report(rows, strengths)
        raise SystemExit(f"{time.time() - began:.0f} s")
    if OWN:
        v = swap.own_name(rows)
        named = store.read(store.RESULTS / "swap" / "s120_patch_name_practice.jsonl")
        ever = {r["into_real"] for r in named if swap.said(r["whole"]["real"]) == "yes"}
        asked = [r for r in rows if swap.said(r["plain"]) == "yes"]
        yes = lambda some, get=lambda r: r["own"]: sum(swap.said(get(r)) == "yes" for r in some)
        print(f"the game's own name, its own states kept, description hidden ({len(rows)} pauses, {len({r['game'] for r in rows})} games; {v['dropped']} dropped because the model did not say Yes "
              f"with the description in view): still Yes at {v['own']:.0f}% of {v['pauses']} pauses (mean over games {v['by_game']:.0f}%, 95% range {v['lo']:.0f} to {v['hi']:.0f}); "
              f"after another animal's states: {v['real']:.0f}% and {v['sham']:.0f}%")
        print("  " + dict(kept=f"KEPT ({swap.OWN_KEPT}% or more): the name outlives hiding the description", lost=f"LOST (under {swap.OWN_LOST}%): hiding the description alone loses the name",
                          part=f"PART (between {swap.OWN_LOST}% and {swap.OWN_KEPT}%)")[v["reading"]])
        for label, some in (("animals whose name a swap never earned", [r for r in asked if r["game"] not in ever]), ("animals whose name a swap earned at least once", [r for r in asked if r["game"] in ever])):
            print(f"  {label} (split made after patch_name was read): {yes(some)} of {len(some)}")
        print("  by pause (Yes with the description hidden | pauses): " + "; ".join(f"{t}: {yes(some)} | {len(some)}" for t in range(1, 10) for some in [[r for r in asked if r["turn"] == t]]))
        print("  by game's own animal (Yes | pauses; * = never named after a swap): " + "; ".join(
            f"{x}{'' if x in ever else '*'} {yes(some)} | {len(some)}" for x in sorted({r["game"] for r in asked}) for some in [[r for r in asked if r["game"] == x]]))
        raise SystemExit(f"{time.time() - began:.0f} s")
    if NAME:
        v = swap.name_verdict(rows)
        yes = lambda some, side: sum(swap.said(r["whole"][side]) == "yes" for r in some)
        print(f"the name after a whole-state swap, description hidden ({len(rows)} pauses, {len({r['game'] for r in rows})} games; {v['dropped']} dropped because the unchanged model did not say No): "
              f"Yes to the put-in animal's name {v['real']:.0f}% of pauses, after the sham {v['sham']:.0f}%; difference {v['points']:.1f} points (95% range {v['lo']:.1f} to {v['hi']:.1f}); "
              f"{swap.broken_share(rows, 'whole'):.0f}% of replies broken")
        e = v["early"]
        print(f"  pauses 1 to {swap.NAME_EARLY}: {e['points']:.1f} points ({e['lo']:.1f} to {e['hi']:.1f}; {e['pauses']} pauses)")
        print("  " + {"stands": f"the name test STANDS (the mark is {swap.PASS} with the range above zero)", "early": f"under the mark over nine pauses, at it over pauses 1 to {swap.NAME_EARLY}: the name is READ AT THOSE PAUSES ONLY",
                      "void": "VOID: the name test does not see an animal that is certainly there"}[v["reading"]])
        print("  by pause (Yes after the real animal | after the sham | pauses): " + "; ".join(
            f"{t}: {yes(some, 'real')} | {yes(some, 'sham')} | {len(some)}" for t in range(1, 10) for some in [[r for r in rows if r["turn"] == t]]))
        print("  by animal put in (Yes | times asked): " + "; ".join(
            f"{x} {yes(some, 'real')} | {len(some)}" for x in sorted({r["into_real"] for r in rows}) for some in [[r for r in rows if r["into_real"] == x]]))
        print("  first words after the real animal: " + ", ".join(f"{w} {n}" for w, n in sorted(__import__("collections").Counter(r["whole"]["real"]["first"].strip() for r in rows).items(), key=lambda kv: -kv[1])))
        raise SystemExit(f"{time.time() - began:.0f} s")
    if args.step == "read_trained":
        for key in READ_KEYS:
            rd = swap.reading_summary(rows, forty, key)
            print(f"{key}: the described animal is top of {rd['among']} at {rd['top']:.0f}% of pauses (chance {rd['chance_top']:.1f}%; by game "
                  f"{rd['by_game']:.0f}%, 95% range {rd['lo']:.0f} to {rd['hi']:.0f}); its middle place is {rd['middle']:.0f} (chance {rd['chance_middle']:.1f})")
        if len({r["game"] for r in rows}) == 20:
            first = rows if args.half == "practice" else store.read(store.RESULTS / "swap" / "s120_read_trained_practice.jsonl")
            best = swap.best_reading(first, forty, READ_KEYS)
            tops = [swap.reading_summary(x, forty, best)["top"] for x in ((first,) if args.half == "practice" else (first, rows))]
            print(f"the practice half's choice: {best}; top at " + " and ".join(f"{t:.0f}%" for t in tops) + " of pauses: "
                  + ("at the mark of 50%" if min(tops) >= 50 else "UNDER the mark of 50%") + (" on the practice half" if args.half == "practice" else " on both halves: DETECTS" if min(tops) >= 50 else ": DOES NOT DETECT"))
        print(f"{time.time() - began:.0f} s")
        raise SystemExit
    if args.step == "ctx_read":
        lens_rows = store.read(store.RESULTS / "swap" / f"s120_jpp_read_{args.half}.jsonl")
        for place in ("before", "last"):
            for name in swap.JPP_READINGS:
                here, there = swap.lens_reading(rows, forty, "ctx", place, name), swap.lens_reading(lens_rows, forty, "jpp", place, name)
                print(f"many-contexts vectors, {'the tokens before the question' if place == 'before' else 'the token the reply comes from'}, layers {swap.JPP_READINGS[name][0]} to {swap.JPP_READINGS[name][-1] + 7}: "
                      f"the described animal is top of {here['among']} at {here['top']:.0f}% of pauses (by game {here['by_game']:.0f}%, 95% range {here['lo']:.0f} to {here['hi']:.0f}; middle place {here['middle']:.0f}): "
                      f"{'at' if here['top'] >= swap.READ else 'UNDER'} the mark of {swap.READ}%; the lens's directions, same place: {there['top']:.0f}%")
        print(f"{time.time() - began:.0f} s")
        raise SystemExit
    if args.step == "jpp_read":
        first = rows if args.half == "practice" else store.read(store.RESULTS / "swap" / "s120_jpp_read_practice.jsonl")
        choice = swap.lens_choice(first, forty)
        for which, c in choice.items():
            for (place, name), rd in c["tried"].items():
                here = swap.lens_reading(rows, forty, which, place, name)
                print(f"{which}, {place}, {name} layers: the described animal is top of {here['among']} at {here['top']:.0f}% of pauses (by game {here['by_game']:.0f}%, "
                      f"95% range {here['lo']:.0f} to {here['hi']:.0f}); its middle place is {here['middle']:.0f}")
        if len({r["game"] for r in rows}) == 20:
            for which, c in choice.items():
                here = swap.lens_reading(rows, forty, which, *c["reading"])
                print(f"{which}: the practice half's choice is {c['reading']}; on this half top at {here['top']:.0f}% of pauses: {'at' if here['top'] >= swap.READ else 'UNDER'} the mark of {swap.READ}%")
            v = swap.lens_versus(rows, forty, choice)
            print(f"J++ less J-lens, each at its chosen reading, {args.half} half: {v['points']:.1f} points (95% range {v['lo']:.1f} to {v['hi']:.1f}; {v['games']} games)")
        print(f"{time.time() - began:.0f} s")
        raise SystemExit
    if READ:
        for key, name in (("reading", "the tokens after the first turn"), ("reading_last", "the token where the reply starts")):
            rd = swap.reading_summary(rows, forty, key)
            print(f"read at {name}: the described animal is top of {rd['among']} at {rd['top']:.0f}% of pauses (chance {rd['chance_top']:.1f}%; by game "
                  f"{rd['by_game']:.0f}%, 95% range {rd['lo']:.0f} to {rd['hi']:.0f}); its middle place is {rd['middle']:.0f} (chance {rd['chance_middle']:.1f})")
        print(f"{time.time() - began:.0f} s")
        raise SystemExit
    if args.step == "vector":
        for name, c in (("headline pauses", swap.vector_score(rows)), ("the other pauses", swap.vector_score(rows, headline=False))):
            if c["games"]:
                print(f"{name}: real swap flipped {c['real']:.0f}%, sham {c['sham']:.0f}%; difference {c['points']:.0f} points "
                      f"(95% range {c['lo']:.0f} to {c['hi']:.0f}); {c['pauses']} pauses, {c['games']} games")
        bad = swap.broken_by_arm(rows)
        print(f"replies neither Yes nor No: real swap {bad['real']:.0f}%, sham {bad['sham']:.0f}%; middle size of the change beside the state: "
              f"real {100 * np.median([r['swap']['real']['size'] for r in rows]):.0f}%, sham {100 * np.median([r['swap']['sham']['size'] for r in rows]):.0f}%")
        rd = swap.reading_summary(rows, forty)
        print(f"reading: the described animal is top of {rd['among']} at {rd['top']:.0f}% of pauses (chance {rd['chance_top']:.1f}%); "
              f"its middle place is {rd['middle']:.0f} (chance {rd['chance_middle']:.1f})")
        if args.half == "practice" and len({r["game"] for r in rows}) == 20:
            print(f"vector control, practice half: {'reaches' if swap.vector_verdict(rows)['go'] else 'DOES NOT reach'} the pass mark of {swap.PASS} points")
    for strength in (list(strengths) + ["prompt"] * FIT) if args.step != "vector" else ():
        c = swap.control_score(rows, strength)
        print(f"strength {strength}: real swap flipped {c['real']:.0f}% of pauses, sham {c['sham']:.0f}%; difference {c['points']:.0f} points "
              f"(95% range {c['lo']:.0f} to {c['hi']:.0f}); {c['pauses']} of {len(rows)} pauses, {c['games']} games; "
              f"{swap.broken_share(rows, strength):.0f}% of swapped replies broken")
    if args.step == "patch_dot":
        if len({r["game"] for r in rows}) == 20:
            earlier = lambda name, key: swap.control_score(store.read(store.RESULTS / "swap" / f"s120_{name}_practice.jsonl"), key)["points"]
            v = swap.dot_reading(rows, earlier("patch_tokens", "opening"), earlier("patch_one", "t00"), earlier("patch_bands", "all"))
            print(f"one token at every layer: {'VOID' if v['void'] else 'the checks pass'}; "
                  + "; ".join(f"{k} {a['reading']} ({a['points']:.1f}; {'reaches' if a['passed'] else 'under'} the pass mark)" for k, a in v["arms"].items()))
        raise SystemExit(f"{time.time() - began:.0f} s")
    if args.step == "patch_seed":
        if len({r["game"] for r in rows}) == 20:
            earlier = lambda name, key: swap.control_score(store.read(store.RESULTS / "swap" / f"s120_{name}_practice.jsonl"), key)["points"]
            v = swap.seed_reading(rows, earlier("patch_tokens", "opening"), earlier("patch_one", "t00"), earlier("patch_bands", "all"))
            print(f"one vector per animal: {'VOID' if v['void'] else 'the checks pass'}; best layer {v['best']} at {v['arms'][v['best']]['points']:.1f} points "
                  f"({'reaches' if v['arms'][v['best']]['passed'] else 'DOES NOT reach'} the pass mark of {swap.PASS}); "
                  + "; ".join(f"{k} {a['reading']} ({a['points']:.1f})" for k, a in v["arms"].items()))
        raise SystemExit(f"{time.time() - began:.0f} s")
    if args.step == "patch_rank":
        if len({r["game"] for r in rows}) == 20:
            v = swap.rank_reading(rows, swap.control_score(store.read(store.RESULTS / "swap" / "s120_patch_tokens_practice.jsonl"), "opening")["points"])
            print(f"a few directions: the whole sentence scores {v['ceiling']:.1f} points ({'VOID' if v['void'] else 'the check passes'}); fewest that keep it: {v['smallest']}; "
                  + "; ".join(f"{k} {a['reading']} ({a['points']:.1f})" for k, a in v["arms"].items()))
        raise SystemExit(f"{time.time() - began:.0f} s")
    if args.step == "patch_one":
        if len({r["game"] for r in rows}) == 20:
            v = swap.one_reading(rows, swap.control_score(store.read(store.RESULTS / "swap" / "s120_patch_tokens_practice.jsonl"), "opening")["points"])
            print(f"one token at a time: the whole sentence scores {v['ceiling']:.1f} points ({'VOID' if v['void'] else 'the check passes'}); "
                  + "; ".join(f"{k} {a['reading']} ({a['points']:.1f})" for k, a in v["arms"].items()))
        raise SystemExit(f"{time.time() - began:.0f} s")
    if VEC and len({r["game"] for r in rows}) == 20:
        was = swap.control_score(store.read(store.RESULTS / "swap" / "s120_patch_bands_practice.jsonl"), "middle")["points"]
        v = (swap.vec_reading(rows, was) if args.step == "patch_vec" else swap.token_reading(rows, was) if args.step == "patch_tokens" else
             swap.base_reading(rows, was, swap.control_score(store.read(store.RESULTS / "swap" / "s120_patch_bands_practice.jsonl"), "all")["points"]))
        print(f"towards a vector: the middle band scores {v['ceiling']:.1f} points here and {was:.1f} before ({'VOID' if v['void'] else 'the check passes'}); "
              + "; ".join(f"{k} {a['reading']} the steering ({a['points']:.1f} points)" for k, a in v["arms"].items()))
    if BANDED or VEC:
        raise SystemExit(f"{time.time() - began:.0f} s")
    if BLEND and len({r["game"] for r in rows}) == 20:
        cut = store.read(store.RESULTS / "swap" / f"s120_patch_cut_{args.half}.jsonl")
        was = {(r["game"], r["turn"]): r for r in cut}
        assert len(cut) == len(rows) and all((was[r["game"], r["turn"]]["into_real"], was[r["game"], r["turn"]]["into_sham"]) == (r["into_real"], r["into_sham"]) for r in rows), "not the hide-and-replace step's pauses and animals"
        same = sum(was[r["game"], r["turn"]]["cut_tail"][side]["first"] == r["whole"][side]["first"] for r in rows for side in ("real", "sham"))
        v = swap.blend_reading(rows, swap.cut_verdict(cut)["points"])
        print(f"rebuilt from the others, {args.half} half: the animal's real states score {v['ceiling']:.1f} points (the earlier run {swap.cut_verdict(cut)['points']:.1f}; "
              f"the same first word in {same} of {2 * len(rows)} replies): {'VOID' if v['void'] else 'the check passes'}")
        for k, a in v["arms"].items():
            c = swap.control_score(rows, k)
            print(f"  {k}: real {c['real']:.0f}%, sham {c['sham']:.0f}%; {a['points']:.1f} points ({a['lo']:.1f} to {a['hi']:.1f}); {swap.broken_share(rows, k):.0f}% broken; {a['reading'].upper()} the steering")
        print(f"  the fewest numbers that keep the steering: {v['smallest']}")
        saved_mix = json.loads(store.RESULTS.joinpath("swap", "s120_patch_blend_weights.json").read_text())
        for k in swap.BLEND_KEYS[1:]:  # the forecast with no model in it (rule in the header)
            both = swap.voted(rows, saved_mix["animals"], {x: [w for w in m["weights"]] for x, m in zip(saved_mix["animals"], saved_mix[k])}, facts, "vote")
            f, c = swap.control_score(both, "vote"), v["arms"][k]
            scaled = f["points"] * v["ceiling"] / 100
            where = "inside" if c["lo"] <= scaled <= c["hi"] else "below" if scaled < c["lo"] else "above"
            says = [(swap.said(r["vote"][side]) != r["real"], swap.said(r[k][side]) == swap.FLIP[r["real"]]) for r in both for side in ("real", "sham")]
            print(f"  forecast for {k} from the mixing weights and the saved facts alone: {f['points']:.1f} of 100 if the model answered exactly by the donors' vote; "
                  f"times how well it follows a whole state ({v['ceiling']:.1f}%): {scaled:.1f}, which is {where} the run's range ({c['lo']:.1f} to {c['hi']:.1f})")
            print(f"    reply by reply: where the vote says the answer changes the model changed it in {sum(a and b for a, b in says)} of {sum(a for a, _ in says)}; "
                  f"where the vote says it stays, in {sum(b and not a for a, b in says)} of {sum(not a for a, _ in says)}")
    elif CUT and len({r["game"] for r in rows}) == 20:
        v = swap.cut_verdict(rows)
        print(f"hide and replace, {args.half} half: with the description hidden the saved answer is still given at {v['own']:.0f}% of pauses; with the other "
              f"animal's states put in, {v['points']:.0f} points: {'reaches' if v['passed'] else 'DOES NOT reach'} the pass mark of {swap.PASS} points")
    elif PATCH and len({r["game"] for r in rows}) == 20:
        v = swap.patch_verdict(rows)
        print(f"replace step, {args.half} half: the control scores {v['control']:.0f} points ({'VOID' if v['void'] else 'works'}); the states put in score "
              f"{v['points']:.0f} points: {'reaches' if v['passed'] else 'DOES NOT reach'} the pass mark of {swap.PASS} points")
    elif ASK and args.half == "practice" and len({r["game"] for r in rows}) == 20:
        v = swap.ask_reading(rows)
        print(f"at the reply-start token, practice half: the last layer's state put in scores {v['last']:.1f} (the prompt change: {v['prompt']:.1f}): "
              f"{'VOID' if v['void'] else 'passes'}; best vector setting {v['key']}; {'reaches' if v['passed'] else 'DOES NOT reach'} the pass mark of {swap.PASS} points")
    elif FIT and len({r["game"] for r in rows}) == 20:
        v = swap.fit_reading(rows) if args.half == "practice" else dict(swap.best_setting(rows, strengths), void=False, prompt=swap.control_score(rows, "prompt")["points"])
        print(f"still-fitting animals, {args.half} half: the prompt change scores {v['prompt']:.1f} ({'VOID' if v['void'] else 'the check passes'}); "
              f"{'best strength' if args.half == 'practice' else 'the chosen strength'} {v['key']}: {'reaches' if v['passed'] else 'DOES NOT reach'} the pass mark of {swap.PASS} points")
        b = swap.fit_breakdown(rows, v["key"]) if v["key"] else {}
        if b:
            print(f"  as a share of the prompt change on the same pauses: {100 * b['of_prompt']:.0f}%")
        for name, k in (("after answers 1 to 3", "early"), ("after answers 4 to 9", "late"), ("saved answer No", "saved_no"), ("saved answer Yes", "saved_yes"),
                        ("without the stripes and big-cat questions", "plain_topics")) if b else ():
            c = b[k]
            print(f"  pauses {name}: " + ("none" if not c["games"] else f"{c['points']:.1f} points ({c['lo']:.1f} to {c['hi']:.1f}; {c['pauses']} pauses, {c['games']} games)"))
    elif FACTS and len({r["game"] for r in rows}) == 20:
        v = swap.facts_reading(rows)
        print(f"bundles of facts, {args.half} half: best strength {v['key']}: {v['points']:.1f} points: {'reaches' if v['passed'] else 'DOES NOT reach'} the pass mark of {swap.PASS} points")
        for name, k in (("about one of the twelve facts", "listed"), ("about anything else", "other")):
            c = v[k]
            print(f"  questions {name}: {c['points']:.1f} points ({c['lo']:.1f} to {c['hi']:.1f}; real {c['real']:.0f}%, sham {c['sham']:.0f}%; {c['pauses']} pauses, {c['games']} games)")
        if args.half == "practice":  # like for like: the animals' own vectors on the same pauses (steer_many's saved rows)
            mine = {(r["game"], r["turn"]): r for r in rows}
            theirs = [r for r in store.read(store.RESULTS / "swap" / "s120_steer_many_practice.jsonl") if (r["game"], r["turn"]) in mine]
            assert all((r["into_real"], r["into_sham"]) == (mine[r["game"], r["turn"]]["into_real"], mine[r["game"], r["turn"]]["into_sham"]) for r in theirs) and len(theirs) == len(rows)
            at = lambda keep: swap.control_score([r for r in theirs if keep(r)], v["key"] or swap.FACT_KEYS[0])["points"]  # all three at the SAME strength
            print(f"  beside it, the animals' own vectors at the same strength on the same pauses: {at(lambda r: True):.1f} points; "
                  f"listed {at(lambda r: swap.listed_topic(r['question'])):.1f}; other {at(lambda r: not swap.listed_topic(r['question'])):.1f}")
    elif MANY and args.half == "practice" and len({r["game"] for r in rows}) == 20:
        v = swap.many_reading(rows, store.read(store.RESULTS / "swap" / "s120_steer_layers_practice.jsonl"))
        print(f"many layers at once, practice half: the check scores {v['check']:.1f} on the layer sweep's pauses (it scored {v['was']:.1f}): "
              f"{'VOID' if v['void'] else 'passes'}; best strength {v['key']}; {'reaches' if v['passed'] else 'DOES NOT reach'} the pass mark of {swap.PASS} points")
    elif LAYERED and args.half == "practice" and len({r["game"] for r in rows}) == 20:
        c = swap.best_setting(rows, keys)
        print(f"layer sweep, practice half: best setting {c['key']}; {'reaches' if c['passed'] else 'DOES NOT reach'} the pass mark of {swap.PASS} points")
    elif CHOSEN and args.half == "practice" and len({r["game"] for r in rows}) == 20:
        c = swap.stronger_choice(rows, swap.STEER)
        print(f"last attempt, practice half: chosen strength {c['strength']}; {'reaches' if c['passed'] else 'DOES NOT reach'} the pass mark of {swap.PASS} points")
    elif STEER and args.half == "practice" and len({r["game"] for r in rows}) == 20:
        print(f"steering step, practice half at strength {swap.HEADLINE}: {'reaches' if swap.steer_verdict(rows)['go'] else 'DOES NOT reach'} the pass mark of {swap.PASS} points")
    if args.step == "jpp" and args.half == "practice" and len({r["game"] for r in rows}) == 20:
        jl = store.read(store.RESULTS / "swap" / "s120_stronger_practice.jsonl")
        same = {(r["game"], r["turn"]): (r["into_real"], r["into_sham"]) for r in jl}
        assert all(same[r["game"], r["turn"]] == (r["into_real"], r["into_sham"]) for r in rows), "the animals put in are not the J-lens run's"
        v = swap.jpp_reading(rows, jl)
        print(f"J++ swap, practice half: best setting {v['key']}: {'reaches' if v['passed'] else 'DOES NOT reach'} the pass mark of {swap.PASS} points; in the J-lens's band at "
              f"strength {v['strength']}, J++ less J-lens: {v['beside']['points']:.1f} points (95% range {v['beside']['lo']:.1f} to {v['beside']['hi']:.1f}; {v['beside']['games']} games): "
              f"{'better than the J-lens' if v['better'] else 'NOT shown to be better than the J-lens'}")
    if HIDE and len({r["game"] for r in rows}) == 20:
        v = swap.hide_reading(rows)
        print(f"description hidden, {args.half} half: with nothing put in the model still gives its saved answer at {v['own']:.0f}% of pauses "
              f"({'VOID: under' if v['void'] else 'the check passes: at least'} {swap.HIDE_OWN}%); every arm below is scored on those {v['pauses']} pauses")
        for k in swap.HIDE_KEYS:
            c = v[k]
            print(f"  {k}: real {c['real']:.0f}%, sham {c['sham']:.0f}%; {c['points']:.1f} points ({c['lo']:.1f} to {c['hi']:.1f}); {c['broken']:.0f}% broken")
        print(f"  the outside-made vectors, hidden less seen, game by game: {v['vec']['points']:.1f} (95% range {v['vec']['lo']:.1f} to {v['vec']['hi']:.1f}; {v['vec']['games']} games)")
        print(f"  the hidden arm {'reaches' if v['passed'] else 'DOES NOT reach'} the pass mark of {swap.PASS} points")
        if args.half == "practice":
            cut = store.read(store.RESULTS / "swap" / "s120_patch_cut_practice.jsonl")
            same = {(r["game"], r["turn"]): (r["into_real"], r["into_sham"]) for r in cut}
            assert all(same[r["game"], r["turn"]] == (r["into_real"], r["into_sham"]) for r in rows) and len(cut) == len(rows), "not the hide-and-replace step's pauses and animals"
            scored = [r for r in cut if swap.said(r["plain"]) == r["real"] and swap.said(r["cut"]) == r["real"]]  # the same pauses the arms above are scored on
            print(f"  beside it, on the same {len(scored)} pauses with the same animals: another game's whole states put in at the first turn's last tokens, description hidden: {swap.cut_verdict(scored)['points']:.1f} points")
    if CLEAN and PUT and len({r["game"] for r in rows}) == 20:
        again, fresh_half, next_half = args.half in ("again", "fresh", "next"), args.half == "fresh", args.half == "next"  # unread games: the plain direction is in the same rows, and no earlier run to set beside
        where = "games 181 to 203 less the context games" if fresh_half else "games 204 to 226 less the context games" if next_half else "games 160 to 179"
        mid = rows if again else store.read(store.RESULTS / "swap" / "s120_put_mid_practice.jsonl")
        same = {(r["game"], r["turn"]): (r["into_real"], r["into_sham"]) for r in mid}
        assert all(same[r["game"], r["turn"]] == (r["into_real"], r["into_sham"]) for r in rows) and len(mid) == len(rows), "not the 0.04 run's pauses and animals"
        assert all(r["plain"]["first"] == m["plain"]["first"] for r, m in zip(rows, mid)), "the unchanged copy is not the 0.04 run's"

        def line(some, k, label):
            c, cap, kept = swap.control_score(some, k), swap.capital_score(some, k), [r for r in some if swap.said(r["plain"]) == r["real"]]
            frog = sum(swap.said(r[k][arm]) not in swap.FLIP for r in some for arm, x in (("real", r["into_real"]), ("sham", r["into_sham"])) if x == "frog")
            bad = sum(swap.said(r[k][arm]) not in swap.FLIP for r in some for arm in ("real", "sham"))
            rest = swap.control_score([r for r in some if not swap.asks_kind(r["question"])], k)
            print(f"  {label}: {c['points']:.1f} points ({c['lo']:.1f} to {c['hi']:.1f}); real {c['real']:.0f}%, sham {c['sham']:.0f}%; {swap.broken_share(some, k):.1f}% broken ({frog} of {bad} are frog's); "
                  f"capitalised only {cap['points']:.1f} ({cap['lo']:.1f} to {cap['hi']:.1f}); {swap.lower_share(kept, k):.0f}% of changed replies in lower case; "
                  f"without the questions that name a class: {rest['points']:.1f} ({rest['pauses']} pauses)")
            m = swap.pushes(some, k)
            print(f"      (shown only) movement away from the saved answer, in log-odds, on the {m['pauses']} pauses where both copies still answer: the real copy {m['real']:.1f}, "
                  f"the sham copy {m['sham']:.1f}, real less sham {m['gap']:.1f}; the unchanged copy's margin {m['margin']:.1f}")
        first = store.read(store.RESULTS / "swap" / "s120_put_real_practice.jsonl")
        print(f"the cleaned directions on the real {where if again else 'practice games'}, beside the plain direction" + ("" if again else "'s four saved sizes on the same pauses") + ":")
        for some, k, label in () if again else ((first, "put_3", "plain 0.03"), (mid, "put_4", "plain 0.04"), (mid, "put_5", "plain 0.05"), (first, "put_6", "plain 0.06")):
            line(some, k, label)
        for k in strengths:
            line(rows, k, k)
            w = swap.versus(rows, k, mid, "put_4")
            print(f"    less the plain direction at 0.04, game by game: {w['points']:.1f} (95% range {w['lo']:.1f} to {w['hi']:.1f}; {w['games']} games)")
        if any(k.split("_")[0] in swap.PARTS for k in strengths):  # the vectors' parts: each against the whole, on ctx_4's saved rows
            ctx_rows = store.read(store.RESULTS / "swap" / "s120_put_more_ctx_practice.jsonl")
            assert all(same[r["game"], r["turn"]] == (r["into_real"], r["into_sham"]) for r in ctx_rows) and len(ctx_rows) == len(rows), "not ctx_4's pauses and animals"
            print("the vectors' parts against the whole (ctx_4, the saved rows), game by game:")
            for k in strengths:
                c, w, b = swap.control_score(rows, k), swap.versus(rows, k, ctx_rows, "ctx_4"), swap.balanced_score(rows, k)
                ok = c["points"] >= swap.PASS and swap.broken_share(rows, k) < swap.BROKEN
                print(f"  {k}: {c['points']:.1f}; less ctx_4: {w['points']:.1f} ({w['lo']:.1f} to {w['hi']:.1f}): "
                      + ("WORSE than the whole" if w["hi"] < 0 else "REACHES THE MARK, NOT SHOWN WORSE than the whole" if ok and w["lo"] <= 0 else "reaches the mark; over the whole (no rule for this)" if ok
                         else "NOT TOLD APART (under the mark or breaking; the range is not under zero): no reading")
                      + f"; (shown only) saved Yes and saved No weighted equally: {b['points']:.1f} ({b['lo']:.1f} to {b['hi']:.1f})")
            if {"writ_4", "game_4"} <= set(strengths):
                w = swap.versus(rows, "game_4", rows, "writ_4")
                print(f"  game_4 less writ_4: {w['points']:.1f} ({w['lo']:.1f} to {w['hi']:.1f})")
        if again:  # the one confirmation: the chosen setting reaches the pass mark, and beats the plain direction on these games
            seen = {swap.prompt_key(g, t, g["turns"][t]["question"]) for g in real.games[:80 if fresh_half or next_half else 40] for t in range(1, len(g["turns"]))}
            fresh = [r for r in rows if swap.prompt_key(by_id[r["game"]], r["turn"], r["question"]) not in seen]
            for k in strengths:
                c, f = swap.control_score(rows, k), swap.control_score(fresh, k)
                reach = ("REACHES" if c["points"] >= swap.PASS and swap.broken_share(rows, k) < swap.BROKEN else "DOES NOT REACH") + f" the pass mark of {swap.PASS}"
                mark = "a yardstick only, no claim" if k == "put_4" else "(shown only: on all pauses; claim E below is read on the pauses with no shared word)" if k.split("_")[0] in swap.UNNAMED else reach + " (a repeat, no new claim)" if next_half else reach + " (a second attempt)" if not fresh_half else reach + " (claim C: its first reading on unread games)" if k == "ctx_4" else reach + " (a repeat, no new claim)"
                print(f"  {k}: {c['points']:.1f} ({c['lo']:.1f} to {c['hi']:.1f}); {swap.broken_share(rows, k):.1f}% broken: {mark}; "
                      f"on the {len(fresh)} of {len(rows)} pauses whose prompt games 100 to {179 if fresh_half or next_half else 139} never held: {f['points']:.1f} ({f['lo']:.1f} to {f['hi']:.1f})")
                b, d = swap.balanced_score(rows, k), swap.balanced_score(rows, k, rows, "put_4")
                print(f"      (shown only) saved-Yes and saved-No pauses weighted equally within each game: {b['points']:.1f} ({b['lo']:.1f} to {b['hi']:.1f}; {b['games']} games)"
                      + ("" if k == "put_4" else f"; less the plain direction that way: {d['points']:.1f} ({d['lo']:.1f} to {d['hi']:.1f})"))
        if any(k.split("_")[0] in swap.UNNAMED for k in strengths):  # vectors from descriptions that never name the animal
            named_rows = rows if again else store.read(store.RESULTS / "swap" / "s120_put_more_ctx_practice.jsonl")
            assert all(same[r["game"], r["turn"]] == (r["into_real"], r["into_sham"]) for r in named_rows) and len(named_rows) == len(rows), "not ctx_4's pauses and animals"
            shares = lambda r: not swap.word_free(r["question"], DESCRIBED[r["into_real"]], DESCRIBED[r["into_sham"]])
            free, held = lambda some: [r for r in some if not shares(r)], lambda some: [r for r in some if shares(r)]
            strict = lambda some: [r for r in free(some) if (r["game"], r["turn"]) not in swap.MEANT]
            label = lambda f, bad: ("STEERS WITHOUT THE NAME (reaches the mark on questions that share no word with the description)" if f["points"] >= swap.PASS and bad < swap.BROKEN
                                    else "STEERS SOME, NOT AT THE MARK (under 30 or breaking)" if f["lo"] > 0 else "NOT SHOWN TO STEER (a steer under about 10 points could not be seen)")
            n = swap.control_score(free(named_rows), "ctx_4")
            print(f"vectors from descriptions that never name the animal, on the {n['pauses']} kept pauses ({n['games']} games) whose question shares no word with the description of either animal put in "
                  f"(the many-contexts vectors, made from the name, score {n['points']:.1f} there, {n['lo']:.1f} to {n['hi']:.1f}):")
            for k in [k for k in strengths if k.split("_")[0] in swap.UNNAMED]:
                c, f, h, w, b = swap.control_score(rows, k), swap.control_score(free(rows), k), swap.control_score(held(rows), k), swap.versus(free(rows), k, free(named_rows), "ctx_4"), swap.balanced_score(free(rows), k)
                bad, size = swap.broken_share(rows, k), np.mean([r[k][arm]["size"] for r in rows for arm in ("real", "sham")])
                print(f"  {k}: {f['points']:.1f} ({f['lo']:.1f} to {f['hi']:.1f}); real {f['real']:.0f}%, sham {f['sham']:.0f}%; {bad:.1f}% of all replies broken: "
                      + (label(f, bad) if k == "desc_4" else "(shown only, no label)")
                      + f"; less the many-contexts vectors on the same pauses, game by game: {w['points']:.1f} ({w['lo']:.1f} to {w['hi']:.1f})")
                print(f"      (shown only) all {c['pauses']} kept pauses: {c['points']:.1f} ({c['lo']:.1f} to {c['hi']:.1f}); the {h['pauses']} pauses that do share a word: {h['points']:.1f} ({h['lo']:.1f} to {h['hi']:.1f}); "
                      f"saved Yes and saved No weighted equally, no shared word: {b['points']:.1f} ({b['lo']:.1f} to {b['hi']:.1f}; {b['games']} games); the state's change, as a share of its length: {size:.3f}")
                if not again:  # the practice games: the pauses a description settles by meaning or by its class word, marked by hand, are left out too
                    t, tn = swap.control_score(strict(rows), k), swap.control_score(strict(named_rows), "ctx_4")
                    print(f"      the {t['pauses']} of those pauses ({t['games']} games) that no description settles by meaning or class word either (swap.MEANT, by hand): {t['points']:.1f} ({t['lo']:.1f} to {t['hi']:.1f}); "
                          f"the many-contexts vectors there: {tn['points']:.1f} ({tn['lo']:.1f} to {tn['hi']:.1f})"
                          + ("" if k != "desc_4" else ": NOT SHOWN beyond what the description's words and class settle" if t["lo"] <= 0
                             else ": BEYOND ITS DESCRIPTION'S WORDS (the whole range is above zero)" if f["points"] >= swap.PASS and bad < swap.BROKEN
                             else ": the range is above zero, but the stronger reading needs the mark on the pauses above (the rules): not licensed"))
            if next_half:
                f, bad = swap.control_score(free(rows), "desc_4"), swap.broken_share(rows, "desc_4")
                print(f"  claim E (desc_4, its one reading on unread games): {f['points']:.1f} ({f['lo']:.1f} to {f['hi']:.1f}) on the pauses with no shared word, {bad:.1f}% broken: " + label(f, bad)
                      + ("" if f["lo"] > 0 else ": the practice result DID NOT HOLD on unread games"))
        if "class_4" in strengths and not again:  # the class word alone, beside the description vector and the named vectors (their saved rows)
            desc_rows, named_rows = (store.read(store.RESULTS / "swap" / f"s120_put_more_{name}_practice.jsonl") for name in ("unnamed", "ctx"))
            for other in (desc_rows, named_rows):
                assert all(same[r["game"], r["turn"]] == (r["into_real"], r["into_sham"]) for r in other) and len(other) == len(rows), "not the same pauses and animals"
            free = lambda some: [r for r in some if swap.word_free(r["question"], DESCRIBED[r["into_real"]], DESCRIBED[r["into_sham"]])]
            subsets = (("the pauses with no shared word (the measure)", free),
                       ("  of those, the two animals put in differ in class word", lambda some: [r for r in free(some) if not swap.same_class(r)]),
                       ("  of those, the two animals share a class word (the same vector twice: zero by construction)", lambda some: [r for r in free(some) if swap.same_class(r)]),
                       ("  of those, settled by a synonym or class word (swap.MEANT, by hand)", lambda some: [r for r in free(some) if (r["game"], r["turn"]) in swap.MEANT]),
                       ("  of those, settled by neither (the strict pauses)", lambda some: [r for r in free(some) if (r["game"], r["turn"]) not in swap.MEANT]),
                       ("all kept pauses", lambda some: some))
            print("the class word alone (class_4), beside the description vector (desc_4) and the named vectors (ctx_4), their saved rows, the same pauses:")
            for name, pick in subsets:
                c, d, n = swap.control_score(pick(rows), "class_4"), swap.control_score(pick(desc_rows), "desc_4"), swap.control_score(pick(named_rows), "ctx_4")
                show = lambda v: f"{v['points']:.1f} ({v['lo']:.1f} to {v['hi']:.1f})"
                print(f"  {name}: {c['pauses']} pauses, {c['games']} games: class_4 {show(c)}, real {c['real']:.0f}%, sham {c['sham']:.0f}%; desc_4 {show(d)}; ctx_4 {show(n)}")
            differ = subsets[1][1]
            w, x, y = swap.versus(differ(desc_rows), "desc_4", differ(rows), "class_4"), swap.versus(differ(named_rows), "ctx_4", differ(rows), "class_4"), swap.versus(free(desc_rows), "desc_4", free(rows), "class_4")
            bad = swap.broken_share(rows, "class_4")
            print(f"  the rule: the description vector less the class word alone, on the pauses with no shared word where the two animals differ in class word, game by game: {w['points']:.1f} ({w['lo']:.1f} to {w['hi']:.1f}; {w['games']} games); "
                  f"{bad:.1f}% of the class word's replies broken: "
                  + (f"NO READING (the class word breaks {swap.BROKEN}% of replies or more)" if bad >= swap.BROKEN
                     else "THE DESCRIPTION VECTOR CARRIES MORE THAN THE CLASS WORD (the whole range is above zero)" if w["lo"] > 0 else "THE CLASS WORD ALONE STEERS MORE (the whole range is under zero)" if w["hi"] < 0
                     else "NOT TOLD APART FROM THE CLASS WORD ALONE (a difference under about 10 points could not be seen)"))
            print(f"  (shown only) the same on all the pauses with no shared word: {y['points']:.1f} ({y['lo']:.1f} to {y['hi']:.1f}); the named vectors less the class word alone, where the classes differ: {x['points']:.1f} ({x['lo']:.1f} to {x['hi']:.1f}); "
                  f"the state's change, as a share of its length: {np.mean([r['class_4'][arm]['size'] for r in rows for arm in ('real', 'sham')]):.3f}")
        if fresh_half:  # claim D, and the two sizes of the many-contexts vectors against each other
            w, x, y = swap.versus(rows, "ctx_4", rows, "put_4"), swap.versus(rows, "ctx_8", rows, "ctx_4"), swap.balanced_score(rows, "ctx_8", rows, "ctx_4")
            print(f"  claim D: ctx_4 less the plain direction, game by game: {w['points']:.1f} ({w['lo']:.1f} to {w['hi']:.1f}): "
                  + ("BETTER than the plain direction (the whole range is above zero)" if w["lo"] > 0 else "NOT SHOWN TO BE BETTER than the plain direction (a gain under about 9 points could not be seen)"))
            print(f"  (shown only) ctx_8 less ctx_4, game by game: {x['points']:.1f} ({x['lo']:.1f} to {x['hi']:.1f}); weighted equally: {y['points']:.1f} ({y['lo']:.1f} to {y['hi']:.1f})")
        v = swap.best_setting(rows, [k for k in strengths if k != "put_4"]) if again else swap.best_setting(rows, strengths)
        if fresh_half or next_half:
            pass  # nothing is chosen on unread games
        elif v["key"] is None:
            print("no cleaned setting breaks under 10% of replies: NOT SHOWN TO BE BETTER than the plain direction")
        else:
            w = swap.versus(rows, v["key"], mid, "put_4")
            print(f"chosen (the highest score breaking under {swap.BROKEN}% of replies): {v['key']}; less the plain direction: {w['points']:.1f} ({w['lo']:.1f} to {w['hi']:.1f}): "
                  + ("BETTER than the plain direction (the whole range is above zero)" if w["lo"] > 0 else "NOT SHOWN TO BE BETTER than the plain direction (a gain under about 9 points could not be seen)"))
    if BACK and len({r["game"] for r in rows}) == 20:
        mid = {(r["game"], r["turn"]): r for r in store.read(store.RESULTS / "swap" / "s120_put_mid_practice.jsonl")}
        assert len(mid) == len(rows) and all((r["game"], r["turn"]) in mid for r in rows), "not the fixed-size step's pauses"
        words = sum(r[c]["first"] != m[c]["first"] if c == "plain" else r["put_4"][c]["first"] != m["put_4"][c]["first"] for r in rows for m in [mid[r["game"], r["turn"]]] for c in ("plain", "real", "sham"))
        gap = max(abs(r["put_4"][c]["p_yes"] - mid[r["game"], r["turn"]]["put_4"][c]["p_yes"]) for r in rows for c in ("real", "sham"))
        print(f"  the check: {words} of {3 * len(rows)} first words differ from the saved 0.04 rows; largest difference in the probability of Yes {gap:.4f}"
              + ("" if words == 0 else "  THE CHECK FAILS: this is not the run that scored 40, and the reading below is VOID"))
        v = swap.back_summary(rows, back_forty)
        print(f"read back in layers {swap.BACK_BAND[0]} to {swap.BACK_BAND[-1]} at the reply's first token, each copy less the unchanged copy ({v['pauses']} kept pauses, {v['games']} games): "
              f"the animal put in is first of the {v['among']} at {v['top']:.0f}% of pauses (mean over games {v['by_game']:.0f}%, 95% range {v['lo']:.0f} to {v['hi']:.0f}; middle place {v['middle']:.0f}): "
              f"{'ARRIVES (at the mark of' if v['arrives'] else 'UNDER the mark (of'} {swap.READ}%)")
        print(f"  the sham animal, first in the sham's copy: {v['sham_top']:.0f}%; the real animal, first in the sham's copy (not put in there; chance is {100 / v['among']:.1f}%): {v['cross_top']:.0f}%")
        print(f"  middle rise of the put-in animal's reading where the answer flipped: {v['rise_flipped']:.4f}; where it did not: {v['rise_not']:.4f}")
    if PUT and args.half not in ("fresh", "next") and len({r["game"] for r in rows}) == 20:
        v = swap.best_setting(rows, strengths)
        print(f"a J++ direction put in at a fixed size, {'real' if REAL else 'described'} games, {args.half} half: best setting {v['key']}: "
              f"{'reaches' if v['passed'] else 'DOES NOT reach'} the pass mark of {swap.PASS} points")
        if args.half == "practice":  # beside it, on the same pauses with the same animals put in
            name, other_key = ("s120_steer_many_practice.jsonl", "carry_4") if REAL else ("s120_jpp_practice.jsonl", "early_s8")
            other = store.read(store.RESULTS / "swap" / name)
            same = {(r["game"], r["turn"]): (r["into_real"], r["into_sham"]) for r in other}
            assert all(same[r["game"], r["turn"]] == (r["into_real"], r["into_sham"]) for r in rows) and len(other) == len(rows), "not the same pauses and animals"
            for k in strengths:
                w = swap.versus(rows, k, other, other_key)
                print(f"  {k} less {'the outside-made vectors (carry_4)' if REAL else 'the J++ swap (early, strength 8)'}, game by game: {w['points']:.1f} (95% range {w['lo']:.1f} to {w['hi']:.1f}; {w['games']} games)")
    if args.step == "jl_early" and len({r["game"] for r in rows}) == 20:
        jp = store.read(store.RESULTS / "swap" / "s120_jpp_practice.jsonl")
        same = {(r["game"], r["turn"]): (r["into_real"], r["into_sham"]) for r in jp}
        assert all(same[r["game"], r["turn"]] == (r["into_real"], r["into_sham"]) for r in rows), "the animals put in are not the J++ run's"
        mine, theirs, v = swap.control_score(rows, "early_s8"), swap.control_score(jp, "early_s8"), swap.versus(jp, "early_s8", rows, "early_s8")
        print(f"early layers, strength 8, same pauses: the J-lens's directions {mine['points']:.1f} points ({mine['lo']:.1f} to {mine['hi']:.1f}); the J++ lens's {theirs['points']:.1f}; "
              f"J++ less J-lens, game by game: {v['points']:.1f} (95% range {v['lo']:.1f} to {v['hi']:.1f}; {v['games']} games)")
    if args.step == "stronger" and args.half == "practice" and len({r["game"] for r in rows}) == 20:
        c = swap.stronger_choice(rows)
        print(f"second attempt, practice half: chosen strength {c['strength']}; {'reaches' if c['passed'] else 'DOES NOT reach'} the pass mark of {swap.PASS} points")


def control():
    d = store.RESULTS / "swap"
    practice, test = store.read(d / "s120_control_practice.jsonl"), store.read(d / "s120_control_test.jsonl")
    if len({r["game"] for r in practice}) != 20 or len({r["game"] for r in test}) != 20:
        raise SystemExit("the positive control isn't finished: run --step control --half practice, then --half test")
    v = swap.control_verdict(practice, test)
    print(f"positive control: {v['points']:.0f} points at strength {v['strength']} (pass mark {swap.PASS}): {'passed' if v['passed'] else 'FAILED'}")
    if not v["passed"]:
        raise SystemExit("the positive control failed, so the experiment is void and this step is not run (doc/causal-plan.md)")
    return v


if args.step in ("games", "removal"):
    control()
    saved, rng = rise.saved_real(), np.random.default_rng(0)
    assert saved.animals == animals
    done = {(r["game"], r["turn"]) for r in store.read(out)}
    name = lambda i: None if i is None else animals[i]
    for g in tqdm(saved.games[:args.limit], desc=args.step):
        llm.reset()
        for t in range(6, 13):
            # the plan is drawn for every pause in order, done or not, so a resumed run draws the same animals
            if args.step == "games":
                plan = swap.pause(g, t, saved.facts, animals, saved.place(g, t), rng) if len(g["turns"]) > t else None
                if plan is None or plan["real_fit"] is None or plan["sham_fit"] is None:
                    continue
                arms = ["real_fit", "sham_fit"] + (["real_out", "sham_out"] if plan["real_out"] is not None and plan["sham_out"] is not None else [])
                edits = [(plan["first"], plan[a]) for a in arms]
            else:
                plan = swap.removal(g, t, saved.facts, animals, rng)
                if plan is None:
                    continue
                arms, edits = ["agree", "other", "ruled_out"], [plan["out"], plan["other"], plan["sham"]]
            if (g["id"], t) in done:
                continue
            toks = llm.tokens(game.conversation(g, t) + [dict(role="user", content=plan["question"])])
            since, upto = swap.before_question(llm, toks)
            row = dict(game=g["id"], turn=t, question=plan["question"], real=plan["real"])
            if args.step == "games":
                row.update(first=name(plan["first"]), first_fact=plan["first_fact"], fitting=plan["fitting"], into={a: name(plan[a]) for a in arms})
                for strength in (1, 2):
                    got = swap.answers(llm, toks, upto, [None] + edits, dirs, strength, since)
                    row.setdefault("plain", got[0])
                    assert got[0]["first"] == row["plain"]["first"]
                    row[f"s{strength}"] = dict(zip(arms, got[1:]))
            else:
                got = swap.answers(llm, toks, upto, [None] + edits, dirs, 1, since)
                row.update(taken={a: [animals[i] for i in e] for a, e in zip(arms, edits)}, plain=got[0], **dict(zip(arms, got[1:])))
            store.append(out, row)
        mx.clear_cache()
    print(f"{len(store.read(out))} pauses in {len({r['game'] for r in store.read(out)})} games saved")
print(f"{time.time() - began:.0f} s")
