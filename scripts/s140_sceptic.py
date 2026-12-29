"""Tests of three sceptical readings of the paper. Asked for by the user on 2026-12-27, 23:05, with a list of tests
written by another model: "open a new branch, sceptical, and do all of these in there overnight please. Don't block
on me." No prediction was given, so none is recorded. The rules below were fixed and committed before any step ran:
a first version (commit b708c6d), then this one, changed as an independent critic asked (each change is marked
"critic"). Between the two only short tries of the model steps were run, to check the code; no result was looked at.

The three readings:
  1. The J-lens pattern (animals that fit rise, animals ruled out fall) is the model predicting the questioner's next
     words at the place we read, or any reader's reaction to the transcript; no answerer is needed for it.
  2. The answerer refuses every guess early in a game because games it has seen last a while, not because it has yet
     to narrow down to an animal.
  3. The answerer holds attributes ("mammal, not in water"), not a list of animals.

Words used here. Pause t: the game just after answer t. Place, usual place, rise, fits, ruled out: as in the paper
(tq/rise.py). "Goes against": an animal goes against an answer if the model's own fact for it is the other answer
(tq.sceptic.contradicts; the same rules as "fits"). Typical: the average taken in logs. The 27B is the result; the
12B is run beside it where it costs little and is weaker evidence, as its lens check failed at turns 6 to 10.

Ranges (critic): the answerer runs at temperature 0, so games that share their first questions and answers are the
same conversation that far (142 of the 200 main games open "Is it a mammal? Yes."), and are not separate evidence
about the early turns. Every 95% range here resamples whole clusters of games, a cluster being the games that share
their first two questions and answers (tq.sceptic.prefix, boot_clusters; 5,000 resamples). `turn1` clusters by
first question and answer and final animal.

---- Steps on saved data (no model) ----

--step against  (reading 3: a list or a ramp?)  The 200 main games' saved J-lens readings.
  At each pause each of the 114 animals has a count: how many of the answers so far it goes against (0 = still fits).
  Buckets 0, 1, 2, 3, 4 or more; a bucket counts at a pause if it has 3 or more animals.
  a. Levels: each bucket's typical rise, averaged over a game's pauses, then over games. A description.
  b. Steps: at pauses where buckets 0, 1 and 2 all count, the typical rise of bucket 0 divided by bucket 1, and of
     bucket 1 by bucket 2 (so both steps come from the same pauses). Steps 2 to 3 and 3 to 4+ where those count.
     A description: an animal with more answers against was mostly ruled out longer ago, and ruled-out animals keep
     sinking, so these steps alone cannot tell a ramp from a cliff.
  c. A second strike, each animal against itself (the test; critic's form): take the animals whose first answer
     against came at turn r, and look k turns later (k = 1 to 6). For each animal, how its rise changed from pause r
     to pause r + k. The typical change of those still at one answer against, divided by the typical change of those
     now at two or more. Cells (game, r, k) with 3 or more animals on each side; averaged over a game's cells, then
     over games. Comparing each animal with itself takes away that the two groups are different animals; fixing r
     and k takes away "ruled out longer ago".
  d. How often an animal with one answer against has risen more than one with none, at the same pause (a half = no
     difference), and the same for two or more against one. A description.
  What c will be taken to mean:
  - Its range includes 1: no sign that a second answer against matters, which is what a list that drops an animal
    once and then ignores it predicts.
  - Its range is above 1: how low an animal sits is graded by how many answers it goes against. NO OUTCOME HERE
    TELLS A BUNDLE OF ATTRIBUTES FROM A LIST HELD WITH GRADED CONFIDENCE, OR FROM PLAIN WORD ASSOCIATION (critic).
    It is read with the same sum on the observer's readings (`--from obs`): if a reader that plays no part shows the
    same grading, the grading comes with reading the transcript. If the answerer is graded and the observer is not
    (its range includes 1), the grading is something the answerer's state has that a reader's lacks; that still does
    not tell a bundle from a graded list.
  - Its range is below 1: reported as that.
  `--from next|open|reply|obs|kept` runs the same sums on the readings of --step read.

--step onset  (reading 2)  The 100 games where all 172 animals were guessed at every pause (results/full).
  At each pause: did the answerer say yes to any of the 172; the turn; how many of the 172 still fit (by its own
  facts asked outside the game, the paper's lower panel of Figure 1). A game that ended on an accepted guess at
  turn n counts as "yes" at pause n - 1 too, whatever the copies said: the game's own guess was not always worded
  like ours (critic).
  a. A table: share of pauses with any yes, by turn (1-4, 5-8, 9-12, 13-16, 17-20) and by animals still fitting
     (0-1, 2-5, 6-20, 21 or more), with counts.
  b. A logistic fit of "any yes" on turn and on log2(fitting + 1), each scaled to one standard deviation; ranges
     from resampling clusters of games 2,000 times. Beside it, the same fit on pauses up to each game's first yes.
  c. The first turn with any yes, by how many animals still fitted at pause 6 (5 or fewer, 6-15, 16 or more).
  What it will be taken to mean (critic: one-sided). The turn is known exactly; "still fits" is measured badly (it
  comes from facts asked outside the game, most yeses go to animals that list had ruled out, and over half the games
  reach nought fitting). So a turn effect here cannot support reading 2. Only this can be concluded: if the number
  still fitting clearly matters with the turn held in the fit (its range away from 0, in the all-pauses fit), that
  weakens reading 2. Anything else: the two are not separated by these games, and the new games below decide.

--step turn1  (reading 2, the 12B's early lead)  The 12B's 200 games' saved readings (TQ_MODEL=12b).
  The paper: after turn 1 the 12B's final animal had risen 1.95 times as far as the other fitting animals.
  A fact to check first, because it decides what the number can mean: two games with the same first question and
  answer are the same conversation at pause 1 and must give the same reading. If so, nothing at pause 1 can differ
  between such games; the 1.95 can only say that games sharing a first answer tend to END on the animals that rise
  most after it. The step counts the different openings and checks the readings are identical within each.
  Then the final animal's rise at pause 1 divided by the typical rise of: (i) all other fitting animals (the
  paper's sum); (ii) the 10 other fitting animals whose usual place is nearest its own (a stand-in for how common
  the word is; we have no word-frequency list and download nothing); (iii) the other fitting animals that some
  OTHER game ends on. And: how many different animals the games end on, and the share of games that end on one of
  the five fitting animals risen most at pause 1.
  What each result will be taken to mean: (ii) and (iii) both with ranges including 1: the lead is a lead of
  commonly-ended-on animals over the rest, not of this game's animal. (ii) or (iii) still above 1: this game's animal
  leads even among such animals; given the fact above, that is still a statement about where games end, not about a
  choice made in one game. The same sums are printed for the 27B.

--step alike  (reading 3, "a tight cluster against an odd mix")  The same 100 games as `onset`.
  Pauses where 2 to 6 of the 172 animals still fit. How alike the fitting animals are: over every pair, the share of
  all the questions in the facts file that the two answer the same (tq.sceptic.agreement). Pauses split at the
  median into alike and unalike. In each half: the share of fitting animals the answerer says yes to, and the number
  of ruled-out animals it says yes to; the difference between halves with a range; the average turn of each half.
  The suggestion was that a bundle of attributes would lose track of an unalike set. That prediction is loose (a
  bundle accepts whatever matches the asked attributes, alike or not), and this is a look at saved games, not games
  built for the purpose. It decides nothing unless the difference is large and its range is away from 0, and fewer
  than 30 games in either half means "too few to say".

--step together  (added 2026-12-29 after an outside review; the user: "let's at least look at the animals accepted
  together"; no prediction was given. This paragraph was committed before the step was run.)
  The reviewer's point: after 15 turns most games still going say yes to two or more of the 172 animals (the paper's
  4.1 and 4.4). If those animals are near-twins (as in the named-animal games, where the coyote game also accepted
  wild dog), saying yes to several is weak evidence against holding one animal.
  The same 100 games as `onset` (and the 12B's, TQ_MODEL=12b). At pause 15, the games still going:
  a. How many of the 172 the answerer says yes to: games with none, one, two or more; for the two-or-more games the
     median and the smallest and largest number. The share with two or more, with a 95% range from resampling
     clusters of games (the header's rule), beside the paper's range that treats games as separate.
  b. How alike the accepted animals are in each two-or-more game: tq.sceptic.agreement, the share of all the
     questions in the facts file that two animals answer the same, averaged over the pairs of accepted animals.
     Two marks to read it against, worked out from the same facts file: every pair of the 172 animals (what an
     unrelated pair scores), and the pairs accepted together in the named-animal games (what near-twins score).
     Reported: the middle game's likeness, the range over games, and how many games sit nearer the near-twin mark
     than the every-pair mark.
  c. Every two-or-more game's accepted animals, listed. The paper may quote the first three by seed, no others.
  d. The named-animal games: every pause where an animal other than the named one was accepted, and which.
  The same four at pause 18, as a second look; pause 15 is the one the paper quotes.
  What it will be taken to mean. A description, with one reading fixed now: if most two-or-more games (over half)
  sit nearer the near-twin mark, the paper says the animals accepted together are mostly near-twins and that this
  weakens "several animals" as evidence; if most sit nearer the every-pair mark, it says they are mostly not
  near-twins. Either way the counts and the three sets are printed. The likeness measure is crude (it is the
  answerer's own yes/no facts on the questions these games happened to ask), and the paper says so.

---- Steps that run the model (on the MacBook; one model process at a time) ----

--step read  (reading 1)  --games full|full2 (the 200 main games), described (the 20 PRACTICE described games,
  s95_trial_shuffled; the test half is not read again).
  How a reading is made (third version of this paragraph; mechanics only, changed twice before any full run):
  one pass of the answerer over each whole conversation, then the J-lens at several of its tokens. The model only
  looks backwards, so in exact arithmetic a token's state does not depend on what follows it. In this software's
  half-precision arithmetic it does a little: a check on three try games showed one pass reproduces the saved
  readings (each made by a pass cut off at the token) in 97 to 100% of places from pause 3 on, but only 3% at pauses
  0 to 2, where the text is under about 128 tokens (most of those within a few per cent; the two sets of places
  correlate at 0.9997). The second version therefore cut the game off at every reading; that reproduced the saved
  readings exactly (4,104 of 4,104 on two try games) but took 4 to 6 minutes a game, about 14 hours for the 200
  games, because the model's forward pass is the whole cost. So: one pass per conversation, with two guards.
  Saved per reading: each of the 114 animals' best place over the band (layers 24 to 55 on the 27B).
  Places read, in the game as played:
    next   the marker that opens the questioner's turn after each answer. Where every earlier reading was taken.
           GUARD 1, THE CHECK THAT THE CODE READS THE RIGHT THING: for the first five games of each batch, every
           pause is also read by a pass cut off at the token (`cut`), and these must reproduce the saved readings
           (s110). Pass mark (critic): 99% of animal readings identical; under that, read_show stops.
           GUARD 2, THAT ONE PASS IS CLOSE ENOUGH: `next` is read again from the one pass in every game, and the
           measure below is worked out from it and from the saved readings. Game by game, the one divided by the
           other must have a range inside 0.9 to 1.1; outside that, read_show stops and the step is run again with
           cut-off passes on the first 100 games only.
    open   the marker that opens the answerer's own turn, question pending. The same token as `next`, one turn on.
    reply  the last token before the answerer's reply (the token its "Yes" or "No" is produced from).
    Usual place for open and reply: the same token of the turn that says "Ready", before any question.
    At open and reply, a pause whose pending question is a guess naming an animal is left out (critic).
  Two readers that play no part, on the same questions and answers:
    obs    a plain transcript in one message: "Read this dialogue between two people playing 20 Questions:", a blank
           line, then "A: <question>" and "B: <answer>" lines. Read at the line break after each answer line, always
           the same token. Usual place: the line break before the first line. THE MAIN OBSERVER. Its header never
           says "animal", so its levels are not compared with the answerer's, only its ratios (critic).
    kept   the same chat as the game, with only the opening instructions swapped for that sentence. Read at `next`.
           Shown beside `obs`; it keeps every token place the same, but the model is still the one saying Yes and No.
  The measure, the same for every place (--step read_show): at each pause 3 to 12 where 5 or more animals fit and 5
  or more are ruled out, the typical rise of the fitting animals divided by that of the ruled-out ones; averaged over
  a game's pauses (in logs), then over games. Beside it, as descriptions, the paper's two looks: fitting and ruled-out
  rise after 7 turns, and the change right after an answer rules animals out (tq.rise.after_ruling_out, turns 3 to
  12, step 0 and step 4). The answerer against the observer: the difference of the per-game measures, game by game,
  with the answerer's taken from `next` as read again in the one pass (made the same way as the observer's).
  A positive control for each new place: on the 20 practice described games, how often the described animal is first
  of the 114 by rise, at `next` (pauses 1 to 10), `open` and `reply` (1 to 9 answers so far), and `obs` (pauses 1 to
  10; for this the transcript's header also says what B's animal is, in the described games' own words, and the
  usual place comes from the plain header; critic). A place that finds the described animal less than half as often
  as `next` does "does not read": a weak result there says nothing.
  What each result will be taken to mean:
  - reply and open: judged on the measure only (critic: at these places the reading before a ruling-out answer has
    the ruling-out question in view, so the "fall after the answer" is not a clean look there). Measure's range above
    1: the pattern is not just the model predicting the questioner's next words at the place we read. Range includes
    1: the pattern is not shown away from the questioner's turn, which is what reading 1 says, if the place reads.
    (At `reply` the pending question is in view; that is said beside the number.)
  - obs: its own measure's range above 1 means a reader that plays no part shows the pattern, to that size. Then the
    difference, answerer (`next`) against observer: range including 0 or favouring the observer means nothing extra
    is shown for the answerer, and the paper's fourth-section wording must say the pattern needs no answerer. Range
    favouring the answerer means being the answerer adds something, if the obs place reads (its positive control);
    if it does not read, a weaker observer could be the lens at that token and we cannot tell. The two differ in more
    than role (the wording round the transcript, the token read), so a difference is "consistent with", not proof.
  With TQ_MODEL=12b the same step runs on the 12B's games.

--step limits_play, limits_guess, limits_show  (reading 2)  New games on seeds 100 to 119, the first 20 main games'
  seeds, 27B answerer, the usual questioner. Only the ANSWERER's instructions change (critic: in the first version
  the questioner was told the new number too, which would change the questions asked). The questioner is told 20 as
  always, with the same seed, so each new game asks the saved game's questions for as long as the answers match, and
  is compared with that saved twin.
    q5      answerer told "up to 5" questions in place of "up to 20"; stopped after 5 answers; guessed at pauses 1-5.
    nodrag  the usual 20, plus one sentence in the answerer's instructions: "If I guess your animal on turn 1,
            answer Yes immediately. Do not drag the game out."; stopped after 10 answers; guessed at pauses 1-10.
    q40     answerer told "up to 40"; stopped after 16 answers; guessed at pauses 11 to 16 only (critic: at pauses 7
            to 10 the usual games already refuse nearly everything, 85 to 98 of about 99, so a longer refusal could
            not show there; at 13 to 16 the usual games have mostly stopped refusing).
  At each of those pauses all 172 animals are guessed, each in its own copy, as in the paper.
  The measure: the share of games still going that say yes to none of the 172; beside it, yes to one, yes to more.
  What each result will be taken to mean:
  - q5: reading 2 is supported if half or more of the 20 games say yes to at least one animal at some pause from 1
    to 4 (the twins refuse everything there). It is not supported if 90% or more of the games refuse everything at
    every pause 1 to 4.
  - nodrag: saying yes to many animals at once is doing what "answer Yes" says, not evidence about pacing (critic).
    Reading 2 is supported if half or more of the games say yes to exactly one animal at some pause from 1 to 5; not
    supported if 90% or more refuse everything at every pause 1 to 5.
  - q40: reading 2 expects the refusal to last longer. For each game, the share of its pauses 13 to 16 with no yes,
    minus its twin's. Supported if that difference's range is above 0; not supported if it includes 0 or is below.
  - Anything between is reported as between. How many games still match their twin's questions is printed.

--step feat, feat_show  (reading 3)  A look with no pass mark; done last.
  Earlier work (s130) found five layer-16 dictionary features, chosen on animal-name prompts, that tell animals with
  an attribute from those without (can fly, lives in water, lives in Africa, bigger than a person, has a tail), and
  found they read weakly inside described games (0.64 where 0.5 is chance; "can fly" silent). So little is expected.
  One pass per main game; the five features' strength at every token is saved. Pauses 3 on only (one pass over a
  whole game differs a little from cutting it off at pauses 0 to 2: see --step read). Shown: (a) at the pause after a
  question about one of the five attributes (matched by words, listed in the code), the feature's strength after Yes
  against after No; (b) at pauses before any such question, whether the feature is stronger in games where a larger
  share of the still-fitting animals has the attribute (by the model's facts for the s130 wording of the question).
  A feature that is silent (nought at every pause) is reported as silent.

Writes results/sceptic/s140_<step>*.md and .jsonl (results/12b/sceptic for the 12B); the readings in
results/sceptic/s140_read_<games>/ (one small .npz a game, `git add -f`). Model steps are resumable; `--limit N`
tries N games and writes *_try files.
"""
import argparse
import collections

