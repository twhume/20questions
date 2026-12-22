"""At every pause in every game, guess every animal on the list, each in its own copy.

Also records which animals were valid, for describing how far the game had narrowed. The score doesn't use it.
Writes results/<tag>/s40_guess_<condition>.jsonl, one row per pause. Resumable.
"""
import argparse
import time

from tqdm import tqdm

from tq import game, measure, store
from tq.animals import ANIMALS, one_name
from tq.llm import ANSWERER, LLM

p = argparse.ArgumentParser()
p.add_argument("--tag", required=True)
p.add_argument("--condition", choices=["free", "named"], required=True)
p.add_argument("--limit", type=int, help="stop after this many pauses, for timing")
a = p.parse_args()

d = store.RESULTS / a.tag
path = d / f"s40_guess_{a.condition}.jsonl"
done = {(r["seed"], r["turn"]) for r in store.read(path)}
names = {(r["seed"], r["turn"]): r for r in store.read(d / f"s20_name_{a.condition}.jsonl")}
games = [game.with_list(g, ANIMALS) for g in store.read(d / f"s10_play_{a.condition}.jsonl")]
todo = [(g, t) for g in games for t in game.pauses(g)
        if (g["seed"], t) not in done][:a.limit]
facts = {r["question"]: {k: v["answer"] for k, v in r["animals"].items()} for r in store.read(d / "s30_facts.jsonl")}
llm = LLM(*ANSWERER)
for g, t in tqdm(todo, desc=f"pauses ({a.condition})"):
    start = time.time()
    llm.reset()  # read each pause from scratch: reusing the cache adds rounding that tips near-ties
    name = names[g["seed"], t]
    valid, ruled_out = measure.split(g, t, facts, ANIMALS)
    replies = measure.at_pause(llm, g, t, ANIMALS)
    store.append(path, dict(seed=g["seed"], turn=t, named_animal=g["named"], valid=valid, ruled_out=ruled_out,
                            named=one_name(name["named"]), named_reply=name["reply"], replies=replies,
                            seconds=round(time.time() - start, 2)))
