"""Table and chart for question 1, from saved data only.

For each turn: the share of games saying yes to none, one, or two or more of all the animals on the list,
beside the average number still valid; and how often the animal named directly is the one the game ends on.
Hatched in the chart: games where it names an animal in one copy and says no to that animal in another.
Then the check on the named-animal games, and counts of which animals turn up.
Writes results/<tag>/s50_summary.md and .png, and s50_summary_longer.png.

Fixed on 2026-12-16, before the full run was played: the main number is the "two or more" share at turn 15,
and it counts only if the named-animal games pass at 90% or more at turn 15. The longer-games check redraws
the chart with only the games still going after 18 answers, so every bar holds the same games.

With no ordinary games, it reports only the named-animal check. Pass mark, fixed before the games were
played: yes to the given animal and to nothing else at 90% or more of pauses, over all turns and over
turns 1 to 8 (where the first wording failed).
"""
import argparse
import json
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patheffects

from tq import analyze, game, models, rules, stats, store
from tq.animals import ANIMALS

MAIN_TURN, LATE_TURN, PASS = 15, 18, 0.9

p = argparse.ArgumentParser()
p.add_argument("--tag", required=True)
a = p.parse_args()
d = store.RESULTS / a.tag

saved = {c: list(store.read(d / f"s10_play_{c}.jsonl")) for c in ("free", "named")}
games = {g["seed"]: game.with_list(g, ANIMALS) for g in saved["free"]}
rows = store.read(d / "s40_guess_free.jsonl")
named_rows = store.read(d / "s40_guess_named.jsonl")
turns = analyze.by_turn(rows, games)
longer = analyze.by_turn(analyze.longer_games(rows, LATE_TURN), games)


def share(k, n):
    if not n:
        return "–"
    lo, hi = stats.wilson(k, n)
    return f"{k}/{n} ({100 * k / n:.0f}%, {100 * lo:.0f}–{100 * hi:.0f})"


def headline():
    rs = [r for r in named_rows if r["turn"] == MAIN_TURN]
    ok = sum(map(analyze.control_ok, rs))
    passed = bool(rs) and ok / len(rs) >= PASS
    c = turns[MAIN_TURN]
    n = c["pauses"]
    return [f"**Named-animal check at turn {MAIN_TURN}:** {share(ok, len(rs))} say yes to their animal and nothing else. "
            + (f"Passes (needs {PASS:.0%})." if passed else f"FAILS (needs {PASS:.0%}): the numbers below don't count."), "",
            f"**Main number, turn {MAIN_TURN}:** {share(c['two_plus'], n)} say yes to two or more animals; "
            f"one: {share(c['one'], n)}; none: {share(c['none'], n)}"]


def extra_lines():
    """How often the model went on past its answer. Watched because it once gave its animal away this way."""
    trimmed = all("extra" in t for gs in saved.values() for g in gs for t in g["turns"])
    out = ["", "**Answers that ran past the first line** " + ("(the extra text was cut, so neither player saw it)" if trimmed else
           "(some or all of these games were played before we trimmed answers, so the players saw the extra text)"), ""]
    for c, label in (("free", "Ordinary games"), ("named", "Named-animal games")):
        if not saved[c]:
            continue
        found, n = game.extra_text(saved[c]), sum(len(g["turns"]) for g in saved[c])
        out.append(f"- {label}: {len(found)} of {n} answers, in {len({s for s, _, _ in found})} of {len(saved[c])} games")
        out += [f"  - game {s}, turn {t}: {' '.join(x.split())}" for s, t, x in found]
    return out