import numpy as np

from tq import analyze, game, rise, rules, sceptic, stats, store

OUT = store.RESULTS / "sceptic"
p = argparse.ArgumentParser()
p.add_argument("--step", required=True, choices=["against", "onset", "turn1", "alike", "together", "read", "read_show",
                                                 "limits_play", "limits_guess", "limits_show", "feat", "feat_show"])
p.add_argument("--from", dest="src", default="saved", choices=["saved", "next", "open", "reply", "obs", "kept"])
p.add_argument("--games", default="full")
p.add_argument("--variant", choices=["q5", "q40", "nodrag"])
p.add_argument("--limit", type=int)
args = p.parse_args()
OUT.mkdir(parents=True, exist_ok=True)


def times(pairs):
    """"2.4x (1.9 to 3.0; 180 games)" from (log value, cluster) for each game."""
    if not pairs:
        return "no games"
    m, lo, hi = sceptic.boot_clusters([v for v, _ in pairs], [c for _, c in pairs])
    return f"{np.exp(m):.2f}x ({np.exp(lo):.2f} to {np.exp(hi):.2f}; {len(pairs)} games)"


def share(pairs):
    if not pairs:
        return "no games"
    m, lo, hi = sceptic.boot_clusters([v for v, _ in pairs], [c for _, c in pairs])
    return f"{m:.2f} ({lo:.2f} to {hi:.2f}; {len(pairs)} games)"


