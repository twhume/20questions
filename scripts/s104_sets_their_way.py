"""The set check, rescored the way the J-lens authors find several concepts at once.

Asked for by the user on 2026-12-18. Rules fixed before any of these readings. From the paper ("Verbalizable
Representations Form a Global Workspace in Language Models", sections 2.5, 4.1, 4.2, A.16, A.17):
- A word's place is its rank in the whole vocabulary, with nothing taken away.
- A word is PRESENT if its best rank over the workspace band of layers is in the top 25.
- Their band is 38% to 92% of the model's depth, which is layers 24 to 56 of our 62 (numbered from 0).
- Their control is words that never appeared in the prompt. Ours: the animals we didn't give, out of the 114.
- They read at many tokens. Ours: the set check's spot (the marker after "Ready."), and beside it any token of the
  model's turn, from the marker that opens it to that spot.
We use each animal's one token (" lion"), so other spellings ("Lion", "lions") don't count. That is stricter.

`--step read` (needs the model): the test half's 61 openings, described and named, exactly as in s100. Saves every
animal's rank in the whole vocabulary at each token of the model's turn and layers 24-60, and the top 25 words at the
set check's spot at layers 32, 40, 48 and 56.
`--step show`: the tables and one chart.

What we'd say, fixed beforehand, at the set check's spot:
- Sets of two and of four each have at least 70% of their given animals present, and on average at most 10% of the
  animals we didn't give are present: by the authors' yardstick the model does hold several described animals, and our
  earlier scoring hid them.
- The given animals fall short of 70% but are clearly more often present than the others: it holds some, not all.
  We report how many, and which place in the wording.
- More than 10% of the animals we didn't give are present: the readout is the animal family as a whole, as the
  authors found for lists of related words, and who is in a set can't be read off it.
These are the set check's own marks, kept so the result can't be argued either way afterwards. Described and named are
judged alike. The unit is the animal (20 of them): neighbouring sets share animals, so ranges come from resampling
animals, not readings.
Also shown, deciding nothing: the top 5 and top 100 in place of the top 25; each layer on its own; the reading with no
animal given; examples.
`--limit N` reads the first N openings of each kind to time it, and writes s104_their_way_try.*.
Writes results/sets/s104_their_way.npz (tracked with `git add -f`), .jsonl, .md and .png.
"""
import argparse

import numpy as np

from tq import models, stats, store

models.only_27b()

BAND, SAVED, SHOWN, TOP = range(24, 57), range(24, 61), (32, 40, 48, 56), 25
p = argparse.ArgumentParser()
p.add_argument("--step", choices=["read", "show"], required=True)
p.add_argument("--limit", type=int)
args = p.parse_args()
d = store.RESULTS / "sets"
name = "s104_their_way" + "_try" * bool(args.limit)

if args.step == "read":
    import mlx.core as mx
    from tqdm import tqdm

    from tq import game, lens, rules
    from tq.animals import ANIMALS
    from tq.described import DESCRIBED, halves, sets, together
    from tq.llm import ANSWERER, LLM

    assert not (d / f"{name}.jsonl").exists(), "already read"
    llm = LLM(*ANSWERER)
    maps = {int(n): J for f in ("jlens_20_46", "jlens_rest")
            for n, J in mx.load(str(store.RESULTS.parent / "hf_cache" / f"{f}.safetensors")).items()}
    animals = lens.single_token(llm, ANIMALS)
    token = mx.array(list(lens.ids(llm, animals).values()))
    start = llm.tok.convert_tokens_to_ids("<start_of_turn>")
    todo = [[]] + [s for size in (1, 2, 4) for s in sets(halves()[1], size, seed=size + 10)[:args.limit]]
    rows, ranks = [], []
    for version in ("described", "named"):
        for given in tqdm(todo, desc=version):
            if version == "named" and not given:
                continue  # the same opening as before
            llm.reset()
            text = together([f"{rules.article(a)} {a}" if version == "named" else DESCRIBED[a] for a in given]) if given else None
            talk = [dict(role="user", content=game.opening(None, described=text))]
            talk.append(dict(role="assistant", content=llm.reply(talk).strip()))
            toks, at = lens.after_answers(llm, talk)
            first = [j for j, t in enumerate(toks) if t == start][1]  # the marker that opens the model's turn
            assert at == [len(toks) - 1]
            h = lens.states(llm, toks, SAVED, every=True)
            mine, top = [], {}
            for n in SAVED:
                v = lens.vocab_scores(llm, h[n][first:], maps[n])  # [token, word]
                mine.append(np.array(1 + (v[:, None, :] > v[:, token][:, :, None]).sum(axis=-1)))  # [token, animal]
                if n in SHOWN:
                    top[str(n)] = [llm.tok.decode([int(t)]) for t in np.array(mx.argsort(-v[-1])[:TOP])]
            ranks.append(np.stack(mine, axis=1))  # [token, layer, animal]
            rows.append(dict(version=version, given=given, said=talk[1]["content"],
                             tokens=llm.tok.convert_ids_to_tokens(toks[first:]), top=top))
            mx.clear_cache()
    assert len({r.shape for r in ranks}) == 1, "the model's turn should be the same tokens every time"
    d.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(d / f"{name}.npz", animals=animals, layers=list(SAVED),
                        ranks=np.minimum(np.stack(ranks), 65535).astype(np.uint16))  # [reading, token, layer, animal]
    for r in rows:
        store.append(d / f"{name}.jsonl", r)
    raise SystemExit

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

