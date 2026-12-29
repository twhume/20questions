"""Question 2's numbers, tables and chart, from s110's readings. Every rule is in s110's header and in
doc/brief-experiment.md (question 2); nothing is chosen here, and the sums are tq.rise's.

`--games described`: the tool check's 20 games, where we described one animal. The check that the measure finds a
known animal (first by rise in at least 70% of readings at turns 1 to 10), then the test on those games.
`--games full --real`: the simple look at the main games as played (the user's direction, 2026-12-18). At each turn,
how far three groups of animals have risen: the animal the game ends on, the other animals that still fit every
answer, and the animals ruled out. A turn is drawn on the chart if at least 5 games have it. Added on 2026-12-18 after
the first 100 games had been looked at and before the second 100 were read: the final animal's standing by place as
well as by rise, and its rise against the other fitting animals inside each game (doc/brief-experiment.md).
`--more full2`: the 100 games added for narrower ranges, shown with the first 100 and beside them.
Added on 2026-12-19 at the user's request: what happens to an animal when an answer rules it out, lined up on that
answer (doc/brief-experiment.md, "What happens to an animal when an answer rules it out", written before it was run).
Changed on 2026-12-29 after an outside review of the paper (the user: "do all you recommend"); this paragraph was
committed before any number was recomputed. In `--real`, every 95% range now resamples groups of games, not single
games: a group is the games that share their first two questions and answers (tq.sceptic.prefix and boot_clusters,
5,000 resamples, seed 0), the rule s140 already uses. The answerer runs at temperature 0, so such games are one
conversation that far and are not separate evidence. Averages do not change; only ranges and the charts' bands do.
The check that the code does what s140 did: the 27B's fitting animals after 7 turns should come out near 18 to 64 and
its ruled-out animals near 2.3 to 2.9 (the two ranges recomputed this way before, in the paper's Limitation 7).
What the new ranges will be taken to mean, fixed now: a sentence in the paper's Sections 4.2 to 4.4 that rests on a
range lying wholly above or below 1, or on two ranges that do not overlap, is reworded if the new range includes 1 or
the two now overlap. Otherwise only the printed ranges change. The rule "drops and stays down" for ruled-out animals
is applied to the new ranges as it was to the old. `--games described` and the test without `--real` are unchanged:
those 20 games each describe a different animal.
Added later on 2026-12-29, at the user's word ("yeah ok"), after the grouped ranges came out very wide and the
user asked whether an analysis could settle which ranges to print. This paragraph was committed before the check
was run. A fact about how the games were made: each game has its own questioner seed (tq.game.play), so the games
are independent draws from this set-up, and a range from resampling single games is the margin of error for "more
games from this same set-up". The grouped range asks a different question: what a different mix of openings would
give. It is very wide because one group holds about half the games. `--real` now ends with a section, "Does the
opening matter?", for the per-game values the paper quotes (after 7 turns: the final animal, the other fitting
animals, the ruled-out animals, the final animal against the others; that last one after 12 turns too; around a
ruling-out answer: the two groups' levels at step -1, each group's change at steps 0 and 4, each group's share at or
above its earlier level at step 0):
  a. the share of the game-to-game variation that goes with the group (the one-way intraclass correlation,
     tq.sceptic.group_share), beside the 95th percentile of the same share when the values are shuffled between
     games 2,000 times, and the share of shuffles at or above it;
  b. the average, with a range from resampling single games, inside the largest group and in all the other games.
  And, as a description, (a) at every turn from 1 to 12 for the three rise values.
What it will be taken to mean, fixed now. The opening "matters" for a value if its share is above the shuffled 95th
percentile. Where the opening does not matter and the average is on the same side of 1 in both halves, the paper
may print the single-game range for that value, giving the grouped range in Limitation 7 as a harsher cross-check.
Where the opening matters, or the two halves sit on different sides of 1, the statement keeps the grouped range or
says that the result depends on the opening. Which of these the paper does is the user's decision; changing which
range is printed after seeing both is a change of rule, and the paper says so.
Changed back later on 2026-12-29, at the user's word ("follow your suggestions yes"), after the check above was
run and recalculated independently. It showed that the opening matters for some values and not others, so neither
kind of range alone is right, and the user chose not to rewrite the paper round the grouped ranges. The main tables
and charts of `--real` resample single games again, as in the published paper. The grouped range of each quoted
value is now a column of the section "Does the opening matter?", beside its two halves; the paper reports the
recheck from that section. This paragraph was committed with the code change and before the tables were redrawn.
Writes results/rise/s111_<games>.md and .png (and s111_<games>_real_games.png, _pair.png, _out.png).
"""
import argparse
import collections
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from tq import game, models, rise, sceptic, stats, store

PASS, TURNS = 0.70, range(1, 11)
FROM, TO, WORDS_AT = rise.BAND.start, rise.BAND.stop - 1, str(models.CHOSEN.shown[2])  # 27B: 24, 56 and "48"
p = argparse.ArgumentParser()
p.add_argument("--games", choices=["described", "pilot2", "full", "full2"], required=True)
p.add_argument("--real", action="store_true")
p.add_argument("--more", choices=["full2"], help="a second batch of games, shown with the first")
args = p.parse_args()
batches = [args.games] + ([args.more] if args.more else [])
tag = "_".join(batches) + "_real" * args.real
d = store.RESULTS / "rise"
games, rows, home, batch, by_animal = [], {}, {}, {}, {}
for b in batches:
    t = b + "_real" * args.real
    mine, read = rise.load(b), {r["id"]: r for r in store.read(d / f"s110_read_{t}.jsonl")}
    assert len(read) == len(mine) + 1, f"s110 hasn't finished reading {b}"
    games += mine
    rows.update(read)
    for g in mine:
        home[g["id"]], batch[g["id"]] = d / f"s110_read_{t}", b
    for r in store.read(d / f"s110_facts_{t}.jsonl"):
        by_animal.setdefault(r["animal"], {}).update(r["questions"])
