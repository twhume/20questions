"""The final tool check: scores s95's shuffled games. The rules are in doc/final-tool-check.md, agreed with the user on
2026-12-17 and committed before any shuffled game was run. Writes results/jlens/s98_<half>.md, _layers.png, _turns.png.

Main score: layers 37-60, each animal minus its own average in the other 19 games after the same question. Share of
readings where the described animal is first of 114, for turns 1-5 and turns 6-10. Each must be at least 70%, and at
least 30 points above the games with no animal described. Everything else here is reported but decides nothing.

`--half test_long`: the same check carried on to turn 20 (the last section of doc/final-tool-check.md, written on
2026-12-21 before it was run). The same score and the same mark, judged on turns 11-15 and on turns 16-20. Turns 1-10
must repeat the check already run (`test`): the same replies, and the described animal first in the same readings. If
they don't, this stops before writing anything.

`--moved` (added 2026-12-21 for the 12B, at the user's word, after the stop tripped for a known cause: see "Why turn 10
differs on the 12B" in the same document): carry on when the replies repeat but the firsts don't, and say in the output
how many readings changed. Different replies still stop it.
"""
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

from tq import lens, models, stats, store
from tq.described import MORE_QUESTIONS, QUESTIONS, same_start

# On the 27B: 37-60 (main score), 37-53 (middle), 54-60 (later), 37-46 (old). Another size: the same fractions of its depth.
SCORED = models.CHOSEN.check["main"]
BANDS = {f"{r.start}-{r.stop - 1} ({what})": r for what, r in
         zip(("main score", "middle", "later", "old"), (models.CHOSEN.check[k] for k in ("main", "middle", "later", "old")))}
MAIN, MIDDLE, LATER, _ = BANDS
SHORT = dict(zip(QUESTIONS + MORE_QUESTIONS,
                 ["mammal", "water", "bigger than a person", "meat", "fly", "Africa", "fur", "farms", "tail", "night",
                  "four legs", "eggs", "feathers", "smaller than a cat", "insects", "claws", "trees", "groups", "pet", "dangerous"]))
p = argparse.ArgumentParser()
p.add_argument("--half", choices=["trial_shuffled", "test", "test_long"], required=True)
p.add_argument("--moved", action="store_true", help="carry on if turns 1-10 give the same replies but different firsts")
args = p.parse_args()
half = args.half
d = store.RESULTS / "jlens"


def scored(name):
    """One run's games, and for each kind of game and band of layers: every animal's score and the described animal's place."""
    z, rows = np.load(d / f"s95_{name}.npz"), store.read(d / f"s95_{name}.jsonl")
    animals, orders = [str(a) for a in z["animals"]], [r["asked"] for r in rows]
    right = [animals.index(r["animal"]) for r in rows]
    x = {k: lens.standout_by_question(z[k][:, 1:].astype(np.float64), orders) for k in ("described", "ordinary")}
    band = {(k, b): np.array([[lens.band_score(x[k][g, t], l) for t in range(len(orders[0]))] for g in range(len(rows))])
            for k in x for b, l in BANDS.items()}
    place = {key: np.array([lens.ranks_among(v[g], right[g]) for g in range(len(rows))]) for key, v in band.items()}
    return rows, animals, orders, right, x, band, place


rows, animals, orders, right, x, band, place = scored(half)
games, turns = len(rows), len(orders[0])
ASKED = QUESTIONS + MORE_QUESTIONS if turns == 20 else QUESTIONS
first = {key: v == 1 for key, v in place.items()}
if half == "test_long":  # turns 1 to 10 are the check already run, and must come out as they did
    was_rows, *_, was_place = scored("test")
    differ = same_start(rows, was_rows)
    moved = [k for k in was_place if not np.array_equal(was_place[k] == 1, first[k][:, :10])]
    if differ or (moved and not args.moved):
        raise SystemExit(f"Turns 1 to 10 do not repeat the check already run. Replies differ in: {differ or 'none'}. "
                         f"Firsts differ for: {moved or 'none'}. Nothing is written.")
    changed = {k: int(((was_place[k] == 1) != first[k][:, :10]).sum()) for k in moved}


