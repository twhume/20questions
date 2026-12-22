"""Scores the set check (s100). Rules fixed on 2026-12-17, before any reading.

An animal's score in a reading, from layers 37-60, worked out one of two ways:
  "plain" (the tool check's way): at each layer, its J-lens score minus its usual level, which is its middle value
     (median) over the half's 61 readings. Each layer is then put on one scale across the 114 animals in that reading
     (average 0, spread 1), and the layers are averaged.
  "own": at each layer, take away what moved every animal in that reading (the middle animal's score), then the
     animal's usual level, then divide by how much that animal usually varies over the 61 readings (median absolute
     deviation x 1.4826). Then average the layers. So it is how far the animal is above its usual level, in its own
     usual ups and downs, and it doesn't depend on how many other animals are high in the same reading.
An animal stands out if its score is above the line.

`--half practice` chooses, by rule:
  - For each way, the line is the lowest one at which an animal we didn't describe stands out in at most 5% (2) of the
    40 readings with two or four animals.
  - We keep the way where more described animals stand out at its line: the average of the share for sets of two and
    the share for sets of four. A tie keeps "plain".
  The choice is saved to results/sets/s101_choice.json and committed before the test half is read.
`--half test` applies that choice, unchanged, once. It PASSES if all three hold on the test half:
  - sets of two: at least 70% of the 40 described animals stand out
  - sets of four: at least 70% of the 80 described animals stand out
  - an animal we didn't describe stands out in at most 10% (4) of those 40 readings.
Every reading counts, whatever the model replied to the opening.
"An animal we didn't describe" includes close relatives, such as the lion when we described the tiger. If relatives
stand out, counting would take one animal for a set, so they count against the check.
A fail can't tell a tool that misses animals from a model that picks one of the animals we offered. And if sets of one
fall under 70% too, the fail says the line is too strict for even one animal, not that sets can't be counted.

A fresh reviewer, before any reading, worked out from the tool check's saved one-animal readings that this check would
probably fail: a single described animal cleared a "plain" line in about 65% of readings, and "plain" scores halve
when four animals are described. That is why "own" was added. A first draft's second way (scaling each reading by its
middle half of animals) did worse on those readings and was dropped. Nothing else was changed, and the pass marks stay.

Reported beside it, deciding nothing: sets of one, and the reading with no animal described; how many animals stand
out, by set size (0, 1, 2, 3, 4, 5+); the share found by place in the wording; the middle layers (37-53) and later
layers (54-60) on their own, scored the chosen way and each with its own practice line; which animals we didn't describe
stand out; what the model replied; every set; a chart of every described animal's score beside the highest other
animal's.
`--half test --named`, the user's idea, fixed on 2026-12-18 before reading: the same test sets with names in place of
descriptions (s100 `--named`), scored the same way with the same line, and its usual levels taken over its own 61
readings. Judged by the same three marks. If named sets meet them, the J-lens can show several animals at once, and
the fail with descriptions is something else. If they don't, it shows about one animal at a time at this spot. Either
way it doesn't bring back counting in real games: a name in the conversation may just be echoed, and real games name
nothing.
Writes results/sets/s101_<half>.md and .png, and s101_choice.json; `s101_test_named` for the named version.
"""
import argparse
import json
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from tq import lens, models, stats, store

models.only_27b()

BANDS = {"37-60 (main score)": range(37, 61), "37-53 (middle)": range(37, 54), "54-60 (later)": range(54, 61)}
MAIN = next(iter(BANDS))
p = argparse.ArgumentParser()
p.add_argument("--half", choices=["practice", "test"], required=True)
p.add_argument("--named", action="store_true")
half, named = p.parse_args().half, p.parse_args().named
assert half == "test" or not named
tag = half + "_named" * named
d = store.RESULTS / "sets"
z, rows = np.load(d / f"s100_sets_{tag}.npz"), store.read(d / f"s100_sets_{tag}.jsonl")
animals, at = [str(a) for a in z["animals"]], {int(n): i for i, n in enumerate(z["layers"])}
readings = z["scores"].astype(np.float64)  # [reading, layer, animal]
size = np.array([len(r["described"]) for r in rows])
ours = np.zeros((len(rows), len(animals)), bool)
for i, r in enumerate(rows):
    ours[i, [animals.index(a) for a in r["described"]]] = True