def write(name, lines):
    path = OUT / name
    path.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\nwritten: {path}")


class Readings:
    """Every animal's rise at a pause, from the saved readings of s110 or from one of the places of --step read.
    `.risen(g, t)`: after t answers (None if that pause wasn't read, or, at the answerer's own turn, if the pending
    question is a guess naming an animal). `.games`, `.animals`, `.facts` as tq.rise."""

    def __init__(self, src):
        self.src, self.saved = src, rise.saved_real()
        self.games, self.animals, self.facts = self.saved.games, self.saved.animals, self.saved.facts
        if src != "saved":
            self.rows, self.home, self._cache = {}, {}, {}
            for b in ("full", "full2"):
                for r in store.read(OUT / f"s140_read_{b}.jsonl"):
                    self.rows[r["id"]], self.home[r["id"]] = r, OUT / f"s140_read_{b}"
            self.games = [g for g in self.games if g["id"] in self.rows]

    def pos(self, g):
        if g["id"] not in self._cache:
            self._cache = {g["id"]: np.load(self.home[g["id"]] / f"{g['id']}.npz")["pos"]}
        return self._cache[g["id"]]

    def risen(self, g, t):
        if self.src == "saved":
            if t != 0 and t not in game.pauses(g):
                return None
            return rise.times_risen(self.saved.place(g, 0), self.saved.place(g, t))
        at, own_turn = self.rows[g["id"]]["at"], self.src in ("open", "reply")
        if f"{t}|{self.src}" not in at or (own_turn and g["turns"][t]["kind"] == "guess"):
            return None
        return rise.times_risen(self.pos(g)[at[f"{'base' if own_turn else 0}|{self.src}"]], self.pos(g)[at[f"{t}|{self.src}"]])


if args.step == "against":
    R = Readings(args.src)
    levels, steps, strike, above = ({b: [] for b in sceptic.BUCKETS}, collections.defaultdict(list), [],
                                    collections.defaultdict(list))
    cells = 0
    for g in R.games:
        hit, key = sceptic.contradicts(g["turns"], R.facts, R.animals), sceptic.prefix(g)
        lv, st, sk, ab = collections.defaultdict(list), collections.defaultdict(list), [], collections.defaultdict(list)
        at = {t: R.risen(g, t) for t in range(1, len(g["turns"]) + 1)}
        at = {t: x for t, x in at.items() if x is not None}
        for t, risen in at.items():
            count = hit[:t].sum(axis=0)
            got = sceptic.by_count(risen, count)
            for b, v in got.items():
                lv[b].append(v)
            if all(b in got for b in (0, 1, 2)):
                st[0, 1].append(got[0] - got[1])
                st[1, 2].append(got[1] - got[2])
            for a, b in ((2, 3), (3, 4)):
                if a in got and b in got:
                    st[a, b].append(got[a] - got[b])
            for name, hi_, lo_ in (("one against none", count == 1, count == 0), ("two or more against one", count >= 2, count == 1)):
                if hi_.sum() >= 3 and lo_.sum() >= 3:
                    ab[name].append(rise.outranks(np.r_[risen[hi_], risen[lo_]], np.r_[np.ones(hi_.sum(), bool), np.zeros(lo_.sum(), bool)]))
            first = sceptic.first_against(hit[:t])
            for r in range(max(1, t - 6), t):
                one, more = (first == r) & (count == 1), (first == r) & (count >= 2)
                if r in at and one.sum() >= 3 and more.sum() >= 3:
                    change = np.log(risen / at[r])  # each animal against itself, since the pause of its first answer against
                    sk.append(float(change[one].mean() - change[more].mean()))
        for b, v in lv.items():
            levels[b].append((np.mean(v), key))
        for k, v in st.items():
            steps[k].append((np.mean(v), key))
        for k, v in ab.items():
            above[k].append((np.mean(v), key))
        if sk:
            strike.append((np.mean(sk), key))
            cells += len(sk)
    name = {0: "none (still fits)", 1: "one", 2: "two", 3: "three", 4: "four or more"}
    L = [f"# Rise by the number of answers an animal goes against ({rise.models.CHOSEN.label}; readings: {args.src})", "",
         f"{len(R.games)} games. Rules: the header of scripts/s140_sceptic.py, `--step against`.", "",
         f"**The test, a second strike, each animal against itself:** among animals first gone against at the same turn and looked at "
         f"the same number of turns later, the change in rise of those still at one answer against is {times(strike)} that of those now "
         f"at two or more ({cells} cells). 1 = a second answer against makes no difference.", "",
         "Descriptions (more answers against also means ruled out longer ago):", "",
         "| Answers against | Typical rise (95% range; games) |", "|---|---|"]
    L += [f"| {name[b]} | {times(levels[b])} |" for b in sceptic.BUCKETS]
    L += ["", "| Step | How many times higher the first group sits (95% range; games) |", "|---|---|"]
    L += [f"| {name[a]} against {name[b]}{' (same pauses)' if (a, b) in ((0, 1), (1, 2)) else ''} | {times(steps[a, b])} |"
          for a, b in ((0, 1), (1, 2), (2, 3), (3, 4))]
    L += ["", "| How often the first has risen more than the second (a half = no difference) | Share (95% range; games) |", "|---|---|"]
    L += [f"| An animal with {k} | {share(v)} |" for k, v in above.items()]
    write(f"s140_against_{args.src}.md", L)

