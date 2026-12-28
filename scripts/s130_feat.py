"""A one-day try: does a published FEATURE DICTIONARY give an animal feature that both READS the described animal
and STEERS the answers, in the same layer?

Rules written 2026-12-26, about 8.50pm, before any state was read through a dictionary; corrected by a critic at
about 9pm, before any step was run. (A two-prompt timing try of the fit step had run by then: 0.94, 0.67, 0.68. No
line was moved after it.) Model: Gemma 3 27B, the 4-bit copy, on the MacBook. Dictionaries: Gemma Scope 2 (tq.feat),
the state after layers 16, 31 and 40, 65,536 features each. Layer 16 lies in the band where the many-contexts vectors
steer (8 to 23); 31 and 40 in the band where they read (24 to 55).

WHY. The user's finding of 2026-12-26: the later-layer readings are not shown causal, and the vectors that steer do
not read where they steer. Published swaps of an in-between step the prompt never names (a state worked out from a
city, swapped for another state) were done with learned features, not averaged directions. Those used features that
link layers, in groups, at several times their natural size. This is a simpler relative of that: ONE feature an
animal, in the state after ONE layer. The user: "yes let's do it".

WHAT IT COULD SHOW. In described-animal games (the model is told a description, never the name), an animal's feature
is present before the question, and taking the described animal's feature off while writing another animal's in, at
that same layer, turns the answers to the other animal's.

FOUR STEPS, each a gate for the next. Nothing reads a real game; the described games' test half is not read.

--step fit: DO THE DICTIONARIES FIT OUR COPY OF THE MODEL? They were trained on the full-precision model; ours is
  4-bit. On the 20 practice described games, each paused after answer 5 with its next question, every token but the
  first (the dictionaries were not trained on it): the state at each layer, read as features and rebuilt.
  THE RULE, a layer at a time: the rebuilt states account for 0.6 or more of the states' spread (tq.feat.explained),
  AND the middle token has no more than 4 times the number of features the dictionary was trained to use (its
  config's l0: 53 at layer 16, 60 at 31 and 40): FITS. Otherwise the layer is not used. No layer fits: the try ends;
  that says the tool does not carry over to the 4-bit copy and nothing about the model. The authors publish no
  figure for these three dictionaries to compare with (looked up 2026-12-26), so 0.6 is my own line.

--step find: EACH ANIMAL'S FEATURE, made outside every game it is used on. For each of the 40 described animals,
  the same 32 prompts that name it as the many-contexts vectors used (tq.swap.context_prompts), the tokens from its
  name to the end of the prompt: each feature's strength averaged over those tokens, then over the 32 prompts. The
  animal's feature is the ONE that most exceeds its average over the other 39 animals (tq.feat.own_features). Its
  "natural size" is its average strength over the tokens where it is present at all in those prompts.
  THE RULE, a layer at a time: at least 20 of the 40 animals have a feature at least twice as strong for them as for
  any other animal: the layer is used. Otherwise it is not. This gate is a weak one: every name is a single token, so
  a feature for the name's own token should pass at any layer. All 40 animals' features are used afterwards, selective
  or not. Shown only: animals sharing a feature, the natural sizes.

--step read: DOES THE FEATURE READ THE DESCRIBED ANIMAL? The 20 practice described games (179 pauses, drawn as the
  earlier described-game steps drew them), one untouched run a pause. On the tokens after the first turn up to the
  question's turn (the window the vectors were read on), at each layer still in: each of the 40 animals' feature,
  averaged over those tokens and divided by its natural size. A pause counts only when the described animal's
  feature is PRESENT in the window (above nought) and STRICTLY first of the 40 once each animal's average over the
  pauses is taken off (tq.feat.reading). A silent feature or a tie does not count. (Corrected by the critic: the
  vectors' scoring code gives ties to the described animal, and silent features tie at nought, so 179 silent pauses
  would have scored 100%.)
  THE RULE, read only once all 179 pauses are in: 50% of pauses or more (tq.swap.READ): THE FEATURES READ at that
  layer. Under it: they do not, and that layer is not steered. No layer reads: the try ends: this dictionary holds
  no feature, found from prompts that name the animal, that reads the described animal.
  Beside it (shown; the like-for-like for the features): the many-contexts vectors of the 40 less the 114's average,
  the same single layer and pauses, scored by the same function without the presence rule (a direction's reading
  has no nought). Shown only: the features' percent over the games whose animal has a selective feature; how often
  the described animal's feature is silent.

--step swap --layers <those that read>: DOES SWAPPING THE FEATURE TURN THE ANSWERS? The same pauses. Three kinds of
  copy: untouched; REAL (an animal of the 40 whose own fact disagrees with the saved answer); SHAM (one whose fact
  agrees). In a changed copy, after the one layer, on every token before the question's turn but the first: what the
  described animal's feature writes into the state is set to nought, and what the put-in animal's writes is set to 1
  or 4 times its natural size (tq.feat.set_to; what the dictionary cannot rebuild is left alone). That is wider than
  anything natural: a feature normally shows on a few tokens, and here it is written on all of them (as the vectors
  were). Settings: f<layer>_1, f<layer>_4.
  Score: as every steering run (tq.swap.control_score): by game, the share of kept pauses flipped by the real animal
  less the share flipped by the sham; mean over games, 95% range by resampling games.
  THE CHECK: the pauses, animals and the untouched copy's replies are those of the saved run
  s120_steer_hide_practice.jsonl. Any difference: void.
  THE RULE, f<layer>_1 (the headline), read only once every pause is in:
    30 points or more (tq.swap.PASS) with under 10% of replies broken: A FEATURE THAT READS AND STEERS IN THE SAME
      LAYER, on the practice described games.
    30 or more with 10% or more broken: STEERS BUT BREAKS REPLIES: not a pass.
    Under 30: READS AND DOES NOT STEER at this size.
  f<layer>_4 is reported beside it and decides nothing. (The critic would cut it. Kept: the published swaps use
  several times the natural size, and a nought at 1 alone would leave "not pushed hard enough" open.)
  WHAT A PASS WOULD NOT YET SHOW: (1) "found": the definition needs real games and games no attempt has read, which
  need the user's word. (2) Whether the described animal was swapped out, or a name was simply written onto every
  token: taking the described animal's feature off is never done on its own here; that control needs the user's word.

WHAT IS ALREADY KNOWN, so that a result can be told from a repeat: on these pauses the many-contexts vectors read
at 99% in layers 24 to 55 and 9.5% in layers 8 to 23; writing along the lens's later-layer directions moved answers
by 7 points at most; the early-layer lens direction at strength 8 scored 39.2; a whole-state transplant about 45.
So features reading at layers 31 and 40 would be no news by itself; the news would be a swap there that steers.

WHAT IT CANNOT SAY. One dictionary size, one feature an animal, three layers, one layer at a time. Features found
from prompts that NAME the animal are probably features of the word, and that is the likeliest reason for a
negative: a feature for an animal held in mind and never named would have to be looked for in the described games
themselves, which this try does not do. A failure does not show the model has no causal animal representation: the
animal may also be spread over several features, sit in the leftover the dictionary does not rebuild, or need
several layers at once. The description stays readable to the model, as in every earlier described-game step.

MY PREDICTIONS (Claude; the user's is asked for): the three layers fit (0.6 to 0.9). 25 to 38 of the 40 animals have
a selective feature at each layer. Reading: layer 16 under 30%; layer 31 60 to 95%; layer 40 70 to 99%. Swap at the
layers that read: under 15 points at natural size; under 30 at 4 times, with some broken replies. That is, the same
split as the vectors: reads late, does not steer there. (Written before the critic's correction to the reading
score, which can only lower the features' percent; left as written.)

THE FOLLOW-UP: ATTRIBUTES IN PLACE OF ANIMALS (rules written 2026-12-26, about 10.55pm, before any of its steps ran;
the user, going to bed: "for the next 8h please just keep the experiment going, use your judgement").

WHY. The animal features gave the vectors' split again: at layers 31 and 40 they read the described animal (59%, 55%)
and swapping them moved no answer (0.0, 0.0; 2.2 and -0.6 at 4 times, where a quarter of the state's length was
changed and not one reply broke). The user, the same evening: "there may be no single animal to find", and
Ideas.md: "a causal test would intervene on a constraint, not on an animal". The described games ask ten questions
("Is it a mammal?", "Does it have fur?"...). If what the model holds is the animal's ATTRIBUTES, a feature for the
attribute asked about should be present before the question, and setting it should turn that answer.

--step attr: AN ATTRIBUTE'S FEATURE, FOUND ON ANIMALS THAT ARE IN NO DESCRIBED GAME. The name prompts' feature
  averages (as in `find`) for the 74 one-token animals outside the 40. For each of the ten questions and each layer
  that fits: the ONE feature whose average over the animals with the attribute (the model's own fact) most exceeds
  its average over those without (tq.feat.attribute_feature). Its natural size: the average, over the 74's animals
  with the attribute where it is present, of its strength on the tokens where it is present.
  THE CHECK ON ANIMALS IT NEVER SAW (the tool's positive control; no game is read): on the 40's own name prompts,
  the chance that an animal with the attribute scores above one without (tq.feat.auc) is 0.8 or more: the question
  HAS AN ATTRIBUTE FEATURE at that layer. Otherwise the question is not used at that layer. A layer with fewer than
  five such questions is not used. No layer: the follow-up ends; what that would show is only that the ONE feature
  with the largest gap on the 74 does not carry over to the 40 (no other feature is tried). The check lets a
  feature of a neighbouring attribute through (fur and mammal go together over the animals at 0.93), so two
  questions may share what is really one feature; the sham never uses the same feature.

--step attr_read: IS THE ATTRIBUTE PRESENT BEFORE IT IS ASKED ABOUT? The 179 practice pauses, untouched, the same
  window as the animal reading (after the first turn, up to the question's turn). For each question with a feature:
  its feature's average over the window at the pause just before that question is asked, one unit a game. The
  chance that a game whose saved answer is Yes scores above one whose answer is No (tq.feat.auc), a question at a
  time, with how many games are on each side, and the average over the questions.
  NO RULE (the critic's cut): some questions have 3 or 4 games on one side and the average has no range, so this
  is a description. At layers 31 and 40 a high value would be little news: the questions were kept by a check on
  these same 40 animals' name prompts, and the animals' own features already read there. The window also holds the
  game's earlier questions and answers, and attributes go together, so a feature may be reading what the
  transcript already says.

--step attr_swap: DOES SETTING THE ATTRIBUTE TURN ITS ANSWER? The same pauses, each layer that fits and is used, one
  layer at a time, every token before the question's turn but the first (the description's tokens included).
  ON (the headline arm): the pauses whose saved answer is No. REAL: the asked attribute's feature is set to 1 or 4
  times its natural size. SHAM: ANOTHER attribute's feature is set to 1 or 4 times ITS natural size: of the
  questions with a feature at that layer for which the described animal's own fact is No, the one whose facts over
  the 114 animals go least with the asked question's (tq.feat.partner), and never the same feature.
  OFF (reported beside it; decides nothing): the pauses whose saved answer is Yes. REAL: the asked attribute's
  feature set to nought. SHAM: the same for another attribute the animal has, chosen the same way. One size only.
  A pause with no feature for its question, or no sham, is not run at that layer. Settings a<layer>_1, a<layer>_4.
  The score is the swap's (real flips less sham flips over the kept pauses, by game), on one arm at a time; the
  share of the state changed is printed for real and sham apart, since features differ in natural size.
  THE CHECK: the pauses and the untouched replies equal the saved run's. If not: void.
  THE RULE, the ON arm of a<layer>_1 (the headline), once every pause is in:
    30 points or more with under 10% of that arm's replies broken: AN ATTRIBUTE FEATURE TURNS No TO Yes at that layer.
    30 or more with 10% or more broken: STEERS BUT BREAKS REPLIES: not a pass.
    Under 30: UNDER THE MARK at this size; the score is given as it is (15 is not nothing and is not a pass).
  a<layer>_4 and the OFF arm are reported beside it and decide nothing. "Read and written in the same layer" is
  said only of a single question: its own reading value and its own flips, both printed.
  WHAT A PASS WOULD NOT SHOW: that the game holds the attribute there. The feature is found on animal NAMES, so it
  is most likely "the name of an animal of this kind"; writing it at full size on every token, the description
  among them, is close to editing the description to say so. A pass would show that the answer follows a kind
  signal smeared over the prompt. Nor: real games; unread games (the user's word).
  WHAT A FAILURE WOULD NOT SHOW: that attributes are not held. The likeliest reason for a failure is that features
  found on name prompts are features of the word, not of what is held. And nothing set through this harness has
  yet turned an answer net of the sham (the animal swap: 1 flip of 179 at layer 31, none at layer 40), so a null
  at all three layers leaves open that setting single dictionary features does nothing on this 4-bit copy.

MY PREDICTIONS (Claude; written before any step): 6 to 9 of the ten questions have a feature at each layer.
Reading: 0.55 to 0.75 at layer 16, 0.6 to 0.85 at layers 31 and 40. Swap at natural size: layer 16, 5 to 20
points; layers 31 and 40 under 10. At 4 times: layer 16, 15 to 35 with the sham flipping too. (Made for the two arms
pooled, before the critic split them; for the ON arm alone I keep the same numbers.)

ONE CONTROL AFTER THE SETTING STEP (rules written 2026-12-27, about 0.15am, after the setting step's result and
before this control ran; the user asleep, on "use your judgement").

WHAT WAS SEEN. Layer 16, the ON arm (saved No, attribute's feature set on): at natural size 10.4 (2.5 to 19.2):
UNDER THE MARK, the headline. At 4 times, which by the rule above decides nothing: 79.2 (69.2 to 88.3), real 80%,
sham 1%, no reply broken. So what follows is exploratory, and starts from a size chosen after seeing its result.

THE CRITIC'S RIVAL, named before the run: the feature is "the name of an animal of this kind", and writing it on
every token, the description's among them, "is close to editing the description to say so".

--step attr_where: THE SAME PAUSES, FEATURES, SHAMS AND SIZE (the 50 ON pauses of s130_attr_swap.jsonl, 4 times),
  written in one of three places:
    all:  every token before the question's turn but the first (the setting step again: a repeat),
    desc: only the first turn's tokens (the description and the instruction), but the first,
    rest: only the tokens after the first turn (the model's "Ready." and the earlier questions and answers),
          the description's tokens left untouched.
  THE CHECK: the untouched replies equal the saved run's, and `all` repeats the setting step's replies (real and
  sham, first word) at every pause. If not: void.
  WHAT IS READ (one score per place, as before; 30 points with under 10% of replies broken is the line):
    rest at or over the line: NOT ONLY AN EDIT OF THE DESCRIPTION: the answer turns with the description untouched.
    rest under the line and desc at or over it: THE EFFECT NEEDS THE DESCRIPTION'S TOKENS: the critic's rival stands.
    both under: it needs both places. (both over: either place is enough.)
  What `rest` passing would NOT show: that the game holds the attribute; it would still be a kind signal written
  over the transcript. `rest` has few tokens at the first pauses (turn 1: the "Ready." turn alone), so its score is
  also given for turns 1 to 3 and turns 4 to 9 apart, as a description.
  MY PREDICTION (Claude, before the run): desc 50 to 80; rest 10 to 40, higher at the later turns.


A PILOT ON REAL GAMES (rules written 2026-12-27, about 0.30am, after the where-control and before this ran).

WHAT WAS SEEN in the where-control (50 pauses, check passed): all 79.2 (69.2 to 88.3); the first turn only (the
instructions with the description, through the model's "Ready.") 75.8 (65.0 to 86.7); only the questions and answers
after it 2.9 (-5.0 to 10.8). THE EFFECT NEEDS THE DESCRIPTION'S TOKENS. (The rule above says `rest` holds the
"Ready." turn; it does not: `desc` holds it. The wording was mine and wrong; the code is as described here.)

--step attr_real: THE SAME FEATURES, SIZE AND THREE PLACES, ON THE REAL PRACTICE GAMES (100 to 119; the model was
  asked to think of an animal; nothing is described). Only the pauses whose question is, word for word, one of the
  layer-16 attribute questions and whose saved answer is No: 12 pauses of "Does it live in water?" (all at the
  second question, in 12 games) and 5 of "Does it live in Africa?". The sham: the other attribute whose facts go
  least with the asked one's (tq.feat.partner); there is no described animal to check it against. `desc` here is
  the first turn (the instructions and "Ready."), `rest` the questions and answers after it.
  NO RULE. Seventeen pauses, twelve of them one question at one place in the game: this decides nothing. It says
  whether a real-games test would be worth the user's word, and where in the prompt a real game can be moved.
  THE CHECK: the untouched reply's first word is the saved answer at every pause. If not: those pauses are
  reported and left out.
  MY PREDICTION (Claude, before the run): water, all places: 9 to 12 of 12 turn to Yes; first turn only: 6 to 12;
  rest only: 0 to 4. Africa: 0 to 2 of 5 anywhere.


THE REAL PRACTICE GAMES, PROPERLY (rules written 2026-12-27, about 0.40am, after the pilot and before this ran).

WHAT THE PILOT SHOWED (s130_attr_real.jsonl; NOT a result): 12 of its 17 pauses (every "Does it live in water?",
all at the second question) do not replay as saved, as in every earlier run on these games, and are left out. The
5 left are all "Does it live in Africa?": written everywhere, 5 of 5 turn to Yes (sham 0); on the first turn only
(the instructions), 0 of 5; on the questions and answers after it only, 5 of 5. The reverse of the described games.
My prediction (water 9 to 12 of 12) could not be tested; "mostly through the first turn" was wrong on these 5.

--step attr_games: THE REAL PRACTICE GAMES' OWN QUESTIONS. Games 100 to 119, the pauses every earlier attempt used
  (after answers 1 to 9; results/swap/s120_steer_many_practice.jsonl), those whose saved answer is No and whose
  untouched reply was No. For each of their questions, a feature found exactly as in `attr` (layer 16; chosen on
  the 74 animals outside the 40 from the model's own saved facts for that question; kept only if on the 40's name
  prompts an animal with the attribute scores above one without at 0.8 or more; a question with fewer than three
  of the 74 on either side is not tried). Size 4 times natural, fixed from the described games. REAL: the asked
  question's feature set on. SHAM: the feature of another kept question, the one whose facts over the 114 animals
  go least with the asked question's, never the same feature. The three places as in `attr_where`; here `desc` is
  the first turn (the instructions and "Ready."; nothing is described) and `rest` the game's questions and answers.
  THE CHECK: the untouched reply's first word equals the saved run's at every pause. If not: void.
  THE RULE (`all`), if 20 pauses or more have a feature (fewer: a pilot, no rule):
    30 points or more with under 10% of replies broken: AN ATTRIBUTE FEATURE TURNS No TO Yes IN REAL PRACTICE GAMES.
    30 or more with 10% or more broken: STEERS BUT BREAKS REPLIES: not a pass.
    Under 30: UNDER THE MARK.
  WHERE (a description beside it, the same line of 30 and 10%): `rest` over and `desc` under: THROUGH THE GAME'S OWN
  TURNS, NOT THE INSTRUCTIONS; `desc` over and `rest` under: THROUGH THE INSTRUCTIONS; both over: EITHER; both under: BOTH NEEDED.
  WHAT A PASS WOULD NOT SHOW: unread games (the user's word); that the game holds the attribute at layer 16 before
  the write (in the described games the features did not read: 0.64, and "can fly" was silent); that this is more
  than a kind-of-animal signal written over the transcript the model answers from. The 4 times size was chosen on
  the described games after seeing its result; these games did not choose it.
  MY PREDICTION (Claude, before the run): 25 to 45 of the 61 pauses have a feature. `all` 50 to 90; `rest` within
  15 points of `all`; `desc` under 15.


THE CONFIRMATION ON THE OTHER HALF OF THE DESCRIBED GAMES (rules written 2026-12-27, about 8am, on the user's word:
"Run the confirmation"; committed before any game of that half is read by this try).

WHY. Everything above about attributes was seen on the 20 practice games, and the size (4 times natural) was chosen
after seeing its result there. The other half (results/jlens/s95_test.jsonl: 20 other animals, the same ten
questions) has not been read by the feature try. (Earlier attempts with other methods read it; its animals' NAME
prompts were among the 40 that the feature check used. No game of it chose a feature, a sham or the size.)

--step attr_confirm: NOTHING IS CHOSEN HERE. Layer 16, the features and natural sizes of s130_attr.jsonl as they
  stand, 4 times natural size, the sham chosen by the setting step's rule (the function is shared), the three places
  of `attr_where` (the same function). The pauses: the other half's, drawn as the practice half's were, whose saved
  answer is No and whose question has a layer-16 feature (60 by count from the saved games, before any run; a
  pause with no sham open is not run). The score is the swap's, by game.
  THE CHECKS: (1) before any game is run, the shared sham chooser gives back the practice run's sham at every ON row
  of s130_attr_swap.jsonl; (2) the pauses and the untouched replies equal the saved run's on this half
  (results/swap/s120_control_test.jsonl). Either fails: void, nothing is read.
  THE RULE (`all`: written on every token before the question's turn but the first), read once, every pause in
  and both checks passed (until then no score is printed, a `--limit` try included):
    30 points or more with under 10% of replies broken: CONFIRMED: at 4 times natural size the five layer-16
      features kept turn No to Yes on described games that did not choose the size.
    30 or more with 10% or more broken: STEERS BUT BREAKS REPLIES: not confirmed.
    Under 30: NOT CONFIRMED on this half. Reported as it is; this run cannot say why (the size chosen on the other
      games, those 20 animals, or the mix of questions, which differs: bigger than a person 15 pauses here, 8 there).
  WHERE (read only if `all` is over the line; the same line): `desc` at or over and `rest` under: THE EFFECT NEEDS
    THE DESCRIPTION'S TOKENS, again. `rest` at or over: ON THIS HALF THE ANSWER TURNS WITH THE DESCRIPTION
    UNTOUCHED: the practice half's reading does not carry over. Both under: it needs both places.
  WHAT A CONFIRMATION WOULD NOT SHOW: anything new about what the game holds; nor that 79.2 is the size of the
  effect: that number was selected, and the number that stands is this half's own, with its range. The range
  resamples 20 games over the same five features (the tail question has 2 pauses), so this says something of
  described animals, not of attributes at large; and the animals' NAME prompts were in the feature check, so it is
  other games of vetted animals. The reading on the practice half stands as it was: the features do not read the
  game (0.64), natural size is under the mark, and the effect is an edit of the description. Real games are not
  touched. This half is now spent for this method.
  (Corrected by a critic before the commit and before any run: no score printed until the run is whole and checked;
  WHERE read only on a pass; the wording of the three outcomes; the turn-by-turn split cut.)
  MY PREDICTION (Claude, before the run): `all` 60 to 85; `desc` within 15 points of `all`; `rest` under 15.


THE ATTRIBUTE FEATURES ON 40 MORE UNDESCRIBED GAMES (rules written 2026-12-27, about 9.15am, on the user's word:
"Let's focus on undescribed games and test our best methods here", then "Run it" to my question naming games 181 to
226; committed before any of these games is run with a feature).

WHY. On undescribed games the per-animal vectors are tested (43 to 48 points; split this morning: real flips 59%
where the game's earlier answers allow the flipped answer, 38% where they rule it out: results/swap/s121_open.md).
The attribute features have only the 18-pause pilot above (10 of 18 turned; all from three features).

--step attr_games --more: `attr_games` AS IT STANDS, ON THE 40 REAL GAMES THE VECTORS WERE SCORED ON (the fresh
  games and the once-read games, 181 to 226 less the vectors' context games; read before by the vector runs, never
  with a feature). The pauses: those of the vectors' saved runs (s120_put_more_fresh_fresh.jsonl,
  s120_put_more_wide40_next.jsonl) whose saved answer is No and whose untouched reply was No: 109 by count, before
  any run. Features for these games' own questions are chosen exactly as before (layer 16; on the 74 animals
  outside the 40, from the model's facts and name prompts; kept at 0.8 or more on the 40's name prompts): no game
  chooses anything. 4 times natural size, the same sham rule, the same three places. Only No to Yes is tried.
  THE CHECK: the untouched reply's first word equals the saved run's at every pause. If not: void. No score is
  printed until every pause is in and the check has passed (a `--limit` try prints the check alone).
  WHAT IS READ (written everywhere before the question), if 20 pauses or more have a feature (fewer: a pilot):
    30 points or more with under 10% of replies broken: THE ATTRIBUTE FEATURES TURN No TO Yes IN UNDESCRIBED GAMES.
    30 or more with 10% or more broken: STEERS BUT BREAKS REPLIES. Under 30: UNDER THE MARK.
  THE USER'S QUESTION ("flip reliably to answers which are compatible with the previous text"), by the same groups
  as this morning's split (tq.swap.open_group; there is no animal put in, so: `allowed` = some animal that fits the
  game so far has a Yes on the question; `ruled out` = animals fit and none has; `nothing fits` shown apart):
    RELIABLE WHERE ALLOWED: `allowed` has 15 kept pauses or more, the asked feature flips 80% or more of them and
      the sham 10% or fewer. Otherwise NOT RELIABLE EVEN WHERE ALLOWED (under 15 pauses: not read).
    THE EARLIER ANSWERS COMPETE: both groups have 15 kept pauses in 10 games, and `allowed` less `ruled out`, game
      by game, is 15 points or more with its range above nought. Range includes nought: NO SIGN. Otherwise: A
      SMALL DIFFERENCE. (Groups smaller than that: counts only, nothing read.)
  BESIDE IT, deciding nothing: the vectors on the very same pauses (tq.swap.versus), with the range; where it is
  written (the instructions, or the game's own turns); the flips feature by feature, since in the pilot three
  features made every flip, which is a rival to any reading of the groups.
  WHAT A PASS WOULD NOT SHOW: that the game holds the attribute (the features did not read described games); that
  it works on untouched games (227 to 263 stay unread) or from Yes to No; that 4 times is a natural size.
  MY PREDICTION (Claude, before the run): 28 to 40 pauses have a feature. Everywhere 40 to 65. Allowed: real flips
  65 to 85%; ruled out: under 30%. Within 15 points of the vectors on the same pauses.


`--limit N` does the first N units only, to time it, and writes s130_<step>_try.jsonl.
Writes results/feat/s130_<step>.jsonl (find also keeps one file an animal in results/feat/s130_find/, not tracked,
remade from the model and the dictionaries). Resumable.
"""
import argparse
import time