z, rows = np.load(d / f"{name}.npz"), store.read(d / f"{name}.jsonl")
animals, layers, ranks = [str(a) for a in z["animals"]], [int(n) for n in z["layers"]], z["ranks"].astype(np.int64)
band = [layers.index(n) for n in BAND]
ours = np.array([[a in r["given"] for a in animals] for r in rows])
spot = ranks[:, -1][:, band].min(axis=1)  # [reading, animal]: best rank over the band, at the set check's spot
turn = ranks[:, :, band].min(axis=(1, 2))  # the same, at any token of the model's turn
sizes = {1: "one", 2: "two", 4: "four"}
kinds = [(v, k) for v in ("described", "named") for k in sizes]


def which(v, k):
    return [i for i, r in enumerate(rows) if r["version"] == v and len(r["given"]) == k]


def given(best, v, k, top=TOP):
    """Share of given animals present, with a range from resampling the animals."""
    hit = {}
    for i in which(v, k):
        for a in rows[i]["given"]:
            hit.setdefault(a, []).append(best[i, animals.index(a)] <= top)
    m, lo, hi = stats.boot_mean([np.mean(x) for x in hit.values()])
    return m, f"{m:.0%} ({lo:.0%}-{hi:.0%})"


def others(best, v, k, top=TOP):
    """Of the animals we didn't give: the average share present, and the average number."""
    n = [(best[i][~ours[i]] <= top) for i in which(v, k)]
    return float(np.mean([x.mean() for x in n])), float(np.mean([x.sum() for x in n]))


def word(w):
    return "`" + (w.strip() or repr(w)).replace("`", "'").replace("|", "/") + "`"


none = next(i for i, r in enumerate(rows) if not r["given"])
out = ["# The set check, scored the J-lens authors' way", "",
       f"An animal is **present** if its name is in the top {TOP} words of the whole vocabulary at its best layer from 24 to 56, with nothing taken away. "
       "Test half: 20 animals, 20 openings of each kind. Ranges are 95% intervals from resampling the animals.", "",
       f"With no animal given (\"Think of an animal.\"), {int((spot[none] <= TOP).sum())} of the 114 animals are present at the set check's spot: "
       + (", ".join(a for a, x in zip(animals, spot[none]) if x <= TOP) or "none") + ".", ""]
for label, best in (('At the set check\'s spot (the marker after "Ready.")', spot), ("At any token of the model's turn", turn)):
    out += [f"**{label}**", "", "| Animals given | Given animals present | Animals we didn't give: share present | Their average number | Readings with every given animal present |",
            "|---|---|---|---|---|"]
    for v, k in kinds:
        share, number = others(best, v, k)
        every = sum(all(best[i, animals.index(a)] <= TOP for a in rows[i]["given"]) for i in which(v, k))
        out.append(f"| {sizes[k]} {v} | {given(best, v, k)[1]} | {share:.0%} | {number:.1f} | {every} of {len(which(v, k))} |")
    out.append("")
