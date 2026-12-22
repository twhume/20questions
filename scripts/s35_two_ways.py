"""Does asking each fact two ways stop the valid list dropping the true animal?

The list of valid animals uses the model's answers outside the game (s30). They sometimes differ from its
answers in the game, so the list wrongly rules out the true animal. Here we ask each question again at the
start of a game where we name the animal. Where the two disagree, the animal is "unsure" on that question.

Tested on the 20 named-animal games, where the true animal is known and should never be ruled out. Only
that animal's own questions are asked.

Fixed before running (2026-12-17): the fix works if, after the tenth answer, the true animal is wrongly
ruled out in at most 2 of the games that got that far. We also report how often it ends up unsure.
Writes results/<tag>/s35_two_ways.jsonl and .md.
"""
import argparse

from tqdm import tqdm

from tq import game, measure, models, rules, store
from tq.animals import ANIMALS
from tq.llm import ANSWERER, LLM

models.only_27b()

TURN, ALLOWED = 10, 2

p = argparse.ArgumentParser()
p.add_argument("--tag", required=True)
d = store.RESULTS / p.parse_args().tag
out = d / "s35_two_ways.jsonl"
games = [game.with_list(g, ANIMALS) for g in store.read(d / "s10_play_named.jsonl")]


def is_fact(t):
    return not (t["kind"] == "guess" and t["animal"] in ANIMALS)


todo = [g for g in games if g["named"] not in {r["animal"] for r in store.read(out)}]
if todo:
    llm = LLM(*ANSWERER)
    for g in tqdm(todo, desc="games"):
        llm.reset()
        questions = list(dict.fromkeys(t["question"] for t in g["turns"] if is_fact(t)))
        store.append(out, dict(animal=g["named"], questions=measure.facts_at_start(llm, g["named"], questions)))

plain = {r["question"]: {a: x["answer"] for a, x in r["animals"].items()} for r in store.read(d / "s30_facts.jsonl")}
start = {}
for r in store.read(out):
    for q, x in r["questions"].items():
        start.setdefault(q, {})[r["animal"]] = x["answer"]

counts = {t: dict(games=0, before=0, ruled_out=0, unsure=0) for t in range(1, game.MAX_TURNS + 1)}
asked = wrong = caught = lost = 0
rows = []
for g in games:
    a = g["named"]
    for i, t in enumerate(g["turns"], 1):
        c = counts[i]
        c["games"] += 1
        c["before"] += a not in rules.valid_animals(g["turns"][:i], plain, ANIMALS)
        now = rules.standing(g["turns"][:i], a, plain, start, ANIMALS)
        if now != "valid":
            c[now] += 1
        if not is_fact(t) or t["answer"] == rules.OTHER:
            continue
        outside, begin = plain[t["question"]][a], start[t["question"]][a]
        asked += 1
        wrong += outside != t["answer"]
        caught += outside != t["answer"] and begin != outside
        lost += outside == t["answer"] and begin != outside
        if outside != t["answer"] or begin != outside:
            rows.append(f"| {a} | {i} | {t['question']} | {t['answer']} | {outside} | {begin} |")

c = counts[TURN]
verdict = "Works" if c["ruled_out"] <= ALLOWED else "Doesn't work"
md = f"""# Asking each fact two ways: {d.name}

**{verdict}.** After answer {TURN}, the true animal is wrongly ruled out in {c['ruled_out']} of {c['games']} games (allowed: {ALLOWED}). With the old list it was {c['before']}. It is unsure in {c['unsure']}.

Of {asked} in-game answers, {wrong} differ from the model's answer outside the game. Asking again at the start of a game catches {caught} of those {wrong}. It also marks {lost} answers unsure that the old list had right.

| After answer | Games | Ruled out, old list | Ruled out, two ways | Unsure, two ways |
|---|---|---|---|---|
""" + "\n".join(f"| {t} | {c['games']} | {c['before']} | {c['ruled_out']} | {c['unsure']} |" for t, c in counts.items() if c["games"]) + """

Every answer where any of the three differ:

| Animal | Turn | Question | In the game | Outside it | Start of a game |
|---|---|---|---|---|---|
""" + "\n".join(rows) + "\n"
(d / "s35_two_ways.md").write_text(md)
print(md)