u = np.load(home[games[0]["id"]] / "usual.npz")
animals, layers = [str(a) for a in u["animals"]], [int(n) for n in u["layers"]]
usual = rise.best(u["pos"], layers)
assert all(np.array_equal(usual, rise.best(np.load(h / "usual.npz")["pos"], layers)) for h in set(home.values())), "the batches start from different places"
assert set(by_animal) == set(animals), "s110 hasn't finished"
top_start = int(np.argmin(usual))  # the animal whose name starts highest (cheetah, 61st, on the 27B)


def fact(question):
    return [by_animal[a][question]["answer"] for a in animals]


def places(g):
    """Every reading's best place for each animal, by key."""
    best = rise.best(np.load(home[g["id"]] / f"{g['id']}.npz")["pos"], layers)
    return {tuple(k.split("|")): best[i] for k, i in rows[g["id"]]["at"].items()}


def other_question(n, t):
    """The scrambled check's question: the one at the same turn of the next game that has a different one there."""
    for step in range(1, len(games)):
        turns = games[(n + step) % len(games)]["turns"]
        if len(turns) >= t and turns[t - 1]["kind"] != "guess" and turns[t - 1]["question"] != games[n]["turns"][t - 1]["question"]:
            return turns[t - 1]["question"]


INK, SOFT, DOT = "#1f2328", "#6b7280", "#3b6fb6"


def times(x):
    return f"{x:.2f}" if x < 10 else f"{x:,.0f}"


def word(w):
    return "`" + (w.strip() or repr(w)).replace("`", "'").replace("|", "/") + "`"


GROUPS = {"end": "The animal the game ends on", "fit": "Other animals that still fit the answers", "out": "Animals ruled out"}
COLOUR = {"end": "#1f5fbf", "fit": "#c2571a", "out": "#6b7280"}
ALL_TURNS = range(0, 21)


def collect(some, facts):
    """One value per game at each turn: the three groups' rises, the final animal against the others that fit, and its standing."""
    logs = {k: {t: [] for t in ALL_TURNS} for k in (*GROUPS, "pair")}
    who = {k: {t: [] for t in ALL_TURNS} for k in logs}  # beside each value, the group of games its game belongs to
    count = {k: {t: [] for t in ALL_TURNS} for k in ("fits", "first", "top5", "first_place", "top5_place", "beats", "end_fits")}
    examples = []
    for g in some:
        at, key = places(g), sceptic.prefix(g)
        end = animals.index(g["final_animal"]) if g["final_animal"] in animals else None
        path = {}
        for t in [0] + game.pauses(g):
            now = at[str(t), "real"]
            risen = rise.times_risen(usual, now)
            ok = rise.still_fits(g["turns"][:t], facts, animals)
            others = ok.copy()
            count["fits"][t].append(int(ok.sum()))
            if end is not None:
                others[end] = False
                by_rise, by_place = rise.standing(risen, end), rise.standing(-now, end)
                logs["end"][t].append(np.log(risen[end]))
                who["end"][t].append(key)
                for k, v in (("first", by_rise == 1), ("top5", by_rise <= 5), ("first_place", by_place == 1), ("top5_place", by_place <= 5),
                             ("end_fits", bool(ok[end]))):
                    count[k][t].append(v)
                pair = rise.against_others(risen, end, ok)
                if pair is not None and t > 0:
                    logs["pair"][t].append(np.log(pair))
                    who["pair"][t].append(key)
                path[t] = (float(risen[end]), int(now[end]), by_rise, risen, by_place)
            for k, m in (("fit", others), ("out", ~ok)):
                if m.any():
                    logs[k][t].append(np.log(rise.typical(risen[m])))
                    who[k][t].append(key)
            if ok.any() and (~ok).any():
                count["beats"][t].append(rise.outranks(risen, ok))
        if end is not None:
            examples.append((g, path))
    return logs, who, count, examples


def cell(x, w):
    if len(x) < 2:
        return ""
    m, lo, hi = (float(np.exp(v)) for v in stats.boot_mean(x))
    return f"**{times(m)}** ({times(lo)} to {times(hi)})"


def band(ax, logs, who, colour, name):
    shown = [t for t in ALL_TURNS if len(logs[t]) >= 5]
    m, lo, hi = np.exp(np.array([stats.boot_mean(logs[t]) for t in shown])).T
    ax.fill_between(shown, lo, hi, color=colour, alpha=0.15, linewidth=0)
    ax.plot(shown, m, color=colour, linewidth=2, marker="o", markersize=3.5)
    ax.annotate(name, (shown[-1], m[-1]), xytext=(8, 0), textcoords="offset points", va="center", color=colour, fontsize=9)
    return dict(zip(shown, m.tolist()))


LABEL, DOTS = models.CHOSEN.label, (0, (1, 1.6))
OTHER = "Gemma 3 27B"  # drawn as dotted lines, without ranges, on a second size's charts