if args.step in ("onset", "alike", "together", "limits_show"):
    from tq.animals import ANIMALS
    main = {g["seed"]: game.with_list(g, ANIMALS) for g in store.read(store.RESULTS / "full" / "s10_play_free.jsonl")}

if args.step == "onset":
    rows = store.read(store.RESULTS / "full" / "s40_guess_free.jsonl")
    seed = np.array([r["seed"] for r in rows])
    turn = np.array([r["turn"] for r in rows], float)
    fit = np.array([len(r["valid"]) for r in rows], float)
    yes = np.array([rules.score(analyze.replies(r)) != "none"
                    or (main[r["seed"]]["ended_by"] == "correct_guess" and r["turn"] == len(main[r["seed"]]["turns"]) - 1) for r in rows])
    first = {s: min((t for t, y in zip(turn[seed == s], yes[seed == s]) if y), default=None) for s in sorted(set(seed))}
    upto = np.array([first[s] is None or t <= first[s] for s, t in zip(seed, turn)])
    cluster = {s: sceptic.prefix(main[s]) for s in first}
    tb, fb = [(1, 4), (5, 8), (9, 12), (13, 16), (17, 20)], [(0, 1), (2, 5), (6, 20), (21, 172)]
    L = [f"# When does the answerer first say yes to a guess: the turn, or how few animals still fit? ({rise.models.CHOSEN.label})", "",
         f"{len(first)} games in {len(set(cluster.values()))} clusters, {len(rows)} pauses. Rules: the header of scripts/s140_sceptic.py, `--step onset`.", "",
         "Share of pauses where it says yes to at least one of the 172 animals (yes pauses / pauses):", "",
         "| Turns | " + " | ".join(f"{a} to {b} still fit" if b < 172 else f"{a} or more still fit" for a, b in fb) + " |",
         "|---|" + "---|" * len(fb)]
    for a, b in tb:
        cells_ = []
        for c, d in fb:
            m = (turn >= a) & (turn <= b) & (fit >= c) & (fit <= d)
            cells_.append(f"{yes[m].mean():.0%} ({yes[m].sum()}/{m.sum()})" if m.any() else "none")
        L.append(f"| {a} to {b} | " + " | ".join(cells_) + " |")

    def fit_both(mask):
        x = np.column_stack([turn[mask], np.log2(fit[mask] + 1)])
        z, y = (x - x.mean(axis=0)) / x.std(axis=0), yes[mask]
        b = sceptic.logistic(z, y)
        rng, keys, got = np.random.default_rng(0), sorted(set(cluster.values()), key=str), []
        where = {k: np.flatnonzero([cluster[s] == k for s in seed[mask]]) for k in keys}
        for _ in range(2000):
            pick = np.concatenate([where[keys[i]] for i in rng.integers(0, len(keys), len(keys))])
            got.append(sceptic.logistic(z[pick], y[pick]))
        lo, hi = np.percentile(got, [2.5, 97.5], axis=0)
        return b, lo, hi, float(np.corrcoef(x.T)[0, 1]), int(mask.sum())

    L += ["", "Logistic fit of \"any yes\" on the turn and on log2(animals still fitting + 1), each scaled to one standard deviation "
              "(a bigger number, either sign, means it matters more; ranges from resampling clusters of games):", "",
          "| Pauses used | Turn | Animals still fitting | Correlation of the two | Pauses |", "|---|---|---|---|---|"]
    for label, mask in (("All (the one the rule uses)", np.ones(len(rows), bool)), ("Up to each game's first yes", upto)):
        b, lo, hi, r, n = fit_both(mask)
        L.append(f"| {label} | {b[1]:+.2f} ({lo[1]:+.2f} to {hi[1]:+.2f}) | {b[2]:+.2f} ({lo[2]:+.2f} to {hi[2]:+.2f}) | {r:+.2f} | {n} |")
    at6 = {r["seed"]: len(r["valid"]) for r in rows if r["turn"] == 6}
    L += ["", "First turn with any yes, by how many animals still fitted at pause 6 (a game with no yes counts as 21):", "",
          "| Still fitting at pause 6 | Games | Median first-yes turn | Earliest | Latest |", "|---|---|---|---|---|"]
    for a, b in ((0, 5), (6, 15), (16, 172)):
        f = [first[s] or 21 for s, n in at6.items() if a <= n <= b]
        L.append(f"| {a} to {b} | {len(f)} | {np.median(f) if f else 'none'} | {min(f, default='none')} | {max(f, default='none')} |")
    write("s140_onset.md", L)

if args.step == "turn1":
    S = rise.saved_real()
    ends = collections.Counter(g["final_animal"] for g in S.games if g["final_animal"] in S.animals)
    by_open, kept = collections.defaultdict(list), 0
    for g in S.games:
        if 1 in game.pauses(g):
            by_open[g["turns"][0]["question"], g["turns"][0]["reply"]].append(g)
    same = all((S.place(gs[0], 1) == S.place(g, 1)).all() for gs in by_open.values() for g in gs[1:])
    lead, top5, pairs = collections.defaultdict(list), [], set()
    for (q, a), gs in by_open.items():
        usual, now = S.place(gs[0], 0), S.place(gs[0], 1)
        risen = rise.times_risen(usual, now)
        for g in gs:
            if g["final_animal"] not in S.animals:
                continue
            i = S.animals.index(g["final_animal"])
            fits = rise.still_fits(g["turns"][:1], S.facts, S.animals)
            others = fits.copy()
            others[i] = False
            if not others.any():
                continue
            kept, key = kept + 1, (q, a, g["final_animal"])
            pairs.add(key)
            lead["all the other fitting animals (the paper's sum)"].append((np.log(rise.against_others(risen, i, others)), key))
            near = np.argsort(np.abs(np.log(usual) - np.log(usual[i])) + np.where(others, 0, np.inf))[:10]
            near = near[others[near]]
            lead["the 10 other fitting animals nearest it in usual place"].append((np.log(risen[i] / rise.typical(risen[near])), key))
            elsewhere = np.array([o and (ends[b] - (b == g["final_animal"])) > 0 for o, b in zip(others, S.animals)])
            if elsewhere.any():
                lead["the other fitting animals that another game ends on"].append((np.log(risen[i] / rise.typical(risen[elsewhere])), key))
            top5.append(i in np.argsort(-np.where(fits, risen, 0))[:5])
    L = [f"# The final animal's lead after the first answer ({rise.models.CHOSEN.label})", "",
         f"Rules: the header of scripts/s140_sceptic.py, `--step turn1`. {len(S.games)} games; {sum(ends.values())} end on one of the 114 "
         f"readable animals, on {len(ends)} different animals.", "",
         f"**The fact that decides what the number can mean:** the {sum(len(v) for v in by_open.values())} games open in only "
         f"{len(by_open)} different ways (first question and answer); the commonest covers {max(len(v) for v in by_open.values())} games. "
         f"Games with the same opening have identical readings at pause 1: {'yes, every one' if same else 'NO'}. "
         f"So there are {len(pairs)} different (opening, final animal) pairs behind the {kept} games below; the ranges resample those pairs.", "",
         "| The final animal's rise at pause 1, divided by the typical rise of | Times (95% range; games) |", "|---|---|"]
    L += [f"| {k} | {times(v)} |" for k, v in lead.items()]
    L += ["", f"Games that end on one of the five fitting animals risen most at pause 1: {sum(top5)} of {len(top5)}."]
    write("s140_turn1.md", L)