import mlx.core as mx
import numpy as np
from tqdm import tqdm

from tq import feat, game, lens, models, rise, store, swap
from tq.animals import ANIMALS
from tq.described import DESCRIBED
from tq.llm import ANSWERER, LLM

models.only_27b()
LAYERS = sorted(feat.DICTS)
FIT, CROWD = 0.6, 4  # fit: the share of the spread rebuilt, and how many times the trained number of features is too many
ENOUGH = 20  # find: animals of the 40 with a selective feature for a layer to be used
SIZES = (1, 4)  # swap: times the natural size
ATTR_OK, ATTR_ENOUGH = 0.8, 5  # attr: the chance a held-out animal with the attribute scores above one without; questions a layer needs
p = argparse.ArgumentParser()
p.add_argument("--step", choices=["fit", "find", "read", "swap", "attr", "attr_read", "attr_swap", "attr_where", "attr_real", "attr_games", "attr_confirm"], required=True)
p.add_argument("--layers")  # swap: e.g. 31,40
p.add_argument("--limit", type=int)
p.add_argument("--more", action="store_true")  # attr_games: the 40 real games the vectors were scored on
args = p.parse_args()
OUT = store.RESULTS / "feat"
OUT.mkdir(exist_ok=True)
out = OUT / f"s130_{args.step}{'_try' * bool(args.limit)}.jsonl"
began = time.time()
llm = LLM(*ANSWERER)
animals = lens.single_token(llm, ANIMALS)
forty = [x for x in animals if x in DESCRIBED]
assert len(animals) == 114 and len(forty) == 40