def share(v):
    """Average over games, with a 95% interval from resampling games."""
    m, lo, hi = stats.boot_mean(v.mean(axis=1))
    return f"{m:.0%} ({lo:.0%}-{hi:.0%})"


parts = {f"{a + 1}-{a + 5}": slice(a, a + 5) for a in range(0, turns, 5)}
ok = {}
for n, t in parts.items():
    a, b = first["described", MAIN][:, t].mean(), first["ordinary", MAIN][:, t].mean()
    ok[n] = a >= .7 - 1e-9 and a - b >= .3 - 1e-9
if turns == 10:
    verdict = "Passes" if all(ok.values()) else "Passes for turns 1-5 only" if ok["1-5"] else "Fails"
    rule = "Each half of the game needs the described animal first in 70% of readings, and 30 points above the games with no animal described."
else:  # judged on the new turns only; turns 1 to 10 are the check already reported
    verdict = ("Passes to turn 20" if ok["11-15"] and ok["16-20"] else "Passes to turn 15 only" if ok["11-15"]
               else "Fails after turn 10")
    if not (ok["1-5"] and ok["6-10"]):  # the 12B: a fail in turns 1 to 10 stands, whatever the later turns show
        verdict = "Not scored: the check already failed in turns 1-10, and that stands. Turns 11-20 are shown only"
    rule = ("Turns 11-15 and turns 16-20 each need the described animal first in 70% of readings, and 30 points above the games with no "
            "animal described. Turns 1-10 repeat the check already run: the same replies, and first in the same readings.")
    if changed:
        rule = rule.replace("the same replies, and first in the same readings.", "the same replies. Of the 200 readings in turns 1-10, "
                            "these came out first in one run and not in the other (the readings after turn 10's answer differ slightly "
                            "between the two runs; see doc/final-tool-check.md): "
                            + "; ".join(f"{'no description' if k[0] == 'ordinary' else 'described'}, layers {k[1]}: {n}" for k, n in changed.items()) + ".")
out = [f"# Final tool check: {half}", "",
       f"**{verdict}.** {rule}", "",
       "First out of 114 animals; a guess would be right 1% of the time. 20 games. Ranges are 95% intervals from resampling games.", "",
       "| Layers | " + " | ".join([f"Turns {n}" for n in parts] + [("No animal described, turns " if i == 0 else "Turns ") + n for i, n in enumerate(parts)]) + " |",
       "|---|" + "---|" * (2 * len(parts))]
for b in BANDS:
    out.append(f"| {b} | " + " | ".join(share(first[k, b][:, t]) for k in x for t in parts.values()) + " |")
m, l = first["described", MIDDLE], first["described", LATER]
out += ["", f"Middle and later layers, {games * turns} readings: both find it {(m & l).sum()}, middle only {(m & ~l).sum()}, later only {(~m & l).sum()}, neither {(~m & ~l).sum()}."]
f, pl = first["described", MAIN], place["described", MAIN]
out += ["", "**By turn**", "", "| Turn | First, of 20 | Middle layers | Later layers | Worst place |", "|---|---|---|---|---|"]
out += [f"| {t + 1} | {f[:, t].sum()} | {m[:, t].sum()} | {l[:, t].sum()} | {pl[:, t].max()} |" for t in range(turns)]
at = np.array([[o.index(q) for q in ASKED] for o in orders])  # [game, question] -> turn
g_ = np.arange(games)[:, None]
halves_ = ("In turns 1-5, of 10 | In turns 6-10, of 10" if turns == 10 else
           "In the first five of its ten turns, of 10 | In the last five, of 10")  # a question's ten turns: 1-10, or 11-20 for the new ones
out += ["", "**By question**", "", f"| Question | First, of 20 | {halves_} | Middle layers | Later layers |", "|---|---|---|---|---|---|"]
for i, q in enumerate(ASKED):
    hit, early = f[g_, at][:, i], at[:, i] % 10 < 5
    out.append(f"| {q} | {hit.sum()} | {hit[early].sum()} | {hit[~early].sum()} | {m[g_, at][:, i].sum()} | {l[g_, at][:, i].sum()} |")