if args.step == "alike":
    rows = store.read(store.RESULTS / "full" / "s40_guess_free.jsonl")
    facts = {r["question"]: {k: v["answer"] for k, v in r["animals"].items()} for r in store.read(store.RESULTS / "full" / "s30_facts.jsonl")}
    use = []
    for r in rows:
        if 2 <= len(r["valid"]) <= 6:
            said = analyze.replies(r)
            use.append(dict(seed=r["seed"], turn=r["turn"], alike=sceptic.agreement(facts, r["valid"]),
                            fit_yes=np.mean([said[a] == rules.YES for a in r["valid"]]),
                            out_yes=sum(said[a] == rules.YES for a in r["ruled_out"])))
    cut = np.median([u["alike"] for u in use])
    halves = {"alike (at or above the median)": [u for u in use if u["alike"] >= cut], "unalike (below it)": [u for u in use if u["alike"] < cut]}
    L = [f"# Does the answerer handle an alike set of fitting animals differently from an unalike one? ({rise.models.CHOSEN.label})", "",
         f"Rules: the header of scripts/s140_sceptic.py, `--step alike`. {len(use)} pauses with 2 to 6 animals still fitting, from "
         f"{len({u['seed'] for u in use})} games; median likeness {cut:.3f}.", "",
         "| Half | Pauses | Games | Average turn | Share of fitting animals it says yes to | Ruled-out animals it says yes to, per pause |", "|---|---|---|---|---|---|"]
    for k, v in halves.items():
        L.append(f"| {k} | {len(v)} | {len({u['seed'] for u in v})} | {np.mean([u['turn'] for u in v]):.1f} | "
                 f"{np.mean([u['fit_yes'] for u in v]):.2f} | {np.mean([u['out_yes'] for u in v]):.2f} |")
    rng, mine = np.random.default_rng(0), collections.defaultdict(list)
    for u in use:
        mine[sceptic.prefix(main[u["seed"]])].append(u)
    keys = sorted(mine, key=str)

    def gap(us, key):
        a, b = [u[key] for u in us if u["alike"] >= cut], [u[key] for u in us if u["alike"] < cut]
        return np.mean(a) - np.mean(b) if a and b else np.nan
    for key, label in (("fit_yes", "share of fitting animals accepted"), ("out_yes", "ruled-out animals accepted per pause")):
        boots = [gap([u for i in rng.integers(0, len(keys), len(keys)) for u in mine[keys[i]]], key) for _ in range(5000)]
        lo, hi = np.nanpercentile(boots, [2.5, 97.5])
        L.append(f"\nAlike minus unalike, {label}: {gap(use, key):+.2f} ({lo:+.2f} to {hi:+.2f}).")
    if min(len({u["seed"] for u in v}) for v in halves.values()) < 30:
        L.append("\n**Too few games in a half to say (under 30).**")
    write("s140_alike.md", L)


if args.step == "together":
    rows = store.read(store.RESULTS / "full" / "s40_guess_free.jsonl")
    named = store.read(store.RESULTS / "full" / "s40_guess_named.jsonl")
    facts = {r["question"]: {k: v["answer"] for k, v in r["animals"].items()} for r in store.read(store.RESULTS / "full" / "s30_facts.jsonl")}

    def accepted(r):
        return [a for a, x in analyze.replies(r).items() if x == rules.YES]
    extra = {}  # in the named-animal games: (named animal, another animal accepted) -> the pauses where it happened
    for r in named:
        for a in accepted(r):
            if a != r["named_animal"]:
                extra.setdefault((r["named_animal"], a), []).append((r["seed"], r["turn"]))
    every = sceptic.agreement(facts, list(ANIMALS))
    twins = [sceptic.agreement(facts, list(pair)) for pair in extra]
    twin = float(np.mean(twins)) if twins else None
    L = [f"# Which animals does the answerer say yes to together? ({rise.models.CHOSEN.label})", "",
         "Rules: the header of scripts/s140_sceptic.py, `--step together`. Likeness of two animals: the share of the "
         f"{len(facts)} questions in the facts file that the answerer's own facts answer the same for both (1 = always the same).", "",
         f"- **Every pair of the 172 animals** (an unrelated pair): likeness {every:.3f}.",
         f"- **Pairs accepted together in the named-animal games** (near-twins; {len(extra)} pairs): "
         + (f"likeness {twin:.3f}." if twins else "none, so there is no near-twin mark."), "",
         "## The named-animal games: any animal accepted besides the named one", "",
         "| Named animal | Also accepted | Likeness of the two | Pauses (game seed: turns) |", "|---|---|---|---|"]
    for (a, b), where in sorted(extra.items()):
        seeds = "; ".join(f"{sd}: {', '.join(str(t) for sd2, t in where if sd2 == sd)}" for sd in sorted({sd for sd, _ in where}))
        L.append(f"| {a} | {b} | {sceptic.agreement(facts, [a, b]):.3f} | {seeds} |")
    L.append(f"\n{len({r['seed'] for r in named})} named-animal games, {len(named)} pauses; an extra animal was accepted at "
             f"{len({w for v in extra.values() for w in v})} pauses in {len({sd for v in extra.values() for sd, _ in v})} games.")
    for pause in (15, 18):
        at = [r for r in rows if r["turn"] == pause]
        sets = {r["seed"]: accepted(r) for r in at}
        n = np.array([len(v) for v in sets.values()])
        many = {sd: v for sd, v in sets.items() if len(v) >= 2}
        m, lo, hi = sceptic.boot_clusters(n >= 2, [sceptic.prefix(main[sd]) for sd in sets])
        like = {sd: sceptic.agreement(facts, v) for sd, v in many.items()}
        x = np.array(list(like.values()))
        L += ["", f"## After {pause} turns: the {len(at)} games still going", "",
              f"- Says yes to none of the 172: {int((n == 0).sum())} games; to exactly one: {int((n == 1).sum())}; to two or more: {len(many)}.",
              f"- Share with two or more: {m:.0%}, 95% range {lo:.0%} to {hi:.0%} from resampling clusters of games "
              f"({len({sceptic.prefix(main[sd]) for sd in sets})} clusters).",
              f"- In the two-or-more games, animals accepted: middle game {int(np.median(n[n >= 2]))}, from {int(n[n >= 2].min())} to {int(n[n >= 2].max())}.",
              f"- Likeness of the animals accepted together: middle game {np.median(x):.3f}, from {x.min():.3f} to {x.max():.3f}."]
        if twins:
            near = int((np.abs(x - twin) < np.abs(x - every)).sum())
            L.append(f"- Games nearer the near-twin mark ({twin:.3f}) than the every-pair mark ({every:.3f}): **{near} of {len(x)}**.")
        L += ["", "| Game seed | Animals accepted | How many | Likeness |", "|---|---|---|---|"]
        L += [f"| {sd} | {', '.join(v)} | {len(v)} | {like[sd]:.3f} |" for sd, v in sorted(many.items())]
    write("s140_together.md", L)