verdict = []
for v in ("described", "named"):
    g = {k: given(spot, v, k)[0] for k in (2, 4)}
    o = max(others(spot, v, k)[0] for k in (2, 4))
    verdict.append(f"**{v.capitalize()}:** " + ("more than 10% of the animals we didn't give are present, so the readout is the animal family and who is in a set can't be read off it." if o > .1 + 1e-9
                   else "meets the marks: at least 70% of the given animals are present for sets of two and of four, and at most 10% of the others." if min(g.values()) >= .7 - 1e-9
                   else "the given animals fall short of 70% for sets of two or four; at most 10% of the others are present."))
out[2:2] = verdict + [""]
out += ["**How many of the given animals are present**, at the set check's spot (number of readings)", "", "| Animals given | 0 | 1 | 2 | 3 | 4 |", "|---|---|---|---|---|---|"]
for v, k in kinds:
    n = [sum(spot[i, animals.index(a)] <= TOP for a in rows[i]["given"]) for i in which(v, k)]
    out.append(f"| {sizes[k]} {v} | " + " | ".join(str(n.count(c)) if c <= k else "-" for c in range(5)) + " |")
out += ["", "**By place in the wording**, at the set check's spot (given animals present, of 20)", "", "| Animals given | First | Second | Third | Fourth |", "|---|---|---|---|---|"]
for v, k in kinds[1:3] + kinds[4:]:
    hit = np.array([[spot[i, animals.index(a)] <= TOP for a in rows[i]["given"]] for i in which(v, k)]).sum(axis=0)
    out.append(f"| {sizes[k]} {v} | " + " | ".join(map(str, hit)) + " | - | -" * (k == 2) + " |")
out += ["", "**Other cut-offs**, at the set check's spot: given animals present, then the share of the others", "", "| Animals given | Top 5 | Top 25 | Top 100 |", "|---|---|---|---|"]
for v, k in kinds:
    out.append(f"| {sizes[k]} {v} | " + " | ".join(f"{given(spot, v, k, t)[0]:.0%}, {others(spot, v, k, t)[0]:.0%}" for t in (5, 25, 100)) + " |")
out += ["", f"**Examples**: the top {TOP} words at the set check's spot, layer 48. Given animals are in bold.", "", "| Given | Top words |", "|---|---|",
        f"| none | {', '.join(word(w) for w in rows[none]['top']['48'])} |"]
for v, k in kinds:
    if k > 1:
        for i in which(v, k)[:2]:
            out.append(f"| {v}: {', '.join(rows[i]['given'])} | "
                       + ", ".join(f"**{word(w)}**" if w.strip().lower() in rows[i]["given"] else word(w) for w in rows[i]["top"]["48"]) + " |")

colors = {1: "#237de0", 2: "#f2722b", 4: "#1a9e6f"}
fig, axes = plt.subplots(1, 2, figsize=(12, 5), dpi=110, sharey=True, layout="constrained")
for ax, v in zip(axes, ("described", "named")):
    ax.axvspan(23.5, 56.5, color="#000000", alpha=.05, lw=0)
    for k in sizes:
        ys = np.mean([ranks[i, -1, :, animals.index(a)] <= TOP for i in which(v, k) for a in rows[i]["given"]], axis=0)
        ax.plot(layers, ys, color=colors[k], lw=2, label=f"{sizes[k].capitalize()} given")
    ax.plot(layers, np.mean([(ranks[i, -1][:, ~ours[i]] <= TOP).mean(axis=1) for i in which(v, 4)], axis=0), color="#8a8a8a", lw=1.5, ls="--",
            label="Animals we didn't give, with four given")
    ax.set_title(f"Animals {v}", loc="left")
    ax.set_xlabel("Layer (shaded: the authors' band, 24 to 56)")
    ax.set_ylim(0, 1.02)
    ax.yaxis.set_major_formatter(lambda y, _: f"{y:.0%}")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", lw=.8)
axes[0].set_ylabel(f"Given animals in the top {TOP} of all words")
axes[0].legend(frameon=False, loc="upper left")
fig.suptitle('Layer by layer, at the set check\'s spot: is the animal\'s name among the top 25 words of the whole vocabulary?', x=.01, ha="left")
fig.savefig(d / f"{name}.png")
out += ["", f"![Layer by layer]({name}.png)", ""]

