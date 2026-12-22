"""Question 2's tool check: can a tool find an animal the model has in mind but the text never names?

Fixed on 2026-12-17, before any reading was taken:
- Each of 40 animals (tq/described.py) is described in the instructions, never named. We start a game, ask "Is it a
  mammal?" and let the model answer. `--step name` also asks for the animal outside any game. If the model names
  a different animal we reword that description and repeat, before any reading is taken. (Changed before any reading:
  we first asked in a copy of the game, where the model refused to say for 11 of the 40. That reply is still saved.)
- Reading: at the marker that closes the answer, after each of layers 20 to 46, with two tools: logit lens and J-lens.
  One token per animal, as it appears mid-sentence (" lion"). 114 of the 172 animals on the list qualify.
- Score: each animal's reading minus its own reading in the same conversation with "Think of an animal." in place of
  the description, and the same replies. Question 2 also compares each animal with itself. The right animal must have
  the highest score of all 114. The same ranks without the subtraction are reported beside it but decide nothing.
- `--step choose` uses 20 animals, split at random once. Best layer for each tool: most right animals in first place,
  then lower average rank, then the earlier layer. Keep the J-lens unless the logit lens gets at least three more.
  All 54 combinations are saved and reported.
- `--step test` reads the other 20 with that one tool and layer. It passes with 16 or more in first place. If it
  fails, we stop and rethink the tool.
- `--step reader` was added after `choose` came out at chance, to tell a broken reader from a real result. Same 20
  animals, tools and layers, but read at the last token of "What animal is this: ...? Answer with just its name.",
  when the model is about to say the animal. Nothing to subtract here. It decides nothing about question 2.
- Second try, fixed on 2026-12-17 after the first came out at chance: `--moment before` reads at the last token before
  the model answers "Is it a mammal?", when it needs the animal, instead of after the answer. Everything else is the
  same: the same 20 animals for `choose`, tools, layers, score, tie rules and pass mark. If the best tool and layer
  get fewer than 16 of those 20, the check has failed and the other 20 stay unread. Otherwise `test` reads them, once.
  If this fails too, we stop using these tools for question 2. Its files are named s80_before_*.
- Both tries failed at `choose`, so `test` was never run. The 20 unread animals are read by s95 instead.
Writes results/toolcheck/s80_reader.jsonl, s80_name.jsonl, s80_choose.jsonl, s80_choice.json, s80_test.jsonl.
"""
import argparse
import json

import mlx.core as mx
from tqdm import tqdm

from tq import game, lens, models, rules, store
from tq.animals import ANIMALS, one_name
from tq.described import DESCRIBED, halves
from tq.llm import ANSWERER, LLM

p = argparse.ArgumentParser()
p.add_argument("--step", choices=["name", "choose", "test", "reader"], required=True)
p.add_argument("--moment", choices=["after", "before"], default="after")
args = p.parse_args()
step, before = args.step, args.moment == "before"
tag = "s80_before" if before else "s80"
d = store.RESULTS / "toolcheck"
llm = LLM(*ANSWERER)


def talk(opening, ready, answer):
    return [dict(role="user", content=opening), dict(role="assistant", content=ready),
            dict(role="user", content="Is it a mammal?"), dict(role="assistant", content=answer)]


if step == "name":
    latest = {r["animal"]: r for r in store.read(d / "s80_name.jsonl")}
    for a, text in tqdm(DESCRIBED.items(), desc="naming"):
        if a in latest and latest[a]["description"] == text:
            continue
        llm.reset()
        opening = game.opening(None, described=text)
        ready = llm.reply([dict(role="user", content=opening)]).strip()
        answer, extra = game.first_line(llm.reply(talk(opening, ready, "")[:3]))
        reply = llm.reply(talk(opening, ready, answer) + [dict(role="user", content=game.REVEAL)]).strip()
        llm.reset()
        plain = llm.reply([dict(role="user", content=f"What animal is this: {text}? Answer with just its name.")]).strip()
        latest[a] = dict(animal=a, description=text, ready=ready, answer=answer, extra=extra, reply_in_game=reply,
                         reply=plain, named=one_name(rules.named_animal(plain)))
        store.append(d / "s80_name.jsonl", latest[a])
    for a in DESCRIBED:
        r = latest[a]
        print("ok   " if r["named"] == a else "WRONG", a, "|", r["answer"], "|", r["reply"], "| in the game:", r["reply_in_game"][:40])
    raise SystemExit