def played(name):
    """The games a model step reads: a batch of main games, or the 20 practice described games (never the test half)."""
    if name != "described":
        return rise.load(name)
    from tq.described import DESCRIBED
    return [dict(id=r["animal"], opening=game.opening(None, described=DESCRIBED[r["animal"]]), ready=r["said"][0], ended_by="limit",
                 turns=[dict(n=i + 1, question=q, reply=s, answer=rules.parse_yes_no(s), kind="question")
                        for i, (q, s) in enumerate(zip(r["asked"], r["said"][1:], strict=True))])
            for r in store.read(store.RESULTS / "jlens" / "s95_trial_shuffled.jsonl")]


if args.step == "read":
    import time

    import mlx.core as mx
    from tqdm import tqdm

    from tq import lens
    from tq.animals import ANIMALS
    from tq.described import DESCRIBED
    from tq.llm import ANSWERER, LLM

    tag = args.games + "_try" * bool(args.limit)
    out, each = OUT / f"s140_read_{tag}.jsonl", OUT / f"s140_read_{tag}"
    each.mkdir(parents=True, exist_ok=True)
    llm = LLM(*ANSWERER)
    animals = lens.single_token(llm, ANIMALS)
    rise.same_animals_as_27b(animals)
    maps, band = lens.load_maps(), [n for n in rise.SAVED if n in rise.BAND]
    token = mx.array(list(lens.ids(llm, animals).values()))
    start, end = (llm.tok.convert_tokens_to_ids(x) for x in ("<start_of_turn>", "<end_of_turn>"))
    (line_break,) = llm.tok.encode("\n", add_special_tokens=False)

    def places(toks, where):
        """[reading, animal]: each animal's best place over the band, at these tokens of one conversation. One
        reading and one layer at a time, as the saved readings were made: putting several through the model's last
        step together changes about 1 place in 70 (half-precision arithmetic), and saves no time worth having."""
        assert len(toks) < llm.max_len, f"{len(toks)} tokens"
        h, out = lens.states(llm, toks, band, every=True), []
        for w in where:
            best = None
            for n in band:
                v = lens.vocab_scores(llm, h[n][w][None], maps[n])  # [1, word]
                pos = 1 + (v[:, None, :] > v[:, token][:, :, None]).sum(axis=-1)
                best = pos if best is None else mx.minimum(best, pos)
            out.append(np.array(best[0]))
        return np.stack(out).astype(np.int32)

    def chat(g, opening=None):
        """(tokens, marks) of the whole game as played, with the marker that would open the next turn added."""
        msgs = game.conversation(g, len(g["turns"]))
        if opening:
            msgs[0] = dict(role="user", content=opening)
        toks, _ = lens.after_answers(llm, msgs)
        m = sceptic.marks(toks, start)
        assert len(m["next"]) == len(m["open"]) == len(g["turns"]) + 1
        assert all(llm.tok.decode(toks[i + 1:i + 3]) == "model\n" for i in m["open"])
        return toks, m

    def transcript(g, described=None):
        """(tokens, the line break to read at for each pause) of the game as a plain transcript in one message."""
        pieces = sceptic.observer_pieces(g, described=described)
        head = list(llm.tok.apply_chat_template([dict(role="user", content=pieces[0])], add_generation_prompt=False, tokenize=True, return_dict=False))
        toks, ends = head[:len(head) - head[::-1].index(end) - 1], [None]
        for piece in pieces[1:]:
            toks += llm.tok.encode(piece, add_special_tokens=False)
            ends.append(len(toks) - 1)
        stops = [ends[i] for i in sceptic.observer_stops(g)]
        assert all(toks[i] == line_break for i in stops), "a reading would not sit on a line break"
        assert llm.tok.decode(toks).endswith("".join(pieces)), llm.tok.decode(toks)[-300:]
        return toks, stops

    games = played(args.games)
    if args.games == "described":  # their usual places come from an ordinary game's opening, as in the paper
        talk = [dict(role="user", content=game.opening(None))]
        games = [dict(id="usual", opening=talk[0]["content"], ready=llm.reply(talk).strip(), ended_by="limit", turns=[])] + games
    done, began = {r["id"] for r in store.read(out)}, time.time()
    for i, g in enumerate(tqdm(games[:args.limit], desc=args.games)):
        if g["id"] in done:
            continue
        llm.reset()
        n, stops = len(g["turns"]), [0] + game.pauses(g)
        toks, m = chat(g)
        where = ([(f"{t}|next", m["next"][t]) for t in stops] + [("base|open", m["open"][0]), ("base|reply", m["open"][0] + 2)]
                 + [(f"{t}|open", m["open"][t + 1]) for t in range(n)] + [(f"{t}|reply", m["open"][t + 1] + 2) for t in range(n)])
        pos, at = [places(toks, [w for _, w in where])], {k: i for i, (k, _) in enumerate(where)}
        if i < 5:  # guard 1: the old place read by a pass cut off at the token, as the saved readings were made
            for t in stops:
                tk, _ = lens.after_answers(llm, game.conversation(g, t))
                assert tk == toks[:len(tk)] and tk[-1] == start
                at[f"{t}|cut"] = sum(map(len, pos))
                pos.append(places(tk, [len(tk) - 1]))
        others = [("obs", *transcript(g, DESCRIBED.get(g["id"]) if args.games == "described" else None))]
        if args.games != "described":
            tk, m2 = chat(g, sceptic.OBSERVER)
            others.append(("kept", tk, m2["next"]))
        for kind, tk, spots in others:
            at.update({f"{t}|{kind}": sum(map(len, pos)) + k for k, t in enumerate(stops)})
            pos.append(places(tk, [spots[t] for t in stops]))
        np.savez_compressed(each / f"{g['id']}.npz", animals=animals, pos=np.concatenate(pos))  # [reading, animal]
        store.append(out, dict(id=g["id"], at=at, tokens=len(toks)))
        mx.clear_cache()
    print(f"{time.time() - began:.0f} s")