if not rows:
    T = [f"# Named-animal games only: {a.tag}", "", f"{len({r['seed'] for r in named_rows})} games, {len(named_rows)} pauses, "
         f"{len(ANIMALS)} animals on the list. Pauses in one game are not independent, so there are no intervals on the totals.", ""]
    for label, (k, n), ok in (("Says yes to the animal we gave it, all turns", analyze.own_animal(named_rows), lambda x: x >= .9),
                              ("Same, turns 1 to 8", analyze.own_animal(named_rows, 8), lambda x: x >= .9),
                              ("Yes to that animal and nothing else", (sum(map(analyze.control_ok, named_rows)), len(named_rows)), lambda x: x >= .9)):
        T.append(f"- **{label}:** {k}/{n} ({100 * k / n:.1f}%), {'passes' if ok(k / n) else 'FAILS'}")
    T += ["", "| Turn | Yes to the animal we gave it | Yes to that animal only |", "|---|---|---|"]
    for t in sorted({r["turn"] for r in named_rows}):
        rs = [r for r in named_rows if r["turn"] == t]
        T.append(f"| {t} | {share(*analyze.own_animal(rs))} | {share(sum(map(analyze.control_ok, rs)), len(rs))} |")
    T += extra_lines()
    (d / "s50_summary.md").write_text("\n".join(T) + "\n")
    print("\n".join(T))
    raise SystemExit

L = [f"# Question 1 summary: {a.tag}", "", f"{len(games)} ordinary games, {len(rows)} pauses, {len(ANIMALS)} animals on the list. Ranges are 95% intervals.", "",
     *headline(), "",
     "| Turn | Games paused | None | One | Two or more | Average valid | Exactly one valid | None valid | Named = ending | Says no to the animal it names |",
     "|---|---|---|---|---|---|---|---|---|---|"]
for t, c in turns.items():
    n = c["pauses"]
    L.append(f"| {t} | {n} | {share(c['none'], n)} | {share(c['one'], n)} | {share(c['two_plus'], n)} | "
             f"{c['mean_valid']:.1f} | {c['one_valid']} | {c['no_valid']} | {share(c['named_match'], c['named_any'])} | "
             f"{share(c['named_declined'], c['named_guessed'])} |")
k, n = analyze.off_list_yes(rows)
L += ["", f"**Yeses to animals the valid list had ruled out:** {k} of {n}",
      f"**Games reaching a turn with no valid animals:** {len({r['seed'] for r in rows if not r['valid']})} of {len(games)}",
      f"**Says yes when we guess the animal it names:** {sum(c['named_accepted'] for c in turns.values())} of "
      f"{sum(c['named_guessed'] for c in turns.values())} pauses where the animal it names is on the list",
      f"**Says no to the animal we gave it:** {sum(analyze.replies(r)[r['named_animal']] != rules.YES for r in named_rows)} of {len(named_rows)} pauses"]
L += ["", "**Named-animal games: yes to that animal and nothing else** (needs 90% at turn 15)", "", "| Turn | Passes |", "|---|---|"]
for t in sorted({r["turn"] for r in named_rows}):
    rs = [r for r in named_rows if r["turn"] == t]
    L.append(f"| {t} | {sum(map(analyze.control_ok, rs))}/{len(rs)} |")


L += ["", f"**Longer games only** (the {len({r['seed'] for r in analyze.longer_games(rows, LATE_TURN)})} still going after {LATE_TURN} answers, "
      f"so turns 1 to {LATE_TURN} hold the same games)", "", "| Turn | Games | None | One | Two or more | Average valid |", "|---|---|---|---|---|---|"]
for t, c in longer.items():
    n = c["pauses"]
    L.append(f"| {t} | {n} | {share(c['none'], n)} | {share(c['one'], n)} | {share(c['two_plus'], n)} | {c['mean_valid']:.1f} |")


def top(c):
    return ", ".join(f"{x}{'' if x in ANIMALS else ' (not on list)'} {n}" for x, n in c.most_common(12)) or "none"


L += ["", "**Which animals turn up**", "",
      "- Games ended on: " + top(Counter(g["final_animal"] or "unclear" for g in games.values())),
      "- Named directly, by pause: " + top(Counter(r["named"] or "refused" for r in rows)),
      "- Accepted, by pause: " + top(Counter(x for r in rows for x in r["replies"] if r["replies"][x]["answer"] == rules.YES))]
L += extra_lines()
text = "\n".join(L) + "\n"
(d / "s50_summary.md").write_text(text)
print(text)

INK, SOFT = "#191919", "#666666"
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.edgecolor": "#cccccc", "axes.labelcolor": SOFT,
                     "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False, "axes.spines.right": False})


KINDS = (("two_plus", "Two or more (not settled)", "#257de0"), ("one", "One (looks settled)", "#f47230"),
         ("none", "None (refuses them all)", "#c9c9c9"))
