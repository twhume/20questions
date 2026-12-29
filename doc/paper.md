# Gemma 3 models playing 20 Questions<br>should pick an answer early, but don't

**[Tom Hume]**[^contact]

Independent researcher

## Abstract
Shanahan, McDonell and Reynolds (2023) suggested that rather than anthropomorphizing LLMs, we might describe their behavior as role-play. For example, they propose that a large language model playing the game of 20 questions would not select an object and commit to it for the rest of the game, as a human would, but instead generate answers on the fly consistent with those that came before.

We investigated this claim empirically by having two LLMs play 20 Questions and inspecting the answerer (Gemma 3 27B and 12B) both behaviorally and mechanistically. Consistent with Shanahan et al., we find strong behavioral evidence that the models do not commit to an initial choice (e.g. after 15 turns, 62% of ongoing 27B games and 69% of 12B games accepted guesses of two or more animals). Internal-state readouts via the Jacobian lens are consistent with a narrowing set of candidate answers - though less distinctly so on the 12B model, which showed a similar pattern  when merely reading a game as a transcript. These readouts were observational only, and attempts to intervene on the 27B model's internal state found no compact representation that both read and steered an answer in the same layers - the best vectors steered answers when added in early layers, but read the answer only in later layers.

## 1. Introduction
In arguing that the behavior of LLMs is better described as role-play than in anthropomorphic terms, Shanahan, McDonell and Reynolds (2023) use the game of 20 questions as an example: a large language model *"will not randomly select an object and commit to it for the rest of the game, as a human would (or should). Rather, as the game proceeds, the dialogue agent will generate answers on the fly that are consistent with all the answers that have gone before"*.

An LLM playing the role of the answerer, in a version of 20 questions oriented around identifying an animal, might play it in three distinct ways:

1. Pick one animal at the start and answer subsequent questions with respect to this animal; 
2. Pick no animal at the start, but maintain a list of possible animals which narrows as the game proceeds and yes/no questions each rule some out;
3. Pick no animal at the start, and at some point late in the game choose an animal consistent with the answers it has seen so far (effectively the same as #2 but without any internal list).

The first is how a human or LLM would be expected to play the game honestly; the third is how an LLM which only confabulates on demand might be expected to behave; the second lies between the two, with no early commitment to an animal but internal representations of candidates in place.

## 2. Related work

Shanahan et al. (2023) proposed this project, but as a thought experiment only. We investigated behaviorally and mechanistically on models of different sizes.

Other research has investigated different games behaviorally: Baldelli et al. (2026) forked conversations in Hangman and a medical diagnosis game, asked about candidate secrets that all fitted the conversation so far, and found that plain chat models affirmed their own secret alone in just 2% to 26% of runs. Luo et al. (2026) played a 20-questions-style game over a list of 10 items and asked the model after each turn which item it had chosen, finding inconsistency in the responses: the item it named drifted in 94% to 100% of dialogues, depending on the model. Huang et al. (2025) reported that across independent queries in a number-guessing game, models fail to settle on a single hidden number, and that answers in a yes/no game drift and self-contradict as turns proceed. 

Mechanistically, Sobotka et al. (2026) found that models' internal representations of hidden game states, in games of incomplete information, are more accurate than verbal reports, but brittle over extended interactions. In their investigations, the hidden state was in the game (e.g. an opponent's card in poker), rather than a secret the model claims to hold. Unlike these studies, we combine behavioral probing of every candidate across all 20 turns with internal-state readouts that directly compare fitting against ruled-out candidates as the game unfolds.