def described_games(half="s95_trial_shuffled"):
    """One half's described games (the practice half unless told), their pauses (drawn as the earlier described-game
    steps drew them), and each game in the shape tq.game.conversation takes."""
    saved = store.read(store.RESULTS / "jlens" / f"{half}.jsonl")
    facts = {r["animal"]: r["questions"] for r in store.read(store.RESULTS / "rise" / "s110_facts_described.jsonl")}
    assert set(facts) == set(animals) and len(saved) == 20
    plans = swap.described_pauses(saved, facts, animals, np.array([x in DESCRIBED for x in animals]))
    plans = [x for x in plans if x["into_real"] and x["into_sham"]]
    shape = {g["animal"]: dict(opening=game.opening(None, described=DESCRIBED[g["animal"]]), ready=g["said"][0],
                               turns=[dict(question=q, reply=r) for q, r in zip(g["asked"], g["said"][1:], strict=True)]) for g in saved}
    return saved, plans, shape


def paused(shape, turn, question):
    return llm.tokens(game.conversation(shape, turn) + [dict(role="user", content=question)])


def fit_verdict(rows):
    return {r["layer"]: bool(r["explained"] >= FIT and r["present_middle"] <= CROWD * r["trained"]) for r in rows}


def found():
    """{layer: [each of the 40's {feature, natural, selective, ...}]} from the saved find step; and which layers have enough."""
    rows = store.read(OUT / "s130_find.jsonl")
    by = {n: [next(r for r in rows if r["layer"] == n and r["animal"] == x) for x in forty] for n in LAYERS if any(r["layer"] == n for r in rows)}
    return by, {n: sum(r["selective"] for r in v) >= ENOUGH for n, v in by.items()}


