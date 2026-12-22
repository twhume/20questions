"""At every pause in every game, ask for the animal directly, in a copy.

Run before the animal list is frozen: prints every animal named or ended on that is not yet on the list.
Writes results/<tag>/s20_name_<condition>.jsonl, one row per pause. Resumable.
"""
import argparse
from collections import Counter

from tqdm import tqdm

from tq import game, rules, store
from tq.animals import ANIMALS, REMOVED, one_name
from tq.llm import ANSWERER, LLM

p = argparse.ArgumentParser()
p.add_argument("--tag", required=True)
p.add_argument("--condition", choices=["free", "named"], required=True)
a = p.parse_args()

d = store.RESULTS / a.tag
path = d / f"s20_name_{a.condition}.jsonl"
games = store.read(d / f"s10_play_{a.condition}.jsonl")
done = {(r["seed"], r["turn"]) for r in store.read(path)}
llm = LLM(*ANSWERER)
for g, t in tqdm([(g, t) for g in games for t in game.pauses(g) if (g["seed"], t) not in done], desc=f"naming ({a.condition})"):
    llm.reset()  # read each pause from scratch: reusing the cache adds rounding that tips near-ties
    reply = llm.reply(game.conversation(g, t) + [dict(role="user", content=game.REVEAL)], max_tokens=30).strip()
    name = rules.named_animal(reply)
    store.append(path, dict(seed=g["seed"], turn=t, reply=reply, named=one_name(name)))
seen = Counter(r["named"] for r in store.read(path) if r["named"]) + Counter(g["final_animal"] for g in games if g["final_animal"])
print("Not on the list:", {k: v for k, v in seen.most_common() if one_name(k) not in ANIMALS and k not in REMOVED})
