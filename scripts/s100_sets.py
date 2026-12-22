"""The set check for question 2: can the J-lens count several described animals at once?

Fixed on 2026-12-17, before any of these readings. The plan is doc/brief-experiment.md, "the set check". The scoring
and the pass rule are in the header of s101_sets_summary.py.
- Animals: the 40 described animals (tq/described.py), in the tool check's two halves: 20 for practice, 20 for the
  test. Each half makes 20 sets of one, 20 of two and 20 of four. The half is put in a random order and every run of
  one, two or four neighbours is a set, so each animal is in every place in the wording exactly once.
- Wording: the ordinary opening, with "Your animal is <description>.", "Your animal is either <a> or <b>." or
  "Your animal is one of these four: <a>; <b>; <c>; or <d>." No animal is named. Plus one reading with the ordinary
  "Think of an animal.".
- Reading: the model replies ("Ready"), and we read the J-lens at the marker that opens the next turn, before any
  question. Every layer, the 114 animals whose name is one token. 61 readings a half.
- `--half practice` first. s101 picks the scoring and the line from it and saves them. Only then `--half test`, once.
- `--half test --named`, the user's idea, fixed on 2026-12-18 before reading: the test half's same sets in the same
  order, with each description replaced by the animal's name ("Your animal is either a tiger or an elephant.").
  Nothing else changes. It asks whether the J-lens can show several animals at once when they get there by name.
Writes results/sets/s100_sets_<half>.jsonl and .npz (tracked); `_test_named` for the named version.
"""
import argparse

import mlx.core as mx
import numpy as np
from tqdm import tqdm

from tq import game, lens, models, rules, store
from tq.animals import ANIMALS
from tq.described import DESCRIBED, halves, sets, together
from tq.llm import ANSWERER, LLM

models.only_27b()

p = argparse.ArgumentParser()
p.add_argument("--half", choices=["practice", "test"], required=True)
p.add_argument("--named", action="store_true")
half, named = p.parse_args().half, p.parse_args().named
assert half == "test" or not named
tag = half + "_named" * named
d = store.RESULTS / "sets"
assert not (d / f"s100_sets_{tag}.jsonl").exists(), "already read"
names = halves()[half == "test"]
todo = [[]] + [s for size in (1, 2, 4) for s in sets(names, size, seed=size + 10 * (half == "test"))]
llm = LLM(*ANSWERER)
maps = {int(n): J for f in ("jlens_20_46", "jlens_rest")
        for n, J in mx.load(str(store.RESULTS.parent / "hf_cache" / f"{f}.safetensors")).items()}
animals = lens.single_token(llm, ANIMALS)
token = list(lens.ids(llm, animals).values())
rows, scores = [], []
for described in tqdm(todo, desc=tag):
    llm.reset()
    text = together([f"{rules.article(a)} {a}" if named else DESCRIBED[a] for a in described]) if described else None
    talk = [dict(role="user", content=game.opening(None, described=text))]
    talk.append(dict(role="assistant", content=llm.reply(talk).strip()))
    toks, at = lens.after_answers(llm, talk)
    assert len(at) == 1
    h = lens.states(llm, toks, maps, every=True)
    scores.append(np.stack([lens.word_scores(llm, h[n][mx.array(at)], token, maps[n])[0] for n in sorted(maps)]))
    rows.append(dict(described=described, opening=talk[0]["content"], said=talk[1]["content"]))
    mx.clear_cache()
d.mkdir(parents=True, exist_ok=True)
np.savez_compressed(d / f"s100_sets_{tag}.npz", animals=animals, layers=sorted(maps),
                    scores=np.stack(scores).astype(np.float32))  # [reading, layer, animal]
for r in rows:
    store.append(d / f"s100_sets_{tag}.jsonl", r)