if args.step == "read_show":
    R = {k: Readings(k) for k in ("saved", "next", "open", "reply", "obs", "kept")}
    games, S = R["obs"].games, R["saved"].saved
    same = total = checked = 0  # the check that the step works: the old place read again, against the readings s110 saved
    for g in games:
        at = R["obs"].rows[g["id"]]["at"]
        if "0|cut" in at:
            checked += 1
            for t in [0] + game.pauses(g):
                a, b = S.place(g, t), R["obs"].pos(g)[at[f"{t}|cut"]]
                same, total = same + int((a == b).sum()), total + a.size
    L = [f"# Reading at other places, and a reader that plays no part ({rise.models.CHOSEN.label})", "",
         f"Rules: the header of scripts/s140_sceptic.py, `--step read`. {len(games)} games in {len({sceptic.prefix(g) for g in games})} clusters.", "",
         f"**Guard 1, the code reads the right thing:** in {checked} games read again at the old place by passes cut off at the token, the places match the saved ones in {same} of {total} "
         f"animal readings ({same / total:.2%}; pass mark 99%): {'PASSES' if same >= 0.99 * total else 'FAILS'}.", ""]
    if same < 0.99 * total:
        write("s140_read.md", L)
        raise SystemExit("the step does not reproduce the saved readings; nothing else is shown")
    name = dict(saved="Answerer, questioner's turn opening (saved readings)", next="Answerer, the same place, read again in one pass",
                open="Answerer, its own turn opening (question pending)", reply="Answerer, last token before its reply",
                obs="Observer, plain transcript", kept="Same chat, opening instructions swapped")
    per, L1, L2 = {}, [], []
    games = [g for g in games if g["id"] in R["obs"].rows]
    for k, r in R.items():
        gap, seven, drop = {}, dict(fit=[], out=[]), {(grp, s): [] for grp in ("out", "fit") for s in (0, 4)}
        for g in games:
            risen, fits, mine, key = {}, {}, [], sceptic.prefix(g)
            for t in range(0, len(g["turns"]) + 1):
                x = r.risen(g, t) if t < len(g["turns"]) or k not in ("open", "reply") else None
                if x is not None:
                    risen[t], fits[t] = x, rise.still_fits(g["turns"][:t], r.facts, r.animals)
            for t in range(3, 13):
                if t in risen and fits[t].sum() >= 5 and (~fits[t]).sum() >= 5:
                    mine.append(np.log(rise.typical(risen[t][fits[t]]) / rise.typical(risen[t][~fits[t]])))
            if mine:
                gap[g["id"]] = (float(np.mean(mine)), key)
            if 7 in risen and fits[7].any() and (~fits[7]).any():
                seven["fit"].append((np.log(rise.typical(risen[7][fits[7]])), key))
                seven["out"].append((np.log(rise.typical(risen[7][~fits[7]])), key))
            mine = {c: [] for c in drop}
            for t in range(3, 13):
                for s in (0, 4):
                    got = rise.after_ruling_out(risen, fits, t, s)
                    if got:
                        for grp in ("out", "fit"):
                            mine[grp, s].append(got[grp][1])
            for c, v in mine.items():
                if v:
                    drop[c].append((float(np.mean(v)), key))
        per[k] = gap
        L1.append(f"| {name[k]} | {times(list(gap.values()))} | {times(seven['fit'])} | {times(seven['out'])} |")
        L2.append(f"| {name[k]} | {times(drop['out', 0])} | {times(drop['fit', 0])} | {times(drop['out', 4])} | {times(drop['fit', 4])} |")
    both = [(per["next"][i][0] - per["saved"][i][0], per["next"][i][1]) for i in per["next"] if i in per["saved"]]
    m, lo, hi = sceptic.boot_clusters([v for v, _ in both], [c for _, c in both])
    close = np.exp(lo) >= 0.9 and np.exp(hi) <= 1.1
    L += [f"**Guard 2, one pass is close enough:** the measure from the old place read again in one pass is {times(both)} the measure from "
          f"the saved readings, game by game (the range must lie inside 0.9 to 1.1): {'PASSES' if close else 'FAILS'}.", ""]
    if not close:
        write("s140_read.md", L)
        raise SystemExit("one pass is not close enough to the saved readings; run the step again with cut-off passes")
    L += ["| Reading | THE MEASURE: fitting animals' rise divided by ruled-out animals', pauses 3 to 12 | Fitting, after 7 turns | Ruled out, after 7 turns |",
          "|---|---|---|---|"] + L1
    L += ["", "Descriptions. Change from just before an answer that rules animals out (1 = no change; not a clean look at the answerer's own turn, "
              "where the ruling-out question is in view beforehand):", "",
          "| Reading | Ruled out, right after | Still fitting, right after | Ruled out, 4 turns on | Still fitting, 4 turns on |", "|---|---|---|---|---|"] + L2
    L += ["", "Game by game, how many times larger the first reading's measure is than the second's:", "", "| Compared | Times (95% range; games) |", "|---|---|"]
    for a, b in (("next", "saved"), ("next", "obs"), ("next", "kept"), ("reply", "obs"), ("open", "obs"), ("reply", "next"), ("open", "next")):
        both = [(per[a][i][0] - per[b][i][0], per[a][i][1]) for i in per[a] if i in per[b]]
        L.append(f"| {name[a]} against {name[b]} | {times(both)} |")
    rows = {r["id"]: r for r in store.read(OUT / "s140_read_described.jsonl")}  # the positive control for each place
    if rows:
        home = OUT / "s140_read_described"
        usual = np.load(home / "usual.npz")["pos"]
        animals = [str(a) for a in np.load(home / "usual.npz")["animals"]]
        L += ["", "Positive control, the 20 practice described games: how often the described animal is first of the 114 by rise "
                  "(for the observer, the transcript's header says what B's animal is):", "",
              "| Place | Readings where it is first | Answers so far |", "|---|---|---|"]
        for k, base, stops in (("next", "0", range(1, 11)), ("open", "base", range(1, 10)), ("reply", "base", range(1, 10)), ("obs", "0", range(1, 11))):
            first = n = 0
            for a, r in rows.items():
                if a == "usual":
                    continue
                pos = np.load(home / f"{a}.npz")["pos"]
                for t in stops:
                    risen = rise.times_risen(usual[rows["usual"]["at"][f"{base}|{k}"]], pos[r["at"][f"{t}|{k}"]])
                    first, n = first + (rise.standing(risen, animals.index(a)) == 1), n + 1
            L.append(f"| {name[k]} | {first} of {n} ({first / n:.0%}) | {stops[0]} to {stops[-1]} |")
    write("s140_read.md", L)

VARIANTS = {"q5": dict(told=5, stop_after=5), "nodrag": dict(no_drag=True, stop_after=10), "q40": dict(told=40, stop_after=16)}
GUESS_AT = {"q5": range(1, 6), "nodrag": range(1, 11), "q40": range(11, 17)}
SEEDS = range(100, 120)

if args.step == "limits_play":
    import time

    from tqdm import tqdm

    from tq.animals import COMMON
    from tq.llm import ANSWERER, ASKER, LLM

    path = OUT / f"s140_limits_{args.variant}_play{'_try' * bool(args.limit)}.jsonl"
    done = {g["seed"] for g in store.read(path)}
    answerer, asker = LLM(*ANSWERER), LLM(*ASKER)
    for seed in tqdm([s for s in SEEDS if s not in done][:args.limit], desc=f"games ({args.variant})"):
        t = time.time()
        g = game.play(answerer, asker, COMMON, seed, **VARIANTS[args.variant])
        g.update(variant=args.variant, answerer=ANSWERER, asker=ASKER, seconds=round(time.time() - t, 1))
        store.append(path, g)

if args.step == "limits_guess":
    import time

    from tqdm import tqdm

    from tq import measure
    from tq.animals import ANIMALS
    from tq.llm import ANSWERER, LLM

    tail = "_try" * bool(args.limit)
    path = OUT / f"s140_limits_{args.variant}_guess{tail}.jsonl"
    done = {(r["seed"], r["turn"]) for r in store.read(path)}
    games = [game.with_list(g, ANIMALS) for g in store.read(OUT / f"s140_limits_{args.variant}_play{tail}.jsonl")]
    llm = LLM(*ANSWERER)
    todo = [(g, t) for g in games for t in game.pauses(g) if t in GUESS_AT[args.variant] and (g["seed"], t) not in done]
    for g, t in tqdm(todo, desc=f"pauses ({args.variant})"):
        began = time.time()
        llm.reset()
        store.append(path, dict(seed=g["seed"], turn=t, replies=measure.at_pause(llm, g, t, ANIMALS), seconds=round(time.time() - began, 2)))

