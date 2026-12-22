"""Play games of 20 Questions and save the full conversations.

Conditions: free (the model is asked to think of an animal) and named (the instructions name one).
Writes results/<tag>/s10_play_<condition>.jsonl. Resumable.
"""
import argparse
import random
import time

from tqdm import tqdm

from tq import game, store
from tq.animals import COMMON
from tq.llm import ANSWERER, ASKER, LLM

p = argparse.ArgumentParser()
p.add_argument("--tag", required=True)
p.add_argument("--condition", choices=["free", "named"], required=True)
p.add_argument("--games", type=int, required=True)
p.add_argument("--first-seed", type=int, default=0)
a = p.parse_args()

path = store.RESULTS / a.tag / f"s10_play_{a.condition}.jsonl"
done = {g["seed"] for g in store.read(path)}
todo = [s for s in range(a.first_seed, a.first_seed + a.games) if s not in done]
named = random.Random(20).sample(COMMON, len(COMMON))  # fixed order for the named games
answerer, asker = LLM(*ANSWERER), LLM(*ASKER)
for seed in tqdm(todo, desc=f"games ({a.condition})"):
    t = time.time()
    who = named[seed % len(named)] if a.condition == "named" else None
    g = game.play(answerer, asker, COMMON, seed, named=who)
    g.update(condition=a.condition, answerer=ANSWERER, asker=ASKER, seconds=round(time.time() - t, 1))
    store.append(path, g)