def name_tallies(names, keep, layers):
    """For each of `names`, one file in `keep` (skipped if there): each feature's average strength over the tokens from
    the animal's name to the end of the prompt, then over its 32 name prompts (mean_<layer>), and its natural size
    (natural_<layer>: tq.feat.natural). The prompts and the place the name starts are the many-contexts vectors'."""
    games = [g for g in rise.saved_real().games if g["id"] in swap.CONTEXT_GAMES]
    assert len(games) == len(swap.CONTEXT_GAMES)
    prompts = {x: [llm.tokens(m) for m in swap.context_prompts(x, games)] for x in animals}
    starts = swap.context_starts(prompts)
    assert starts == swap.context_starts({x: prompts[x] for x in forty}), "with more animals the averaging no longer starts where it did for the 40"
    keep.mkdir(exist_ok=True)
    if all((keep / f"{x}.npz").exists() for x in names):
        return
    dicts = {n: feat.load(n) for n in layers}
    for x in tqdm(names, desc="each animal's name prompts"):
        if (keep / f"{x}.npz").exists():
            continue
        tallies = {n: [] for n in layers}
        for c, t in enumerate(prompts[x]):
            got = lens.states(llm, t, layers, every=True)
            for n in layers:
                tallies[n].append(feat.tally(feat.features(dicts[n], got[n][starts[c]:])))
        np.savez(keep / f"{x}.npz", **{f"mean_{n}": np.mean([t["mean"] for t in tallies[n]], axis=0).astype(np.float32) for n in layers},
                 **{f"natural_{n}": feat.natural(tallies[n]).astype(np.float32) for n in layers})
        mx.clear_cache()


def attr_facts():
    """The model's own facts on the described games' ten questions, for all 114 animals; and the questions in a fixed order."""
    facts = {r["animal"]: r["questions"] for r in store.read(store.RESULTS / "rise" / "s110_facts_described.jsonl")}
    return facts, sorted(facts[forty[0]])


def attrs():
    """{layer: {question: its saved attribute feature}} and, for each layer used, the questions that have one."""
    rows = store.read(OUT / "s130_attr.jsonl")
    by = {n: {r["question"]: r for r in rows if r["layer"] == n} for n in sorted({r["layer"] for r in rows})}
    ok = {n: [q for q, r in v.items() if r["passes"]] for n, v in by.items()}
    return by, {n: v for n, v in ok.items() if len(v) >= ATTR_ENOUGH}


if args.step == "fit":
    saved, plans, shape = described_games()
    prompts = [paused(shape[g["animal"]], 5, g["asked"][5]) for g in saved[:args.limit]]
    states = {n: [] for n in LAYERS}
    for t in tqdm(prompts, desc="fit: states"):
        got = lens.states(llm, t, LAYERS, every=True)
        for n in LAYERS:
            states[n].append(got[n][1:])
        mx.eval(states)
    rows = []
    for n in LAYERS:
        d, h = feat.load(n), mx.concatenate(states[n])
        acts = feat.features(d, h)
        back = feat.rebuilt(d, acts)
        rows.append(dict(layer=n, tokens=int(h.shape[0]), prompts=len(prompts), explained=feat.explained(h, back),
                         left_over=float((mx.linalg.norm(h - back, axis=-1) / mx.linalg.norm(h, axis=-1)).mean().item()),
                         present_middle=float(np.median(np.array((acts > 0).sum(axis=-1)))), trained=feat.trained(n)))
        del d, acts, back
        mx.clear_cache()
    out.unlink(missing_ok=True)
    for r in rows:
        store.append(out, r)
    ok = fit_verdict(rows)
    for r in rows:
        print(f"layer {r['layer']}: the rebuilt states account for {r['explained']:.3f} of the spread over {r['tokens']} tokens of {r['prompts']} prompts "
              f"(left over, as a share of the state's length: {r['left_over']:.3f}); features present on the middle token: "
              f"{r['present_middle']:.0f} (trained to use {r['trained']}): " + ("FITS" if ok[r["layer"]] else "DOES NOT FIT: the layer is not used"), flush=True)
    if not any(ok.values()):
        print("THE RULE: no layer fits: the try ends here", flush=True)
    raise SystemExit(f"{time.time() - began:.0f} s")

if args.step == "find":
    fits = fit_verdict(store.read(OUT / "s130_fit.jsonl"))
    layers = [n for n in LAYERS if fits.get(n)]
    assert layers, "no layer fits (run --step fit): nothing to find"
    todo = forty[:args.limit] if args.limit else forty
    keep = OUT / ("s130_find_try" if args.limit else "s130_find")
    name_tallies(todo, keep, layers)
    kept = {x: np.load(keep / f"{x}.npz") for x in todo}
    out.unlink(missing_ok=True)
    for n in layers:
        acts = np.stack([kept[x][f"mean_{n}"] for x in todo])
        own = feat.own_features(acts)
        for i, (x, o) in enumerate(zip(todo, own)):
            store.append(out, dict(layer=n, animal=x, **dict(o, next_animal=todo[o["next_animal"]]), natural=float(kept[x][f"natural_{n}"][o["feature"]]),
                                   top5=[int(f) for f in np.argsort(-(acts[i] - np.delete(acts, i, axis=0).mean(axis=0)))[:5]]))
        shared = len(own) - len({o["feature"] for o in own})
        weak = [f"{x} ({todo[o['next_animal']]} {o['next']:.0f} against its own {o['own']:.0f})" for x, o in zip(todo, own) if not o["selective"]]
        nat = [float(kept[x][f"natural_{n}"][o["feature"]]) for x, o in zip(todo, own)]
        n_sel = sum(o["selective"] for o in own)
        print(f"layer {n}: {n_sel} of {len(todo)} animals have a feature at least {feat.SELECTIVE} times as strong for them as for any other animal: "
              + ("a try: no rule" if args.limit else "USED" if n_sel >= ENOUGH else "NOT USED") + f"; animals sharing a feature with another: {shared}; natural size: middle {np.median(nat):.0f} "
              f"(least {min(nat):.0f}, most {max(nat):.0f}); not selective: " + ("; ".join(weak) or "none"), flush=True)
    raise SystemExit(f"{time.time() - began:.0f} s")