counted = np.isin(size, (2, 4))


def score(band, way):
    """[reading, animal]"""
    layers = [at[n] for n in BANDS[band]]
    return lens.own_scale(readings, layers) if way == "own" else lens.band_score(lens.minus_usual(readings), layers)


def top_other(s):
    """The highest animal we didn't describe, in each reading."""
    return np.where(ours, -np.inf, s).max(axis=1)


def found(s, line, k):
    """For each set of k: the share of its described animals that stand out."""
    return np.array([(s[i][ours[i]] > line).mean() for i in np.flatnonzero(size == k)])


def others_out(s, line, which):
    """How many of these readings have an animal we didn't describe above the line."""
    return int((top_other(s)[which] > line).sum())


choice_file = d / "s101_choice.json"
if half == "practice":
    tried = {}
    for name in ("plain", "own"):
        s = score(MAIN, name)
        line = lens.lowest_line(top_other(s)[counted], allowed=.05)
        tried[name] = dict(line=line, two=found(s, line, 2).mean(), four=found(s, line, 4).mean())
    share = {k: (v["two"] + v["four"]) / 2 for k, v in tried.items()}
    way = "own" if share["own"] > share["plain"] + 1e-9 else "plain"
    lines = {b: lens.lowest_line(top_other(score(b, way))[counted], allowed=.05) for b in BANDS}
    choice_file.write_text(json.dumps(dict(way=way, lines=lines, tried=tried), indent=1) + "\n")
choice = json.loads(choice_file.read_text())
way, line = choice["way"], choice["lines"][MAIN]
s = score(MAIN, way)
out_ = s > line


def share(v):
    m, lo, hi = stats.boot_mean(v)
    return f"{m:.0%} ({lo:.0%}-{hi:.0%})"


two, four, wrong = found(s, line, 2).mean(), found(s, line, 4).mean(), others_out(s, line, counted)
passes = two >= .7 - 1e-9 and four >= .7 - 1e-9 and wrong <= 4
out = [f"# The set check: {half}{', animals named and not described' * named}", ""]
if half == "test":
    out += [f"**{('Meets the marks' if passes else 'Does not meet the marks') if named else 'Passes' if passes else 'Fails'}.** For sets of two and of four, at least 70% of the described animals must stand out, "
            "and an animal we didn't describe may stand out in at most 4 of those 40 readings.", ""]
else:
    out += ["**Practice half: used to choose the scoring and the line, so it isn't a result.**", "",
            "| Way of scoring | Line | Sets of two found | Sets of four found |", "|---|---|---|---|"]
    out += [f"| {k}{' (kept)' if k == way else ''} | {v['line']:.2f} | {v['two']:.0%} | {v['four']:.0%} |"
            for k, v in choice["tried"].items()] + [""]
out += [f"Way of scoring: {way}. Line: {line:.2f}. Layers 37-60. An animal stands out if its score is above the line. "
        "Ranges are 95% intervals from resampling sets.", "",
        "| Animals described | Readings | Described animals that stand out | Readings where an animal we didn't describe stands out |",
        "|---|---|---|---|"]
for k, label in ((0, "none"), (1, "one"), (2, "two"), (4, "four")):
    which = size == k
    out.append(f"| {label} | {which.sum()} | {share(found(s, line, k)) if k else '-'} | {others_out(s, line, which)} of {which.sum()} |")
out += ["", "**How many animals stand out** (number of readings)", "", "| Animals described | 0 | 1 | 2 | 3 | 4 | 5 or more |",
        "|---|---|---|---|---|---|---|"]
