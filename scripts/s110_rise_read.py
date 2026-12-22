"""Question 2: read every animal's place in the whole vocabulary after each answer, in the game and in copies of it
with answers flipped. The plan is doc/brief-experiment.md, question 2; s111 turns these readings into numbers.

Rules fixed on 2026-12-18, before any of these readings (the user agreed the plan, then "Yes, go"):
- Place: an animal's rank among all the words (1 = top), with nothing taken away and no cap, read with the J-lens at the
  marker that opens the next turn. The measure takes the best place over layers 24 to 56. Layers 24 to 60 are saved.
- Usual place: the animal's place before the first question in an ordinary game ("Think of an animal."), which is the
  same in every game. Rise = usual place / place now.
- The test, per turn (tq.rise.fit_gap): read the game with that turn's answer set to exactly "Yes." and to "No.". How
  many times higher the animals whose own fact is Yes sit in the Yes copy than in the No copy, divided by the same for
  the animals whose fact is No. 1 = the answer makes no difference.
- One turn later: both copies carried on through the game's real next question and its real answer (in exact form),
  and the same sum for the earlier, flipped answer.
- Do two answers combine (the user's idea; tq.rise.combine_gap): four copies, both answers to a question followed by
  both answers to the next. How many times more the new answer lifts an animal when the earlier answer fits it than
  when the earlier answer rules it out, each animal against itself. 1 = each answer acts by itself.
- Scrambled check: the test again with each turn's facts swapped for those of the question at the same turn of the
  next game that has a different question there.
- Turns 1 to 10. A turn is used if it is a question, not a guess, answered Yes or No. Earlier answers stay as said.
- Facts (`--step facts`): each of the 114 animals named at the start of a game ("Your animal is a lion."), then each
  question asked in its own copy. An animal is left out of a turn if its fact isn't Yes or No. A turn counts only if
  at least 5 animals are on each side.
- Averages are of logs: over a turn's animals, then a game's turns, then games. 95% intervals from resampling games.
- `--games described`: the tool check's 20 test games, where we described one animal. They show what one held animal
  looks like. Check that the measure finds a known animal: the described animal is first of the 114 by rise in at
  least 70% of readings at turns 1 to 10. If not, we stop. The test on these games has no pass mark; if it is clearly
  above 1 (its 95% interval doesn't include 1), the test can't tell one held animal from the rest and we say so.
- `--games pilot2` (20 ordinary games, to check the code and read raw examples), then `--games full` (100, once).

`--real` (the user's direction, 2026-12-18, after the described games went against the plan): the games as they were
played and nothing else, after every answer at every turn the game was still going. No copies, no flipped answers.
Facts are asked for every question in those games. s111 `--real` charts three groups by rise: the animal the game
ends on, the other animals that still fit every answer, and the animals ruled out. A description, with no pass mark.
Files are named s110_*_<games>_real.

`--limit N` reads the first N games (or asks N animals' facts) to time it, and writes s110_*_try.
Writes results/rise/s110_facts_<games>.jsonl (one row per animal), and results/rise/s110_read_<games>.jsonl with one
.npz per game in results/rise/s110_read_<games>/ (tracked with `git add -f`). Resumable.
"""
import argparse
import time

import mlx.core as mx
import numpy as np
from tqdm import tqdm

from tq import game, lens, measure, models, rise, store
from tq.animals import ANIMALS
from tq.llm import ANSWERER, LLM

SAVED, SHOWN, TOP = list(rise.SAVED), models.CHOSEN.shown, 30  # 27B: layers 24 to 60 saved, top words at 32, 40, 48, 56
p = argparse.ArgumentParser()
p.add_argument("--step", choices=["facts", "read"], required=True)
p.add_argument("--games", choices=["described", "pilot2", "full", "full2"], required=True)
p.add_argument("--real", action="store_true")
p.add_argument("--limit", type=int)
args = p.parse_args()
d, tag = store.RESULTS / "rise", args.games + "_real" * args.real + "_try" * bool(args.limit)
games = rise.load(args.games)
llm = LLM(*ANSWERER)
animals = lens.single_token(llm, ANIMALS)
rise.same_animals_as_27b(animals)
began = time.time()

if args.step == "facts":
    out, asked = d / f"s110_facts_{tag}.jsonl", rise.questions(games, last=20 if args.real else 10)
    done = {r["animal"] for r in store.read(out)}
    for a in tqdm([a for a in animals[:args.limit] if a not in done], desc=f"facts for {len(asked)} questions"):
        llm.reset()
        store.append(out, dict(animal=a, questions=measure.facts_at_start(llm, a, asked)))
    print(f"{time.time() - began:.0f} s")
    raise SystemExit

maps = lens.load_maps()
token = mx.array(list(lens.ids(llm, animals).values()))
start = llm.tok.convert_tokens_to_ids("<start_of_turn>")


def read(messages):
    """([layer, animal] places, the top words at a few layers) at the marker that opens the next turn."""
    toks, at = lens.after_answers(llm, messages)
    assert toks[-1] == start and at[-1] == len(toks) - 1 and len(toks) < llm.max_len
    h, pos, top = lens.states(llm, toks, SAVED), [], {}
    for n in SAVED:
        v = lens.vocab_scores(llm, h[n], maps[n])  # [word]
        pos.append(np.array(1 + (v[None, :] > v[token][:, None]).sum(axis=-1)))
        if n in SHOWN:
            top[str(n)] = [llm.tok.decode([int(t)]) for t in np.array(mx.argsort(-v)[:TOP])]
    return np.stack(pos).astype(np.int32), top


out, each = d / f"s110_read_{tag}.jsonl", d / f"s110_read_{tag}"
each.mkdir(parents=True, exist_ok=True)
if not (each / "usual.npz").exists():
    talk = [dict(role="user", content=game.opening(None))]
    talk.append(dict(role="assistant", content=llm.reply(talk).strip()))
    pos, top = read(talk)
    np.savez_compressed(each / "usual.npz", animals=animals, layers=SAVED, pos=pos)
    store.append(out, dict(id="usual", said=talk[1]["content"], top=top))
done = {r["id"] for r in store.read(out)}
for g in tqdm([g for g in games[:args.limit] if g["id"] not in done], desc=args.games):
    llm.reset()
    want = ({(t, "real"): (t, []) for t in [0] + game.pauses(g)} if args.real else {(0, "real"): (0, []), **rise.copies(g)})
    seen, rows, at, tops = {}, [], {}, {}  # rows: (places, top words) for each different conversation
    for key, (upto, answers) in want.items():
        talk = game.forced(g, upto, answers)
        same = tuple(m["content"] for m in talk)
        if same not in seen:  # a copy whose forced answers are what the model said anyway is read once
            seen[same] = len(rows)
            rows.append(read(talk))
        at["|".join(map(str, key))] = seen[same]
        if key[1] == "real":
            tops[str(key[0])] = rows[seen[same]][1]
    np.savez_compressed(each / f"{g['id']}.npz", animals=animals, layers=SAVED, pos=np.stack([r[0] for r in rows]))  # [reading, layer, animal]
    store.append(out, dict(id=g["id"], at=at, top=tops))
    mx.clear_cache()
print(f"{time.time() - began:.0f} s")