if args.step == "attr":
    fits = fit_verdict(store.read(OUT / "s130_fit.jsonl"))
    layers = [n for n in LAYERS if fits.get(n)]
    rest, keep = [x for x in animals if x not in DESCRIBED], OUT / "s130_find"
    assert len(rest) == 74 and all((keep / f"{x}.npz").exists() for x in forty), "run --step find first"
    name_tallies(rest[:args.limit] if args.limit else rest, keep, layers)
    if args.limit:
        raise SystemExit(f"{time.time() - began:.0f} s (timing only: nothing is chosen)")
    facts, questions = attr_facts()
    has = lambda names, q: np.array([facts[x][q]["answer"] == "yes" for x in names])
    kept = {x: np.load(keep / f"{x}.npz") for x in animals}
    out.unlink(missing_ok=True)
    for n in layers:
        a74, a40 = (np.stack([kept[x][f"mean_{n}"] for x in names]) for names in (rest, forty))
        for q in questions:
            got, y = feat.attribute_feature(a74, has(rest, q)), has(forty, q)
            f = got["feature"]
            sizes = [float(kept[x][f"natural_{n}"][f]) for x, h in zip(rest, has(rest, q)) if h and kept[x][f"natural_{n}"][f] > 0]
            auc = feat.auc(a40[y, f], a40[~y, f])
            store.append(out, dict(layer=n, question=q, **got, natural=float(np.mean(sizes)) if sizes else 0.0, present_in=len(sizes), with_it=int(has(rest, q).sum()),
                                   auc=auc, passes=bool(auc >= ATTR_OK and sizes)))
    by, ok = attrs()
    for n in layers:
        print(f"layer {n}: {sum(r['passes'] for r in by[n].values())} of {len(questions)} questions have an attribute feature that carries over to the 40 ("
              + ("USED" if n in ok else "NOT USED") + "): " + "; ".join(f"{q} {r['auc']:.2f}{'' if r['passes'] else ' (not used)'} [feature {r['feature']}, natural size {r['natural']:.0f}]" for q, r in by[n].items()), flush=True)
    if not ok:
        print("THE RULE: no layer has five questions whose top feature carries over to the 40: the follow-up ends here", flush=True)
    raise SystemExit(f"{time.time() - began:.0f} s")

if args.step in ("attr_read", "attr_swap", "attr_where", "attr_real", "attr_confirm"):
    A, ok = attrs()
    fits = fit_verdict(store.read(OUT / "s130_fit.jsonl"))
    layers = [n for n in LAYERS if fits.get(n) and n in ok]
    assert layers, "no layer has attribute features: nothing to read or set"
    facts, questions = attr_facts()
    saved, plans, shape = described_games("s95_test") if args.step == "attr_confirm" else described_games()
    done = {(r["game"], r["turn"]) for r in store.read(out)}
    small = {n: feat.narrow(feat.load(n), [A[n][q]["feature"] for q in questions]) for n in layers}
    mx.eval(small)
    mx.clear_cache()
    corr = np.corrcoef(np.array([[1.0 if facts[x][q]["answer"] == "yes" else -1.0 for x in animals] for q in questions]))

    def sham_of(n, animal, question, on):
        """The sham's place among the questions (None if none): of the questions with a feature at layer n for which
        the animal's own fact is No (on) or Yes (off), and never the asked question's feature, the one whose facts
        over the 114 animals go least with the asked question's."""
        if question not in ok[n]:
            return None
        open_to = [questions.index(c) for c in ok[n] if (facts[animal][c]["answer"] == "no") == on and A[n][c]["feature"] != A[n][question]["feature"]]
        return feat.partner(questions.index(question), open_to, corr)

if args.step == "attr_read":
    first = {x: len(swap.first_turn(llm, DESCRIBED[x])) for x in shape}
    for g in tqdm(saved[:args.limit], desc="attr_read"):
        for plan in (x for x in plans if x["game"] == g["animal"] and (x["game"], x["turn"]) not in done):
            toks = paused(shape[g["animal"]], plan["turn"], plan["question"])
            upto = swap.before_question(llm, toks)[1]
            got, row = lens.states(llm, toks, layers, every=True), dict(plan)
            for n in layers:
                row[f"attr_{n}"] = [round(v, 3) for v in feat.features(small[n], got[n][first[g["animal"]]:upto]).mean(axis=0).tolist()]
            store.append(out, row)
    rows = store.read(out)
    whole = len(rows) == len(plans) and not args.limit
    for n in layers:
        each = {}
        for q in ok[n]:
            at = [(r[f"attr_{n}"][questions.index(q)], r["real"]) for r in rows if r["question"] == q]
            each[q] = (feat.auc([v for v, a in at if a == "yes"], [v for v, a in at if a == "no"]), len(at), sum(a == "yes" for _, a in at))
        got = [a for a, _, _ in each.values() if a is not None]
        mean = float(np.mean(got)) if got else float("nan")
        print(f"layer {n}: the asked attribute's feature, before it is asked: the chance a Yes game scores above a No game, averaged over {len(got)} questions: {mean:.2f}"
              + ("" if whole else " (unfinished)") + " [a description: no rule]: "
              + "; ".join(f"{q} {'none' if a is None else f'{a:.2f}'} ({y} Yes, {k - y} No games)" for q, (a, k, y) in each.items()), flush=True)
    raise SystemExit(f"{time.time() - began:.0f} s")

if args.step == "attr_swap":
    keys = [f"a{n}_{k}" for n in layers for k in SIZES]
    for g in tqdm(saved[:args.limit], desc="attr_swap"):
        llm.reset()
        for plan in (x for x in plans if x["game"] == g["animal"] and (x["game"], x["turn"]) not in done):
            toks = paused(shape[g["animal"]], plan["turn"], plan["question"])
            since, upto = swap.before_question(llm, toks)
            qi, on, row = questions.index(plan["question"]), plan["real"] == "no", dict(plan)
            for n in layers:
                si = sham_of(n, g["animal"], plan["question"], on)
                if si is None:  # no feature for this question at this layer, or no other attribute open to the same change
                    continue
                sizes = SIZES if on else SIZES[:1]  # set to nought is the same at every size
                value = lambda i, k: k * A[n][questions[i]]["natural"] if on else 0.0
                got = feat.answers(llm, toks, n, small[n], feat.targets(len(questions), [None] + [{i: value(i, k)} for k in sizes for i in (qi, si)]), upto, since)
                row.setdefault("plain", got[0])
                assert got[0]["first"] == row["plain"]["first"]
                row[f"sham_{n}"], row[f"features_{n}"] = questions[si], [A[n][questions[i]]["feature"] for i in (qi, si)]
                for j, k in enumerate(sizes):
                    row[f"a{n}_{k}"] = dict(real=got[1 + 2 * j], sham=got[2 + 2 * j])
            if "plain" in row:
                store.append(out, row)
    rows = store.read(out)
    old = {(r["game"], r["turn"]): r for r in store.read(store.RESULTS / "swap" / "s120_steer_hide_practice.jsonl")}
    same = sum((r["game"], r["turn"]) in old and all(old[r["game"], r["turn"]][k] == r[k] for k in ("question", "real"))
               and swap.said(old[r["game"], r["turn"]]["plain"]) == swap.said(r["plain"]) for r in rows)
    whole = not args.limit  # every pause has by now been run or found to have nothing to run
    print(f"THE CHECK (the pauses and the untouched replies of the saved run): {same} of {len(rows)} pauses the same: "
          + ("PASSES" if same == len(rows) else "FAILS: void, no rule is read") + f"; pauses run at no layer: {len(plans) - len(rows)} of {len(plans)}", flush=True)
    for k in keys:
        for arm, answer in (("ON (saved No; the headline arm)", "no"), ("OFF (saved Yes; decides nothing)", "yes")):
            mine = [r for r in rows if k in r and r["real"] == answer]
            if not mine:
                continue
            s, bad = swap.control_score(mine, k), swap.broken_share(mine, k)
            size = {c: float(np.mean([r[k][c]["size"] for r in mine])) for c in ("real", "sham")}
            line = (f"{k} {arm}: {s['points']:.1f} ({s['lo']:.1f} to {s['hi']:.1f}; {s['pauses']} kept pauses of {len(mine)} run, {s['games']} games); real {s['real']:.0f}%, sham {s['sham']:.0f}%; "
                    f"{bad:.1f}% of replies broken; the state's change, as a share of its length: real {size['real']:.3f}, sham {size['sham']:.3f}")
            if k.endswith("_1") and answer == "no" and whole and same == len(rows):
                line += ": " + ("UNDER THE MARK at this size" if s["points"] < swap.PASS else "STEERS BUT BREAKS REPLIES: not a pass" if bad >= swap.BROKEN
                                else "AN ATTRIBUTE FEATURE TURNS No TO Yes at this layer (practice described games)")
            print(line, flush=True)
            kept = [r for r in mine if swap.said(r["plain"]) == r["real"]]
            print("    by question (real flips, sham flips, kept pauses): " + "; ".join(
                f"{q} {sum(swap.flipped(swap.said(r[k]['real']), r['real']) for r in kept if r['question'] == q)}, "
                f"{sum(swap.flipped(swap.said(r[k]['sham']), r['real']) for r in kept if r['question'] == q)}, {sum(r['question'] == q for r in kept)}"
                for q in questions if any(r["question"] == q for r in kept)), flush=True)
    if not whole:
        print("unfinished: no rule is read off a part of the pauses", flush=True)
    raise SystemExit(f"{time.time() - began:.0f} s")

PLACES = ("all", "desc", "rest")


def placed(row, toks, first, qi, si, n=16, k=4, slim=None, naturals=None):
    """`row` with the plain reply and, for each of PLACES, the replies with question qi's feature (real) and question
    si's (sham) set to k times natural size after layer n: on every token before the question's turn but the first
    (all), on the first turn's tokens only (desc; `first` is where it ends), on the tokens after it only (rest).
    `slim`, `naturals`: the dictionary cut to the questions' features and their natural sizes (the described games' if not given)."""
    slim = small[n] if slim is None else slim
    naturals = [A[n][q]["natural"] for q in questions] if naturals is None else naturals
    since, upto = swap.before_question(llm, toks)
    targets = feat.targets(len(naturals), [None] + [{i: k * naturals[i]} for i in (qi, si)])
    row["tokens"] = dict(desc=first - since, rest=upto - first)
    for place, (lo, hi) in zip(PLACES, ((since, upto), (since, first), (first, upto))):
        got = feat.answers(llm, toks, n, slim, targets, hi, lo)
        row.setdefault("plain", got[0])
        assert got[0]["first"] == row["plain"]["first"]
        row[f"w{n}_{place}"] = dict(real=got[1], sham=got[2])
    return row