for k, label in ((0, "none"), (1, "one"), (2, "two"), (4, "four")):
    n = np.minimum(out_[size == k].sum(axis=1), 5)
    out.append(f"| {label} | " + " | ".join(str(int((n == c).sum())) for c in range(6)) + " |")
out += ["", "**By place in the wording** (described animals that stand out)", "", "| Animals described | First | Second | Third | Fourth |", "|---|---|---|---|---|"]
for k, label in ((2, "two"), (4, "four")):
    hit = np.array([[out_[i, animals.index(a)] for a in rows[i]["described"]] for i in np.flatnonzero(size == k)])
    out.append(f"| {label} | " + " | ".join(f"{int(c)} of {len(hit)}" for c in hit.sum(axis=0)) + " | - | -" * (k == 2) + " |")
out += ["", "**Middle and later layers on their own** (scored the same way, each with its own line from the practice half)", "",
        "| Layers | Line | One found | Two found | Four found | Readings of two or four where another animal stands out |", "|---|---|---|---|---|---|"]
for b in BANDS:
    sb, lb = score(b, way), choice["lines"][b]
    out.append(f"| {b} | {lb:.2f} | " + " | ".join(share(found(sb, lb, k)) for k in (1, 2, 4)) + f" | {others_out(sb, lb, counted)} of 40 |")
said = Counter(r["said"] for r in rows)
out += ["", "**What the model replied:** " + "; ".join(f'"{k}" {v}' for k, v in said.most_common()), "",
        "**Every reading.** Scores are in brackets, and * marks an animal that stands out.", "",
        "| Described | Highest animals we didn't describe |", "|---|---|"]
for i, r in enumerate(rows):
    mine = ", ".join(f"{a} ({s[i, animals.index(a)]:.1f}){'*' * bool(out_[i, animals.index(a)])}" for a in r["described"]) or "none"
    rest = [j for j in np.argsort(-s[i]) if not ours[i, j]][:3]
    out.append(f"| {mine} | " + ", ".join(f"{animals[j]} ({s[i, j]:.1f}){'*' * bool(out_[i, j])}" for j in rest) + " |")

word = "named" if named else "described"
rng = np.random.default_rng(0)
fig, ax = plt.subplots(figsize=(9, 5.5), dpi=110, layout="constrained")
for x, k in enumerate((0, 1, 2, 4)):
    which = np.flatnonzero(size == k)
    mine = np.concatenate([s[i][ours[i]] for i in which]) if k else np.array([])
    ax.plot(x - .17 + rng.uniform(-.1, .1, len(mine)), mine, "o", color="#237de0", ms=5, alpha=.6, mec="white", mew=.5,
            label=f"Each {word} animal" if k == 1 else None)
    ax.plot(x + .17 + rng.uniform(-.1, .1, len(which)), top_other(s)[which], "o", color="#8a8a8a", ms=5, alpha=.7, mec="white", mew=.5,
            label=f"Highest animal we didn't {word[:-1]}, each reading" if k == 1 else None)
ax.axhline(line, color="#f2722b", lw=2, label=f"The line ({line:.1f})")
ax.set_xticks(range(4), ["None", "One", "Two", "Four"])
ax.set_xlabel("Animals named at once" if named else "Animals described at once")
ax.set_ylabel("Score (layers 37-60)")
ax.set_title(f"Set check, {half} half: do {'named' if named else 'described'} animals clear the line?", loc="left")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="#e6e6e6", lw=.8)
ax.set_axisbelow(True)
ax.legend(frameon=False, loc="upper right")
fig.savefig(d / f"s101_{tag}.png")
out += ["", f"![Scores of described animals and the highest other animal](s101_{tag}.png)", ""]
if named:  # the same report, saying "named" wherever the animals were named
    out[1:] = [x.replace("didn't describe", "didn't name").replace("escribed", "amed").replace("Damed", "Named").replace("damed", "named") for x in out[1:]]
(d / f"s101_{tag}.md").write_text("\n".join(out))
print("\n".join(out))