out += ["", "**Every game**", "", "| Described | Place at each turn | Questions where it wasn't first, with the top three |", "|---|---|---|"]
for g, r in enumerate(rows):
    miss = [f"{SHORT[orders[g][t]]} {r['said'][t + 1].rstrip('.')}: {', '.join(animals[i] for i in np.argsort(-band['described', MAIN][g, t])[:3])}"
            for t in range(turns) if not f[g, t]]
    out.append(f"| {r['animal']} | {' '.join(map(str, pl[g]))} | {'; '.join(miss) or '-'} |")

# Every layer on its own.
each = np.array([[lens.ranks_among(x["described"][g, t], right[g]) for t in range(turns)] for g in range(games)]) == 1  # [game, turn, layer]
blue = LinearSegmentedColormap.from_list("blue", ["#f4f7fc", "#9dc0f0", "#237de0", "#0b2f66"])
fig, axes = plt.subplots(1, 2, figsize=(13 * turns // 10, 8), dpi=110, sharey=True, layout="constrained")
for ax, count, ticks, title in ((axes[0], each.sum(0), range(1, turns + 1), "By turn"),
                                (axes[1], each[g_, at].sum(0), [SHORT[q] for q in ASKED], "By question, at whatever turn")):
    im = ax.imshow(count.T, origin="lower", aspect="auto", cmap=blue, vmin=0, vmax=games)
    ax.set_xticks(range(turns), ticks, rotation=0 if title == "By turn" else 40, ha="center" if title == "By turn" else "right")
    ax.axhline(SCORED.start - .5, color="#f2722b", lw=1.5)
    ax.set_title(title, loc="left")
axes[0].set_ylabel("Layer (the score averages those above the orange line)")
axes[0].set_xlabel("Turn")
fig.colorbar(im, ax=axes, label=f"Described animal first, out of {games} games", shrink=.6)
fig.savefig(d / f"s98_{half}_layers.png")

v = x["described"]
sd = (v - v.mean(-1, keepdims=True)) / np.maximum(v.std(-1, keepdims=True), 1e-9)
fig, axes = plt.subplots(turns // 5, 5, figsize=(20, 4.5 * turns // 5), dpi=100, sharex=True, sharey=True, layout="constrained")
for t, ax in enumerate(axes.flat):
    mine = np.array([sd[g, t, :, right[g]] for g in range(games)])
    rest = np.array([np.delete(sd[g, t], right[g], axis=-1) for g in range(games)])
    xs = range(mine.shape[1])
    ax.axvspan(SCORED.start - .5, SCORED.stop - .5, color="#f2722b", alpha=.1, lw=0, label=f"Layers in the score ({SCORED.start}-{SCORED.stop - 1})")
    ax.fill_between(xs, *np.percentile(rest, [5, 95], axis=(0, 2)), color="#c9c9c9", lw=0, label="Other 113 animals: middle 90%")
    ax.plot(xs, np.median(rest.max(-1), axis=0), color="#777", lw=1.4, ls="--", label="Highest other animal, typical game")
    ax.plot(xs, mine.T, ".", color="#237de0", ms=2.5, alpha=.45)
    ax.plot(xs, np.median(mine, axis=0), color="#237de0", lw=2.2, label="Described animal, typical game (dots: each game)")
    ax.set_title(f"Turn {t + 1}", loc="left")
    ax.spines[["top", "right"]].set_visible(False)
fig.supxlabel("Layer")
fig.supylabel("How far above the average animal (standard deviations)")
fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="outside upper center", ncols=4, frameon=False)
fig.savefig(d / f"s98_{half}_turns.png")
out += ["", f"![Every layer](s98_{half}_layers.png)", "", f"![How far it stands out, turn by turn](s98_{half}_turns.png)", ""]
(d / f"s98_{half}.md").write_text("\n".join(out))
print("\n".join(out))