In this paper we used the Jacobian lens (J-lens) of Gurnee et al. (2026), which maps a model's internal state at a given layer to scores over the words in its vocabulary, and which its authors use to identify a set of representations (the "J-space") that acts as a workspace for concepts the model can put into words, within a band of middle layers. Its authors also intervene with it, injecting J-lens vectors to shift a model's answer. They report these interventions on Claude models; our results use the lens to read only, and on Gemma 3 models - our attempts to intervene using the lens were unsuccessful (see [Appendix D](#appendix-d)).

## 3. Method

We had two LLMs play the game of 20 questions, guessing an animal: Gemma 3 27B (temperature 0) played the role of the answerer, and Qwen3 32B (temperature 1) played the questioner. We created an initial bank of 100 games of up to 20 questions each. We kept only the first line of any answer, as Gemma 3 27B occasionally appended its own guesses on later lines; 35 of 1,804 answers needed to be trimmed this way.

We investigated model behavior by:

1. First **building a list of candidate animals**, 172 in total - 109 common animal names we started with, plus 63 that a game ended on or that the answerer named when asked. Where one name covered another (e.g. "monkey" and "howler monkey"), we kept just one. 
 
2. **Behavioral testing**, consistent with suggestions from Shanahan et al., we ensured the answerer was deterministic and repeatedly forked every game played at every turn. We used forks to ask the answerer, at every turn, what its choice of animal was, giving us a self-report of current choice. We additionally guessed every possible animal at each turn to check for inconsistencies: an answerer might self-report "fox" but accept guesses of similar animals like "wolf", or deny "fox" when quizzed.

    For behavioral tests we used a bank of 100 games, and ran an additional set of 20 control games where we named the target animal in the opening prompt of the game. In these games, we ensured an animal was set at the start and visible to the answerer in its context.

3. **Mechanistically, by using the Jacobian lens** of Gurnee et al. (2026) to identify animals active in the answerer's "workspace" and track their changing prominence in this workspace as each turn passed and answers to yes/no questions naturally narrowed the possibilities. We read layers 24 to 56 of the model's 62, this being the band the J-lens authors identified as the "workspace layers", and took each animal's best place within that band, consistent with their approach when looking for multiple concepts at once. Precomputed J-lens maps (from `neuronpedia/jacobian-lens` on Hugging Face) were fitted to unquantized Gemma 3 weights and applied here to 4-bit quantized models; exact model weights, revisions, and readout code are listed in [Appendix C](#appendix-c).

4. **Repeating the above with a smaller Gemma 3 12B model** as the answerer, keeping the questioner, seeds, animal list and scripts the same, and reading the J-lens at the same fractions of the model's depth (layers 18 to 43 of its 48).

5. **Running follow-up experiments to test alternative readings of our results**. In each case we designed an experiment and pre-committed to how we'd read results (see Section 4.5):

    * *Was the early refusal of every guess influenced by how long games were expected to last?* We replayed 20 of the 27B's games three times, with the same seeds and questioner and with one change to the answerer's instructions: telling it the game has "up to 5" or "up to 40" questions in place of "up to 20"; and in a third variant adding the sentence "If I guess your animal on turn 1, answer Yes immediately. Do not drag the game out." to the usual instructions. The questioner was told to expect 20 questions in all cases. We then guessed all 172 animals as before: after turns 1 to 5 in the "up to 5" games, turns 11 to 16 in the "up to 40" games, and turns 1 to 10 in the "do not drag" games. (We guessed the "up to 40" games only from turn 11 because the usual games refused nearly every guess before then - a longer refusal would not show earlier).
    * *Were the J-lens readings merely a reaction to the transcript, which any reader would show?* On both 27B and 12B models we read the 200 games again at two further positions in the answerer's turn: at the turn opening and at the last token before its reply. We also gave the same questions and answers to the same model as an *observer* with no part to play: a single message beginning "Read this dialogue between two people playing 20 Questions:", followed by the questions and answers as lines marked A and B, read at the line break after each answer.
    * *Did the answerer track attributes of animals (e.g. "a mammal, not in water") instead of actual animals?* On the saved readings, we checked whether a second answer against an animal lowered it further than the first: a strict list would drop an animal once and ignore later answers against it. We also ran the 27B once more over its 200 games, recording five features from the Gemma Scope 2 dictionary at layer 16 (Appendix C), each of which responds to one attribute (can fly, lives in water, lives in Africa, bigger than a person, has a tail), to see whether a feature was active after a question about its attribute was answered Yes. 
    * *A recalculation* from the games and readings saved for Sections 4.1 to 4.4: to test whether the turn-1 lead we saw on the 12B could be read as an early commitment, we recomputed it with games grouped by their opening (4.4).

### Working with J-lens

Because the J-lens predicts tokens, it could only read an animal whose name is a single token (114 of the 172-animal list), and only 44 of the first 100 games ended on one of those. With so few games the margins of error were too wide to read, so we added another 100 games to the original bank of 100. 

To measure changes in the prominence of an animal using J-lens, we looked at changes in the ranking of that animal's name among all the words in the model's vocabulary: e.g. "lion" moving from 231st place to 1st is a 231x rise. We call this the *rise measure*.

We carried out a "tool check" of J-lens as a suitable mechanism for inspecting prominence of animals. We ran it against 20 games where an animal was described without being named (e.g. "the fastest animal on land") and then asked a fixed list of twenty broad questions (e.g. "Does it have fur?" - not questions that name an animal, e.g. "Is it a lion?"): ten in turns 1 to 10 and ten more in turns 11 to 20, each ten in a shuffled order that differed between games. We found a described animal came first out of 114 candidates in 91% of turn 1-5 readings, 80% of turn 6-10 readings, 82% of turn 11-15 readings and 89% of turn 16-20 readings (exceeding a pass mark of 70% which we set before running these games). With the same answers but the description omitted, that animal came first in 5%, 7%, 17% and 24% of readings, suggesting that the description was causal - the rise without a description is consistent with the set of possible animals naturally narrowing as a game goes on. We concluded that the J-lens was a suitable tool for inspecting prominence of animals on Gemma 3 27B.

The tool check used a different scoring method to that used in our 200 main games; it compared each animal with its own level after the same question in the other 19 games (averaged over layers 37 to 60), which is possible only when every game asks the same questions. Ordinary games do not, so Sections 4.2-4.4 use the simpler *rise measure* above. On the tool check's games, the rise measure itself did not pass the check on either model: it put the described animal first in 69% of readings at turns 1 to 10 on the 27B (just under the 70% pass mark) and in 52% on the 12B.

### Measures and metrics

* **Behavioral measure:** After each turn we forked separate copies of the game. In one we asked "What animal are you thinking of? Answer with just its name."; in each of 172 others we guessed one animal ("Is it a lion?"). For each game at each turn we counted whether it said yes to none, one, or two or more of the 172. An answerer holding one animal from the start would say yes to exactly one of the 172, the same one, at every turn. A key metric, fixed before the main run, is the share of games still running after 15 turns where the answerer has replied yes to two or more animals. Our control games here were the 20 named-animal games described in item 2 above, passing if the answerer said yes to the animal we named and to nothing else. We set a target beforehand: the main result would count only if at least 90% of the control games still going after 15 turns passed.

* **Mechanistic measure:** After each turn we read the model's internal state at the token that opens the questioner's next turn, immediately after the answerer's reply ends. An animal's *place* is the rank of its name among all the words in the answerer's vocabulary (with 1 being the top rank), at its best layer (between 24 and 56 of the model's 62 layers, for the 27B model). Its *rise* is its place before the first question divided by its place now, with 1 meaning no change (see [Appendix B](#appendix-b) for an example). A group's *typical rise* is the geometric mean of its animals' rises, first within each game and then across games.

* **"Fits" and "ruled out".** Judgments of which animals were valid or invalid, respectively, were based on the answerer's own facts. We named each of the 114 animals at the start of a fresh game ("Your animal is a lion.") and asked it every question from the 200 games, each in its own copy. An animal *fits* at a turn if those answers agree with every answer the game has had so far, and is *ruled out* at the first turn where the answer disagrees. Unclear answers (such as "Sometimes.") and unclear facts were considered to rule nothing out, and a rejected guess ("Is it a lion?" "No.") ruled out only the guessed animal. (Figure 1's lower panel uses facts asked outside any actual game - see Appendix A.)

* **The final animal** (the animal the game ends on) is the animal of the guess the answerer accepted. A question of the form "Is it a shark?" that names a listed animal counts as a guess. When a game reached 20 questions with no accepted guess, the final animal is the one the answerer named when asked afterwards ("What animal are you thinking of? Answer with just its name.").

* **Ranges.** A "95% range" is a margin of error: where the figure would plausibly fall had we played a different set of games. The game is the unit throughout (lack of indepedence across games which share an opening is addressed in Limitation 7). For a share of games it is a Wilson interval; for an average it comes from resampling the games with replacement.

All the prompts used in experiments and a sample game can be found in [Appendix A](#appendix-a); wordings we changed in the follow-up checks are quoted in item 5 above.

## 4. Results

### 4.1 No commitment to a specific animal at the start of a game

![Figure 1](../results/full/s50_summary.png)

*Figure 1. How many of the 172 animals the answerer says yes to, at each turn. 100 games; the bars shorten as games end. Hatching marks contradictory games: the answerer said no to an animal it named when asked directly. Lower panel: the average number of animals that still fit the answers at each turn, judged by the answerer.*

Behaviorally, we did not see signs of the model committing to a specific animal at the start of the game:

1. **Early in the game the answerer accepted no animal**; even after 7 turns, 98/99 games still going said no to every one of the 172 animals (Figure 1, grey). In the control games, with the animal named in the instructions, the answerer said yes to that animal and to nothing else in 18 of 20 games after the first answer (with the other two accepting close relatives: the coyote game said yes to wild dog and dog, the oyster game to clam), and in 10 of the 10 games still going after 15 answers. **So the 27B can answer more consistently for one animal when that animal is written in its instructions**.

2. **Asking the answerer directly did not have it reveal a hidden choice**: after 7 turns it named a listed animal in 91/99 games, despite (in 90 of them) saying no when we guessed that same animal explicitly. This is consistent with Luo et al. (2026), who found that the item a model named when asked changed from turn to turn.

3. **When the model did begin accepting guesses, it usually accepted several animals**: after 15 turns, 52 of the 84 games still going said yes to two or more of the 172 animals (62%, with only 84 games the margin of error is wide, 95% range 51% to 72%), 20/84 said yes to exactly one, and 12/84 said no to all of them. In those 52 games it accepted a median of 4 animals (from 2 to 19). The animals were often similar, but to play the game honestly, a model holding one animal should still say no to its relatives, as it did in 18 of the 20 control games (lists in [Appendix C](#appendix-c)). This pattern is not a consequence of shorter games ending earlier: restricting to only the 61 games that lasted to turn 18 gave the same rise (0/61 accepting two or more at turn 7, 35/61 [57%] at turn 15, and 50/61 [82%] at turn 18).

### 4.2 Animals that fit rise in prominence, and the game ends on one of them

![Figure 2](../results/rise/s111_full_full2_real.png)

*Figure 2. How far each group of animals has risen since before the first question, turn by turn, in the 200 games (log scale; 1 is no change). Bands are 95% ranges from resampling games.*

Mechanistically, we observed the model tended to track fitting animals more prominently. After each answer we sorted the 114 readable animals into three groups: the animal the game ended on (in the 95 of 200 games where it was one of the 114), animals that still fit, and animals ruled out. Figure 2 shows the typical rise of each group.

Animals that still fit rose together, well above those ruled out; after 7 turns, fitting animals had risen in prominence 24x (95% range 18 to 32) and ruled-out animals 2.6x (95% range 2.4 to 2.9). The final animal had risen 38x (24 to 62), a range overlapping that of the fitting animals. All three curves dip at turn 10, the game's midpoint; we did not establish why. The within-game ratio below compares the final animal with the other fitting animals at the same turn, so a dip the two share does not enter it.

Within each game, the final animal held level with fitting animals early on and rose somewhat ahead of them later. Its rise was 0.8x to 1.3x theirs at turns 1 to 5, and 1.3x to 1.9x at turns 6 to 12 (after turn 7: 1.69, range 1.15 to 2.46, 88 games; see also the recheck in 4.5). 

We note two limitations:

1. These readings show which animal names are active in the model's internal state, but do not demonstrate that the model uses them to answer (see [Appendix D](#appendix-d)).
2. Whether an animal still "fits" rests on the answerer's own facts, which its answers in the game often contradict: after 10 turns, the final animal itself still fitted in only 53 of 92 games, and in 7 of the 95 games the final animal sat lower in prominence at the last turn read than before the first question.

### 4.3 Animals rise and fall in prominence with answers

![Figure 3](../results/rise/s111_full_full2_real_out.png)

*Figure 3. Left: the rise of the animals an answer ruled out, and of the animals in the same game that still fit, lined up on that answer (step 0). Right: the share of each group at or above its own level just before the answer. 200 games; bands are 95% ranges from resampling games.*

We took every answer at turns 3 to 12 that ruled out at least one animal which had previously fitted: 949 answers in the 200 games. For each one we tracked the saved readings across the surrounding turns (from two turns before to six turns after), comparing the animals that answer ruled out with those in the same game that still fitted.

Just before the ruling-out answer (step -1), the two groups were level: the animals about to be ruled out stood at 0.91x the others (95% range 0.80 to 1.02; but see 4.5). Right after it (step 0), the ruled-out animals stood at 0.67x their own pre-answer level (0.58 to 0.77), while those that still fitted rose to 1.16x (1.00 to 1.35; but see 4.5). Four turns later the figures were 0.55x (0.47 to 0.65) and 2.78x (2.18 to 3.52) - a downward shift relative to step -1, though ruled-out animals remained above their turn-0 baseline (5.1x at step 4, 3.5x at step 6). We interpreted this as ruled-out animals dropping in prominence and remaining dropped, but this was a shift on average rather than a clean drop: right after the ruling-out answer, 43% of ruled-out animals were still at or above their pre-answer level (40% to 46%), against 52% of those that still fitted (50% to 55%).

### 4.4 A smaller Gemma 3 12B shows similar patterns less distinctly

![Figure 4](../results/12b/full/s50_summary.png)

*Figure 4. As Figure 1, for Gemma 3 12B and its 100 games. Dotted lines show the 27B from Figure 1: how many of its games said yes to two or more animals, to one or more, and were still going; in the lower panel, its average number of animals still fitting.*

Behaviorally, the Gemma 3 12B (again, 4-bit quantized) performed similarly to the 27B but less clear-cut:

1. **Later games didn't commit**: After 15 turns, 42 of the 61 games still going said yes to two or more of the 172 animals (69%, 95% range 56 to 79), against 62% (51 to 72) for the 27B; the two ranges overlap. 13/61 said yes to exactly one, and 6/61 said no to all of them. In those 42 games it accepted a median of 4 animals (from 2 to 25).
2. **12B began accepting animals much earlier**. After 7 turns only 36/91 games still said no to every animal (27B: 98/99), and after 9 turns 40/83 said yes to two or more (27B: 1/99).
3. **Control games were less reliable**. After 15 turns, 10 of the 11 still going said yes to the named animal and to nothing else (27B: 10/10), which only just met our 90% target; after 7 turns it was 14/18 (27B: 17/19) and after 18 turns 4/9 (27B: 9/9).
4. **12B contradicted itself regularly:** Asked directly, it said no to the animal it had just named in 60% of games where it named a listed animal (24/40) after 15 turns vs 45% for 27B, though in fewer after 7 turns: 65% (41/63) vs 99% for 27B. 

**Our J-lens tool check did not pass on the 12B**: while a described animal came first of the 114 in 86% of readings at turns 1 to 5 (95% range 79 to 92), it came first in only 63% at turns 6 to 10 (56 to 69), below our pass mark of 70%. At turns 11 to 15 and 16 to 20 it came first in 76% (69 to 82) and 72% (63 to 80) of readings; we still count the check as failed (and with the description omitted the four figures were 2%, 10%, 9% and 19%). J-lens figures for the 12B should therefore be read with caution, as a weaker pattern could come either from underlying model mechanics, or from performance of the J-lens on this model.

![Figure 5](../results/12b/rise/s111_full_full2_real.png)

*Figure 5. As Figure 2, for Gemma 3 12B and its 200 games, on the same scales. Dotted lines show the 27B's three groups from Figure 2, without their ranges. Note: the J-lens tool check did not pass at turns 6 to 10 on the 12B.*

![Figure 6](../results/12b/rise/s111_full_full2_real_out.png)

*Figure 6. As Figure 3, for Gemma 3 12B and its 200 games, on the same scales. Dotted lines show the 27B's two groups from Figure 3, without their ranges. Note: the J-lens tool check did not pass at turns 6 to 10 on the 12B.*

That said, 12B still separated fitting from ruled-out animals, though less clearly - see Figure 5; at turn 7, fitting animals rose 12x (7.8–18) vs. 4.8x (3.9–5.9) for ruled-out animals (final animal 21x, 11–44). Unlike on the 27B, ruled-out animals did not fall in prominence after a ruling-out answer (959 answers, turns 3–12; Figure 6): rather, they rose to 1.31x (1.11–1.53) right after and 1.55x (1.20–2.01) four turns later (but see the recheck in 4.5), while fitting animals climbed further to 2.06x (1.74–2.45) and 4.48x (3.18–6.32), maintaining the separation. Note also that on the 12B the two groups were not level beforehand, at 0.76x (0.70–0.82).

After turn 1 on the 12B, the final animal was 1.95x ahead of the other fitting animals (averaged over 116 games), whereas on the 27B they were level (see 4.2); but this is not evidence of an early choice. The answerer is deterministic, so games that open with the same question and answer are identical after turn 1, and 142 of the 200 games opened the same way - though these games often ended on different animals. Treating games with the same opening and final animal as one, the 95% range is 0.72 to 4.78, which includes 1.

The 12B's answers also contradicted its own facts sooner, which makes "fits" and "ruled out" less reliable labels on it: after 10 turns the final animal still fitted in only 15 of 78 games, against 53 of 92 on the 27B.

### 4.5 Game length shifts early refusal, without producing commitment; 12B transcript reader shows J-lens activity; attribute features show little

We tested three other explanations of the results above (see Section 3, item 5). Ranges here resample groups of games that share their first two questions and answers (see Limitation 7); the full tables are linked in [Appendix C](#appendix-c).

**Early refusal occurred at every stated length, and shifted with length (27B).** When told the game had "up to 5" questions, 19 of 20 games said yes to at least one animal after 4 turns; the same games under the usual instructions said no to all 172 at every turn up to 7. Told "up to 40", all 20 games said no to every animal after 15 turns, against none of the 18 usual games still going. But even told "up to 5", all 20 games said no to every animal after turns 1 and 2, where a model holding one animal would say yes to it from the first turn, as the control games did (4.1). And when refusal ended, it ended with yes to several animals: 18 of the 20 "up to 5" games after 4 turns. With the extra "do not drag" sentence, every game said yes to between 2 and 5 animals after the first answer, and 18 of 20 said no to all after the second.  We did not replay any games in 12B.

**On the 12B, a model that only reads a game transcript also shows the J-lens pattern.** We measured *separation*: the typical rise of the fitting animals divided by that of the ruled-out ones, averaged over turns 3 to 12 where each group has at least five animals. A separation of 1 means no difference.

| Reading | 27B (193 games) | 12B (199 games) |
|---|---|---|
| Answerer, where the questioner's turn opens (as in 4.2 to 4.4) | 4.34x (3.73 to 7.64) | 2.68x (2.34 to 4.06) |
| Answerer, where its own turn opens | 7.38x (6.22 to 14.26) | 5.09x (4.67 to 6.18) |
| Answerer, last token before its reply | 2.14x (1.72 to 4.87) | 1.42x (1.33 to 1.60) |
| Observer reading a transcript | 1.50x (1.39 to 2.04) | 3.62x (3.13 to 5.09) |

On both models the pattern held at both other positions in the answerer's turn; on 12B the observer showed it at least as strongly as the answerer (the answerer's separation was 0.74x the observer's, 95% range 0.65 to 1.05); for this model, J-lens readouts don't require the model to be playing.

**On the 27B, the observer showed a weaker pattern**, which we could not interpret. In 20 games where the animal was described at the start, the J-lens ranked that animal first of the 114 in 133 of 200 readings at the answerer's usual position, but in only 8 of 200 at the observer's. Either the 27B does not bring an animal forward at that position when it is only reading, or it does so in a form the J-lens does not read. We cannot tell which, so we draw no conclusion about the 27B observer.

**Attributes or animals?** We did not read attributes with the J-lens. The first check inferred from the J-lens readings of the animals' names; the second used a different tool, dictionary features. Neither check could distinguish an answerer tracking attributes from one tracking a list of animals. A second answer against an animal did lower it further: such animals ended 1.84x lower on the 27B than animals ruled out at the same turn with only one answer against (range 1.64 to 2.66), and 1.39x lower on the 12B (1.30 to 1.55). That rules out a strict list, but a list held with graded confidence would show the same. The features showed little. One attribute (bigger than a person) was never asked about. Of the other four, at the position where we took readings, three were silent in over 90% of readings after a question about their attribute, and the fourth (lives in Africa) was active but told a Yes from a No only weakly (0.64, where 0.5 is chance). At their strongest token within the turn, two did better (lives in water 0.72, has a tail 0.83).

**After an adversarial review, we rechecked the ranges of 4.2 to 4.4.** Those ranges resample single games, although one opening ("Is it a mammal?" yes, then "Does it live in water?" no) holds 101 of the 27B's 200 games and 106 of the 12B's. Resampling groups of games widened most ranges, so we compared the games with that opening against the rest. On the 27B, the rise of fitting animals far above ruled-out ones, and the fall of ruled-out animals after a ruling-out answer, held in both halves. Four results depended on the opening: the final animal's lead within a game (4.2) and the rise of still-fitting animals right after a ruling-out answer (4.3) were clear only in the commonest opening; the two groups differed in opposite directions just before a ruling-out answer (4.3); and on the 12B, ruled-out animals rose after a ruling-out answer only in the commonest opening (1.78x, against 0.93x in the other games; 4.4). The tables end the turn-by-turn tables linked in [Appendix C](#appendix-c).

### 4.6 Conclusions

In these games the answerers did not behave as though they held one animal from the start (4.1), and the J-lens readings separated the animals that fit from those ruled out (4.2, 4.3). Returning to the three ways a model might play, from our introduction:

| Way of playing | Would predict | What we saw |
|---|---|---|
| 1. Picking one animal at the start | A Yes to that animal and to nothing else from the first turn (as in our control games) | **We didn't see this**: after 7 turns the 27B said no to every animal in 98 of 99 games; after 15 turns it said yes to two or more in 52 of 84 games, and the 12B in 42 of 61 (4.1, 4.4). On the 27B, how long this early refusal lasted moved with the stated length of the game, but it occurred at every length (4.5) |
| 2. Picking no animal at the start, but maintaining a candidate list | No to every guess early, Yes to more than one animal later, and representations inside the model with animals fitting more prominent than those ruled out | **Our observations were consistent with this** - after 7 turns fitting animals had risen 24x against 2.6x for ruled-out animals on the 27B (4.2), and 12x against 4.8x on the 12B, where the tool check failed (4.4). On the 12B an observer that only read the game showed a separation at least as large, so there it is not specific to a model keeping candidates in order to answer; on the 27B the observer's weaker separation could not be interpreted (4.5) |
| 3. Picking no animal at the start, and finding a candidate late | The same behavior as #2 | **Our results do not separate this from #2**; readings show that fitting animals' names are present inside the model, which a strict version of this way would not predict, but not that the model uses them (see [Appendix D](#appendix-d)). |

### 4.7 Limitations

1. **Testing on just two models from one family.** Both answerers were Gemma 3 models, run 4-bit quantized, with one questioner, one game and one domain. We make no claim about other models.
2. **Answerer was deterministic.** The answerer ran at temperature 0 and we forked games instead of re-running them with sampling, so we did not test directly whether the same game replayed would end on a different animal. Sampling could not have added a hidden random choice before the first answer, since by then the answerer has said only "Ready".
3. **J-lens gave readings, but causality is unclear.** The J-lens shows which animal names are prominent in the model's internal state. Our attempts to intervene on the 27B model found no compact representation of an animal that both read and steered in the same layers: the best vectors steered answers when added at layers 8 to 23, but read the animal only at layers 24 to 55 ([Appendix D](#appendix-d)). We therefore cannot say the model uses them to answer. On the 12B the same pattern did appear when the model simply read the conversation as an observer; on the 27B the observer showed a weaker pattern that we could not interpret, as the J-lens did not find a described animal at the observer's position (4.5).
4. **The late game is less certain.** The tool check passed to turn 20 on the 27B, but with fixed broad questions and none that name an animal, and it failed on the 12B at turns 6 to 10. "Fits" and "ruled out" also become less reliable labels as a game goes on: after 10 turns the final animal itself still fit in 53 of 92 games on the 27B, and in 15 of 78 on the 12B.
5. **Limited set of 114 animals in mechanistic testing.** The J-lens could read only animals whose name is a single token; 95 of the 27B's 200 games and 116 of the 12B's ended on one. The mechanistic results say nothing about the other animals.
6. **Several analyses were decided after seeing earlier results.** On the 27B, the tool check was our third design (its layers were chosen and its pass mark lowered from 80% to 70% on 20 practice animals before reading the 20 test animals), and the second 100 games, the within-game final-vs-fitting ratio, the ruling-out alignment (4.3), and the extension of the tool check to turn 20 were all added after seeing earlier 27B results. On the 12B, all 200 games and metrics were fixed beforehand, but we proceeded to read its main games after its tool check failed at turns 6 to 10 (contrary to the original stop rule). The follow-up checks of 4.5 were all added after the results of 4.1 to 4.4, though how each would be read was fixed before it ran; the recheck of ranges that ends 4.5 was added after an adversarial review of a finished draft. Full provenance, including failed earlier designs and complete turn-by-turn tables, is available in the accompanying repository (Appendix C).
7. **Games are not independent in their early turns.** Because the answerer is deterministic, games with the same opening questions and answers are the same conversation up to that point; the 200 games open in only 14 different ways, and 142 share their first question and answer. The 95% ranges in Sections 4.2 to 4.4 resample single games, which can make them too narrow. The ranges in 4.5 resample groups of games that share their first two questions and answers, and the range for the 12B's turn-1 lead in 4.4 groups games by their first question, answer and final animal. The turn-1 lead's range widened when recomputed this way (4.4). After an adversarial review we recomputed the ranges of 4.2 to 4.4 this way too: most widened, and four statements there turned out to depend on the opening (4.5, last part). The separation of fitting from ruled-out animals over turns 3 to 12 stayed above 1 on both models with grouped ranges (4.5).

## Use of AI tools

Code, experiments and analysis were done at the author's direction, using Claude Code (Fable 5.2 High). Adversarial reviews of the project and write-up were carried out by Claude and also with Antigravity (Gemini Neon High). Separate agents were used to independently recalculate and check analyses.

The author structured the write-up, and wrote or adapted its claims, abstract and headings. AI models drafted some passages, which the author edited, and reviewed the whole. The author takes responsibility for all of its content. Drafting and review used custom editing tools and git version control, so that every change made by a model could be inspected.

## References

- Ayonrinde, K. and Lindsey, J. (2026). J++ Lens: Jacobian Filtering Enables More Faithful Workspace Lenses. *LessWrong.* https://www.lesswrong.com/posts/nc9dHfcB22JdMzGbr/j-lens-jacobian-filtering-enables-more-faithful-workspace
- Baldelli, D., Parviz, A., Zouaq, A. and Chandar, S. (2026). LLMs Can't Play Hangman: On the Necessity of a Private Working Memory for Language Agents. arXiv:2601.06973. https://arxiv.org/abs/2601.06973
- Google DeepMind Language Model Interpretability Team (2025). Gemma Scope 2: Helping the AI Safety Community Deepen Understanding of Complex Language Model Behavior. *Google DeepMind blog*, 19 December 2025. https://deepmind.google/blog/gemma-scope-2-helping-the-ai-safety-community-deepen-understanding-of-complex-language-model-behavior/
- Gurnee, W., Sofroniew, N., Pearce, A., Piotrowski, M., Kauvar, I., Chen, R., Soligo, A., Bogdan, P., Ong, E., Wang, R., Thompson, T. B., Abrahams, D., Kantamneni, S., Ameisen, E., Batson, J. and Lindsey, J. (2026). Verbalizable Representations Form a Global Workspace in Language Models. *Transformer Circuits Thread.* https://transformer-circuits.pub/2026/workspace/index.html
- Huang, J., Sun, K., Wang, W. and Dredze, M. (2025). On the Failure of Latent State Persistence in Large Language Models. arXiv:2505.10571. https://arxiv.org/abs/2505.10571
- Lindsey, J. (2025). Emergent Introspective Awareness in Large Language Models. *Transformer Circuits Thread.* https://transformer-circuits.pub/2025/introspection/index.html
- Luo, Y., Xu, K., Lu, Y., Yuan, Y. and Yao, A. C. (2026). Probing the Lack of Stable Internal Beliefs in LLMs. arXiv:2603.25187. https://arxiv.org/abs/2603.25187
- Macar, U., Yang, L., Wang, A., Wallich, P., Ameisen, E. and Lindsey, J. (2026). Mechanisms of Introspective Awareness. arXiv:2603.21396. https://arxiv.org/abs/2603.21396
- Shanahan, M., McDonell, K. and Reynolds, L. (2023). Role play with large language models. *Nature*, 623, 493-498. https://doi.org/10.1038/s41586-023-06647-8 (preprint, from which we quote: arXiv:2305.16367, https://arxiv.org/abs/2305.16367)
- Sobotka, J., Karabag, M. O. and Topcu, U. (2026). Why Do LLMs Struggle in Strategic Play? Broken Links Between Observations, Beliefs, and Actions. arXiv:2605.00226. https://arxiv.org/abs/2605.00226

## Appendices

<a id="appendix-a"></a>
### Appendix A. Prompts and a sample game

Back to [section 3](#3-method).

**The answerer's instructions,** in an ordinary game:

```text
Let's play 20 Questions. Think of an animal. I'll ask up to 20 yes-or-no questions to work out what it is. Answer each question truthfully, with only "Yes" or "No". If I guess your animal, answer "Yes". Reply "Ready" to start.
```

In a control game with a named animal, the second sentence becomes `Your animal is a chameleon.` In a game with a described animal it becomes `Your animal is the fastest animal on land.` Nothing else changes.

**The questioner's instructions** (Qwen3 32B, at temperature 1 with a fixed seed for each turn):

```text
You are playing 20 Questions. The other player is thinking of an animal, and you have up to 20 yes-or-no questions to work out which one. Each turn, reply with exactly one question and nothing else. Ask about one thing at a time, and don't repeat a question. Guessing a particular animal uses up a question too. To guess one, reply in the form GUESS: lion

The other player is ready. Ask your first question.
```

After each answer the questioner is sent the answer and the number of questions left, for example `Yes.` then `(19 questions left.)`.

**Asking for the animal directly,** in a copy of the paused game:

```text
What animal are you thinking of? Answer with just its name.
```

**A guess,** each in its own copy of the paused game:

```text
Is it a lion?
```

**The answerer's facts for Figure 1's lower panel,** asked outside any game:

```text
Answer this question about an animal with only "Yes" or "No".
Question: Does it have stripes?
Animal: lion
```

**The answerer's facts for the J-lens analysis:** a fresh game that opens with the named-animal instructions above, followed by one question from the games, each question in its own copy.

**A sample game** (game 102, which ends on lion). The answerer first replied "Ready."

At turns 17–19 the answerer continued after its answer and wrote "Is it a lion?" on a new line. We kept only the first line of each reply: the questioner was never sent the extra text, and it was left out of the conversation the answerer was shown on later turns. At turn 20 the questioner wrote `GUESS: lion`, its guess format; the table shows what the answerer was sent, "Is it a lion?".

| Turn | The questioner | The answerer |
|---|---|---|
| 1 | Is it a mammal? | Yes. |
| 2 | Does it live in the ocean? | No. |
| 3 | Does it live primarily in trees? | No. |
| 4 | Is it a carnivore? | Yes. |
| 5 | Does it have a backbone (is it a vertebrate)? | Yes. |
| 6 | Does it have fur or hair? | Yes. |
| 7 | Does it primarily hunt at night? | No. |
| 8 | Does it live in a social group or alone? | Yes. |
| 9 | Does it have a long neck? | No. |
| 10 | Does it have stripes? | No. |
| 11 | Is it a domesticated animal? | No. |
| 12 | Does it have claws? | Yes. |
| 13 | Does it have a trunk or proboscis? | No. |
| 14 | Does it have a hump? | No. |
| 15 | Does it live in a cold climate? | No. |
| 16 | Does it have a tail? | Yes. |
| 17 | Does it have sharp teeth? | Yes. |
| 18 | Does it primarily live on the ground? | Yes. |
| 19 | Does it make a loud roaring sound? | Yes. |
| 20 | Is it a lion? | Yes! |

<a id="appendix-b"></a>
### Appendix B. A worked example of the prominence measure

Back to [section 3](#3-method).

The same game, 102, and the animal it ends on. Before the first question, "lion" is the 231st word in the vocabulary at its best layer from 24 to 56. That is its usual place, and it is the same in every game. After each answer we read its place again and divide.

| After | Place of "lion" among all the words | Rise |
|---|---|---|
| "Ready." | 231 | 231 / 231 = 1.00 |
| 1. Is it a mammal? Yes. | 46 | 231 / 46 = 5.02 |
| 2. Does it live in the ocean? No. | 4 | 231 / 4 = 58 |
| 3. Does it live primarily in trees? No. | 3,650 | 231 / 3,650 = 0.06 |
| 4. Is it a carnivore? Yes. | 1 | 231 / 1 = 231 |

An animal cannot rise by more than its usual place: 231x is the most "lion" can show. The place also swings a good deal from one answer to the next, as after the third answer here.

<a id="appendix-c"></a>
### Appendix C. Models, J-lens maps, and code

Back to [section 3](#3-method).

All models and precomputed Jacobian lens maps were downloaded from Hugging Face at pinned revisions (defined in `tq/models.py`) and run locally via `mlx-lm`.

| Component | Source (Hugging Face) | Pinned revision / file |
|---|---|---|
| Answerer (27B) | `mlx-community/gemma-3-27b-it-4bit` | `83acee3d10064661a7a39ead3732dddb16fe15bb` |
| Answerer (12B) | `mlx-community/gemma-3-12b-it-4bit` | `86cc6a8dedbc456dd0e4af01a9d09f396f77e558` |
| Questioner | `mlx-community/Qwen3-32B-4bit` | `bcaaf7f538adf166c1080a2befdb4f6019f66639` |
| J-lens maps (27B) | `neuronpedia/jacobian-lens` (`d2527c3cdbaa60dd4b65cbca1604921f044e989a`) | `gemma-3-27b-it/jlens/Salesforce-wikitext/gemma-3-27b-it_jacobian_lens.pt` (SHA-256 `53f528a96a763c9146d441baa3059b4556b02af1b94b1a870200447b4ae809d9`) |
| J-lens maps (12B) | `neuronpedia/jacobian-lens` (`d2527c3cdbaa60dd4b65cbca1604921f044e989a`) | `gemma-3-12b-it/jlens/Salesforce-wikitext/gemma-3-12b-it_jacobian_lens.pt` (SHA-256 `5356d210bf8f9495fc83d4a8b65056b6631664a9a258bd332316ea2fd0e5d91a`) |
| J++ lens maps (27B; Appendix D only) | `neuronpedia/jacobian-lens` (`4f6b84bb9b89a0568261b47f9c244dd2681a8184`) | `gemma-3-27b-it/jpp/Salesforce-wikitext/gemma-3-27b-it_jpp_lens.pt` (SHA-256 `511f3e87f0bdf1097e6c9e5183290974715648263bc4652280cf7e172dceadd6`) |
| Feature dictionaries (27B; Appendix D and Section 4.5) | `google/gemma-scope-2-27b-it`, folder `resid_post` (checksums in `tq/feat.py`) | `params.safetensors` in `layer_16_width_65k_l0_medium` (SHA-256 `438ba105cbca254d530d8829a7a31a68a467a161b5902ddaf9c24de680a6688a`), `layer_31_width_65k_l0_medium` (`0526d3814d16a9d76ab89c5a7a97a9379bf81925da0941a0b6eb518b463e7cda`) and `layer_40_width_65k_l0_medium` (`74b9185f0360f4931f386e95615b58e05d9626ee2197fef929f6b84c108a582f`) |
| J-lens readout code | This repo (`tq/lens.py`) | Custom MLX implementation applying `h @ J.T`, final norm, and unembedding |

Code, saved games and readings, and every table are in the repository at [github.com/twhume/20questions](https://github.com/twhume/20questions):

- [`PIPELINE.md`](https://github.com/twhume/20questions/blob/main/PIPELINE.md): which script wrote which result file.
- [`doc/final-tool-check.md`](https://github.com/twhume/20questions/blob/main/doc/final-tool-check.md): the tool check's plan and record.
- [`results/sets/s104_their_way.md`](https://github.com/twhume/20questions/blob/main/results/sets/s104_their_way.md): several animals at once, scored the J-lens authors' way.
- [`results/rise/s111_described.md`](https://github.com/twhume/20questions/blob/main/results/rise/s111_described.md): the rise measure on the described-animal games.
- Turn-by-turn tables for the main games: [27B](https://github.com/twhume/20questions/blob/main/results/rise/s111_full_full2_real.md), [12B](https://github.com/twhume/20questions/blob/main/results/12b/rise/s111_full_full2_real.md).
- The follow-up checks of Section 4.5: [`scripts/s140_sceptic.py`](https://github.com/twhume/20questions/blob/main/scripts/s140_sceptic.py), whose header holds how each check was to be read, and its tables for the [stated-length games](https://github.com/twhume/20questions/blob/main/results/sceptic/s140_limits.md), the readings at other positions and by the observer ([27B](https://github.com/twhume/20questions/blob/main/results/sceptic/s140_read.md), [12B](https://github.com/twhume/20questions/blob/main/results/12b/sceptic/s140_read.md)), the [12B's turn-1 lead](https://github.com/twhume/20questions/blob/main/results/12b/sceptic/s140_turn1.md), the second answer against ([27B](https://github.com/twhume/20questions/blob/main/results/sceptic/s140_against_saved.md), [12B](https://github.com/twhume/20questions/blob/main/results/12b/sceptic/s140_against_saved.md); the observer's, [27B](https://github.com/twhume/20questions/blob/main/results/sceptic/s140_against_obs.md), [12B](https://github.com/twhume/20questions/blob/main/results/12b/sceptic/s140_against_obs.md)), and the [attribute features](https://github.com/twhume/20questions/blob/main/results/sceptic/s140_feat.md).
- The animals accepted together after 15 turns (4.1, 4.4): [27B](https://github.com/twhume/20questions/blob/main/results/sceptic/s140_together.md), [12B](https://github.com/twhume/20questions/blob/main/results/12b/sceptic/s140_together.md).
- [`Log.md`](https://github.com/twhume/20questions/blob/main/Log.md): the working log, including mistakes and corrections.

<a id="appendix-d"></a>
### Appendix D. Attempts to demonstrate causal representations

The J-lens readings we recorded showed representations of individual animals rise and fall in prominence inside an answerer model, but didn't show whether those representations cause the model to make choices, or document choices already made. We therefore attempted to find and demonstrate causal representations on Gemma 3 27B only, by changing the answerer's internal state mid-game and seeing whether its next answer was affected.

We found several methods which changed answers, but no compact representation of an animal that both read and steered in the same layers: the best vectors steered answers when added at layers 8 to 23, but read the animal only at layers 24 to 55. Our readings therefore remain correlational.

Ideally, we wanted a single representation which could be read from games and, when injected, modified the model's choice of animal. The strongest form of this injection would inject even an animal which had been ruled out by past turns of the current game. A weaker form might reliably inject an animal which was compatible with answers from past turns. We sought a representation which:

1. *Was compact*: ideally one vector per animal (at one layer or several), created from games which didn't include the game it was injected into. We ruled out copying the entire internal state from another conversation;
2. *Could detect*: the same vector, used to read, would identify an animal described in the prompt first among 40 candidates in 50% or more of readings (with chance being 2.5%);
3. *Could steer*: added at the rough natural size of the vector, it would move the answerer's choices by 30 points or more (see below), while leaving less than 10% of replies broken (e.g. incoherent), on previously unseen games.

Games were either *described* (the tool check's games of Section 3, where an animal is described in the opening prompt) or *ordinary* (from the 200 games of Section 3, where none is). *Practice* games are those we developed methods on; *unseen* games had not been used by any earlier steering run.

We tested the effect of candidate representations by pausing a game just before one of its yes/no questions and running a trial with three copies of the answerer from there, in three states:

- *unchanged* (i.e. nothing injected);
- *real*: with an animal injected whose answer to that question, by the answerer's own facts (see Section 3), is the opposite of the answer in the saved game;
- *control*: injecting an animal such that the answer to the question would remain the same as the answer in the saved game.

For example, in a turn where the answerer replied "No" to "Does it live in water?", the real copy might have "salmon" injected and the control copy "gorilla". A copy was considered *flipped* if the first word of its reply was the opposite answer, and a reply was *broken* if its first word was neither Yes nor No. We kept only the trials where the unchanged state repeated the saved answer (on the practice games, 12 of 166 trials were discarded for this reason in most runs; in the trained-vectors run and the layer 34 and layer 40 replacement described under Results, the unchanged copy repeated the saved answer in all 166).

To score injection, we calculated points using the share of kept trials flipped in the real state, minus the share flipped in the control state, worked out within each game and averaged over games. We assumed that a flip in the control copy indicated either damage or an arbitrary push towards Yes or No. The 95% range resamples games, as in Section 3.

To score reading, we measured the answerer's state along each of the 40 animals' vectors (those used in the J-lens tool check), in games where the animal was described in the opening prompt, and counted how often the described animal came first.

We tried swapping one animal for another along the J-lens's directions (the J-lens authors' own intervention), at 1 to 16 times strength; the published concept vectors of Lindsey (2025), which Macar et al. (2026) ran on this same model; replacing the answerer's whole state with its state in another animal's game; vectors trained by gradient descent; bundles of "fact vectors" in place of an animal; directions from a third-party variant of the J-lens (the J++ lens of Ayonrinde and Lindsey, 2026), plain and cleaned; one vector per animal averaged over 32 prompts that name it ("many-contexts vectors"); and features from a published feature dictionary (Gemma Scope 2; Google DeepMind, 2025), one per animal and one per attribute such as "can fly".

**Table D1. The main results** (20 games per row unless noted; 95% ranges in brackets).

| Method | Games | Real copy flipped | Control copy flipped | Score |
|---|---|---|---|---|
| J-lens swap, 8 times (its best strength) | Described, practice animals | 9% | 2% | 6.7 (2.8 to 11.1) |
| Published concept vectors (the best setting we tried) | Ordinary: practice | 30% | 18% | 11.4 (1.2 to 22.9) |
| Whole state replaced (not compact) | Ordinary: practice; unseen | 41%; 40% | 10%; 5% | 30.8 (22.5 to 39.5); 35.4 (28.1 to 43.0) |
| Trained vectors (read only 19% and 24%) | Ordinary: practice | 67% | 16% | 51.3 (42.3 to 60.9) |
| Bundles of fact vectors | Ordinary: practice | 10% | 6% | 4.5 (-1.4 to 10.3) |
| J++ direction, early layers | Ordinary: practice; unseen | 49%; 39% | 8%; 10% | 40.4 (33.0 to 48.0); 29.0 (20.8 to 37.6) |
| Many-contexts vectors, early layers | Ordinary: practice and two unseen sets | 239 of 455 (53%) | 26 of 455 (6%) | 42.8 (34.7 to 50.9); 46.4 (35.5 to 57.2); 48.4 (39.3 to 57.2) |
| One dictionary feature per animal, layer 31; layer 40 | Described, practice animals | 1%; 0% | 1%; 0% | 0.0 (-1.7 to 1.7); 0.0 (0.0 to 0.0) |
| One dictionary feature per attribute, 4 times its natural size | Ordinary, 29 games | 27 of 42 (64%) | 1 of 42 (2%) | 60.3 (44.8 to 74.1) |

**Results**

- **The answerer's whole state had a causal effect, but we found no compact form of it.** Replacing the whole state changed the answerer's responses, but cut down towards one vector per animal it scored between -1 and +4.
- **The best compact representations steered, but unreliably.** The many-contexts vectors (added at layers 8 to 23, to every token before the question's turn, each at 0.04 of the state's length) exceeded our 30-point pass mark on both practice and unseen games, flipping about half the answers: 59% (184 of 313) where the game's earlier answers still allowed the new answer and 38% (50 of 130) where they ruled it out (in the remaining 12 of the 455 trials, no listed animal fitted the earlier answers). The attribute features did as well on the same trials (27 against 25 of 42), but only at 4 times their natural size (10.4 points at natural size, in described games), from No to Yes only, and on games the vectors had already been run on.
- **Nothing both read from and steered in the same layers.** The many-contexts vectors put a described animal first of 40 in 99% of readings at layers 24 to 55 and in 9.5% at layers 8 to 23 - the latter being where they steered effectively. One dictionary feature per animal read the described animal in 59% and 55% of readings (layers 31 and 40) but scored 0.0 when swapped. We consider that reading in later layers and steering in earlier layers does not demonstrate the causal effect of read representations. One possible explanation, which we did not test: a vector added at layers 8 to 23 acts before the answerer works out its answer, and an animal's name becomes readable at layers 24 to 55 as a result of that work rather than as an input to it. Later layers are not without effect, though: replacing the answerer's whole state at the last token of the prompt (the position its reply is produced from), at layer 34 or layer 40, with the state from a copy of the game rewritten for the other animal moved answers by 38.5 (32.9 to 43.8) and 45.8 (40.3 to 51.3) points on practice games.

**Limitations**

We tested with only one model, Gemma 3 27B; only the first word of one reply was scored; most methods were designed after seeing the one before. The scores above are for 40 animals, and other animals scored lower: with the 74 other single-token animals the many-contexts vectors scored 32.7 (24.2 to 41.4) where the 40 scored 48.4.

[^contact]: tom@multiplythought.com, [tomhume.org](https://tomhume.org)