def lines_file():
    return f"s111_{tag}_lines.json"


def other_size():
    """The 27B's lines for the same charts, when this is a second size. Run the 27B first."""
    return json.loads((models.CHOSEN.beside / "rise" / lines_file()).read_text()) if models.CHOSEN.beside else None


def dotted(ax, line, colour):
    xs = sorted(int(k) for k in line)
    ax.plot(xs, [line[str(k)] for k in xs], color=colour, linewidth=1.5, linestyle=DOTS, zorder=3)


def dotted_note(ax, where="upper left"):
    ax.legend(handles=[plt.Line2D([], [], color=SOFT, linewidth=1.5, linestyle=DOTS, label=f"Dotted: {OTHER}, the same groups")],
              loc=where, frameon=False, fontsize=8, labelcolor=SOFT, handlelength=2.6)


STEPS, RULED, AFTER = range(-2, 7), range(3, 13), 4
SIDES = {"out": "Animals the answer ruled out", "fit": "Animals in the same game that still fit"}
LINES_OUT = {"out": "Ruled out by\nthe answer", "fit": "Still fit after\nthe answer"}  # the chart's line labels, both panels


def ruled_out(facts):
    """What happens to an animal when an answer rules it out, lined up on that answer. The table's lines; draws the chart."""
    per = {k: {name: [] for name in SIDES} for k in STEPS}  # [step][group] -> one (level, change, share back) per game
    answers, flat, shown = 0, {k: [] for k in STEPS}, []
    whose = {k: [] for k in STEPS}  # beside each game's value at a step, the group of games it belongs to
    for g in games:
        at, turns = places(g), [0] + game.pauses(g)
        risen = {t: rise.times_risen(usual, at[str(t), "real"]) for t in turns}
        fits = {t: rise.still_fits(g["turns"][:t], facts, animals) for t in turns}
        mine = {k: {name: [] for name in SIDES} for k in STEPS}
        for r in RULED:
            if r not in fits or g["turns"][r - 1]["kind"] == "guess" or rise.after_ruling_out(risen, fits, r, 0) is None:
                continue
            answers += 1
            gone = fits[r - 1] & ~fits[r]
            for k in STEPS:
                x = rise.after_ruling_out(risen, fits, r, k)
                if x is not None:
                    for name in SIDES:
                        mine[k][name].append(x[name])
                    flat[k] += list(risen[r + k][gone] >= risen[r - 1][gone])
            if len(shown) < 4:
                shown.append((g, r, gone, risen))
        for k in STEPS:
            if mine[k]["out"]:
                whose[k].append(sceptic.prefix(g))
                for name in SIDES:
                    per[k][name].append(np.mean(mine[k][name], axis=0))
    per = {k: {name: np.array(v) for name, v in sides.items()} for k, sides in per.items()}

    def boot(k, name, col):
        return stats.boot_mean(per[k][name][:, col])

    def ratio(k, name, col):
        m, lo, hi = np.exp(boot(k, name, col))
        return f"**{times(m)}** ({times(lo)} to {times(hi)})"

    def part(k, name):
        m, lo, hi = boot(k, name, 2)
        return f"**{m:.0%}** ({lo:.0%} to {hi:.0%})"

    drawn = [k for k in STEPS if len(per[k]["out"]) >= 5]
    now, later = np.exp(boot(0, "out", 1)), np.exp(boot(AFTER, "out", 1))
    verdict = ("**no drop**: at step 0 the range " + ("lies wholly above 1" if now[1] > 1 else "includes 1") if now[2] >= 1 else
               f"**drops and stays down**: the range is wholly below 1 at step 0 and at step {AFTER}" if later[2] < 1 else
               f"**drops and recovers**: the range is wholly below 1 at step 0, and at step {AFTER} it includes 1 or lies above it")
    gap = np.exp(stats.boot_mean(per[-1]["out"][:, 0] - per[-1]["fit"][:, 0]))
    out = ["## What happens to an animal when an answer rules it out", "",
           f"Added on 2026-12-19 at the user's request; the rule was written first. Every answer to a question at turns {RULED[0]} to {RULED[-1]} "
           f"that ruled out at least one animal which fitted until then: {answers} answers in {len(per[0]['out'])} games. Step 0 is the reading "
           "after that answer. The comparison is the animals in the same game that fitted after that answer and still fit at that step; a step "
           "counts only while there is one. Guesses are left out. Each game counts once; ranges are 95% intervals from resampling games.", "",
           f"![ruled out](s111_{tag}_out.png)", "",
           "| Step | Games | Ruled out: rise | Still fit: rise | Ruled out: change since step -1 | Still fit: change since step -1 "
           "| Ruled out: share at or above their level at step -1 | Still fit: the same share |",
           "|---|---|---|---|---|---|---|---|"]
    out += [f"| {k} | {len(per[k]['out'])} | {ratio(k, 'out', 0)} | {ratio(k, 'fit', 0)} | {ratio(k, 'out', 1)} | {ratio(k, 'fit', 1)} "
            f"| {part(k, 'out')} | {part(k, 'fit')} |" for k in STEPS if len(per[k]["out"]) >= 2]
    out += ["", f"**By the rule fixed beforehand** (the ruled-out animals' change since step -1): {verdict}.", "",
            f"**The check on the comparison:** just before the answer (step -1) the animals about to be ruled out sit at {times(gap[0])} times the "
            f"level of those about to stay ({times(gap[1])} to {times(gap[2])}). 1 means level.", "",
            f"**Against the picture:** counting every ruled-out animal once for each answer, {sum(flat[1])} of {len(flat[1])} are at or above their "
            f"level from just before one turn later, and {sum(flat[AFTER])} of {len(flat[AFTER])} at step {AFTER}.", "",
            "**Raw examples** (the first four such answers): each ruled-out animal's place among all the words, at steps -1, 0, 1 and 4.", "",
            "| Game | The answer | Animals it ruled out (place at step -1 → 0 → 1 → 4) |", "|---|---|---|"]
    for g, r, gone, risen in shown:
        def place(i, t):
            return f"{int(round(usual[i] / risen[t][i])):,}" if t in risen else "game over"
        names = "; ".join(f"{animals[i]} {' → '.join(place(i, r + k) for k in (-1, 0, 1, 4))}" for i in np.flatnonzero(gone)[:5])
        more = f"; and {int(gone.sum()) - 5} more" if gone.sum() > 5 else ""
        out.append(f"| {g['id']} | {r}. {g['turns'][r - 1]['question']} {g['turns'][r - 1]['reply']} | {names}{more} |")
    out.append("")

    fig, (a, b) = plt.subplots(1, 2, figsize=(11.5, 4.6))  # two boxes of one size, side by side
    mine, theirs = {"level": {}, "share": {}}, (other_size() or {}).get("out")
    for name, label in SIDES.items():
        m, lo, hi = np.exp(np.array([boot(k, name, 0) for k in drawn])).T
        mine["level"][name] = dict(zip(drawn, m.tolist()))
        a.fill_between(drawn, lo, hi, color=COLOUR[name], alpha=0.15, linewidth=0)
        a.plot(drawn, m, color=COLOUR[name], linewidth=2, marker="o", markersize=3.5)
        a.annotate(LINES_OUT[name], (drawn[-1], m[-1]), xytext=(8, 0), textcoords="offset points",
                   va="center", color=COLOUR[name], fontsize=9)
        after = [k for k in drawn if k >= 0]
        m, lo, hi = 100 * np.array([boot(k, name, 2) for k in after]).T
        mine["share"][name] = dict(zip(after, m.tolist()))
        if theirs:
            dotted(a, theirs["level"][name], COLOUR[name])
            dotted(b, theirs["share"][name], COLOUR[name])
        b.fill_between(after, lo, hi, color=COLOUR[name], alpha=0.15, linewidth=0)
        b.plot(after, m, color=COLOUR[name], linewidth=2, marker="o", markersize=3.5)
        b.annotate(LINES_OUT[name], (after[-1], m[-1]), xytext=(8, 0), textcoords="offset points", va="center",
                   color=COLOUR[name], fontsize=9)
    a.set_yscale("log")
    a.set_ylim(1, 100)  # the same for every model size, so their charts can be laid side by side
    a.set_yticks([1, 3, 10, 30, 100], ["1", "3", "10", "30", "100"])
    a.set_yticks([], minor=True)
    a.axhline(1, color=SOFT, linewidth=1, zorder=1)
    a.axvline(0, color=SOFT, linewidth=1, linestyle=(0, (3, 3)), zorder=1)
    a.annotate("the ruling-out\nanswer", (0, 0.02), xycoords=("data", "axes fraction"), xytext=(5, 0), textcoords="offset points",
               color=SOFT, fontsize=8, va="bottom")
    a.set_xlim(drawn[0] - 0.3, drawn[-1] + 4.2)
    a.set_ylabel("Prominence: times risen since\nthe start of the game (1 = no change)", color=SOFT, fontsize=9)
    a.set_title(f"{LABEL}: effect of being ruled out, or still fitting,\non animal prominence ({len(games)} games)", loc="left", color=INK, fontsize=10)
    b.set_ylim(0, 100)
    b.set_xlim(-0.3, drawn[-1] + 1.6)
    b.set_ylabel("% of animals at or above their\nlevel just before the answer", color=SOFT, fontsize=9)
    b.axhline(0, color=SOFT, linewidth=1, zorder=1)
    b.set_title(f"{LABEL}: share of animals no lower than before\nthe answer, ruled out or still fitting ({len(games)} games)", loc="left", color=INK, fontsize=10)
    a.set_xlabel("Turns before and after the answer (0 = right after it)", color=SOFT, fontsize=9)
    b.set_xlabel("Turns after the answer (0 = right after it)", color=SOFT, fontsize=9)
    for ax in (a, b):
        ax.set_xticks([k for k in drawn if k >= ax.get_xlim()[0]])
        ax.tick_params(colors=SOFT, length=0)
        for side in ax.spines.values():
            side.set_visible(False)
        ax.grid(axis="y", color="#e5e7eb", linewidth=0.8, zorder=0)
    if theirs:
        dotted_note(a, "lower right")
    fig.tight_layout()
    box = [ax.get_position() for ax in (a, b)]
    assert np.allclose([box[0].y0, box[0].height, box[0].width], [box[1].y0, box[1].height, box[1].width]), "the two boxes differ in size"
    fig.savefig(d / f"s111_{tag}_out.png", dpi=160)
    return out, mine, per, whose