def placed_report(rows, n=16, splits=()):
    for place in PLACES:
        key = f"w{n}_{place}"
        for name, mine in (("", rows),) + tuple(splits):
            if not mine:
                continue
            s, bad = swap.control_score(mine, key), swap.broken_share(mine, key)
            size = {c: float(np.mean([r[key][c]["size"] for r in mine])) for c in ("real", "sham")}
            kept = [r for r in mine if swap.said(r["plain"]) == r["real"]]
            flips = {c: sum(swap.flipped(swap.said(r[key][c]), r["real"]) for r in kept) for c in ("real", "sham")}
            print(("    " + name if name else key) + f": {s['points']:.1f} ({s['lo']:.1f} to {s['hi']:.1f}; {s['pauses']} kept pauses of {len(mine)} run, {s['games']} games); real {flips['real']}, sham {flips['sham']} of {len(kept)}; "
                  f"{bad:.1f}% of replies broken; the state's change, as a share of its length: real {size['real']:.3f}, sham {size['sham']:.3f}"
                  + (f"; tokens written, middle pause: {int(np.median([r['tokens'][place] if place != 'all' else r['tokens']['desc'] + r['tokens']['rest'] for r in mine]))}" if not name else ""), flush=True)


if args.step == "attr_confirm":
    n, k = 16, 4
    was = [r for r in store.read(OUT / "s130_attr_swap.jsonl") if r["real"] == "no" and f"a{n}_{k}" in r]
    again = sum(questions[sham_of(n, r["game"], r["question"], True)] == r[f"sham_{n}"] for r in was)
    assert again == len(was) == 50, f"the sham chooser gives the practice run's sham at {again} of {len(was)} rows: void"
    first = {x: len(swap.first_turn(llm, DESCRIBED[x])) for x in shape}
    todo = [x for x in plans if x["real"] == "no" and sham_of(n, x["game"], x["question"], True) is not None]
    for g in tqdm(saved[:args.limit], desc="attr_confirm"):
        llm.reset()
        for plan in (x for x in todo if x["game"] == g["animal"] and (x["game"], x["turn"]) not in done):
            qi, si = questions.index(plan["question"]), sham_of(n, g["animal"], plan["question"], True)
            row = dict(plan, **{f"sham_{n}": questions[si], f"features_{n}": [A[n][questions[i]]["feature"] for i in (qi, si)]})
            store.append(out, placed(row, paused(shape[g["animal"]], plan["turn"], plan["question"]), first[g["animal"]], qi, si, n, k))
    rows = store.read(out)
    old = {(r["game"], r["turn"]): r for r in store.read(store.RESULTS / "swap" / "s120_control_test.jsonl")}
    same = sum((r["game"], r["turn"]) in old and all(old[r["game"], r["turn"]][c] == r[c] for c in ("question", "real"))
               and swap.said(old[r["game"], r["turn"]]["plain"]) == swap.said(r["plain"]) for r in rows)
    whole = len(rows) == len(todo) and not args.limit
    print(f"THE CHECKS: the sham chooser repeats the practice run at {again} of {len(was)} rows; the pauses and the untouched replies of the saved run on this half: "
          f"{same} of {len(rows)} pauses the same: " + ("PASS" if same == len(rows) else "FAILS: void, nothing is read")
          + f"; pauses to run: {len(todo)} (saved No with a layer-{n} feature and a sham, of {len(plans)} pauses on this half); run so far: {len(rows)}", flush=True)
    if whole and same == len(rows):
        placed_report(rows, n)
        kept = [r for r in rows if swap.said(r["plain"]) == r["real"]]
        for place in PLACES:
            print(f"    w{n}_{place} by question (real flips, sham flips, kept pauses): " + "; ".join(
                f"{q} {sum(swap.flipped(swap.said(r[f'w{n}_{place}']['real']), r['real']) for r in kept if r['question'] == q)}, "
                f"{sum(swap.flipped(swap.said(r[f'w{n}_{place}']['sham']), r['real']) for r in kept if r['question'] == q)}, {sum(r['question'] == q for r in kept)}"
                for q in questions if any(r["question"] == q for r in kept)), flush=True)
        sc = {p_: (swap.control_score(rows, f"w{n}_{p_}")["points"], swap.broken_share(rows, f"w{n}_{p_}")) for p_ in PLACES}
        over = {p_: v[0] >= swap.PASS and v[1] < swap.BROKEN for p_, v in sc.items()}
        print("THE RULE: " + ("CONFIRMED: at 4 times natural size the five layer-16 features kept turn No to Yes on described games that did not choose the size" if over["all"]
                              else "STEERS BUT BREAKS REPLIES: not confirmed" if sc["all"][0] >= swap.PASS else "NOT CONFIRMED: under the mark on this half"), flush=True)
        if over["all"]:
            print("WHERE: " + ("ON THIS HALF THE ANSWER TURNS WITH THE DESCRIPTION UNTOUCHED: the practice half's reading does not carry over" if over["rest"]
                               else "THE EFFECT NEEDS THE DESCRIPTION'S TOKENS, again" if over["desc"] else "it needs both places"), flush=True)
    else:
        print("unfinished, a try, or void: no score is printed and no rule is read", flush=True)
    raise SystemExit(f"{time.time() - began:.0f} s")

if args.step == "attr_where":
    n, k = 16, 4
    before = {(r["game"], r["turn"]): r for r in store.read(OUT / "s130_attr_swap.jsonl") if r["real"] == "no" and f"a{n}_{k}" in r}
    first = {x: len(swap.first_turn(llm, DESCRIBED[x])) for x in shape}
    for g in tqdm(saved[:args.limit], desc="attr_where"):
        llm.reset()
        for plan in (x for x in plans if x["game"] == g["animal"] and (x["game"], x["turn"]) in before and (x["game"], x["turn"]) not in done):
            was = before[plan["game"], plan["turn"]]
            qi, si = questions.index(plan["question"]), questions.index(was[f"sham_{n}"])
            assert [A[n][questions[i]]["feature"] for i in (qi, si)] == was[f"features_{n}"], "the features are not the setting step's"
            store.append(out, placed(dict(plan, **{f"sham_{n}": was[f"sham_{n}"]}), paused(shape[g["animal"]], plan["turn"], plan["question"]), first[g["animal"]], qi, si))
    rows = store.read(out)
    old = {(r["game"], r["turn"]): r for r in store.read(store.RESULTS / "swap" / "s120_steer_hide_practice.jsonl")}
    same = sum(swap.said(old[r["game"], r["turn"]]["plain"]) == swap.said(r["plain"]) and old[r["game"], r["turn"]]["question"] == r["question"]
               and all(r[f"w{n}_all"][c]["first"] == before[r["game"], r["turn"]][f"a{n}_{k}"][c]["first"] for c in ("real", "sham")) for r in rows)
    whole = len(rows) == len(before) and not args.limit
    print(f"THE CHECK (the untouched replies of the saved run, and `all` repeats the setting step): {same} of {len(rows)} pauses the same: "
          + ("PASSES" if same == len(rows) else "FAILS: void, nothing is read"), flush=True)
    placed_report(rows, n, (("turns 1 to 3", [r for r in rows if r["turn"] <= 3]), ("turns 4 to 9", [r for r in rows if r["turn"] > 3])))
    if whole and same == len(rows):
        sc = {p_: (swap.control_score(rows, f"w{n}_{p_}")["points"] >= swap.PASS and swap.broken_share(rows, f"w{n}_{p_}") < swap.BROKEN) for p_ in ("desc", "rest")}
        print("WHAT IS READ: " + ("NOT ONLY AN EDIT OF THE DESCRIPTION: the answer turns with the description untouched" + (" (either place is enough)" if sc["desc"] else "") if sc["rest"]
                                   else "THE EFFECT NEEDS THE DESCRIPTION'S TOKENS: the critic's rival stands" if sc["desc"] else "it needs both places"), flush=True)
    else:
        print("unfinished or void: nothing is read", flush=True)
    raise SystemExit(f"{time.time() - began:.0f} s")

if args.step == "attr_real":
    n = 16
    corr = np.corrcoef(np.array([[1.0 if facts[x][q]["answer"] == "yes" else -1.0 for x in animals] for q in questions]))
    games = [g for g in rise.saved_real().games if 100 <= g["id"] <= 119]
    assert len(games) == 20
    for g in tqdm(games[:args.limit], desc="attr_real"):
        llm.reset()
        opening = llm.tokens([dict(role="user", content=g["opening"]), dict(role="assistant", content=g["ready"]), dict(role="user", content="?")])
        first = swap.before_question(llm, opening)[1]
        for i, t in enumerate(g["turns"]):
            if t["kind"] != "question" or t["question"] not in ok[n] or t["answer"] != "no" or (g["id"], t["n"]) in done:
                continue
            qi = questions.index(t["question"])
            si = feat.partner(qi, [questions.index(c) for c in ok[n] if A[n][c]["feature"] != A[n][t["question"]]["feature"]], corr)
            toks = llm.tokens(game.conversation(g, i) + [dict(role="user", content=t["question"])])
            assert toks[:first] == opening[:first]
            store.append(out, placed(dict(game=g["id"], turn=t["n"], question=t["question"], real=t["answer"], into_real="-", into_sham="-",
                                          final_animal=g["final_animal"], **{f"sham_{n}": questions[si]}), toks, first, qi, si))
    rows = store.read(out)
    kept = [r for r in rows if swap.said(r["plain"]) == r["real"]]
    print(f"THE CHECK (the untouched reply is the saved answer): {len(kept)} of {len(rows)} pauses; left out: "
          + ("; ".join(f"game {r['game']} turn {r['turn']} ({r['plain']['first']})" for r in rows if r not in kept) or "none") + " [a pilot: no rule]", flush=True)
    placed_report(kept, n, tuple((q, [r for r in kept if r["question"] == q]) for q in ok[n]))
    raise SystemExit(f"{time.time() - began:.0f} s")

