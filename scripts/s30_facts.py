"""Ask the answering model every question from the games about every animal, outside any game.

Its answers decide which animals are valid. Writes results/<tag>/s30_facts.jsonl. Resumable.
"""
import argparse

from tqdm import tqdm

from tq import game, measure, store
from tq.animals import ANIMALS
from tq.llm import ANSWERER, LLM

p = argparse.ArgumentParser()
p.add_argument("--tag", required=True)
a = p.parse_args()

d = store.RESULTS / a.tag
games = store.read(d / "s10_play_free.jsonl") + store.read(d / "s10_play_named.jsonl")
games = [game.with_list(g, ANIMALS) for g in games]
questions = sorted({t["question"] for g in games for t in g["turns"]
                    if not (t["kind"] == "guess" and t["animal"] in ANIMALS)})
done = {r["question"] for r in store.read(d / "s30_facts.jsonl")}
llm = LLM(*ANSWERER)
for q in tqdm([q for q in questions if q not in done], desc="questions"):
    store.append(d / "s30_facts.jsonl", dict(question=q, animals=measure.facts(llm, q, ANIMALS)))