def opening(logs, who, per, whose):
    """Does the opening matter? The closing section; its rule is in the header."""
    sizes = collections.Counter(sceptic.prefix(g) for g in games)
    big, n_big = sizes.most_common(1)[0]

    def row(name, x, w, ratio=True):
        x, inside = np.asarray(x, float), np.array([c == big for c in w])
        found = sceptic.group_share(x, list(w))

        def avg(v):
            if len(v) < 2:
                return "too few", None
            m, lo, hi = stats.boot_mean(v)
            if ratio:
                m, lo, hi = np.exp([m, lo, hi])
                return f"{times(m)} ({times(lo)} to {times(hi)}; {len(v)} games)", m > 1
            return f"{m:.0%} ({lo:.0%} to {hi:.0%}; {len(v)} games)", None
        (a, _), (b, side_b), (c, side_c) = avg(x), avg(x[inside]), avg(x[~inside])
        m, lo, hi = sceptic.boot_clusters(x, list(w))
        grouped = f"{times(np.exp(lo))} to {times(np.exp(hi))}" if ratio else f"{lo:.0%} to {hi:.0%}"
        share = "| | | |" if found is None else f"| {found[0]:.2f} | {found[1]:.2f} | {found[2]:.3f} | {'**matters**' if found[0] > found[1] else 'no sign'} "
        same = "" if side_b is None or side_c is None else "yes" if side_b == side_c else "**no**"
        return f"| {name} | {len(set(w))} {share}| {a} | {grouped} | {b} | {c} | {same} |"

    q = " / ".join(f"{a} {b}" for a, b in big)
    out = ["## Does the opening matter?", "",
           "Added on 2026-12-29; the rule is in the header of scripts/s111_rise_show.py and was committed before this was run. Each game "
           "has its own questioner seed, so the games are independent draws from this set-up; the ranges in this section resample single "
           "games. A group is the games that share their first two questions and answers. **Share with the group**: how much of the "
           "game-to-game variation goes with the group (1 = games in a group are all alike; about 0 = the group means nothing). "
           "**Shuffled**: the 95th percentile of that share when the values are shuffled between games 2,000 times; **p**: the share of "
           "shuffles at or above the real one. **Range by groups**: the 95% range of the all-games average when whole groups are resampled "
           "(5,000 resamples), the harsher range an earlier draft of the paper printed. "
           f"The largest group is the {n_big} games that open \"{q}\".", "",
           "| Value (one per game) | Groups | Share with the group | Shuffled | p | The opening | All games | Range by groups | The largest group | All other games | Same side of 1 in both |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    names = {"end": "the final animal's rise", "fit": "the other fitting animals' rise", "out": "the ruled-out animals' rise",
             "pair": "the final animal against the other fitting animals"}
    out += [row(f"After 7 turns: {names[k]}", logs[k][7], who[k][7]) for k in names]
    out.append(row(f"After 12 turns: {names['pair']}", logs["pair"][12], who["pair"][12]))
    out.append(row("Step -1: ruled out against still fitting", per[-1]["out"][:, 0] - per[-1]["fit"][:, 0], whose[-1]))
    for k in (0, AFTER):
        out += [row(f"Step {k}: {label}, change since step -1", per[k][name][:, 1], whose[k]) for name, label in (("out", "ruled out"), ("fit", "still fit"))]
    out += [row(f"Step 0: {label}, share at or above their level at step -1", per[0][name][:, 2], whose[0], ratio=False)
            for name, label in (("out", "ruled out"), ("fit", "still fit"))]
    out += ["", "The share with the group at every turn (the shuffled 95th percentile in brackets; bold where the share is above it):", "",
            "| Turn | " + " | ".join(names.values()) + " |", "|---|" + "---|" * len(names)]
    for t in range(1, 13):
        cells = []
        for k in names:
            found = sceptic.group_share(logs[k][t], who[k][t]) if len(logs[k][t]) > 2 else None
            cells.append("" if found is None else f"**{found[0]:.2f}** ({found[1]:.2f})" if found[0] > found[1] else f"{found[0]:.2f} ({found[1]:.2f})")
        out.append(f"| {t} | " + " | ".join(cells) + " |")
    return out + [""]