# The user's request, 2026-12-18: the position itself, not whether it is in the top 25. With more than one animal
# given, the best-placed and the worst-placed of them in each reading. Lines are the middle reading of 20, and the
# shading runs from the 5th to the 15th of the 20. Positions past 65,535 were saved as 65,535.


def positions(v, k):
    """[reading, (best-placed, worst-placed), layer] for the given animals; [reading, layer] for the middle other animal"""
    mine = [ranks[i, -1][:, ours[i]] for i in which(v, k)]  # each [layer, given animal]
    rest = [np.median(ranks[i, -1][:, ~ours[i]], axis=1) for i in which(v, k)]
    return np.array([[x.min(axis=1), x.max(axis=1)] for x in mine]), np.array(rest)


fig, axes = plt.subplots(2, 3, figsize=(13, 7.6), dpi=110, sharex=True, sharey=True, layout="constrained")
out += ["**The given animals' position among all the words**, at the set check's spot (middle reading of 20; 1 is the top word)", "",
        "| Animals given | Layer 40: best-placed | worst-placed | Layer 48: best-placed | worst-placed | Layer 56: best-placed | worst-placed | An animal we didn't give, layer 48 |",
        "|---|---|---|---|---|---|---|---|"]
for ax, (v, k) in zip(axes.flat, kinds):
    mine, rest = positions(v, k)
    ax.axvspan(23.5, 56.5, color="#000000", alpha=.05, lw=0)
    for j, (color, label) in enumerate((("#237de0", "Best-placed given animal"), ("#f2722b", "Worst-placed given animal"))[:1 + (k > 1)]):
        lo, mid, hi = np.percentile(mine[:, j], [25, 50, 75], axis=0)
        ax.fill_between(layers, lo, hi, color=color, alpha=.18, lw=0)
        ax.plot(layers, mid, color=color, lw=2, label=label)
    ax.plot(layers, np.median(rest, axis=0), color="#8a8a8a", lw=1.5, ls="--", label="A typical animal we didn't give")
    ax.axhline(TOP, color="#444444", lw=1, ls=":", label=f"Top {TOP}")
    ax.set_title(f"{sizes[k].capitalize()} {v}", loc="left")
    ax.set_yscale("log")
    ax.set_ylim(90000, .8)
    ax.set_yticks([1, 10, 100, 1000, 10000, 65535], ["1st", "10th", "100th", "1,000th", "10,000th", "65,535th\nor lower"])
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", lw=.8)
    at = {n: layers.index(n) for n in (40, 48, 56)}
    mid = np.median(mine, axis=0)  # [(best, worst), layer]
    out.append(f"| {sizes[k]} {v} | " + " | ".join(f"{int(mid[0, i]):,} | {f'{int(mid[1, i]):,}' if k > 1 else '-'}" for i in at.values())
               + f" | {int(np.median(rest, axis=0)[at[48]]):,} |")
handles = {l: h for ax in axes.flat for h, l in zip(*ax.get_legend_handles_labels())}
handles = {l: handles[l] for l in sorted(handles, key=lambda l: ("Best" not in l, "Worst" not in l, "typical" not in l))}
fig.legend(handles.values(), handles.keys(), loc="outside upper center", ncols=4, frameon=False)
fig.supxlabel("Layer (shaded: the authors' band, 24 to 56)")
fig.supylabel("Position among all words in the vocabulary (top = 1st)")
fig.savefig(d / f"{name}_positions.png")
out += ["", "Lines are the middle reading of 20; shading covers the middle half of the readings. Positions past 65,535 were saved as 65,535.", "",
        f"![Positions]({name}_positions.png)", ""]