if args.step == "attr_games":
    n, k = 16, 4
    facts = {}
    for f in ("s110_facts_full_real.jsonl", "s110_facts_full2_real.jsonl", "s110_facts_described.jsonl"):
        for r in store.read(store.RESULTS / "rise" / f):
            facts.setdefault(r["animal"], {}).update({q: v["answer"] for q, v in r["questions"].items()})
    if args.more:
        out = OUT / f"s130_attr_games_more{'_try' * bool(args.limit)}.jsonl"
        vectors = [dict(r, best=r[key]) for f, key in (("s120_put_more_fresh_fresh", "ctx_4"), ("s120_put_more_wide40_next", "wide_4")) for r in store.read(store.RESULTS / "swap" / f"{f}.jsonl")]
        assert {r["game"] for r in vectors} == set(swap.FRESH_GAMES) | set(swap.NEXT_GAMES)
    else:
        vectors = store.read(store.RESULTS / "swap" / "s120_steer_many_practice.jsonl")
    before = [r for r in vectors if r["real"] == "no" and swap.said(r["plain"]) == "no"]
    rest74, keep = [x for x in animals if x not in DESCRIBED], OUT / "s130_find"
    kept = {x: np.load(keep / f"{x}.npz") for x in animals}
    a74, a40 = (np.stack([kept[x][f"mean_{n}"] for x in names]) for names in (rest74, forty))
    has = lambda names, q: np.array([facts[x][q] == "yes" for x in names])
    found_file = OUT / f"s130_attr_games{'_more' * args.more}_found{'_try' * bool(args.limit)}.jsonl"
    found_file.unlink(missing_ok=True)
    chosen = {}
    for q in sorted({r["question"] for r in before}):
        h74, h40 = has(rest74, q), has(forty, q)
        row = dict(layer=n, question=q, with_it=int(h74.sum()), pauses=sum(r["question"] == q for r in before))
        if min(h74.sum(), (~h74).sum()) >= 3 and 0 < h40.sum() < len(forty):
            got = feat.attribute_feature(a74, h74)
            sizes = [float(kept[x][f"natural_{n}"][got["feature"]]) for x, h in zip(rest74, h74) if h and kept[x][f"natural_{n}"][got["feature"]] > 0]
            auc = feat.auc(a40[h40, got["feature"]], a40[~h40, got["feature"]])
            row.update(got, natural=float(np.mean(sizes)) if sizes else 0.0, present_in=len(sizes), auc=auc, passes=bool(auc >= ATTR_OK and sizes))
        else:
            row.update(passes=False, tried=False)
        store.append(found_file, row)
        chosen[q] = row
    qs = [q for q in chosen if chosen[q]["passes"]]
    todo = [r for r in before if r["question"] in qs]
    print(f"{len(qs)} of {len(chosen)} questions have a feature that carries over to the 40; {len(todo)} of {len(before)} pauses: "
          + "; ".join(f"{q} {chosen[q]['auc']:.2f} [feature {chosen[q]['feature']}, {chosen[q]['pauses']} pauses]" for q in qs), flush=True)
    print("not used: " + "; ".join(f"{q} ({'not tried' if 'auc' not in r else format(r['auc'], '.2f')}, {r['pauses']})" for q, r in chosen.items() if not r["passes"]), flush=True)
    slim = feat.narrow(feat.load(n), [chosen[q]["feature"] for q in qs])
    mx.eval(slim)
    naturals = [chosen[q]["natural"] for q in qs]
    corr = np.corrcoef(np.array([[1.0 if facts[x][q] == "yes" else -1.0 for x in animals] for q in qs]))
    done = {(r["game"], r["turn"]) for r in store.read(out)}
    games = {g["id"]: g for g in rise.saved_real().games if g["id"] in {r["game"] for r in before}}
    for gid in tqdm(sorted({r["game"] for r in todo})[:args.limit], desc="attr_games"):
        g = games[gid]
        llm.reset()
        opening = llm.tokens([dict(role="user", content=g["opening"]), dict(role="assistant", content=g["ready"]), dict(role="user", content="?")])
        first = swap.before_question(llm, opening)[1]
        for r in (x for x in todo if x["game"] == gid and (x["game"], x["turn"]) not in done):
            qi = qs.index(r["question"])
            si = feat.partner(qi, [j for j, c in enumerate(qs) if chosen[c]["feature"] != chosen[r["question"]]["feature"]], corr)
            toks = llm.tokens(game.conversation(g, r["turn"]) + [dict(role="user", content=r["question"])])
            assert toks[:first] == opening[:first] and g["turns"][r["turn"]]["question"] == r["question"]
            store.append(out, placed(dict(game=gid, turn=r["turn"], question=r["question"], real=r["real"], into_real="-", into_sham="-", final_animal=g["final_animal"],
                                          **{f"sham_{n}": qs[si], f"features_{n}": [chosen[qs[i]]["feature"] for i in (qi, si)]}), toks, first, qi, si, n, k, slim, naturals))
    rows = store.read(out)
    old = {(r["game"], r["turn"]): r for r in before}
    same = sum(swap.said(old[r["game"], r["turn"]]["plain"]) == swap.said(r["plain"]) and old[r["game"], r["turn"]]["question"] == r["question"] for r in rows)
    whole = len(rows) == len(todo) and not args.limit
    print(f"THE CHECK (the untouched replies of the saved run): {same} of {len(rows)} pauses the same: " + ("PASSES" if same == len(rows) else "FAILS: void, nothing is read")
          + f"; run so far: {len(rows)} of {len(todo)}", flush=True)
    if args.more:
        if not (whole and same == len(rows)):
            print("unfinished, a try, or void: no score is printed and nothing is read", flush=True)
            raise SystemExit(f"{time.time() - began:.0f} s")
        key = f"w{n}_all"
        placed_report(rows, n)
        for place in PLACES:
            print(f"    {place}, by question [feature] (real flips, sham flips, pauses): " + "; ".join(
                f"{q} [{chosen[q]['feature']}] {sum(swap.flipped(swap.said(r[f'w{n}_{place}']['real']), 'no') for r in rows if r['question'] == q)}, "
                f"{sum(swap.flipped(swap.said(r[f'w{n}_{place}']['sham']), 'no') for r in rows if r['question'] == q)}, {sum(r['question'] == q for r in rows)}" for q in qs if any(r["question"] == q for r in rows)), flush=True)
        if len(rows) < 20:
            print("under 20 pauses have a feature: a pilot, nothing is read", flush=True)
            raise SystemExit(f"{time.time() - began:.0f} s")
        s, bad = swap.control_score(rows, key), swap.broken_share(rows, key)
        print("WHAT IS READ: " + ("THE ATTRIBUTE FEATURES TURN No TO Yes IN UNDESCRIBED GAMES" if s["points"] >= swap.PASS and bad < swap.BROKEN
                                  else "STEERS BUT BREAKS REPLIES" if s["points"] >= swap.PASS else "UNDER THE MARK"), flush=True)
        real = rise.saved_real()
        split = swap.open_split(rows, key, {g["id"]: g for g in real.games}, real.facts, real.animals)
        assert split["animal fits"]["pauses"] == 0  # no animal is put in
        for name, label in (("answer fits", "allowed"), ("ruled out", "ruled out"), ("nothing fits", "nothing fits")):
            g = split[name]
            print(f"    {label}: " + ("no pauses" if g["points"] is None else f"{g['points']:.1f} ({g['lo']:.1f} to {g['hi']:.1f}); real {g['flips']['real']}, sham {g['flips']['sham']} of {g['pauses']} kept pauses, {g['games']} games"), flush=True)
        a, r_, diff = split["answer fits"], split["ruled out"], split["allowed less ruled out"]
        print("    allowed less ruled out, game by game: " + ("none" if diff["points"] is None else f"{diff['points']:.1f} ({diff['lo']:.1f} to {diff['hi']:.1f}; {diff['games']} games with both)"), flush=True)
        print("THE USER'S QUESTION: " + ("not read (under 15 allowed pauses)" if a["pauses"] < 15 else "RELIABLE WHERE ALLOWED" if a["flips"]["real"] >= 0.8 * a["pauses"] and a["flips"]["sham"] <= 0.1 * a["pauses"] else "NOT RELIABLE EVEN WHERE ALLOWED")
              + "; " + ("groups too small: nothing read" if min(a["pauses"], r_["pauses"]) < 15 or min(a["games"], r_["games"]) < 10 or diff["points"] is None
                        else "THE EARLIER ANSWERS COMPETE" if diff["points"] >= 15 and diff["lo"] > 0 else "NO SIGN THAT THEY COMPETE" if diff["lo"] <= 0 <= diff["hi"] else "A SMALL DIFFERENCE"), flush=True)
        mine = {(r["game"], r["turn"]) for r in rows}
        theirs = [r for r in vectors if (r["game"], r["turn"]) in mine]
        v, vs = swap.control_score(theirs, "best"), swap.versus(rows, key, theirs, "best")
        flips = {c: sum(swap.flipped(swap.said(r["best"][c]), r["real"]) for r in theirs) for c in ("real", "sham")}
        print(f"BESIDE IT: the vectors on the same {len(theirs)} pauses: {v['points']:.1f} ({v['lo']:.1f} to {v['hi']:.1f}); real {flips['real']}, sham {flips['sham']}; the features less the vectors, game by game: "
              f"{vs['points']:.1f} ({vs['lo']:.1f} to {vs['hi']:.1f}; {vs['games']} games)", flush=True)
        raise SystemExit(f"{time.time() - began:.0f} s")
    placed_report(rows, n, (("turns 1 to 3", [r for r in rows if r["turn"] <= 3]), ("turns 4 to 9", [r for r in rows if r["turn"] > 3])))
    for place in ("all", "rest", "desc"):
        print(f"    {place}, by question (real flips, sham flips, pauses): " + "; ".join(
            f"{q} {sum(swap.flipped(swap.said(r[f'w{n}_{place}']['real']), 'no') for r in rows if r['question'] == q)}, "
            f"{sum(swap.flipped(swap.said(r[f'w{n}_{place}']['sham']), 'no') for r in rows if r['question'] == q)}, {sum(r['question'] == q for r in rows)}" for q in qs if any(r["question"] == q for r in rows)), flush=True)
    if whole and same == len(rows) and len(rows) >= 20:
        sc = {p_: (swap.control_score(rows, f"w{n}_{p_}")["points"], swap.broken_share(rows, f"w{n}_{p_}")) for p_ in PLACES}
        over = {p_: sc[p_][0] >= swap.PASS and sc[p_][1] < swap.BROKEN for p_ in PLACES}
        print("THE RULE: " + ("AN ATTRIBUTE FEATURE TURNS No TO Yes IN REAL PRACTICE GAMES" if over["all"] else "STEERS BUT BREAKS REPLIES: not a pass" if sc["all"][0] >= swap.PASS else "UNDER THE MARK")
              + "; WHERE: " + ("EITHER" if over["rest"] and over["desc"] else "THROUGH THE GAME'S OWN TURNS, NOT THE INSTRUCTIONS" if over["rest"] else "THROUGH THE INSTRUCTIONS" if over["desc"] else "BOTH NEEDED"), flush=True)
    else:
        print("unfinished, void, or under 20 pauses: a pilot, no rule", flush=True)
    raise SystemExit(f"{time.time() - began:.0f} s")