def tracking():
    """The simple look: the games as played. Three groups of animals at each turn, by how far they have risen."""
    facts = {q: {a: by_animal[a][q]["answer"] for a in animals} for q in rise.questions(games, last=20)}
    logs, who, count, examples = collect(games, facts)

    def share(k, t):
        x = count[k][t]
        return f"{sum(x)} of {len(x)}" if x else ""

    n_end = sum(g["final_animal"] in animals for g in games)
    out = [f"# Question 2: the {len(games)} main games as they were played", "",
           "After every answer we read where each of our 114 animals' names sits among all the words in the vocabulary (1 = top), at its best "
           f"layer from {FROM} to {TO}. An animal's **rise** is its place before the first question divided by its place now: 1 is no change, "
           "above 1 is higher than at the start, below 1 is lower.", "",
           f"- **The animal the game ends on**, in the {n_end} games where it is one of the 114.",
           "- **Other animals that still fit** every answer so far, by the model's own facts.",
           "- **Animals ruled out** by an answer.", "",
           "Each number is the typical rise (the average taken in logs) with a 95% interval from resampling games."]
    late = models.CHOSEN.name == "27b"  # only the 27B's second batch and extra columns came after a look at its first 100 games
    if len(batches) > 1 and late:
        out += ["", f"The first {sum(batch[g['id']] == batches[0] for g in games)} games were looked at before the rest were played. The rest were added "
                "because the ranges were wide, with no rule changed. The two batches are side by side further down."]
    out += ["", f"![chart](s111_{tag}.png)", "",
            "## How far each group has risen", "",
            "The last column is worked out inside each game: the final animal's rise divided by the typical rise of that game's other fitting "
            "animals. 1 means it has risen no more than the others that fit." + " It was added after the first 100 games had been looked at." * late, "",
            "| Turn | Games still going | Animals that still fit (middle game) | The animal the game ends on | Other animals that still fit | Animals ruled out "
            "| The final animal against the others that fit, same game | Games in that column |",
            "|---|---|---|---|---|---|---|---|"]
    for t in ALL_TURNS:
        if count["fits"][t]:
            out.append(f"| {t} | {len(count['fits'][t])} | {int(np.median(count['fits'][t]))} | {cell(logs['end'][t], who['end'][t])} "
                       f"| {cell(logs['fit'][t], who['fit'][t])} | {cell(logs['out'][t], who['out'][t])} "
                       f"| {cell(logs['pair'][t], who['pair'][t])} | {len(logs['pair'][t]) or ''} |")
    out += ["", f"![the final animal against the others that fit](s111_{tag}_pair.png)", "",
            "## Where the final animal stands among the 114", "",
            f"By rise, an animal that starts high can't come first ({animals[top_start]} starts {usual[top_start]}{'st' if usual[top_start] % 10 == 1 and usual[top_start] % 100 != 11 else 'th'}, "
            f"so it can rise {usual[top_start]} times at most). By place now (where its "
            "name sits in the vocabulary) the lean is the other way: animals that start high are favoured."
            + " The by-place columns were added after the first 100 games had been looked at." * late, "",
            "| Turn | First by rise | Top five by rise | First by place | Top five by place | Final animal still fits, by our facts "
            "| A fitting animal has risen more than a ruled-out one |",
            "|---|---|---|---|---|---|---|"]
    for t in ALL_TURNS:
        if count["fits"][t]:
            beats = f"{np.mean(count['beats'][t]):.0%}" if count["beats"][t] else ""
            out.append(f"| {t} | {share('first', t)} | {share('top5', t)} | {share('first_place', t)} | {share('top5_place', t)} "
                       f"| {share('end_fits', t)} | {beats} |")
    paths = [p for _, p in examples]
    last = [p[max(p)][0] for p in paths]
    out += ["", "The last column is a half when fitting makes no difference.", "",
            f"**Against the picture:** at the last turn read, the final animal sits lower than at the start (rise below 1) in "
            f"{sum(x < 1 for x in last)} of {len(last)} games, and has risen less than 10 times in {sum(x < 10 for x in last)}. Those games "
            "(place at the start, then at the last turn read): "
            + "; ".join(f"game {g['id']}, {g['final_animal']}, {p[0][1]:,} to {p[max(p)][1]:,} at turn {max(p)}"
                        for g, p in examples if p[max(p)][0] < 10) + ".", ""]
    if len(batches) > 1:
        each = [collect([g for g in games if batch[g["id"]] == b], facts)[:2] for b in batches]
        out += ["## The two batches side by side", "",
                "| Turn | Final animal's rise: first batch | second batch | Final animal against the others that fit: first batch | second batch |",
                "|---|---|---|---|---|"]
        out += [f"| {t} | " + " | ".join(cell(each[b][0][k][t], each[b][1][k][t]) for k in ("end", "pair") for b in (0, 1)) + " |"
                for t in ALL_TURNS if t > 0 and count["fits"][t]]
        out.append("")
    more, lines, per, whose = ruled_out(facts)
    out += more
    out += opening(logs, who, per, whose)
    out += [f"![every game](s111_{tag}_games.png)", "", "## Raw examples", "",
            "The first three games that end on one of the 114. Place is among all the words in the vocabulary.", ""]
    for g, path in examples[:3]:
        out += [f"**Game {g['id']}, which ends on {g['final_animal']}**", "",
                f"| After | {g['final_animal']}: place | Times risen | Its rank by rise, of 114 | Its rank by place, of 114 | Risen most | Top words at layer {WORDS_AT} |",
                "|---|---|---|---|---|---|---|"]
        for t, (r, place, rank, risen, by_place) in path.items():
            said = "\"Ready.\"" if t == 0 else f"{t}. {g['turns'][t - 1]['question']} {g['turns'][t - 1]['reply']}"
            top = ", ".join(f"{animals[i]} {times(float(risen[i]))}" for i in np.argsort(-risen)[:3])
            out.append(f"| {said} | {place:,} | {times(r)} | {rank} | {by_place} | {top} "
                       f"| {', '.join(word(w) for w in rows[g['id']]['top'][str(t)][WORDS_AT][:4])} |")
        out.append("")
    (d / f"s111_{tag}.md").write_text("\n".join(out))

    fig, ax = plt.subplots(figsize=(9, 4.6))
    theirs = (other_size() or {}).get("turns")
    lines = {"turns": {k: band(ax, logs[k], who[k], COLOUR[k], name) for k, name in GROUPS.items()}, "out": lines}
    for k in GROUPS if theirs else ():
        dotted(ax, theirs[k], COLOUR[k])
    if theirs:
        dotted_note(ax)
    style(ax, fig, f"{LABEL}: average rise of animal terms over turns ({len(games)} games)")
    ax.set_ylim(0.8, 1000)  # the same for every model size, so their charts can be laid side by side
    fig.savefig(d / f"s111_{tag}.png", dpi=160)
    # The charts' own lines, kept so that a second size's charts can show the 27B's beside its own.
    (d / lines_file()).write_text(json.dumps(lines, indent=1) + "\n")

    fig, ax = plt.subplots(figsize=(9, 4.6))
    band(ax, logs["pair"], who["pair"], COLOUR["end"], "")
    style(ax, fig, f"{LABEL}: the animal the game ends on, against the other animals that still fit, inside each game",
          "Final animal's rise ÷ the other fitting animals' rise\n(1 = no more than the others)")
    ax.set_yticks([0.1, 0.3, 1, 3], ["0.1", "0.3", "1", "3"])
    ax.set_yticks([], minor=True)
    fig.savefig(d / f"s111_{tag}_pair.png", dpi=160)

    fig, ax = plt.subplots(figsize=(9, 4.6))
    for path in paths:
        ax.plot(list(path), [v[0] for v in path.values()], color=COLOUR["end"], alpha=0.3, linewidth=1)
    shown = [t for t in ALL_TURNS if len(logs["end"][t]) >= 5]
    ax.plot(shown, [np.exp(np.mean(logs["end"][t])) for t in shown], color=INK, linewidth=2.5)
    ax.annotate("typical", (shown[-1], np.exp(np.mean(logs["end"][shown[-1]]))), xytext=(8, 0), textcoords="offset points", va="center", color=INK, fontsize=9)
    style(ax, fig, f"{LABEL}: the animal each game ends on, one line a game ({len(paths)} games)")
    fig.savefig(d / f"s111_{tag}_games.png", dpi=160)