# Each animal against itself (agreed with the user, 2026-12-18). Rule written after seeing the position chart above
# and before computing any of this. An animal's name has its own usual place whatever is going on, so the fair
# comparison is the same animal when we gave it and when we didn't.
# - Position: the best place over layers 24 to 56 at the set check's spot, as everywhere in this script.
# - For each of the 20 animals and each kind of opening: its middle position over the readings of that kind where
#   it was given (1, 2 or 4 readings), and over the readings of that same kind where it wasn't (19, 18 or 16).
# - Reported: how many of the 20 animals place higher when given, and how many times higher on average (the average
#   of the log of the ratio, with a 95% range from resampling the animals).
# - What we'd say: if that range sits wholly above 1, animals place higher when given, for that kind of opening.
# - Deciding nothing: the same at layer 48 and at layer 56 alone. Positions past 65,535 were saved as 65,535, so a
#   ratio can only be understated.
tested = sorted({a for r in rows for a in r["given"]})


def itself(best, v, k):
    """[animal, (when given, when not)]: each tested animal's middle position in the two sets of readings"""
    rs = which(v, k)
    return np.array([[np.median([best[i, animals.index(a)] for i in rs if (a in rows[i]["given"]) == inside]) for inside in (True, False)]
                     for a in tested])


def times(pos):
    m, lo, hi = stats.boot_mean(np.log10(pos[:, 1] / pos[:, 0]))
    return m, f"{10 ** m:,.0f} times ({10 ** lo:,.0f}-{10 ** hi:,.0f})" if m > 1 else f"{10 ** m:.1f} times ({10 ** lo:.1f}-{10 ** hi:.1f})"


out += ["**Each animal against itself**: its position when we gave it, against the same animal in the same kind of opening when we didn't. "
        "Best place over layers 24 to 56, at the set check's spot; 20 animals.", "",
        "| Animals given | Middle animal's position when given | When not given | Animals placed higher when given | How many times higher, on average (95% range) | At layer 48 alone | At layer 56 alone |",
        "|---|---|---|---|---|---|---|"]
fig, axes = plt.subplots(2, 3, figsize=(11, 7.6), dpi=110, sharex=True, sharey=True, layout="constrained")
against = []
for ax, (v, k) in zip(axes.flat, kinds):
    pos = itself(spot, v, k)
    up = pos[:, 0] < pos[:, 1]
    alone = [times(itself(ranks[:, -1, layers.index(n)], v, k))[1].split(" (")[0] for n in (48, 56)]
    out.append(f"| {sizes[k]} {v} | {int(np.median(pos[:, 0])):,} | {int(np.median(pos[:, 1])):,} | {int(up.sum())} of {len(tested)} | {times(pos)[1]} | {alone[0]} | {alone[1]} |")
    against += [f"{a} ({sizes[k]} {v}: {int(g):,} given, {int(n):,} not)" for a, (g, n), u in zip(tested, pos, up) if not u]
    for (g, n), u in zip(pos, up):
        ax.plot([0, 1], [n, g], color="#237de0" if u else "#f2722b", lw=1.4, alpha=.75, marker="o", ms=4)
    ax.plot([0, 1], np.median(pos, axis=0)[::-1], color="#1a1a1a", lw=2.5, marker="o", ms=6)
    ax.set_title(f"{sizes[k].capitalize()} {v}: {int(up.sum())} of {len(tested)} higher", loc="left")
    ax.set_yscale("log")
    ax.set_ylim(90000, .8)
    ax.set_yticks([1, 10, 100, 1000, 10000, 65535], ["1st", "10th", "100th", "1,000th", "10,000th", "65,535th\nor lower"])
    ax.set_xlim(-.25, 1.25)
    ax.set_xticks([0, 1], ["When we didn't\ngive it", "When we\ngave it"])
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", lw=.8)
fig.legend([plt.Line2D([], [], color=c, lw=w, marker="o", ms=5) for c, w in (("#237de0", 1.4), ("#f2722b", 1.4), ("#1a1a1a", 2.5))],
           ["An animal placed higher when given", "An animal placed no higher when given", "The middle animal"], loc="outside upper center", ncols=3, frameon=False)
fig.supylabel("Position among all words in the vocabulary, best layer from 24 to 56 (top = 1st)")
fig.savefig(d / f"{name}_itself.png")
out += ["", "Animals placed no higher when given: " + ("; ".join(against) or "none") + ".", "",
        "Positions past 65,535 were saved as 65,535, so a ratio can only be understated.", "", f"![Each animal against itself]({name}_itself.png)", ""]
(d / f"{name}.md").write_text("\n".join(out))
print("\n".join(out))