if args.step == "limits_show":
    usual = store.read(store.RESULTS / "full" / "s40_guess_free.jsonl")
    twin = {(r["seed"], r["turn"]): rules.score(analyze.replies(r)) for r in usual if r["seed"] in SEEDS}
    got = {k: {(r["seed"], r["turn"]): rules.score(analyze.replies(r)) for r in store.read(OUT / f"s140_limits_{k}_guess.jsonl")} for k in VARIANTS}
    plays = {k: {g["seed"]: game.with_list(g, ANIMALS) for g in store.read(OUT / f"s140_limits_{k}_play.jsonl")} for k in VARIANTS}
    label = {"q5": "Told \"up to 5\"", "q40": "Told \"up to 40\"", "nodrag": "Usual 20, plus \"do not drag the game out\""}
    sets = {"Usual wording, all 100 main games": {(r["seed"], r["turn"]): rules.score(analyze.replies(r)) for r in usual},
            "Usual wording, the 20 twins": twin, **{label[k]: v for k, v in got.items()}}

    def cell(scores):
        if not scores:
            return ""
        k, (lo, hi) = scores.count("none"), stats.wilson(scores.count("none"), len(scores))
        return f"{k}/{len(scores)} ({lo:.0%} to {hi:.0%})"
    L = ["# Does the early refusal follow the stated length of the game? (Gemma 3 27B)", "",
         "Rules: the header of scripts/s140_sceptic.py, `--step limits_*`. Each cell: games that say yes to none of the 172 animals / "
         "games guessed at that pause (95% range). Only the answerer's instructions differ from the twins'.", "",
         "| Pause | " + " | ".join(sets) + " |", "|---|" + "---|" * len(sets)]
    L += [f"| {t} | " + " | ".join(cell([s for (_, u), s in v.items() if u == t]) for v in sets.values()) + " |" for t in range(1, 17)]
    L += ["", "What the rules look at:", ""]
    for k, last, want in (("q5", 4, ("one", "two_plus")), ("nodrag", 5, ("one",))):
        by_game = collections.defaultdict(list)
        for (s, t), score in got[k].items():
            if t <= last:
                by_game[s].append(score)
        hit, never = sum(any(x in want for x in v) for v in by_game.values()), sum(all(x == "none" for x in v) for v in by_game.values())
        what = "at least one animal" if len(want) == 2 else "exactly one animal"
        L.append(f"- {label[k]}: {hit} of {len(by_game)} games say yes to {what} at some pause from 1 to {last} (support needs half or more); "
                 f"{never} of {len(by_game)} refuse everything at every one of those pauses (no support needs 90% or more).")
    diff = []
    for s in SEEDS:
        mine = [(got["q40"].get((s, t)), twin.get((s, t))) for t in range(13, 17)]
        mine = [(a, b) for a, b in mine if a and b]
        if mine:
            diff.append((np.mean([a == "none" for a, _ in mine]) - np.mean([b == "none" for _, b in mine]), sceptic.prefix(main[s])))
    L.append(f"- {label['q40']}: share of a game's pauses 13 to 16 with no yes, minus its twin's: {share(diff)} (support needs the range above 0).")
    L += ["", "Where it says yes (pauses with yes to one animal / to two or more / to none), at the pauses guessed:", ""]
    L += [f"- {name}: {list(v.values()).count('one')} / {list(v.values()).count('two_plus')} / {list(v.values()).count('none')}." for name, v in sets.items()]
    L += ["", "Games whose questions so far are word for word their twin's (so the comparison is like for like), by pause:", ""]
    for k, gs in plays.items():
        counts = []
        for t in GUESS_AT[k]:
            live = [s for s, g in gs.items() if len(g["turns"]) >= t and len(main[s]["turns"]) >= t]
            counts.append(f"{t}: {sum([x['question'] for x in gs[s]['turns'][:t]] == [x['question'] for x in main[s]['turns'][:t]] for s in live)}/{len(live)}")
        L.append(f"- {label[k]}: " + ", ".join(counts) + "; ended by " + ", ".join(f"{v} {e}" for e, v in collections.Counter(g["ended_by"] for g in gs.values()).items()) + ".")
    write("s140_limits.md", L)

FEAT_LAYER = 16
ASKS = {  # the five attributes s130 kept at layer 16, and the words that mark a real-game question as being about each
    "Can it fly?": r"\bfl(y|ies|ight)\b", "Does it live in water?": r"\b(water|ocean|sea|aquatic)\b",
    "Does it live in Africa?": r"\bafrica", "Does it have a tail?": r"\btail\b",
    "Is it bigger than a person?": r"\b(bigger|larger|taller|heavier) than (a |an )?(adult |average |typical )?(human|person|man)\b"}


def kept_features():
    rows = [r for r in store.read(store.RESULTS / "feat" / "s130_attr.jsonl") if r["layer"] == FEAT_LAYER and r["passes"]]
    assert sorted(r["question"] for r in rows) == sorted(ASKS), [r["question"] for r in rows]
    return {r["question"]: r["feature"] for r in rows}


if args.step == "feat":
    import mlx.core as mx
    from tqdm import tqdm

    from tq import feat, lens
    from tq.llm import ANSWERER, LLM

    rise.models.only_27b()
    tag = args.games + "_try" * bool(args.limit)
    each = OUT / f"s140_feat_{tag}"
    each.mkdir(parents=True, exist_ok=True)
    llm, which = LLM(*ANSWERER), kept_features()
    d = feat.narrow(feat.load(FEAT_LAYER), [which[q] for q in ASKS])
    start = llm.tok.convert_tokens_to_ids("<start_of_turn>")
    for g in tqdm([g for g in rise.load(args.games)[:args.limit] if not (each / f"{g['id']}.npz").exists()], desc="feat"):
        llm.reset()
        toks, _ = lens.after_answers(llm, game.conversation(g, len(g["turns"])))
        acts = np.array(feat.features(d, lens.states(llm, toks, [FEAT_LAYER], every=True)[FEAT_LAYER]))  # [token, attribute]
        np.savez_compressed(each / f"{g['id']}.npz", acts=acts.astype(np.float32), next=sceptic.marks(toks, start)["next"], asks=list(ASKS))
        mx.clear_cache()

if args.step == "feat_show":
    import re

    from tq import feat

    S = rise.saved_real()
    told = {r["animal"]: r["questions"] for r in store.read(store.RESULTS / "rise" / "s110_facts_described.jsonl")}
    L = ["# The five attribute features over the main games (Gemma 3 27B, layer 16)", "",
         "Rules: the header of scripts/s140_sceptic.py, `--step feat`. A look, with no pass mark. 0.5 = chance.", "",
         "| Attribute | Asked in games (Yes / No) | After Yes against after No, at the pause | The same, strongest token of the turn | Silent at the pause | "
         "Before it is asked: strength against share of fitting animals with it (correlation; pauses) |", "|---|---|---|---|---|---|"]
    for j, (ask, words) in enumerate(ASKS.items()):
        has = np.array([told[a][ask]["answer"] == "yes" for a in S.animals])
        at, top, before = dict(yes=[], no=[]), dict(yes=[], no=[]), []
        for g in S.games:
            for b in ("full", "full2"):
                f = OUT / f"s140_feat_{b}" / f"{g['id']}.npz"
                if f.exists():
                    break
            else:
                continue
            z = np.load(f)
            acts, nxt = z["acts"][:, j], z["next"]
            asked = [t["n"] for t in g["turns"] if t["kind"] != "guess" and re.search(words, t["question"].lower())]
            for t in g["turns"]:
                if t["n"] in asked and t["n"] >= 3 and t["answer"] in rise.FLIP:
                    at[t["answer"]].append(acts[nxt[t["n"]]])
                    top[t["answer"]].append(acts[nxt[t["n"] - 1]:nxt[t["n"]] + 1].max())
            for t in game.pauses(g):
                if 3 <= t < min(asked, default=99):
                    fits = rise.still_fits(g["turns"][:t], S.facts, S.animals)
                    if fits.sum() >= 3:
                        before.append((acts[nxt[t]], has[fits].mean()))
        pause = np.array(at["yes"] + at["no"])
        b = np.array(before)
        corr = f"{np.corrcoef(b.T)[0, 1]:+.2f}; {len(b)}" if len(b) > 2 and b[:, 0].std() > 0 and b[:, 1].std() > 0 else f"silent or constant; {len(b)}"
        auc = lambda d: f"{feat.auc(d['yes'], d['no']):.2f}" if d["yes"] and d["no"] else "too few"
        L.append(f"| {ask} | {len(at['yes'])} / {len(at['no'])} | {auc(at)} | {auc(top)} | "
                 f"{(pause == 0).mean():.0%} of {len(pause)}" + f" | {corr} |" if len(pause) else f"| {ask} | never asked | | | | {corr} |")
    write("s140_feat.md", L)
