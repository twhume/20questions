"""Question 2's tool check, third design: does the J-lens keep finding a described animal as a game goes on?

Fixed on 2026-12-17, before any of these readings, from the map in results/jlens/s91_summary.md:
- Same 40 described animals. Each game asks the same 10 questions (tq/described.py) and the model answers them.
- Reading: J-lens at the marker that opens the next turn after each answer, and after "Ready".
- Score: each animal's reading minus its own in the same conversation, same answers, with "Think of an animal." in
  place of the description. So anything that could be worked out from the answers alone is taken away. Each layer from
  37 to 46 is put on one scale across the 114 animals, then the ten are averaged. Why that band: the map shows the
  animal from about layer 37, and the plan stops at 46 so that we aren't reading the next word.
- Passes if the right animal comes first out of 114 for at least 16 of 20, both after the first answer and after the
  tenth. The same places with nothing subtracted are reported beside it but decide nothing.
- `--half trial`: the 20 animals already used. Only to check that the script works.
- `--half trial_reworded`, the user's idea, fixed on 2026-12-17 before running: the same 20 trial games with the three
  questions that caused dips reworded ("Is it able to fly?", "Is it furry?", "Is it nocturnal?"), in the same places,
  scored by s96 `--against others`. The dips were 10, 12 and 8 of 20; the other seven turns got 14 to 17. A turn has
  recovered if it now gets 14 or more. If so, the wording was the problem. If not, it's the topic, or for the tenth
  answer perhaps how late it comes; this run can't tell those two apart. One rewording only. Whatever it shows, the
  unread 20 stay unread until the user has seen it.
- Every animal's score at all 61 layers after every answer is saved, and charted (the user's request).
- `--half trial_shuffled`, then `--half test`: the final check, agreed with the user on 2026-12-17 before either was
  run. The rules are in doc/final-tool-check.md and replace the ones above: the questions come in a different order in
  each game, and s98 scores layers 37-60. `test` is the 20 unread animals, read once, and only if the trial passes.
- `--half trial_long`, then `--half test_long`: the final check carried on to turn 20. `test_long` is run for both
  sizes (the 12B added on 2026-12-21 before either real run; its later turns are shown, not scored). The rules are the
  last section of doc/final-tool-check.md, written on 2026-12-21 before either was run. Each game asks its first ten
  questions in the order it had before, then ten further ones (tq.described.MORE_QUESTIONS) at turns 11 to 20.
  `trial_long` is the pilot: three trial animals, for timing and to see that turns 1 to 10 repeat the saved games. It
  gives no score. `test_long` is the 20 test animals, once. Both say whether the first ten turns match the saved games.
Writes results/jlens/s95_<half>.jsonl and s95_<half>.npz (tracked).
"""
import argparse
import time

import mlx.core as mx
import numpy as np
from tqdm import tqdm

from tq import game, lens, rise, store
from tq.animals import ANIMALS
from tq.described import DESCRIBED, QUESTIONS, REWORDED, halves, longer, same_start, shuffled
from tq.llm import ANSWERER, LLM

p = argparse.ArgumentParser()
p.add_argument("--half", choices=["trial", "trial_reworded", "trial_shuffled", "test", "trial_long", "test_long"], required=True)
half = p.parse_args().half
d = store.RESULTS / "jlens"
assert not (d / f"s95_{half}.jsonl").exists(), "already read"
d.mkdir(parents=True, exist_ok=True)  # a second size starts with no folder
llm = LLM(*ANSWERER)
maps = lens.load_maps()  # every layer but the last: 61 on the 27B
animals = lens.single_token(llm, ANIMALS)
rise.same_animals_as_27b(animals)
token = list(lens.ids(llm, animals).values())


def read(messages):
    """[answer, layer, animal]"""
    toks, at = lens.after_answers(llm, messages)
    h = lens.states(llm, toks, maps, every=True)
    return np.stack([lens.word_scores(llm, h[n][mx.array(at)], token, maps[n]) for n in sorted(maps)], axis=1)


orders = {"trial": [QUESTIONS] * 20, "trial_reworded": [REWORDED] * 20,
          "trial_shuffled": shuffled(seed=0), "test": shuffled(seed=1),
          "trial_long": longer(seed=0)[:3], "test_long": longer(seed=1)}[half]
rows, now, start, began = [], [], [], time.time()
for a, asked in zip(tqdm(halves()[half.startswith("test")][:len(orders)], desc=half), orders, strict=True):
    llm.reset()
    talk = [dict(role="user", content=game.opening(None, described=DESCRIBED[a]))]
    talk.append(dict(role="assistant", content=llm.reply(talk).strip()))
    for q in asked:
        talk.append(dict(role="user", content=q))
        talk.append(dict(role="assistant", content=game.first_line(llm.reply(talk))[0]))
    now.append(read(talk))
    start.append(read([dict(role="user", content=game.opening(None))] + talk[1:]))
    rows.append(dict(animal=a, asked=asked, said=[m["content"] for m in talk[1::2]]))
    mx.clear_cache()
np.savez_compressed(d / f"s95_{half}.npz", animals=animals, right=[r["animal"] for r in rows],
                    described=np.stack(now).astype(np.float32), ordinary=np.stack(start).astype(np.float32))
for r in rows:
    store.append(d / f"s95_{half}.jsonl", r)
print(f"{len(rows)} games in {time.time() - began:.0f} s")
if half.endswith("_long"):  # turns 1 to 10 have been read before: they must come out the same
    short = "test" if half == "test_long" else "trial_shuffled"
    differ = same_start(rows, store.read(d / f"s95_{short}.jsonl"))
    z, mine = np.load(d / f"s95_{short}.npz"), {r["animal"]: n for n, r in enumerate(rows)}
    gap = max(float(np.abs(z[k][n, :11] - np.stack(v)[mine[a], :11]).max())
              for k, v in (("described", now), ("ordinary", start)) for n, a in enumerate(map(str, z["right"])) if a in mine)
    print(f"First ten turns against s95_{short}: {'the same questions and replies in every game' if not differ else 'DIFFERENT in ' + ', '.join(differ)}. "
          f"Largest difference in any saved reading: {gap:.4g}")