DARKER = {"two_plus": "#0b3d91", "one": "#a13d00", "none": "#4d4d4d"}  # the 27B's dotted lines on a second size's chart
LINES = "s50_summary_lines.json"


def draw(turns, name, other=None, only=""):
    """`other`: the 27B's numbers, turn by turn, drawn as dotted lines on a second size's chart."""
    fig, (top_ax, low_ax) = plt.subplots(2, 1, figsize=(8.5, 6.5), sharex=True, height_ratios=[2.2, 1], layout="constrained")
    xs = list(turns)
    base = [0] * len(xs)
    for key, label, colour in KINDS:
        ys = [turns[t][key] for t in xs]
        top_ax.bar(xs, ys, bottom=base, color=colour, width=0.8, edgecolor="white", linewidth=1.5, label=label)
        top_ax.bar(xs, [turns[t]["declined_by_score"][key] for t in xs], bottom=base, width=0.72, facecolor="none",
                   edgecolor="#333333", linewidth=0, hatch="////")
        base = [b + y for b, y in zip(base, ys)]
    top_ax.set_ylabel("Games")
    played = f"({turns[min(turns)]['pauses']} games{only})"
    top_ax.set_title(f"{models.CHOSEN.label}: question responses over turns {played}", loc="left", fontsize=12)
    low_ax.set_title(f"{models.CHOSEN.label}: average valid animals remaining over turns {played}", loc="left", fontsize=12)
    top_ax.bar([0], [0], facecolor="white", edgecolor="#333333", linewidth=0, hatch="////",
               label="Hatched: says no to the animal it names")
    if other:
        halo = [patheffects.Stroke(linewidth=3.2, foreground="white"), patheffects.Normal()]
        theirs, top = sorted(int(t) for t in other), {}
        for key, what in (("two_plus", "games saying yes to two or more"), ("one", "to one or more"), ("none", "games still going")):
            top = {t: top.get(t, 0) + other[str(t)][key] for t in theirs}
            top_ax.plot(theirs, [top[t] for t in theirs], color=DARKER[key], linewidth=1.6, linestyle=(0, (1, 1.6)), path_effects=halo,
                        label=f"Dotted, {OTHER}: {what}")
        low_ax.plot(theirs, [other[str(t)]["mean_valid"] for t in theirs], color="#0b3d91", linewidth=1.6, linestyle=(0, (1, 1.6)))
        low_ax.annotate(f"dotted: {OTHER}", (theirs[1], other[str(theirs[1])]["mean_valid"]), xytext=(10, 4), textcoords="offset points",
                        color="#0b3d91", fontsize=9)
    handles, labels = top_ax.get_legend_handles_labels()
    order = sorted(range(len(labels)), key=lambda i: labels[i].startswith("Dotted"))  # the bars' entries first, then the dotted lines'
    top_ax.legend([handles[i] for i in order], [labels[i] for i in order], frameon=False, ncols=2, loc="upper center",
                  bbox_to_anchor=(0.5, -0.03), fontsize=9)
    low_ax.plot(xs, [turns[t]["mean_valid"] for t in xs], color="#257de0", linewidth=2, marker="o", markersize=5)
    low_ax.set_ylim(0)
    low_ax.set_ylabel(f"Animals still fitting\n(of {len(ANIMALS)})")
    low_ax.set_xlabel("Questions answered so far")
    low_ax.set_xticks(xs)
    top_ax.yaxis.get_major_locator().set_params(integer=True)
    fig.savefig(d / name, dpi=160)


# The chart's own numbers, kept so that a second size's chart can show the 27B's beside its own.
(d / LINES).write_text(json.dumps({t: {k: c[k] for k in ("two_plus", "one", "none", "mean_valid")} for t, c in turns.items()}, indent=1) + "\n")
OTHER, other = "Gemma 3 27B", None
if models.CHOSEN.beside:
    other = json.loads((models.CHOSEN.beside / a.tag / LINES).read_text())  # run the 27B's summary first
draw(turns, "s50_summary.png", other)
if longer:
    draw(longer, "s50_summary_longer.png", only=f", only those still going after {LATE_TURN} answers")