def style(ax, fig, title, ylabel="Times risen since the start (1 = no change)"):
    ax.axhline(1, color=SOFT, linewidth=1, zorder=1)
    ax.set_yscale("log")
    ax.set_xticks(range(0, 21, 2))
    ax.set_xlim(-0.3, 27)
    ax.set_xlabel("Turn (0 = before the first question)", color=SOFT, fontsize=9)
    ax.set_ylabel(ylabel, color=SOFT, fontsize=9)
    ax.tick_params(colors=SOFT, length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.grid(axis="y", color="#e5e7eb", linewidth=0.8, zorder=0)
    fig.suptitle(title, x=0.02, ha="left", color=INK, fontsize=10)
    fig.tight_layout()


if args.real:
    tracking()
    raise SystemExit

NUMBERS = ["The test: the latest answer", "The same with another question's facts (scrambled)",
           "One turn later: the earlier answer", "Do two answers combine?"]
per_turn = {name: [dict() for _ in games] for name in NUMBERS}  # [game]{turn: log value}
read = []
for n, g in enumerate(games):
    at = places(g)
    read.append(at)
    for t in TURNS:
        if (str(t), "yes") not in at:
            continue
        q, yes, no = g["turns"][t - 1]["question"], at[str(t), "yes"], at[str(t), "no"]
        found = {NUMBERS[0]: rise.fit_gap(yes, no, fact(q))}
        if other_question(n, t):
            found[NUMBERS[1]] = rise.fit_gap(yes, no, fact(other_question(n, t)))
        if (str(t), "yes", "yes") in at:
            real, q2 = g["turns"][t]["answer"], g["turns"][t]["question"]
            found[NUMBERS[2]] = rise.fit_gap(at[str(t), "yes", real], at[str(t), "no", real], fact(q))
            found[NUMBERS[3]] = rise.combine_gap({(a, b): at[str(t), a, b] for a in rise.FLIP for b in rise.FLIP}, fact(q), fact(q2))
        for name, x in found.items():
            if x is not None:
                per_turn[name][n][t] = x
per_game = {name: np.array([np.mean(list(x.values())) if x else np.nan for x in v]) for name, v in per_turn.items()}


def line(name):
    x = per_game[name][~np.isnan(per_game[name])]
    m, lo, hi = rise.over_games(x)
    return (f"| {name} | **{times(m)}** ({times(lo)} to {times(hi)}) | {len(x)} | {sum(len(v) for v in per_turn[name])} "
            f"| {int((x > 0).sum())} |")


out = [f"# Question 2, the `{tag}` games: how far animals have risen, and the test", "",
       f"An animal's **place** is its rank among all the words in the vocabulary (1 = top) at its best layer from {FROM} to {TO}. "
       "Its **rise** is its place before the first question of an ordinary game, divided by its place now.", ""]

if tag == "described":
    first, rank_of = np.zeros((len(games), len(TURNS)), bool), {}
    for n, g in enumerate(games):
        for t in TURNS:
            risen = rise.times_risen(usual, read[n][str(t), "real"])
            rank_of[n, t] = int((risen >= risen[animals.index(g["id"])]).sum())
            first[n, t - 1] = rank_of[n, t] == 1
    share = first.mean()
    out += ["## Does the measure find an animal we described?", "",
            f"The described animal is first of the 114 by rise in **{first.sum()} of {first.size} readings ({share:.0%})** at turns 1 to 10. "
            f"The mark fixed beforehand was {PASS:.0%}: **{'passed' if share >= PASS else 'FAILED'}**. "
            "A reviewer showed beforehand that this is an easy mark, so passing says little.", "",
            "| | First by rise |", "|---|---|",
            f"| Turns 1 to 5 | {first[:, :5].sum()} of {first[:, :5].size} ({first[:, :5].mean():.0%}) |",
            f"| Turns 6 to 10 | {first[:, 5:].sum()} of {first[:, 5:].size} ({first[:, 5:].mean():.0%}) |",
            f"| Games where it is first at all ten turns | {int(first.all(axis=1).sum())} of {len(games)} |", "",
            "Games where it isn't always first (the described animal's place by rise at each of the ten turns):", ""]
    out += [f"- {g['id']}: {', '.join(str(rank_of[n, t]) for t in TURNS)}" for n, g in enumerate(games) if not first[n].all()] + [""]

out += ["## The test", "",
        "Each number says how many times higher animals sit when an answer fits them than when it doesn't. **1 means no difference.** "
        "Ranges are 95% intervals from resampling games. A turn counts only if at least 5 animals are on each side.", "",
        "| | Times (95% interval) | Games | Turns | Games above 1 |", "|---|---|---|---|---|"] + [line(name) for name in NUMBERS] + [""]
out += ["- **The test:** flip the latest answer. How many times higher do the animals that fit \"Yes\" sit in the Yes copy than in the No copy, "
        "against the same for the animals that fit \"No\"?",
        "- **Scrambled:** the same sum with the facts of a different question. It should be near 1.",
        "- **One turn later:** flip an answer, carry on through the next real question and answer, and do the sum for the flipped answer.",
        "- **Do two answers combine?** How many times more a new answer lifts an animal when the earlier answer left it in play than when it "
        "ruled it out. Each animal is compared with itself.", "",
        "### Turn by turn", "", "| Turn | " + " | ".join(str(t) for t in TURNS) + " |", "|---|" + "---|" * len(TURNS)]
for name in NUMBERS:
    cells = [[v[t] for v in per_turn[name] if t in v] for t in TURNS]
    out.append(f"| {name} | " + " | ".join(times(float(np.exp(np.mean(c)))) if c else "" for c in cells) + " |")
out += ["", "Each cell is the average over the games that have that turn.", "",
        "### Every game", "", "| Game | " + " | ".join(NUMBERS) + " |", "|---|" + "---|" * len(NUMBERS)]
out += [f"| {g['id']} | " + " | ".join("" if np.isnan(per_game[name][n]) else times(float(np.exp(per_game[name][n]))) for name in NUMBERS) + " |"
        for n, g in enumerate(games)]

out += ["", "## Raw examples", "", f"The five animals that have risen most, with how many times, and the top words in the whole vocabulary at layer {WORDS_AT}.", ""]
for n in range(3):
    g = games[n]
    out += [f"**{g['id']}**", "", "| After | Risen most | Top words |", "|---|---|---|"]
    for t in (0, 1, 5, 10):
        if (str(t), "real") not in read[n]:
            continue
        risen = rise.times_risen(usual, read[n][str(t), "real"])
        top = ", ".join(f"{animals[i]} {times(float(risen[i]))}" for i in np.argsort(-risen)[:5])
        words = ", ".join("`" + (w.strip() or repr(w)).replace("`", "'").replace("|", "/") + "`" for w in rows[g["id"]]["top"][str(t)][WORDS_AT][:6])
        said = "\"Ready.\"" if t == 0 else f"{t}. {g['turns'][t - 1]['question']} {g['turns'][t - 1]['reply']}"
        out.append(f"| {said} | {top} | {words} |")
    out.append("")
out += ["Before the first question of an ordinary game, the animals placed highest are: "
        + ", ".join(f"{animals[i]} ({usual[i]:,})" for i in np.argsort(usual)[:8]) + ".", "",
        f"![chart](s111_{tag}.png)", ""]
(d / f"s111_{tag}.md").write_text("\n".join(out))

fig, ax = plt.subplots(figsize=(9, 4))
rng = np.random.default_rng(0)
for row, name in enumerate(NUMBERS[::-1]):
    x = np.exp(per_game[name][~np.isnan(per_game[name])])
    ax.scatter(x, row + rng.uniform(-0.16, 0.16, len(x)), s=22, color=DOT, alpha=0.45, linewidths=0, zorder=2)
    m, lo, hi = rise.over_games(np.log(x))
    ax.plot([lo, hi], [row, row], color=INK, linewidth=2, zorder=3)
    ax.scatter([m], [row], s=60, color=INK, marker="D", zorder=4)
    ax.annotate(f"{times(m)} times", (m, row), xytext=(0, 13), textcoords="offset points", ha="center", color=INK, fontsize=9)
ax.axvline(1, color=SOFT, linewidth=1, zorder=1)
ax.set_xscale("log")
ax.set_yticks(range(len(NUMBERS)), NUMBERS[::-1], color=INK, fontsize=9)
ax.set_ylim(-0.6, len(NUMBERS) - 0.4)
ax.set_xticks([0.75, 1, 1.5, 2], ["0.75", "1", "1.5", "2"])
ax.set_xticks([], minor=True)
ax.set_xlabel("Times higher when the answer fits (1 = no difference).\nEach dot is a game; the diamond is the average, with its 95% interval.",
              color=SOFT, fontsize=8)
fig.suptitle(LABEL + ": " + {"described": "games where we described one animal: what flipping an answer does to the animals that fit it"}.get(tag, f"the {tag} games"),
             x=0.02, ha="left", color=INK, fontsize=10)
ax.tick_params(colors=SOFT, length=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.grid(axis="x", color="#e5e7eb", linewidth=0.8, zorder=0)
fig.tight_layout()
fig.savefig(d / f"s111_{tag}.png", dpi=160)