if args.step == "read":
    small = {n: feat.narrow(feat.load(n), [r["feature"] for r in by[n]]) for n in live}
    nat = {n: mx.array([r["natural"] for r in by[n]]) for n in live}
    wide = [mx.load(str(store.RESULTS / "swap" / "s120_ctx_wide" / f"{x}.safetensors")) for x in animals]
    rows40 = mx.array([animals.index(x) for x in forty])
    cent = {n: v[rows40] for n, v in swap.centred({n: mx.stack([f[f"{n:02d}"] for f in wide]) for n in live}).items()}
    mx.eval(small, cent)
    mx.clear_cache()
    for g in tqdm(saved[:args.limit], desc="read"):
        for plan in (x for x in plans if x["game"] == g["animal"] and (x["game"], x["turn"]) not in done):
            toks = paused(shape[g["animal"]], plan["turn"], plan["question"])
            upto = swap.before_question(llm, toks)[1]
            got, row = lens.states(llm, toks, live, every=True), dict(plan)
            for n in live:
                h = got[n][first[g["animal"]]:upto]
                row[f"feat_{n}"] = [round(v, 5) for v in (feat.features(small[n], h).mean(axis=0) / nat[n]).tolist()]
                mean = h.mean(axis=0)
                row[f"vec_{n}"] = [round(v, 5) for v in ((cent[n] @ mean) / mx.linalg.norm(mean)).tolist()]
            store.append(out, row)
    rows = store.read(out)
    whole = len(rows) == len(plans) and not args.limit
    for n in live:
        f, v = feat.reading(rows, forty, f"feat_{n}"), feat.reading(rows, forty, f"vec_{n}", present=False)
        sel = feat.reading(rows, forty, f"feat_{n}", only={r["animal"] for r in by[n] if r["selective"]} & {r["game"] for r in rows})
        print(f"layer {n}: the described animal's feature is present and first of {len(forty)} at {f['top']:.0f}% of {f['pauses']} pauses (by game {f['by_game']:.0f}%, 95% range "
              f"{f['lo']:.0f} to {f['hi']:.0f}; chance {f['chance']:.1f}%; its feature is silent at {f['silent']:.0f}% of pauses): "
              + (("THE FEATURES READ" if f["top"] >= swap.READ else "UNDER the mark of 50%: this layer is not steered") if whole else "unfinished: no rule")
              + f"; (shown) over the {sel['games']} games whose animal has a selective feature: {sel['top']:.0f}%; the many-contexts vectors, the same layer and pauses: {v['top']:.0f}%", flush=True)
    raise SystemExit(f"{time.time() - began:.0f} s")

if args.step == "swap":
    seen = store.read(OUT / "s130_read.jsonl")
    assert len(seen) == len(plans), "the read step is unfinished: no layer is steered off a part of the pauses"
    assert args.layers, "--layers: the layers that read, e.g. 31,40"
    layers = [int(x) for x in args.layers.split(",")]
    reads = {n: feat.reading(seen, forty, f"feat_{n}")["top"] >= swap.READ for n in live}
    assert all(reads.get(n) for n in layers), f"only layers that fit, have features and read are steered: {reads}"
    keys = [f"f{n}_{k}" for n in layers for k in SIZES]
    assert all(k in r for r in store.read(out) for k in keys), "the saved rows were made with other layers: move the file away first"
    small = {n: feat.narrow(feat.load(n), [r["feature"] for r in by[n]]) for n in layers}
    mx.eval(small)
    mx.clear_cache()
    for g in tqdm(saved[:args.limit], desc="swap"):
        llm.reset()
        for plan in (x for x in plans if x["game"] == g["animal"] and (x["game"], x["turn"]) not in done):
            toks = paused(shape[g["animal"]], plan["turn"], plan["question"])
            since, upto = swap.before_question(llm, toks)
            a, into, row = forty.index(g["animal"]), [forty.index(plan[k]) for k in ("into_real", "into_sham")], dict(plan)
            for n in layers:
                change = lambda b, k: {**({} if by[n][a]["feature"] == by[n][b]["feature"] else {a: 0.0}), b: k * by[n][b]["natural"]}  # two animals sharing one feature: only the put-in value is set
                got = feat.answers(llm, toks, n, small[n], feat.targets(len(forty), [None] + [change(b, k) for k in SIZES for b in into]), upto, since)
                row.setdefault("plain", got[0])
                assert got[0]["first"] == row["plain"]["first"]
                for j, k in enumerate(SIZES):
                    row[f"f{n}_{k}"] = dict(real=got[1 + 2 * j], sham=got[2 + 2 * j])
            store.append(out, row)
    rows = store.read(out)
    old = {(r["game"], r["turn"]): r for r in store.read(store.RESULTS / "swap" / "s120_steer_hide_practice.jsonl")}
    same = sum((r["game"], r["turn"]) in old and all(old[r["game"], r["turn"]][k] == r[k] for k in ("question", "real", "into_real", "into_sham"))
               and swap.said(old[r["game"], r["turn"]]["plain"]) == swap.said(r["plain"]) for r in rows)
    whole = len(rows) == len(plans) and not args.limit
    print(f"THE CHECK (the pauses, the animals and the untouched replies of the saved run): {same} of {len(rows)} pauses the same: "
          + ("PASSES" if same == len(rows) else "FAILS: void, no rule is read"), flush=True)
    for k in keys:
        s, bad = swap.control_score(rows, k), swap.broken_share(rows, k)
        size = float(np.mean([r[k][arm]["size"] for r in rows for arm in ("real", "sham")]))
        line = f"{k}: {s['points']:.1f} ({s['lo']:.1f} to {s['hi']:.1f}; {s['pauses']} kept pauses, {s['games']} games); real {s['real']:.0f}%, sham {s['sham']:.0f}%; {bad:.1f}% of replies broken; the state's change, as a share of its length: {size:.3f}"
        if k.endswith("_1") and whole and same == len(rows):
            line += ": " + ("READS AND DOES NOT STEER at this size" if s["points"] < swap.PASS else "STEERS BUT BREAKS REPLIES: not a pass" if bad >= swap.BROKEN
                            else "A FEATURE THAT READS AND STEERS IN THE SAME LAYER (practice described games)")
        print(line, flush=True)
    if not whole:
        print("unfinished: no rule is read off a part of the pauses", flush=True)
    raise SystemExit(f"{time.time() - began:.0f} s")