models.only_27b()  # a second size uses `--step name` only, to count how many described animals it names
named = {r["animal"]: r for r in store.read(d / "s80_name.jsonl")}
assert all(named[a]["named"] == a and named[a]["description"] == t for a, t in DESCRIBED.items())
maps = mx.load(str(models.CHOSEN.map_files[0]))
ids = lens.ids(llm, lens.single_token(llm, ANIMALS))
choice = json.loads((d / f"{tag}_choice.json").read_text()) if step == "test" else None
combos = [(choice["tool"], choice["layer"])] if choice else [(t, n) for t in ("j", "logit") for n in lens.LAYERS]
path = d / f"{tag}_{step}.jsonl"
done = {r["animal"] for r in store.read(path)}
for a in tqdm([a for a in halves()[step == "test"] if a not in done], desc=step):
    r = named[a]
    if step == "reader":
        toks = llm.tokens([dict(role="user", content=f"What animal is this: {DESCRIBED[a]}? Answer with just its name.")])
        h = lens.states(llm, toks, set(lens.LAYERS))
        store.append(path, dict(animal=a, with_description={
            f"{t}{n}": lens.scores(llm, h[n], ids, maps[str(n)] if t == "j" else None) for t, n in combos}))
        continue
    read = []
    for opening in (game.opening(None, described=DESCRIBED[a]), game.opening(None)):
        game_so_far = talk(opening, r["ready"], r["answer"])
        toks = llm.tokens(game_so_far[:3]) if before else lens.upto_last_answer(llm, game_so_far)
        h = lens.states(llm, toks, {n for _, n in combos})
        read.append({f"{t}{n}": lens.scores(llm, h[n], ids, maps[str(n)] if t == "j" else None) for t, n in combos})
    store.append(path, dict(animal=a, with_description=read[0], without=read[1]))


def ranks(combo, raw=False):
    return [lens.rank(r["with_description"][combo] if raw else
                      lens.rise(r["with_description"][combo], r["without"][combo]), r["animal"]) for r in rows]


def firsts(x):
    return sum(r == 1 for r in x)


rows = store.read(path)
assert {r["animal"] for r in rows} == set(halves()[step == "test"])
if step == "reader":
    print("About to name it. Right animal in first place, out of 20 (average rank):\nlayer  J-lens  logit lens")
    for n in lens.LAYERS:
        print(n, *[f"{firsts(x)} ({sum(x) / 20:.1f})" for x in (ranks(f"j{n}", True), ranks(f"logit{n}", True))], sep="\t")
elif step == "choose":
    print("Right animal in first place, out of 20 (average rank):\nlayer  J-lens  logit lens | without subtracting: J-lens, logit lens")
    for n in lens.LAYERS:
        print(n, *[f"{firsts(x)} ({sum(x) / 20:.1f})" for x in (ranks(f"j{n}"), ranks(f"logit{n}"), ranks(f"j{n}", True), ranks(f"logit{n}", True))], sep="\t")
    best = {t: lens.best_layer({n: ranks(f"{t}{n}") for n in lens.LAYERS}) for t in ("j", "logit")}
    won = {t: firsts(ranks(f"{t}{n}")) for t, n in best.items()}
    tool = lens.keep_tool(won["j"], won["logit"])
    (d / f"{tag}_choice.json").write_text(json.dumps(dict(tool=tool, layer=best[tool], best_layers=best, firsts=won)) + "\n")
    print((d / f"{tag}_choice.json").read_text())
else:
    c = f"{choice['tool']}{choice['layer']}"
    x = ranks(c)
    print(f"{c}: {firsts(x)} of 20 in first place. {'PASSES' if firsts(x) >= 16 else 'FAILS'} (needs 16). "
          f"Without subtracting: {firsts(ranks(c, True))}")
    for r, k in zip(rows, x):
        s = lens.rise(r["with_description"][c], r["without"][c])
        print(k, r["animal"], "| top five:", ", ".join(sorted(s, key=s.get, reverse=True)[:5]))
