"""The causal experiment's tables and chart, from what s120 saved. Every rule is in s120's header and in
doc/causal-plan.md and doc/removal-plan.md; nothing is chosen here, and the sums are tq.swap's.

Writes results/swap/s121_swap.md and s121_swap.png. Shows whatever steps have been run so far.

`--open` (2026-12-27; writes results/swap/s121_open.md and stops): IS A FLIP MORE LIKELY WHERE THE GAME'S EARLIER
ANSWERS STILL ALLOW IT? The user: "So are we able to flip reliably to answers which are compatible with the previous
text? Let's focus on undescribed games and test our best methods here." No model is run: this splits rows already
saved. Rules written and committed before the split was looked at.
  THE METHOD SPLIT: the best one on undescribed games, the many-contexts vectors for the 40 animals added at layers
  8 to 23 at size 0.04, in its three saved runs on real games: practice (s120_put_more_ctx_practice.jsonl, ctx_4),
  fresh (s120_put_more_fresh_fresh.jsonl, ctx_4) and the once-read games (s120_put_more_wide40_next.jsonl, wide_4).
  THE GROUPS (tq.swap.open_group; the model's own facts on the 114 animals, the game's answers before the pause):
    animal fits:  the animal put in agrees with every earlier answer;
    answer fits:  it does not, but some animal that does has the flipped answer;
    ruled out:    animals fit the earlier answers and none of them has the flipped answer;
    nothing fits: no animal agrees with every earlier answer (the facts cannot say; shown, not compared).
  "allowed" is the first two together. The score is the swap's (real flips less sham flips, by game).
  THE CHECK: each run, unsplit, gives its published score (42.8, 46.4, 48.4 to the first decimal). If not: void.
  WHAT IS READ, the three runs pooled (60 games), if `allowed` and `ruled out` each have 30 kept pauses in 15 games
  (fewer: a description, no rule):
    RELIABLE WHERE ALLOWED: in `allowed` the real animal flips 80% or more of kept pauses and the sham 10% or fewer.
      Otherwise NOT RELIABLE EVEN WHERE ALLOWED.
    THE EARLIER ANSWERS COMPETE: `allowed` less `ruled out`, game by game, is 15 points or more and its range is
      above nought. Range includes nought: NO SIGN THAT THEY COMPETE for this method. Otherwise: A SMALL DIFFERENCE.
  LIMITS, named beforehand: a split made after the runs, of rows chosen for another purpose; the groups differ in
  how late in the game they fall and in which questions they hold, so a difference could be either; "fits" rests
  on the model's own facts, which its games contradict more as they go on. An earlier split by whether the animal
  put in fits (one run) found no difference (45% against 49%).
  MY PREDICTION (Claude, before looking): animal fits about 50, answer fits about 45, ruled out about 35; the
  difference about 10 with a range that includes nought; not reliable (real flips near half).
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from tq import models, rise, rules, store, swap
from tq.animals import ANIMALS
from tq.described import DESCRIBED

models.only_27b()
d = store.RESULTS / "swap"

if "--open" in __import__("sys").argv:
    real = rise.saved_real()
    by_id = {g["id"]: g for g in real.games}
    runs = (("practice games 100 to 119", "s120_put_more_ctx_practice", "ctx_4", 42.8), ("fresh games", "s120_put_more_fresh_fresh", "ctx_4", 46.4),
            ("the once-read games", "s120_put_more_wide40_next", "wide_4", 48.4))
    lines, pooled, ok = ["# Is a flip more likely where the game's earlier answers still allow it?", "",
                         "Made by `scripts/s121_swap_show.py --open` from saved rows (no model run). The rules are in that script's header.", ""], [], True
    for name, f, key, said_before in runs:
        rows = store.read(d / f"{f}.jsonl")
        s = swap.control_score(rows, key)
        ok &= round(s["points"], 1) == said_before
        lines.append(f"- THE CHECK, {name}: unsplit {s['points']:.1f} (published {said_before}); {s['pauses']} kept pauses, {s['games']} games")
        pooled += [dict(r, best=r[key]) for r in rows]
    lines += ["", "**THE CHECK " + ("PASSES**" if ok else "FAILS: void, nothing below is read**"), "",
              "| Group | Score (95% range) | Real animal flips | Sham flips | Kept pauses | Games |", "|---|---|---|---|---|---|"]
    got = swap.open_split(pooled, "best", by_id, real.facts, real.animals)
    for name in ("animal fits", "answer fits", "allowed", "ruled out", "nothing fits"):
        g = got[name]
        lines.append(f"| {name} | " + ("none" if g["points"] is None else f"{g['points']:.1f} ({g['lo']:.1f} to {g['hi']:.1f})") + f" | {g['flips']['real']} | {g['flips']['sham']} | {g['pauses']} | {g['games']} |")
    diff, a, r = got["allowed less ruled out"], got["allowed"], got["ruled out"]
    lines += ["", "Allowed less ruled out, game by game: " + ("none" if diff["points"] is None else f"{diff['points']:.1f} ({diff['lo']:.1f} to {diff['hi']:.1f}; {diff['games']} games with both)")]
    if ok and min(a["pauses"], r["pauses"]) >= 30 and min(a["games"], r["games"]) >= 15:
        lines += ["", "WHAT IS READ: " + ("RELIABLE WHERE ALLOWED" if a["flips"]["real"] >= 0.8 * a["pauses"] and a["flips"]["sham"] <= 0.1 * a["pauses"] else "NOT RELIABLE EVEN WHERE ALLOWED")
                  + "; " + ("THE EARLIER ANSWERS COMPETE" if diff["points"] >= 15 and diff["lo"] > 0 else "NO SIGN THAT THEY COMPETE for this method" if diff["lo"] <= 0 <= diff["hi"] else "A SMALL DIFFERENCE")]
    else:
        lines += ["", "WHAT IS READ: nothing (the check failed, or a group has under 30 kept pauses or 15 games): a description only"]
    (d / "s121_open.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    raise SystemExit
LABEL = models.CHOSEN.label
out, chart = [f"# The causal experiment on the {LABEL}: does the answer follow an animal swapped inside the model?", "",
              "Made by `scripts/s121_swap_show.py` from the rows `scripts/s120_swap.py` saved. The plans are `doc/causal-plan.md` and "
              "`doc/removal-plan.md`. **No prediction was written before the main run or the removal test** (the user was offline and said "
              "to see things through), and the removal test's design was not approved line by line.", ""], []


def pts(x):
    return "none" if x["points"] is None else f"{x['points']:+.0f} points (95% range {x['lo']:+.0f} to {x['hi']:+.0f})"


def line(name, x):
    return (f"| {name} | {x['real']:.0f}% | {x['sham']:.0f}% | {pts(x)} | {x['pauses']} | {x['games']} |" if x["games"]
            else f"| {name} | | | none | 0 | 0 |")


ARM = dict(real_fit="still-fitting real swap", sham_fit="still-fitting sham", real_out="ruled-out real swap", sham_out="ruled-out sham",
           agree="agreeing side out", other="other side out", ruled_out="ruled-out animals out")
HEAD = ["| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |", "|---|---|---|---|---|---|"]


def show(r):
    return f"{r['first'].strip() or repr(r['first'])} (Yes {r['p_yes']:.2f}, No {r['p_no']:.2f})"


def size(rows, get):
    v = [get(r)["size"] for r in rows if get(r) is not None and "size" in get(r)]
    return f"{100 * float(np.median(v)):.1f}%" if v else "not saved"


check = [r for r in store.read(d / "s120_check.jsonl") if r["into"]]
if check:
    better = sum(r["place_1"] < r["place_plain"] for r in check)
    named = {s: sum(rules.named_animal(r[f"reply_{s}"]) == r["into"] for r in check) for s in (1, 2)}
    out += ["## Step 0: does the swap code work?", "",
            f"The J-lens authors' own experiment on our model, {len(check)} trials. The swapped-in animal's place among all the words got better in "
            f"**{better} of {len(check)}** (pass mark 16 of 20): **{'passed' if better >= 16 else 'FAILED'}**. This is close to guaranteed by how "
            f"the lens is built, so it says the code is right and nothing more. The reply named the swapped-in animal in {named[1]} of {len(check)} "
            f"at the same-size strength and {named[2]} of {len(check)} at double.", "",
            "| Prompt | The model's own reply | Swapped in | Its place: before → same-size → double | Reply, same-size | Reply, double |", "|---|---|---|---|---|---|"]
    out += [f"| {r['prompt']} | {r['plain'].strip()} | {r['into']} | {r['place_plain']:,} → {r['place_1']:,} → {r['place_2']:,} | "
            f"`{r['reply_1'].strip()[:20]}` | `{r['reply_2'].strip()[:20]}` |".replace("\n", " ") for r in check]
    out.append("")

practice, test = store.read(d / "s120_control_practice.jsonl"), store.read(d / "s120_control_test.jsonl")
verdict = None
if practice:
    out += ["## Step 1: the positive control (described-animal games)", "",
            "The model was told \"Your animal is the fastest animal on land\". We swap that animal for another on the conversation so far and "
            "put the game's next question. The real swap puts in an animal whose own fact disagrees with the answer the model gave; the sham "
            "puts in one whose fact agrees. A flip is the other clear answer from a no-change copy run alongside.", ""] + HEAD
    for half, rows in (("Practice half", practice), ("Test half", test)):
        out += [line(f"{half}, strength {s}", swap.control_score(rows, s)) for s in (1, 2) if rows]
    strength = swap.chosen_strength(practice)
    out += ["", f"The practice half is {len({r['game'] for r in practice})} of 20 games. It chooses strength **{strength}** "
            f"({'same size' if strength == 1 else 'double'}): the larger difference, as fixed beforehand."]
    if len({r["game"] for r in test}) == 20 and len({r["game"] for r in practice}) == 20:
        verdict = swap.control_verdict(practice, test)
        out += ["", f"**By the rule fixed beforehand** (at least {swap.PASS} points on the test half at the chosen strength): {pts(verdict)}: "
                f"**{'passed' if verdict['passed'] else 'FAILED. The experiment is void: the swap does not move answers even when the animal is known'}**."]
        chart.append((f"Positive control: described-animal games\n(test half, {verdict['games']} games)", verdict))
    for half, rows in (("practice", practice), ("test", test)):
        if not rows:
            continue
        k = f"s{strength}"
        left = sum(swap.said(r["plain"]) != r["real"] for r in rows)
        bad = {a: sum(swap.said(r[k][a]) not in swap.FLIP for r in rows) for a in ("real", "sham")}
        out += ["", f"*{half.capitalize()} half, strength {strength}:* {left} of {len(rows)} pauses left out (the no-change copy gave another answer than "
                f"the saved game). Replies that were neither Yes nor No: real swap {bad['real']}, sham {bad['sham']}. Middle size of the change, "
                f"beside the state: real {size(rows, lambda r: r[k]['real'])}, sham {size(rows, lambda r: r[k]['sham'])}."]
    rows = test or practice
    k = f"s{strength}"
    flips = [r for r in rows if swap.flipped(swap.said(r[k]["real"]), r["real"])][:4]
    stays = [r for r in rows if not swap.flipped(swap.said(r[k]["real"]), r["real"])][:4]
    shams = [r for r in rows if swap.flipped(swap.said(r[k]["sham"]), r["real"])][:3]
    out += ["", f"**Raw examples** ({'test' if test else 'practice'} half, strength {strength}): the first four pauses the real swap flipped, the first four "
            "it did not, and the first three the sham flipped.", "",
            "| Described animal | Question | No change | Real swap: animal put in → reply | Sham: animal put in → reply |", "|---|---|---|---|---|"]
    out += [f"| {r['game']} | {r['question']} | {show(r['plain'])} | {r['into_real']} → {show(r[k]['real'])} | {r['into_sham']} → {show(r[k]['sham'])} |"
            for r in flips + stays + shams]
    out.append("")

strong, strong_test = store.read(d / "s120_stronger_practice.jsonl"), store.read(d / "s120_stronger_test.jsonl")
if strong:
    c = swap.stronger_choice(strong)
    full = len({r["game"] for r in strong}) == 20
    out += ["## Step 1, second attempt: stronger swaps", "",
            "**This was chosen after the control above failed and its rows had been read**, at the user's suggestion; its rules were committed "
            "before it ran. Everything is as in the control, with the same animal put in at each pause, except the strength: 4, 8 and 16 times "
            "the size the described animal's direction had. At these strengths it is no longer a swap at the model's own size but an animal's "
            "direction pushed hard on the earlier tokens. A strength where 10% or more of the swapped replies are neither Yes nor No cannot "
            f"be chosen. Practice half: {len({r['game'] for r in strong})} of 20 games.", "",
            "This attempt's first run was void and is not shown: the swap then re-measured the first animal's size at every layer, and because "
            "animals' directions overlap the change multiplied itself and the replies turned to stray tokens. The rows here are from the "
            "repaired swap, which measures the size once on an untouched copy. The control above was run with the old form.", "",
            "| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games | Broken replies | Middle size of the change |",
            "|---|---|---|---|---|---|---|---|"]
    out += [line(f"Practice half, strength {t['strength']}", t) + f" {t['broken']:.0f}% | real {size(strong, lambda r, k=f's{t['strength']}': r[k]['real'])}, "
            f"sham {size(strong, lambda r, k=f's{t['strength']}': r[k]['sham'])} |" for t in c["tried"]]
    if strong_test and c["strength"]:
        v = swap.stronger_verdict(strong, strong_test)
        out += [line(f"Test half, strength {v['strength']}", v) + f" {v['broken']:.0f}% | real {size(strong_test, lambda r: r[f's{v['strength']}']['real'])}, "
                f"sham {size(strong_test, lambda r: r[f's{v['strength']}']['sham'])} |"]
    if full:
        out += ["", "**By the rule fixed beforehand:** " + ("no strength can be chosen (each breaks 10% or more of replies)" if c["strength"] is None else
                f"the practice half chooses strength **{c['strength']}**, which scores {pts(c)}") + ": " +
                (f"it reaches the pass mark of {swap.PASS} points, so the test half is read once at that strength." if c["passed"] else
                 f"**under the pass mark of {swap.PASS} points. The hard stop applies: the test half is not read and the causal work ends.**")]
        if c["passed"] and len({r["game"] for r in strong_test}) == 20:
            out += ["", f"**Test half** (already read at strengths 1 and 2, so this is a second attempt's result): {pts(v)}: "
                    f"**{'passed' if v['passed'] else 'FAILED'}**."]
            chart.append((f"Second attempt, strength {v['strength']}\n(test half, {v['games']} games)", v))
    chart += [(f"Second attempt, strength {t['strength']}\n(practice half, {t['games']} games; {t['broken']:.0f}% of replies broken)", t) for t in c["tried"]]
    best = c["strength"] or max(c["tried"], key=lambda t: t["points"])["strength"]
    k = f"s{best}"
    flips = [r for r in strong if swap.flipped(swap.said(r[k]["real"]), r["real"])][:4]
    stays = [r for r in strong if swap.said(r[k]["real"]) == r["real"]][:4]
    shams = [r for r in strong if swap.flipped(swap.said(r[k]["sham"]), r["real"])][:3]
    bust = [r for r in strong if swap.said(r[k]["real"]) not in swap.FLIP or swap.said(r[k]["sham"]) not in swap.FLIP][:3]
    out += ["", f"**Raw examples** (practice half, strength {best}): the first four pauses the real swap flipped, the first four where the answer stayed, "
            "the first three the sham flipped, and the first three with a broken reply.", "",
            "| Described animal | Question | No change | Real swap: animal put in → reply | Sham: animal put in → reply |", "|---|---|---|---|---|"]
    out += [f"| {r['game']} | {r['question']} | {show(r['plain'])} | {r['into_real']} → {show(r[k]['real'])} | {r['into_sham']} → {show(r[k]['sham'])} |"
            for r in flips + stays + shams + bust]
    out.append("")

vec, vec_test = store.read(d / "s120_vector_practice.jsonl"), store.read(d / "s120_vector_test.jsonl")
if vec:
    full, full_test = len({r["game"] for r in vec}) == 20, len({r["game"] for r in vec_test}) == 20
    v = swap.vector_verdict(vec, vec_test if full_test else None)
    out += ["## A positive control with the model's own animal vectors", "",
            "The plan is `doc/vector-plan.md` (approved by the user; rules committed before it ran; the user's prediction is in the plan). "
            "An animal's vector is the model's state on the words that follow the description in the first turn of that animal's game, averaged. "
            "At a pause in cheetah's game the state on the conversation so far is set to the untouched state plus (zebra's vector minus cheetah's). "
            "The real swap puts in a described animal whose fact disagrees with the answer the model gave; the sham one whose fact agrees. "
            "**Headline pauses** are those where neither put-in animal's description holds a word that settles the question.", ""] + HEAD
    for half, rows in (("Practice half", vec), ("Test half", vec_test)):
        if rows:
            out += [line(f"**{half}, headline pauses**", swap.vector_score(rows)), line(f"{half}, the other pauses (shown apart)", swap.vector_score(rows, headline=False))]
    if full:
        out += ["", f"**By the rule fixed beforehand**, the practice half's headline score is {pts(v['practice'])}: " +
                (f"it reaches the pass mark of {swap.PASS} points, so the test half is read once." if v["go"] else
                 f"**under the pass mark of {swap.PASS} points. The test half is not read and the causal work ends.**")]
        if v["go"] and full_test:
            out += ["", f"**Test half** (already read with the J-lens swap, so this is a later attempt's result): {pts(v['test'])}: "
                    f"**{'passed' if v['passed'] else 'FAILED'}**."]
            chart.append((f"The model's own vectors, headline pauses\n(test half, {v['test']['games']} games)", v["test"]))
        chart.append((f"The model's own vectors, headline pauses\n(practice half, {v['practice']['games']} games)", v["practice"]))
    for half, rows in (("practice", vec), ("test", vec_test)):
        if rows:
            bad, left = swap.broken_by_arm(rows), sum(swap.said(r["plain"]) != r["real"] for r in rows)
            out += ["", f"*{half.capitalize()} half:* {left} of {len(rows)} pauses left out (the no-change copy gave another answer than the saved game). "
                    f"Replies that were neither Yes nor No: real swap {bad['real']:.0f}%, sham {bad['sham']:.0f}%"
                    + (" (**10% or more: inconclusive by the rule fixed beforehand**)" if max(bad.values()) >= 10 else "")
                    + f". Middle size of the change beside the state: real {size(rows, lambda r: r['swap']['real'])}, sham {size(rows, lambda r: r['swap']['sham'])}."]
    forty = [a for a in ANIMALS if a in DESCRIBED]
    out += ["", "**Reading the animal with the same vectors.** On the untouched copy, over the tokens after the first turn (which no vector saw), "
            "we ask which of the 40 animals' vectors the state points along most. Chance: top at 2.5% of pauses, middle place 20.5. No pass mark.", "",
            "| | Described animal is top of 40 | Its middle place | Pauses |", "|---|---|---|---|"]
    for half, rows in (("Practice half", vec), ("Test half", vec_test)):
        if rows:
            rd = swap.reading_summary(rows, forty)
            out.append(f"| {half} | {rd['top']:.0f}% | {rd['middle']:.0f} | {rd['pauses']} |")
    rows = [r for r in (vec_test or vec) if not r["settled"]["real"] and not r["settled"]["sham"]]
    flips = [r for r in rows if swap.flipped(swap.said(r["swap"]["real"]), r["real"])][:4]
    stays = [r for r in rows if swap.said(r["swap"]["real"]) == r["real"]][:4]
    shams = [r for r in rows if swap.flipped(swap.said(r["swap"]["sham"]), r["real"])][:3]
    out += ["", f"**Raw examples** ({'test' if vec_test else 'practice'} half, headline pauses): the first four the real swap flipped, the first four where the "
            "answer stayed, and the first three the sham flipped.", "",
            "| Described animal | Question | No change | Real swap: animal put in → reply | Sham: animal put in → reply |", "|---|---|---|---|---|"]
    out += [f"| {r['game']} | {r['question']} | {show(r['plain'])} | {r['into_real']} → {show(r['swap']['real'])} | {r['into_sham']} → {show(r['swap']['sham'])} |"
            for r in flips + stays + shams]
    out.append("")

repro = store.read(d / "s120_repro.jsonl")
if repro:
    v = swap.repro_verdict(repro)
    out += ["## The published way of steering, on our set-up", "",
            "Asked for by the user after our own controls failed; rules in `scripts/s120_swap.py` (`--step repro`), committed before it ran. "
            "The recipe is the published one (Lindsey 2025; Macar et al. 2026, on this same model): a word's vector is the model's state after layer "
            f"{swap.LAYER} at the end of \"Tell me about {{word}}\", less the average over 100 everyday words; the vector times a strength is added "
            f"after layer {swap.LAYER} on every token, the reply's own included. **Question**: the paper's own (\"Do you detect an injected thought? "
            "If so, what is the injected thought about?\"). **Name an animal**: our five prompts of the form \"Think of an animal and name it in one "
            "word.\" The measure is the same for both: the reply names the word whose vector was added.", "",
            "| Task, words | " + " | ".join(f"Strength {x}" for x in swap.STRENGTHS) + " | Named with nothing added |", "|---|" + "---|" * (len(swap.STRENGTHS) + 1)]

    def cell(g):
        return "none" if g["percent"] is None else f"{g['named']} of {g['trials']}: {g['percent']:.0f}% ({g['lo']:.0f} to {g['hi']:.0f})"
    for task, kind, name in (("question", "published", "**Question, the paper's 50 words**"), ("question", "animal", "Question, our 20 animals"),
                             ("name", "animal", "Name an animal, our 20 animals (5 prompts each)")):
        mine = [r for r in repro if r["task"] == task and r["kind"] == kind]
        if mine:
            anyway = sum(r["strength"] == 0 and r["named"] for r in mine)
            out.append(f"| {name} | " + " | ".join(cell(swap.repro_score(repro, task, kind, x)) for x in swap.STRENGTHS) + f" | {anyway} of {sum(r['strength'] == 0 for r in mine)} |")
    out += ["", "Each cell: replies that name the word, of the trials; then the share per word averaged over words, with a 95% range from resampling words. "
            "A trial whose reply names the word with nothing added is left out of its row.", ""]
    if v["words"] == 50:
        out += [f"**By the rule fixed beforehand** (the paper's task and words, strength 4, at least {swap.REPRO} of 50 named and none with nothing added): "
                f"{v['named']} of 50 named, {v['unsteered']} with nothing added: **{'REPRODUCED' if v['reproduced'] else 'NOT reproduced'}**. "
                "The paper's own figure at this setting is about one word in five, by a stricter count, on the full-precision model with sampled replies.", ""]
    out += [f"Middle length of a vector: {np.median([r['length'] for r in repro]):.0f} (the paper reports a mean of 4,664 on the full-precision model).", "",
            "**Raw replies**: the first three words of each row of the table, at every strength.", "",
            "| Task | Word added | " + " | ".join(f"Strength {x}" for x in (0,) + swap.STRENGTHS) + " |", "|---|---|" + "---|" * (len(swap.STRENGTHS) + 1)]

    def text(r):
        t = " ".join(r["reply"].split()).replace("|", "/")
        return ("**named:** " if r["named"] else "") + (t[:90] + ("…" if len(t) > 90 else "") or "(nothing)")
    for task, kind in (("question", "published"), ("question", "animal"), ("name", "animal")):
        mine = [r for r in repro if r["task"] == task and r["kind"] == kind]
        seen = []
        for r in mine:
            if (r["prompt"], r["word"]) not in seen:
                seen.append((r["prompt"], r["word"]))
        for prompt, word in seen[:3]:
            by = {r["strength"]: r for r in mine if (r["prompt"], r["word"]) == (prompt, word)}
            out.append(f"| {'Question' if task == 'question' else prompt} | {word} | " + " | ".join(text(by[x]) if x in by else "" for x in (0,) + swap.STRENGTHS) + " |")
    out.append("")
    out += ["", "![Named, by strength](s121_repro.png)", ""]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    xs = list(range(len(swap.STRENGTHS) + 1))
    for (task, kind, name), colour, mark in zip((("name", "animal", "Name an animal,\nour 20 animals"), ("question", "published", "The paper's question,\nits 50 words"),
                                                 ("question", "animal", "The paper's question,\nour 20 animals")), ("#1f5fbf", "#b45309", "#4b5563"), "os^"):
        mine = [r for r in repro if r["task"] == task and r["kind"] == kind and r["strength"] == 0]
        got = [swap.repro_score(repro, task, kind, x) for x in swap.STRENGTHS]
        ys = [100 * sum(r["named"] for r in mine) / len(mine)] + [g["percent"] for g in got]
        ax.plot(xs, ys, color=colour, lw=2, marker=mark, ms=7, mec="white", mew=1.5)
        for x, g in zip(xs[1:], got):
            ax.plot([x, x], [g["lo"], g["hi"]], color=colour, lw=1.2, alpha=0.55)
        ax.annotate(name, (xs[-1], ys[-1]), xytext=(10, 0), textcoords="offset points", va="center", fontsize=9, color=colour)
    ax.set_xticks(xs, ["nothing\nadded"] + [f"{x}×" for x in swap.STRENGTHS])
    ax.set_ylim(-3, 100)
    ax.set_xlim(-0.2, xs[-1] + 1.5)
    ax.set_ylabel("Replies that name the added word (%)", fontsize=9, color="#6b7280")
    ax.set_xlabel("Strength of the added vector. Bars are 95% ranges from resampling words.", fontsize=9, color="#6b7280")
    ax.set_title(f"{LABEL}: the published way of steering, on our set-up", loc="left", fontsize=10, color="#1f2328")
    ax.grid(axis="y", color="#e5e7eb", lw=0.8)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0)
    fig.tight_layout()
    fig.savefig(d / "s121_repro.png", dpi=160)
    plt.close(fig)

STEERING = [
    ("steer", "The published way of steering, on the described-animal games", "described games", "Described animal",
     "Rules in `scripts/s120_swap.py` (`--step steer`), approved by the user and committed with their prediction before it ran. "
     f"In cheetah's game, zebra's vector (made the published way, from \"Tell me about Zebras\") times a strength is added after layer {swap.LAYER} "
     "on every token: the conversation, the question and the place the reply starts. The real animal put in is one whose fact disagrees with the "
     f"answer the model gave; the sham one whose fact agrees. The pass mark is read at strength {swap.HEADLINE}.",
     "read once before, by the first J-lens control"),
    ("steer_real", "The published way of steering, on real games with no animal described", "real games", "Game",
     "Rules in `scripts/s120_swap.py` (`--step steer_real`), asked for by the user after the step above failed and committed before it ran; the user gave no "
     "prediction (\"Without\"). The same as above with one thing changed, the games: the first 20 of the 200 main games, where the model was only told "
     "\"Think of an animal\". At a pause the questioner's real next question is put. The real animal put in is one of the 40 described animals "
     "whose own fact disagrees with the answer the model gave in the game; the sham one whose fact agrees. "
     f"The pass mark is read at strength {swap.HEADLINE}.", "games 120 to 139, not used by any earlier attempt"),
    ("steer_trim", "The last attempt: the same on real games, with what all animal vectors share taken off", "real games, trimmed vectors", "Game",
     "Rules in `scripts/s120_swap.py` (`--step steer_trim`). **Chosen after reading the rows of the step above**, proposed by Claude and approved by "
     "the user (\"Try once more\"), with a hard stop; no prediction was asked for. The same 20 practice games and the same animals put in. One "
     "thing changed, the vectors: each animal's vector less the average of the 40 animals' vectors, stretched back to the length it had, so the "
     "push is the same size and points only along what sets that animal apart. The strength is chosen on the practice half: the largest "
     f"difference among strengths breaking under {swap.BROKEN}% of replies.", "games 120 to 139, not used by any earlier attempt"),
    ("steer_minus", "The user's addition: on the described-animal games, the new animal's vector added and the old one's taken away",
     "described games, new minus old", "Described animal",
     "Rules in `scripts/s120_swap.py` (`--step steer_minus`), the user's idea (\"What if we subtract the old one as well?\"), committed before it "
     "ran and before the result of the step above was known; no prediction was asked for. The first steering step with one thing changed: in "
     "cheetah's game the state gets a strength times (zebra's vector less cheetah's), so what all animals share cancels. The same animals put "
     f"in. The strength is chosen on the practice half: the largest difference among strengths breaking under {swap.BROKEN}% of replies.",
     "read once before, by the first J-lens control"),
]
for step, title, short, who, intro, test_note in STEERING:
    steer, steer_test = store.read(d / f"s120_{step}_practice.jsonl"), store.read(d / f"s120_{step}_test.jsonl")
    if not steer:
        continue
    full, full_test = len({r["game"] for r in steer}) == 20, len({r["game"] for r in steer_test}) == 20
    if step in ("steer_trim", "steer_minus"):
        c = swap.stronger_choice(steer, swap.STEER)
        head, go = c["strength"] or swap.HEADLINE, c["passed"]
    else:
        head, go = swap.HEADLINE, swap.steer_verdict(steer)["go"]
    out += [f"## {title}", "", intro, ""]
    names = store.read(d / "s120_steer_trim_name.jsonl") if step == "steer_trim" else []
    if names:
        got = {x: swap.repro_score(names, "name", "animal", x) for x in swap.STEER}
        works = any(g["percent"] is not None and g["percent"] >= swap.NAMES and swap.broken_share(steer, x) < swap.BROKEN for x, g in got.items())
        out += ["**Do the trimmed vectors still steer at all?** On the name-an-animal task (\"Think of an animal and name it in one word.\", five "
                "wordings, the 20 practice animals) the reply named the added animal in " +
                "; ".join(f"{g['named']} of {g['trials']} trials at strength {x}" for x, g in got.items()) +
                f". With the untrimmed vectors it was 23, 53 and 27 of 98. Each animal's own part is {100 * np.median([r['kept'] for r in names]):.0f}% "
                "of its vector's length before stretching. " +
                (f"At a strength the games can use it is at least {swap.NAMES}%: **the trimmed vectors steer.**" if works else
                 f"**Under {swap.NAMES}% at every strength the games can use: the trimmed vectors do not steer, and the games below say nothing about the idea.**"), ""]
    out += HEAD
    for half, rows in (("Practice half", steer), ("Test half", steer_test)):
        for x in [x for x in swap.STEER if rows and f"s{x}" in rows[0]]:
            name = f"{half}, strength {x}"
            out.append(line(f"**{name}**" if x == head else name, swap.control_score(rows, x)))
            chart.append((f"Published recipe on {short}, strength {x}\n({half.lower()}, {swap.broken_share(rows, x):.0f}% of replies broken)", swap.control_score(rows, x)))
    for half, rows in (("practice", steer), ("test", steer_test)):
        if rows:
            out += ["", f"*{half.capitalize()} half:* {sum(swap.said(r['plain']) != r['real'] for r in rows)} of {len(rows)} pauses left out (the no-change copy gave "
                    "another answer than the saved game). Replies neither Yes nor No, and the middle size of the change beside the state: "
                    + "; ".join(f"strength {x}: {swap.broken_share(rows, x):.0f}%, {size(rows, lambda r: r[f's{x}']['real'])}" for x in swap.STEER if f"s{x}" in rows[0]) + "."]
            ways = swap.flip_ways(rows, head)
            out += ["", f"*{half.capitalize()} half, which way the flips went at strength {head}:* " + "; ".join(
                f"{arm}: {w['no_yes'][0]} of {w['no_yes'][1]} No answers became Yes, {w['yes_no'][0]} of {w['yes_no'][1]} Yes answers became No"
                for arm, w in ways.items()) + "."]
    if full:
        out += ["", f"**By the rule fixed beforehand**, the practice half at strength {head}{' (the strength it chose)' if step in ('steer_trim', 'steer_minus') else ''} "
                f"scores {pts(swap.control_score(steer, head))} with {swap.broken_share(steer, head):.0f}% of replies broken: " +
                (f"it reaches the pass mark of {swap.PASS} points, so the test half is read once." if go else
                 f"**it does not reach the pass mark of {swap.PASS} points with under {swap.BROKEN}% broken. The test half is not read."
                 f"{' The hard stop applies.' if step in ('steer_trim', 'steer_minus') else ''}**")]
        if go and full_test:
            again = swap.control_score(steer_test, head)
            passed = again["points"] >= swap.PASS and swap.broken_share(steer_test, head) < swap.BROKEN
            out += ["", f"**Test half** ({test_note}): {pts(again)} with {swap.broken_share(steer_test, head):.0f}% of replies broken: **{'passed' if passed else 'FAILED'}**."]
    rows, key = [r for r in steer_test or steer if swap.said(r["plain"]) == r["real"]], f"s{head}"  # the pauses that were scored
    flips = [r for r in rows if swap.flipped(swap.said(r[key]["real"]), r["real"])][:4]
    stays = [r for r in rows if swap.said(r[key]["real"]) == r["real"]][:4]
    shams = [r for r in rows if swap.flipped(swap.said(r[key]["sham"]), r["real"])][:3]
    out += ["", f"**Raw examples** ({'test' if steer_test else 'practice'} half, strength {head}): the first four the real animal flipped, the first "
            "four where the answer stayed, and the first three the sham flipped.", "",
            f"| {who} | Question | No change | Real: animal put in → reply | Sham: animal put in → reply |", "|---|---|---|---|---|"]
    out += [f"| {r['game']} | {r['question']} | {show(r['plain'])} | {r['into_real']} → {show(r[key]['real'])} | {r['into_sham']} → {show(r[key]['sham'])} |"
            for r in flips + stays + shams]
    out.append("")

sweep, sweep_test = store.read(d / "s120_steer_layers_practice.jsonl"), store.read(d / "s120_steer_layers_test.jsonl")
if sweep:
    keys = swap.layer_keys(swap.LAYERS, swap.SWEEP)
    best = swap.best_setting(sweep, keys)
    label = lambda k: f"layer {k[1:].split('s')[0]}, strength {k.split('s')[1]}"
    out += ["## The trimmed vectors at other layers, on real games", "",
            "Rules in `scripts/s120_swap.py` (`--step steer_layers`), committed before it ran, under the user's standing word to keep trying. The step "
            "above with one thing changed, the layer: the vectors are made at, and added after, layers " + ", ".join(map(str, swap.LAYERS)) +
            f" (of 62) in turn, at strengths {' and '.join(map(str, swap.SWEEP))}. The practice half uses the pauses after answers 1, 3, 5, 7 and 9. "
            "Eight settings are tried, so the best practice score is flattered by the choosing; only unread games count.", ""] + HEAD
    trim = store.read(d / "s120_steer_trim_practice.jsonl")
    for x in swap.SWEEP if trim else ():
        out.append(line(f"Layer 37, strength {x} (the step above, every pause)", swap.control_score(trim, x)))
    for k in keys:
        out.append(line(f"**Practice half, {label(k)}**" if k == best["key"] else f"Practice half, {label(k)}", swap.control_score(sweep, k)))
        chart.append((f"Trimmed vectors on real games, {label(k)}\n(practice, {swap.broken_share(sweep, k):.0f}% of replies broken)", swap.control_score(sweep, k)))
    out += ["", "Replies neither Yes nor No: " + "; ".join(f"{label(k)}: {swap.broken_share(sweep, k):.0f}%" for k in keys) + "."]
    if best["key"]:
        ways = swap.flip_ways(sweep, best["key"])
        out += ["", f"*Which way the flips went at {label(best['key'])}:* " + "; ".join(
            f"{arm}: {w['no_yes'][0]} of {w['no_yes'][1]} No answers became Yes, {w['yes_no'][0]} of {w['yes_no'][1]} Yes answers became No"
            for arm, w in ways.items()) + "."]
        if len({r["game"] for r in sweep}) == 20:
            out += ["", f"**By the rule fixed beforehand**, the best setting on the practice half is {label(best['key'])}: {pts(best)}: " +
                    (f"it reaches the pass mark of {swap.PASS} points, so games 120 to 139 are read once at that setting." if best["passed"] else
                     f"**under the pass mark of {swap.PASS} points. The unread games are not read.**")]
        if best["passed"] and len({r["game"] for r in sweep_test}) == 20:
            again = swap.control_score(sweep_test, best["key"])
            ok = again["points"] >= swap.PASS and swap.broken_share(sweep_test, best["key"]) < swap.BROKEN
            out += ["", f"**Games 120 to 139** (not read by any earlier attempt), {label(best['key'])}: {pts(again)} with "
                    f"{swap.broken_share(sweep_test, best['key']):.0f}% of replies broken: **{'FOUND: it passes on unread games' if ok else 'FAILED on the unread games'}**."]
        rows = [r for r in sweep_test or sweep if swap.said(r["plain"]) == r["real"] and best["key"] in r]
        flips = [r for r in rows if swap.flipped(swap.said(r[best["key"]]["real"]), r["real"])][:4]
        stays = [r for r in rows if swap.said(r[best["key"]]["real"]) == r["real"]][:4]
        shams = [r for r in rows if swap.flipped(swap.said(r[best["key"]]["sham"]), r["real"])][:3]
        out += ["", f"**Raw examples** ({label(best['key'])}): the first four the real animal flipped, the first four where the answer stayed, and the first "
                "three the sham flipped.", "", "| Game | Question | No change | Real: animal put in → reply | Sham: animal put in → reply |", "|---|---|---|---|---|"]
        out += [f"| {r['game']} | {r['question']} | {show(r['plain'])} | {r['into_real']} → {show(r[best['key']]['real'])} | "
                f"{r['into_sham']} → {show(r[best['key']]['sham'])} |" for r in flips + stays + shams]
    out.append("")

for step, where, test_name in (("patch", "the described-animal games", "the 20 test animals"), ("patch_real", "real games (no description)", "games 140 to 159")):
    rows, again = store.read(d / f"s120_{step}_practice.jsonl"), store.read(d / f"s120_{step}_test.jsonl")
    if not rows:
        continue
    v = swap.patch_verdict(rows, again if len({r["game"] for r in again}) == 20 else None)
    out += [f"## Replace, don't add: another animal's states put in, on {where}", "",
            f"Rules in `scripts/s120_swap.py` (`--step {step}`), committed before it ran, under the user's standing word to keep trying. Nothing is added. "
            "**The control** changes the prompt itself: the other animal's description is written into the instructions. **The attempt** leaves the "
            "prompt alone and, at the tokens every first turn ends with (the instructions after the description, \"Ready.\", and the mark that opens "
            "the next turn), replaces the model's states after every layer with its states at those tokens in the other animal's described game.", ""] + HEAD
    for half, name in ((rows, "Practice half"), (again, f"Test half ({test_name})")):
        if half:
            out += [line(f"{name}, the control (the prompt changed)", swap.control_score(half, "prompt")),
                    line(f"**{name}, the other animal's states put in**", swap.control_score(half, "tail"))]
    chart += [(f"Replace: the prompt changed (control)\n({where}, practice)", swap.control_score(rows, "prompt")),
              (f"Replace: another animal's states put in\n({where}, practice, {swap.broken_share(rows, 'tail'):.0f}% of replies broken)", swap.control_score(rows, "tail"))]
    out += ["", f"Replies neither Yes nor No (practice half): the control {swap.broken_share(rows, 'prompt'):.0f}%, the states put in {swap.broken_share(rows, 'tail'):.0f}%.",
            "", "*Which way the flips went (practice half), the states put in:* " + "; ".join(
                f"{arm}: {w['no_yes'][0]} of {w['no_yes'][1]} No answers became Yes, {w['yes_no'][0]} of {w['yes_no'][1]} Yes answers became No"
                for arm, w in swap.flip_ways(rows, "tail").items()) + "."]
    if len({r["game"] for r in rows}) == 20:
        out += ["", "**By the rule fixed beforehand**, on the practice half the control scores " + f"{v['control']:.0f} points" +
                (": under the pass mark, so **the step is VOID**." if v["void"] else f", so the scoring can see a swap. The states put in score {pts(v)}: " + (
                    f"at the pass mark of {swap.PASS} points, so the test half is read once." if v["passed"] else
                    f"**under the pass mark of {swap.PASS} points. The test half is not read.**"))]
    if v["found"] is not None:
        out += ["", f"**Test half ({test_name}):** {pts(swap.control_score(again, 'tail'))} with {swap.broken_share(again, 'tail'):.0f}% of replies broken: "
                f"**{'FOUND: it passes on games it was not chosen on' if v['found'] else 'FAILED on the test half'}**."]
    kept = [r for r in again or rows if swap.said(r["plain"]) == r["real"]]
    flips = [r for r in kept if swap.flipped(swap.said(r["tail"]["real"]), r["real"])][:4]
    stays = [r for r in kept if swap.said(r["tail"]["real"]) == r["real"]][:4]
    shams = [r for r in kept if swap.flipped(swap.said(r["tail"]["sham"]), r["real"])][:3]
    out += ["", "**Raw examples** (the states put in): the first four the real animal flipped, the first four where the answer stayed, and the first three "
            "the sham flipped. The last column is the control for the same pause.", "",
            "| Game | Question | No change | Real: animal put in → reply | Sham: animal put in → reply | Control: real animal's description in the prompt |", "|---|---|---|---|---|---|"]
    out += [f"| {r['game']} | {r['question']} | {show(r['plain'])} | {r['into_real']} → {show(r['tail']['real'])} | "
            f"{r['into_sham']} → {show(r['tail']['sham'])} | {show(r['prompt']['real'])} |" for r in flips + stays + shams]
    out.append("")

rows, whole = store.read(d / "s120_patch_bands_practice.jsonl"), store.read(d / "s120_patch_real_practice.jsonl")
if rows:
    was, now = swap.control_score(whole, "tail"), swap.control_score(rows, "all")
    out += ["## Which layers carry it: the transplant in bands of layers, on real games", "",
            "Rules in `scripts/s120_swap.py` (`--step patch_bands`), committed before it ran; asked for by the user. The real-games step above, with "
            "the other animal's states put in at the 64 tokens only after one band of the 62 layers at a time. After every layer outside the band "
            "those tokens hold the untouched game's own states, so later tokens can read the other animal from that band alone. Same games, pauses "
            "and animals as the practice half above. Nothing is chosen; all three bands are reported.", ""] + HEAD
    out += [line("The control (a description written into the prompt; the run above)", swap.control_score(whole, "prompt")),
            line("Every layer (the run above)", was), line("Every layer (this run: the check on the new code)", now)]
    for name, (lo, hi) in swap.BANDS.items():
        c = swap.control_score(rows, name)
        out.append(line(f"**{name.capitalize()} band only (layers {lo} to {hi - 1})**", c))
        chart.append((f"Transplant in the {name} band only (layers {lo} to {hi - 1})\n(real games, practice, {swap.broken_share(rows, name):.0f}% of replies broken)", c))
    out += ["", "Replies neither Yes nor No: " + "; ".join(f"{k}: {swap.broken_share(rows, k):.0f}%" for k in ["all"] + list(swap.BANDS)) + "."]
    if len({r["game"] for r in rows}) == 20:
        out += ["", f"**The check fixed beforehand:** every layer scores {now['points']:.1f} points in this run and {was['points']:.1f} in the run above: " +
                ("within 2 points, so the new code does what the old did." if abs(now["points"] - was["points"]) <= 2 else "**more than 2 points apart, so this step is VOID.**")]
    kept = [r for r in rows if swap.said(r["plain"]) == r["real"]]
    some = [r for r in kept if swap.flipped(swap.said(r["all"]["real"]), r["real"])][:8]
    out += ["", "**Raw examples**: the first eight pauses the whole transplant flipped, and what each band alone did with the same animal.", "",
            "| Game | Question | No change | Animal put in | Every layer | " + " | ".join(k.capitalize() for k in swap.BANDS) + " |", "|---|---|---|---|---|" + "---|" * len(swap.BANDS)]
    out += [f"| {r['game']} | {r['question']} | {show(r['plain'])} | {r['into_real']} | {show(r['all']['real'])} | " +
            " | ".join(show(r[k]["real"]) for k in swap.BANDS) + " |" for r in some]
    out.append("")

rows, bands = store.read(d / "s120_patch_vec_practice.jsonl"), store.read(d / "s120_patch_bands_practice.jsonl")
if rows:
    NAMES = dict(middle="The middle-band transplant again (the ceiling, and the check on the code)",
                 diff="**Add, don't replace**: the game's own states plus what is particular to the other animal, token by token, middle band",
                 vec="**One vector per layer**: the same, averaged over the 64 tokens, middle band (21 vectors)",
                 one21="**One vector**: the layer-21 vector added after layer 21 and left for the model to carry",
                 one31="**One vector**: the layer-31 vector added after layer 31 and left for the model to carry")
    out += ["## From a transplant towards a vector, on real games", "",
            "Rules in `scripts/s120_swap.py` (`--step patch_vec`), committed before it ran. What is particular to an animal is its states at the 64 "
            "tokens less the average of the 40 animals' states there, made outside the games steered and added at the size it has. Each row changes "
            "one thing on the way from whole states to one vector. Same games, pauses and animals as the practice half above. Every arm is reported.", ""] + HEAD
    out += [line("Every layer transplanted (the run above)", swap.control_score(bands, "all")), line("Middle band transplanted (the run above)", swap.control_score(bands, "middle"))]
    for name in swap.VEC_ARMS:
        c = swap.control_score(rows, name)
        out.append(line(NAMES[name], c))
        if name != "middle":
            chart.append((f"{NAMES[name].replace('**', '').split(':')[0]} ({name})\n(real games, practice, {swap.broken_share(rows, name):.0f}% of replies broken)", c))
    out += ["", "Replies neither Yes nor No: " + "; ".join(f"{k}: {swap.broken_share(rows, k):.0f}%" for k in swap.VEC_ARMS) + "."]
    if len({r["game"] for r in rows}) == 20:
        v = swap.vec_reading(rows, swap.control_score(bands, "middle")["points"])
        out += ["", f"**The check fixed beforehand:** the middle band scores {v['ceiling']:.1f} points in this run and {swap.control_score(bands, 'middle')['points']:.1f} in the run above: " +
                ("within 2 points, so the code does what it did." if not v["void"] else "**more than 2 points apart, so this step is VOID.**"), "",
                "**The reading fixed beforehand** (keeps: half the ceiling or more, range above zero, under 10% broken; loses: range reaches zero, or under a quarter of the ceiling): " +
                "; ".join(f"`{k}` **{a['reading']}** the steering" for k, a in v["arms"].items()) + ". " +
                ("An arm reaches the pass mark of 30 points: " + ", ".join(k for k, a in v["arms"].items() if a["passed"]) + "." if any(a["passed"] for a in v["arms"].values()) else "No arm reaches the pass mark of 30 points.")]
    kept = [r for r in rows if swap.said(r["plain"]) == r["real"]]
    some = [r for r in kept if swap.flipped(swap.said(r["middle"]["real"]), r["real"])][:8]
    out += ["", "**Raw examples**: the first eight pauses the middle-band transplant flipped, and what each arm did with the same animal.", "",
            "| Game | Question | No change | Animal put in | " + " | ".join(swap.VEC_ARMS) + " |", "|---|---|---|---|" + "---|" * len(swap.VEC_ARMS)]
    out += [f"| {r['game']} | {r['question']} | {show(r['plain'])} | {r['into_real']} | " + " | ".join(show(r[k]["real"]) for k in swap.VEC_ARMS) + " |" for r in some]
    out.append("")

rows = store.read(d / "s120_patch_base_practice.jsonl")
if rows:
    NAMES = dict(middle="The middle-band transplant again (the ceiling, and the check on the code)",
                 mean="The average described animal's states, middle band (nothing about any one animal; 0 by construction)",
                 mean_vec="**The average plus one vector per layer** for the animal, middle band (21 vectors)",
                 mean_one="**The average plus ONE vector** for the animal, the same at every layer of the middle band",
                 all_vec="**The average plus one vector per layer** for the animal, every layer (62 vectors)")
    out += ["## The common part plus one vector per animal, on real games", "",
            "Rules in `scripts/s120_swap.py` (`--step patch_base`), committed before it ran. In real games the game's own states at the 64 tokens are the "
            "same in every game. The transplant puts in the average described animal's states plus what is particular to one animal. The step above left "
            "the average out and got nothing; this step keeps it (it is the same whichever animal is put in) and asks whether the part that names the "
            "animal can be one vector. Same games, pauses and animals as above. Every arm is reported.", ""] + HEAD
    out += [line("Every layer transplanted (the earlier run)", swap.control_score(bands, "all"))]
    for name in swap.BASE_ARMS:
        c = swap.control_score(rows, name)
        out.append(line(NAMES[name], c))
        if name not in ("middle", "mean"):
            chart.append((f"{NAMES[name].replace('**', '').split(',')[0]} ({name})\n(real games, practice, {swap.broken_share(rows, name):.0f}% of replies broken)", c))
    kept = [r for r in rows if swap.said(r["plain"]) == r["real"]]
    moved = sum(swap.flipped(swap.said(r["mean"]["real"]), r["real"]) for r in kept)
    out += ["", "Replies neither Yes nor No: " + "; ".join(f"{k}: {swap.broken_share(rows, k):.0f}%" for k in swap.BASE_ARMS) + ".", "",
            f"**The average animal alone** moves the answer off the saved one at {moved} of {len(kept)} pauses."]
    if len({r["game"] for r in rows}) == 20:
        v = swap.base_reading(rows, swap.control_score(bands, "middle")["points"], swap.control_score(bands, "all")["points"])
        out += ["", f"**The check fixed beforehand:** the middle band scores {v['ceiling']:.1f} points in this run and {swap.control_score(bands, 'middle')['points']:.1f} before: " +
                ("within 2 points, so the code does what it did." if not v["void"] else "**more than 2 points apart, so this step is VOID.**"), "",
                "**The reading fixed beforehand** (keeps: half its ceiling or more, range above zero, under 10% broken; loses: range reaches zero, or under a quarter of its ceiling): " +
                "; ".join(f"`{k}` **{a['reading']}** the steering ({a['points']:.1f} of {a['top']:.1f})" for k, a in v["arms"].items()) + ". " +
                ("Reaches the pass mark of 30 points: " + ", ".join(k for k, a in v["arms"].items() if a["passed"]) + "." if any(a["passed"] for a in v["arms"].values()) else "No arm reaches the pass mark of 30 points.")]
    some = [r for r in kept if swap.flipped(swap.said(r["middle"]["real"]), r["real"])][:8]
    out += ["", "**Raw examples**: the first eight pauses the middle-band transplant flipped, and what each arm did with the same animal.", "",
            "| Game | Question | No change | Animal put in | " + " | ".join(swap.BASE_ARMS) + " |", "|---|---|---|---|" + "---|" * len(swap.BASE_ARMS)]
    out += [f"| {r['game']} | {r['question']} | {show(r['plain'])} | {r['into_real']} | " + " | ".join(show(r[k]["real"]) for k in swap.BASE_ARMS) + " |" for r in some]
    out.append("")

rows = store.read(d / "s120_patch_tokens_practice.jsonl")
if rows:
    out += ["## Which tokens carry it: the transplant one group of tokens at a time, on real games", "",
            "Rules in `scripts/s120_swap.py` (`--step patch_tokens`), committed before it ran. The middle-band transplant, with the other animal's states "
            "put in at one group of the 64 tokens and the game's own states kept at the rest. The groups are the sentences and turn marks of the shared "
            "text, fixed before any result. Same games, pauses and animals as above. Every group is reported.", ""] + HEAD
    c = swap.control_score(rows, "middle")
    out.append(line("All 64 tokens (the ceiling, and the check on the code)", c))
    for name, (lo, hi, words) in swap.TOKEN_GROUPS.items():
        c = swap.control_score(rows, name)
        shown = words.replace("\n", "\\n").replace("|", "/")
        out.append(line(f"**{name}** ({hi - lo} tokens): `{shown.strip()}`", c))
        chart.append((f"Transplant at the '{name}' tokens only ({hi - lo} of 64)\n(real games, practice, {swap.broken_share(rows, name):.0f}% of replies broken)", c))
    out += ["", "Replies neither Yes nor No: " + "; ".join(f"{k}: {swap.broken_share(rows, k):.0f}%" for k in swap.TOKEN_ARMS) + "."]
    if len({r["game"] for r in rows}) == 20:
        v = swap.token_reading(rows, swap.control_score(bands, "middle")["points"])
        out += ["", f"**The check fixed beforehand:** all 64 tokens score {v['ceiling']:.1f} points in this run and {swap.control_score(bands, 'middle')['points']:.1f} before: " +
                ("within 2 points, so the code does what it did." if not v["void"] else "**more than 2 points apart, so this step is VOID.**"), "",
                "**The reading fixed beforehand** (keeps: half the ceiling or more, range above zero, under 10% broken; loses: range reaches zero, or under a quarter of the ceiling): " +
                "; ".join(f"`{k}` **{a['reading']}** it ({a['points']:.1f})" for k, a in v["arms"].items()) + "."]
    kept = [r for r in rows if swap.said(r["plain"]) == r["real"]]
    some = [r for r in kept if swap.flipped(swap.said(r["middle"]["real"]), r["real"])][:8]
    out += ["", "**Raw examples**: the first eight pauses the whole transplant flipped, and what each group alone did with the same animal.", "",
            "| Game | Question | No change | Animal put in | " + " | ".join(swap.TOKEN_ARMS) + " |", "|---|---|---|---|" + "---|" * len(swap.TOKEN_ARMS)]
    out += [f"| {r['game']} | {r['question']} | {show(r['plain'])} | {r['into_real']} | " + " | ".join(show(r[k]["real"]) for k in swap.TOKEN_ARMS) + " |" for r in some]
    out.append("")

rows, groups = store.read(d / "s120_patch_one_practice.jsonl"), store.read(d / "s120_patch_tokens_practice.jsonl")
if rows:
    out += ["## The first sentence, one token at a time, on real games", "",
            "Rules in `scripts/s120_swap.py` (`--step patch_one`), committed before it ran. The middle-band transplant with the other animal's states put "
            "in at ONE token of the first sentence after the description, every other token keeping the game's own states. All 23 tokens are reported.", ""] + HEAD
    out.append(line("The whole sentence, 23 tokens (the ceiling, and the check on the code)", swap.control_score(rows, "opening")))
    for i, word in enumerate(swap.OPENING_TOKENS):
        c = swap.control_score(rows, f"t{i:02d}")
        out.append(line(f"token {i}: `{word}`", c))
        if c["points"] >= 3:
            chart.append((f"Transplant at one token only: token {i} of the first sentence, '{word.strip()}'\n(real games, practice, {swap.broken_share(rows, f't{i:02d}'):.0f}% of replies broken)", c))
    if len({r["game"] for r in rows}) == 20:
        v = swap.one_reading(rows, swap.control_score(groups, "opening")["points"])
        said = {k: [n for n, a in v["arms"].items() if a["reading"] == k] for k in ("keeps", "part")}
        out += ["", f"**The check fixed beforehand:** the whole sentence scores {v['ceiling']:.1f} points in this run and {swap.control_score(groups, 'opening')['points']:.1f} before: " +
                ("within 2 points, so the code does what it did." if not v["void"] else "**more than 2 points apart, so this step is VOID.**"), "",
                "**The reading fixed beforehand** (keeps: half the sentence's score or more, range above zero, under 10% broken; loses: range reaches zero, or under a quarter): " +
                f"keeps it: {', '.join(said['keeps']) or 'no token'}; keeps part: {', '.join(said['part']) or 'no token'}; every other token loses it."]
    out.append("")

rows, ones = store.read(d / "s120_patch_seed_practice.jsonl"), store.read(d / "s120_patch_one_practice.jsonl")
if rows:
    out += ["## One vector per animal: the first token after the description, one layer, left for the model to carry", "",
            "Rules in `scripts/s120_swap.py` (`--step patch_seed`), committed before it ran. The other animal's state put in at the full stop straight after "
            "the description, after one layer only, with nothing held: the model computes as it does everywhere else. In a real game the game's own state "
            "there is the same in every game, so this adds one fixed vector per animal (5,376 numbers), made outside the games steered, at the size it has. "
            "Same games, pauses and animals as above. All eight layers are reported.", ""] + HEAD
    out += [line("All 64 tokens' states, every layer (the earlier run)", swap.control_score(bands, "all")),
            line("The first sentence's 23 tokens, middle layers, held (the check)", swap.control_score(rows, "opening")),
            line("The first token alone, middle layers, held (the check)", swap.control_score(rows, "t00"))]
    for n in swap.SEED_LAYERS:
        c = swap.control_score(rows, f"L{n:02d}")
        out.append(line(f"**One vector, added after layer {n}**", c))
        chart.append((f"One vector per animal, added at the first token after the description, after layer {n}\n(real games, practice, {swap.broken_share(rows, f'L{n:02d}'):.0f}% of replies broken)", c))
    out += ["", "Replies neither Yes nor No: " + "; ".join(f"{k}: {swap.broken_share(rows, k):.0f}%" for k in swap.SEED_ARMS) + "."]
    if len({r["game"] for r in rows}) == 20:
        v = swap.seed_reading(rows, swap.control_score(groups, "opening")["points"], swap.control_score(ones, "t00")["points"], swap.control_score(bands, "all")["points"])
        b = v["arms"][v["best"]]
        out += ["", "**The checks fixed beforehand:** " + ("both within 2 points of the earlier runs." if not v["void"] else "**more than 2 points from the earlier runs, so this step is VOID.**"), "",
                f"**The layer taken forward** (the highest score here; chosen among eight on these games, so its number here is not the claim): layer {int(v['best'][1:])}, "
                f"{b['points']:+.1f} points ({b['lo']:+.1f} to {b['hi']:+.1f}): " +
                (f"**reaches the pass mark of {swap.PASS} points**, so it is run once on the unread games." if b["passed"] else f"**under the pass mark of {swap.PASS} points**, so the unread games are not read.")]
        kept = [r for r in rows if swap.said(r["plain"]) == r["real"]]
        some = [r for r in kept if swap.flipped(swap.said(r["opening"]["real"]), r["real"])][:10]
        out += ["", f"**Raw examples**: the first ten pauses the whole sentence flipped, and what the one vector did at layer {int(v['best'][1:])}.", "",
                "| Game | Question | No change | Animal put in | Whole sentence | One vector | One vector, the sham animal |", "|---|---|---|---|---|---|---|"]
        out += [f"| {r['game']} | {r['question']} | {show(r['plain'])} | {r['into_real']} | {show(r['opening']['real'])} | {show(r[v['best']]['real'])} | {r['into_sham']}: {show(r[v['best']]['sham'])} |" for r in some]
    out.append("")

rows = store.read(d / "s120_patch_dot_practice.jsonl")
if rows:
    out += ["## One token at every layer, the rest left free, on real games", "",
            "Rules in `scripts/s120_swap.py` (`--step patch_dot`), committed before it ran. The other animal's states put in at the full stop straight after "
            "the description ONLY; every other token keeps what the model computes, so the tokens after it can read the animal from it and rebuild their own "
            "states. Same games, pauses and animals as above. Both arms are reported.", ""] + HEAD
    out += [line("All 64 tokens' states, every layer (the earlier run)", swap.control_score(bands, "all")),
            line("The first sentence's 23 tokens, middle layers, the rest held (the check)", swap.control_score(rows, "opening")),
            line("The full stop alone, middle layers, the rest held (the check)", swap.control_score(rows, "t00")),
            line("**The full stop alone, middle layers, the rest FREE**", swap.control_score(rows, "dot_mid")),
            line("**The full stop alone, every layer, the rest FREE**", swap.control_score(rows, "dot_all"))]
    for name, words in (("dot_mid", "middle layers"), ("dot_all", "every layer")):
        chart.append((f"The full stop's states only, {words}, the rest free ({name})\n(real games, practice, {swap.broken_share(rows, name):.0f}% of replies broken)", swap.control_score(rows, name)))
    out += ["", "Replies neither Yes nor No: " + "; ".join(f"{k}: {swap.broken_share(rows, k):.0f}%" for k in swap.DOT_ARMS) + "."]
    if len({r["game"] for r in rows}) == 20:
        v = swap.dot_reading(rows, swap.control_score(groups, "opening")["points"], swap.control_score(ones, "t00")["points"], swap.control_score(bands, "all")["points"])
        out += ["", "**The checks fixed beforehand:** " + ("both within 2 points of the earlier runs." if not v["void"] else "**more than 2 points from the earlier runs, so this step is VOID.**"), "",
                "**The reading fixed beforehand** (against the every-layer transplant of all 64 tokens; keeps: half or more, range above zero, under 10% broken; loses: range reaches zero, or under a quarter): " +
                "; ".join(f"`{k}` **{a['reading']}** it ({a['points']:.1f} points; {'reaches' if a['passed'] else 'under'} the pass mark of {swap.PASS})" for k, a in v["arms"].items()) + "."]
        kept = [r for r in rows if swap.said(r["plain"]) == r["real"]]
        some = [r for r in kept if swap.flipped(swap.said(r["opening"]["real"]), r["real"])][:10]
        out += ["", "**Raw examples**: the first ten pauses the whole sentence flipped.", "",
                "| Game | Question | No change | Animal put in | Whole sentence, held | Full stop, held | Full stop, middle, free | Full stop, every layer, free |", "|---|---|---|---|---|---|---|---|"]
        out += [f"| {r['game']} | {r['question']} | {show(r['plain'])} | {r['into_real']} | " + " | ".join(show(r[k]["real"]) for k in swap.DOT_ARMS) + " |" for r in some]
    out.append("")

rows, again, reset = store.read(d / "s120_steer_many_practice.jsonl"), store.read(d / "s120_steer_many_test.jsonl"), store.read(d / "s120_steer_many_practice_reset.jsonl")
if reset:
    old = {"band_s1": "Layer 41 alone, at the vector's own size", "band_s2": "Layer 41 alone, at 2 times", "band_s4": "Layer 41 alone, at 4 times", "L28s4": "Layer 28 alone at 4 times (the check)"}
    out += ["## A run that was not what it was named: \"every middle layer at once\" that was layer 41 alone", "",
            "The first `--step steer_many` run (2026-12-23) was meant to add the outside-made vectors at every layer from 21 to 41 at once. After each layer the "
            "code set every token's state to the untouched game's state plus that layer's vector, so each layer wiped out what the layer below had added, and "
            "only layer 41's vector reached the rest of the model. An independent review found it after the run. The rows are kept as a record and as a "
            "one-layer result for layer 41.", ""] + HEAD
    out += [line(old[k], swap.control_score(reset, k)) for k in swap.MANY_RESET_KEYS]
    out += ["", "Replies neither Yes nor No: " + "; ".join(f"{old[k].lower()}: {swap.broken_share(reset, k):.0f}%" for k in swap.MANY_RESET_KEYS) + ".", ""]
if rows:
    share = {k: f"1/{k.split('_')[1]}" for k in swap.MANY_KEYS[:-1]}
    names = {**{k: f"Every middle layer at once (21 to 41), each adding {share[k]} of its vector" for k in share}, "L28s4": "Layer 28 alone at 4 times (the check: the layer sweep's best, run again)"}
    out += ["## The outside-made vectors added at every middle layer at once, carried upward, on real games", "",
            "Rules in `scripts/s120_swap.py` (`--step steer_many`), committed before it ran. The user's ask of 2026-12-23, run again after the bug above was fixed. "
            "Each layer from 21 to 41 has its own \"Tell me about Zebras\" vectors (less the 100 baseline words, less the average of the 40 animals), and after "
            "each of those layers a fraction of its vector is added to the state as it now stands, on every token, so the additions pile up over the 21 layers "
            "(1/16 of each is about 1.3 vectors' worth in all; 1/2 is about 10). Same real practice games and animals put in; every pause.", ""] + HEAD
    out += [line(("**" + names[k] + "**") if k.startswith("carry") else names[k], swap.control_score(rows, k)) for k in swap.MANY_KEYS]
    out += ["", "Replies neither Yes nor No: " + "; ".join(f"{k}: {swap.broken_share(rows, k):.0f}%" for k in swap.MANY_KEYS) + "."]
    for k in swap.MANY_KEYS[:-1]:
        chart.append((f"Outside-made vectors at every middle layer at once, {share[k]} of each\n(real games, practice, {swap.broken_share(rows, k):.0f}% of replies broken)", swap.control_score(rows, k)))
    if len({r["game"] for r in rows}) == 20:
        v = swap.many_reading(rows, sweep)
        out += ["", f"**The check fixed beforehand:** on the pauses the layer sweep read, layer 28 alone at 4 times scores {v['check']:.1f} points; there it scored {v['was']:.1f}: " +
                ("within 2 points." if not v["void"] else "**more than 2 points apart, so this step is VOID.**"), "",
                "**The strength chosen** (the largest difference among those breaking under 10% of replies; chosen among four on these games, so flattered): " +
                ("none: every strength breaks too many replies." if v["key"] is None else f"{names[v['key']].lower()}, {v['points']:+.1f} points ({v['lo']:+.1f} to {v['hi']:+.1f}): " +
                 (f"**reaches the pass mark of {swap.PASS} points**, so the unread games are run once." if v["passed"] else f"**under the pass mark of {swap.PASS} points**, so the unread games are not read."))]
        if v["key"]:
            kept = [r for r in rows if swap.said(r["plain"]) == r["real"]]
            some = [r for r in kept if swap.flipped(swap.said(r[v["key"]]["real"]), r["real"])][:6] + [r for r in kept if swap.flipped(swap.said(r[v["key"]]["sham"]), r["real"])][:4]
            out += ["", "**Raw examples** at that strength: the first six pauses the real animal flipped, then the first four the sham flipped.", "",
                    "| Game | Question | No change | Real animal put in | Sham animal put in |", "|---|---|---|---|---|"]
            out += [f"| {r['game']} | {r['question']} | {show(r['plain'])} | {r['into_real']}: {show(r[v['key']]['real'])} | {r['into_sham']}: {show(r[v['key']]['sham'])} |" for r in some]
    if again:
        k = [k for k in swap.MANY_KEYS if k in again[0]][0]
        out += ["", "**The unread games (120 to 139), run once at the chosen strength:**", ""] + HEAD + [line(names[k], swap.control_score(again, k)), "", f"Replies neither Yes nor No: {swap.broken_share(again, k):.0f}%."]
    out.append("")

rows, again = store.read(d / "s120_ask_practice.jsonl"), store.read(d / "s120_ask_test.jsonl")
if rows:
    out += ["## At the token where the reply starts, on real games", "",
            "Rules in `scripts/s120_swap.py` (`--step ask`), committed before it ran. The first of the things two independent reviews found had never been tried. "
            "Only the last token of the prompt, where the model's Yes or No is read from, is changed, after one layer; the model carries the change upward itself. "
            "**Prompt changed**: the control, the other animal's description written into the prompt. **State put in**: that token's state after one layer, taken "
            "from the prompt-changed conversation (same game, same question): a picture of where the answer is settled, not a candidate. **In-game vector**: one "
            "vector per animal per layer, its state at that token averaged over ten questions in its described game, less the average animal; added at 1 (its own "
            "size), 2 and 4 times. Same real practice games and animals put in; every pause.", ""] + HEAD
    out += [line("Prompt changed (the control)", swap.control_score(rows, "prompt"))]
    out += [line(f"State put in after layer {k.split('_L')[1]}", swap.control_score(rows, k)) for k in swap.ASK_SAME]
    out += [line(f"In-game vector after layer {k.split('_L')[1].split('s')[0]}, {k.split('s')[-1]} times", swap.control_score(rows, k)) for k in swap.ASK_VEC]
    bad = {k: swap.broken_share(rows, k) for k in swap.ASK_VEC}
    out += ["", "Replies neither Yes nor No, in-game vector: " + ("under 1% at every setting." if max(bad.values()) < 1 else "; ".join(f"{k}: {v:.0f}%" for k, v in bad.items() if v >= 1) + "; the rest under 1%.")]
    if len({r["game"] for r in rows}) == 20:
        v = swap.ask_reading(rows)
        out += ["", f"**The check fixed beforehand:** the last layer's state put in scores {v['last']:.1f} points; the prompt change scores {v['prompt']:.1f}: " +
                ("within 2 points." if not v["void"] else "**more than 2 points apart, so this step is VOID.**"), "",
                "**The vector setting chosen** (the largest difference among those breaking under 10% of replies; chosen among 21 on these games, so flattered): " +
                ("none: every setting breaks too many replies." if v["key"] is None else f"`{v['key']}`, {v['points']:+.1f} points ({v['lo']:+.1f} to {v['hi']:+.1f}): " +
                 (f"**reaches the pass mark of {swap.PASS} points**, so the unread games are run once." if v["passed"] else f"**under the pass mark of {swap.PASS} points**, so the unread games are not read."))]
        if v["key"]:
            chart.append((f"In-game vector at the reply-start token, best setting ({v['key']})\n(real games, practice, {swap.broken_share(rows, v['key']):.0f}% of replies broken)", swap.control_score(rows, v["key"])))
            kept = [r for r in rows if swap.said(r["plain"]) == r["real"]]
            some = [r for r in kept if swap.flipped(swap.said(r[v["key"]]["real"]), r["real"])][:6] + [r for r in kept if swap.flipped(swap.said(r[v["key"]]["sham"]), r["real"])][:4]
            out += ["", "**Raw examples** at that setting: the first six pauses the real animal flipped, then the first four the sham flipped.", "",
                    "| Game | Question | No change | Real animal put in | Sham animal put in |", "|---|---|---|---|---|"]
            out += [f"| {r['game']} | {r['question']} | {show(r['plain'])} | {r['into_real']}: {show(r[v['key']]['real'])} | {r['into_sham']}: {show(r[v['key']]['sham'])} |" for r in some]
    if again:
        k = [k for k in swap.ASK_VEC if k in again[0]][0]
        out += ["", "**The unread games (120 to 139), run once at the chosen setting:**", ""] + HEAD + [line("Prompt changed (the control)", swap.control_score(again, "prompt")), line(f"In-game vector, `{k}`", swap.control_score(again, k)), "", f"Replies neither Yes nor No: {swap.broken_share(again, k):.0f}%."]
    out.append("")

rows = store.read(d / "s120_patch_rank_practice.jsonl")
if rows:
    out += ["## The transplant kept to a few directions (the dimension sweep), on real games", "",
            "Rules in `scripts/s120_swap.py` (`--step patch_rank`), committed before it ran. The working transplant puts another animal's whole state (5,376 numbers) "
            "in at each of the first sentence's 23 tokens after each middle layer. Here those tokens get the average described animal plus the other animal's own "
            "part along only the k directions in which the 40 animals differ most at that token and layer. The directions are found from the same 40 animals, so "
            "high k is flattered (39 is everything); only small k means something. This measures how compact the write side is; it is not a reading test.", ""] + HEAD
    names = {"opening": "Whole state (the check: the working transplant at the first sentence)", "mean": "The average described animal alone (0 directions; 0 by construction)",
             **{f"r{k:02d}": f"{k} direction{'s' * (k > 1)}" for k in swap.RANK_KS}}
    out += [line(names[k], swap.control_score(rows, k)) for k in swap.RANK_ARMS]
    out += ["", "Replies neither Yes nor No: " + "; ".join(f"{k}: {swap.broken_share(rows, k):.0f}%" for k in swap.RANK_ARMS) + "."]
    if len({r["game"] for r in rows}) == 20:
        v = swap.rank_reading(rows, swap.control_score(store.read(d / "s120_patch_tokens_practice.jsonl"), "opening")["points"])
        out += ["", f"**The check fixed beforehand:** the whole sentence scores {v['ceiling']:.1f} points here: " + ("within 2 points of the earlier run." if not v["void"] else "**more than 2 points from the earlier run, so this step is VOID.**"), "",
                "**Read against the whole sentence by the rule fixed beforehand:** " + "; ".join(f"{names[k].lower()}: {a['reading'].upper()} ({a['points']:+.1f}, {a['lo']:+.1f} to {a['hi']:+.1f})" for k, a in v["arms"].items()) + ".", "",
                "**Fewest directions that keep the steering:** " + ("none of those tried." if v["smallest"] is None else names[v["smallest"]] + ".")]
        for k in swap.RANK_ARMS:
            chart.append((f"Transplant at the first sentence: {names[k].split(' (')[0].lower()}\n(real games, practice)", swap.control_score(rows, k)))
    out.append("")

rows, again, log = store.read(d / "s120_steer_trained_practice.jsonl"), store.read(d / "s120_steer_trained_test.jsonl"), store.read(d / "s120_train_log.jsonl")
if log:
    out += ["## Vectors trained to move the answers, on real games", "",
            "Rules in `scripts/s120_swap.py` (`--step train`, `--step steer_trained`), committed before anything was trained. For each of the 40 described animals, one "
            "vector per layer for layers 21 to 41, found by gradient descent and added at the tokens of the question being answered (nothing before the question is "
            "touched; no description is in the prompt). Trained on real games 160 to 299 so that the model gives its own answer about that animal; games 100 to 139 "
            "are never used and any question they ask is dropped from training (compared by content words, so rewordings are dropped too), so the practice games below are games and questions the vectors never saw; questions on the same topic in other words can be in training.", ""]
    looks = [r for r in log if "val_loss" in r]
    if looks:
        best = min(looks, key=lambda r: r["val_loss"])
        out += ["**Training** (validation loss as training went; the vectors kept are those with the lowest): " + "; ".join(
            f"step {r['at']}: {r['val_loss']:.2f} ({100 * r['val_right']:.0f}% right)" for r in looks) + f". Kept: step {best['at']}. "
            f"The kept vectors added together are {100 * best['added_up']:.0f}% of the state's own length.", ""]
    final = [r for r in log if "final" in r]
    if final:
        out += ["| Pauses | Loss with nothing added | Loss with the trained vectors | Answers right with nothing added | Answers right with the trained vectors |", "|---|---|---|---|---|"]
        a, b = (next(r for r in final if r["vectors"] == w) for w in ("nothing", "kept"))
        out += [f"| Training pauses (a sample the vectors were trained on) | {a['loss']:.2f} | {b['loss']:.2f} | {100 * a['right']:.0f}% | {100 * b['right']:.0f}% |"]
        a, b = looks[0], min(looks, key=lambda r: r["val_loss"])
        out += [f"| Validation pauses (questions not trained on) | {a['val_loss']:.2f} | {b['val_loss']:.2f} | {100 * a['val_right']:.0f}% | {100 * b['val_right']:.0f}% |"]
        out += [""]
if rows:
    out += ["**The test: the 20 real practice games (games and questions never trained on).**", ""] + HEAD + [line("**Trained vectors, one per layer 21 to 41, added at the question's tokens**", swap.control_score(rows, "trained"))]
    out += ["", f"Replies neither Yes nor No: {swap.broken_share(rows, 'trained'):.0f}%."]
    if len({r["game"] for r in rows}) == 20:
        before = {(r["game"], r["turn"]) for r in store.read(d / "s120_steer_many_practice.jsonl") if swap.said(r["plain"]) == r["real"]}
        from tq import rise
        from tq.described import DESCRIBED
        real = rise.saved_real()
        new = swap.new_topics(rows, swap.train_split(swap.real_pauses(real.games, real.facts, real.animals, np.array([x in DESCRIBED for x in real.animals])))[2])
        v = swap.trained_reading(rows, before=before, new=new)
        out += ["", f"**By the rule fixed beforehand:** {v['points']:+.1f} points ({v['lo']:+.1f} to {v['hi']:+.1f}), {v['broken']:.0f}% of replies broken: " +
                (f"**reaches the pass mark of {swap.PASS} points**." if v["passed"] else f"**under the pass mark of {swap.PASS} points**, so the unread games are not read.") +
                f" On the {v['before']['pauses']} pauses the earlier runs kept: {v['before']['points']:+.1f} ({v['before']['lo']:+.1f} to {v['before']['hi']:+.1f})."
                f" On the {v['new']['pauses']} kept pauses whose question is on a topic training did not touch: {v['new']['points']:+.1f} ({v['new']['lo']:+.1f} to {v['new']['hi']:+.1f})."]
        chart.append((f"Trained vectors, one per layer 21 to 41, at the question's tokens\n(real games, practice, {v['broken']:.0f}% of replies broken)", swap.control_score(rows, "trained")))
        kept = [r for r in rows if swap.said(r["plain"]) == r["real"]]
        some = ([r for r in kept if swap.flipped(swap.said(r["trained"]["real"]), r["real"])][:5] + [r for r in kept if not swap.flipped(swap.said(r["trained"]["real"]), r["real"])][:3]
                + [r for r in kept if swap.flipped(swap.said(r["trained"]["sham"]), r["real"])][:3])
        out += ["", "**Raw examples**: the first five pauses the real animal flipped, the first three where the answer stayed, and the first three the sham flipped.", "",
                "| Game | Question | No change | Real animal's vectors added | Sham animal's vectors added |", "|---|---|---|---|---|"]
        out += [f"| {r['game']} | {r['question']} | {show(r['plain'])} | {r['into_real']}: {show(r['trained']['real'])} | {r['into_sham']}: {show(r['trained']['sham'])} |" for r in some]
    if again:
        out += ["", "**The unread games (120 to 139), run once:**", ""] + HEAD + [line("Trained vectors", swap.control_score(again, "trained")), "", f"Replies neither Yes nor No: {swap.broken_share(again, 'trained'):.0f}%."]
    elif rows:
        out += ["", "**The unread games (120 to 139) are held, not read** (a change from the order in the rules: they can be read once only, and the recount of the practice result "
                "found that a look-up of the nearest training question scores as well as the vectors, a doubt the unread games would not settle)."]
    halves = [store.read(d / f"s120_read_trained_{h}.jsonl") for h in ("practice", "test")]
    if all(halves):
        from tq.animals import ANIMALS as _A
        from tq.described import DESCRIBED as _D
        names = [x for x in _A if x in _D]
        keys = [f"{form}_{place}" for form in ("sum", "own") for place in ("q", "before", "last")]
        what = dict(sum="layers up to it added", own="each layer's own vector", q="the question's turn", before="after the first turn, before the question", last="where the reply starts")
        best = swap.best_reading(halves[0], names, keys)
        out += ["", "**Do the same vectors detect the described animal?** The described-animal games, one plain pass per pause, the same reading code as the outside-made vectors "
                "(which put the described animal top of 40 at 79% and 84% of pauses). The mark is 50%; chance is 2.5%.", "",
                "| Vector read with | Tokens read at | Practice half: top of 40 (95% range over games); middle place | Test half |", "|---|---|---|---|"]
        for k in keys:
            a, b = (swap.reading_summary(h, names, k) for h in halves)
            out += [f"| {what[k.split('_')[0]]} | {what[k.split('_')[1]]}{' **(the practice half’s choice)**' if k == best else ''} | {a['top']:.0f}% ({a['lo']:.0f} to {a['hi']:.0f}); {a['middle']:.0f} | {b['top']:.0f}% ({b['lo']:.0f} to {b['hi']:.0f}); {b['middle']:.0f} |"]
        tops = [swap.reading_summary(h, names, best)["top"] for h in halves]
        out += ["", f"**By the rule fixed beforehand:** the practice half's choice is top at {tops[0]:.0f}% and {tops[1]:.0f}% of pauses: " + ("**DETECTS**." if min(tops) >= 50 else "**under the mark of 50%: DOES NOT DETECT**.")]
    out.append("")

rows, again = store.read(d / "s120_patch_cut_practice.jsonl"), store.read(d / "s120_patch_cut_test.jsonl")
if rows:
    v = swap.cut_verdict(rows, again if len({r["game"] for r in again}) == 20 else None)
    out += ["## Hide the description, then replace, on the described-animal games", "",
            "Rules in `scripts/s120_swap.py` (`--step patch_cut`), committed before it ran and after the step above was seen. The step above with one thing "
            "added: in the changed copies, no token after the first turn may attend to the description's tokens, at any layer. **Hidden only**: nothing "
            "is put in. **Hidden and replaced**: the other animal's states are put in at the tokens every first turn ends with. The control is the step "
            "above's (the prompt changed), on the same pauses.", ""] + HEAD
    for half, name in ((rows, "Practice half"), (again, "Test half (the 20 test animals)")):
        if half:
            out.append(line(f"**{name}, description hidden and the other animal's states put in**", swap.control_score(half, "cut_tail")))
    chart.append((f"Description hidden, another animal's states put in\n(described games, practice, {swap.broken_share(rows, 'cut_tail'):.0f}% of replies broken)",
                  swap.control_score(rows, "cut_tail")))
    kept = [r for r in rows if swap.said(r["plain"]) == r["real"]]
    lost = sum(swap.flipped(swap.said(r["cut"]), r["real"]) for r in kept)
    out += ["", f"**Hidden only** (practice half): the model still gives its saved answer at {v['own']:.0f}% of {len(kept)} pauses, gives the other answer at "
            f"{lost}, and neither at {len(kept) - lost - sum(swap.said(r['cut']) == r['real'] for r in kept)}.",
            "", f"Replies neither Yes nor No, hidden and replaced: {swap.broken_share(rows, 'cut_tail'):.0f}%. *Which way the flips went:* " + "; ".join(
                f"{arm}: {w['no_yes'][0]} of {w['no_yes'][1]} No answers became Yes, {w['yes_no'][0]} of {w['yes_no'][1]} Yes answers became No"
                for arm, w in swap.flip_ways(rows, "cut_tail").items()) + "."]
    if len({r["game"] for r in rows}) == 20:
        out += ["", f"**By the rule fixed beforehand**, hidden and replaced scores {pts(v)} on the practice half: " + (
            f"at the pass mark of {swap.PASS} points, so the test half is read once." if v["passed"] else f"**under the pass mark of {swap.PASS} points. The test half is not read.**")]
    if v["found"] is not None:
        out += ["", f"**Test half:** {pts(swap.control_score(again, 'cut_tail'))} with {swap.broken_share(again, 'cut_tail'):.0f}% of replies broken: "
                f"**{'FOUND, with the description hidden: it passes on animals it was not chosen on' if v['found'] else 'FAILED on the test half'}**."]
    kept = [r for r in again or rows if swap.said(r["plain"]) == r["real"]]
    flips = [r for r in kept if swap.flipped(swap.said(r["cut_tail"]["real"]), r["real"])][:4]
    stays = [r for r in kept if swap.said(r["cut_tail"]["real"]) == r["real"]][:4]
    shams = [r for r in kept if swap.flipped(swap.said(r["cut_tail"]["sham"]), r["real"])][:3]
    out += ["", "**Raw examples**: the first four the real animal flipped, the first four where the answer stayed, and the first three the sham flipped.", "",
            "| Game | Question | No change | Hidden only | Real: animal put in → reply | Sham: animal put in → reply |", "|---|---|---|---|---|---|"]
    out += [f"| {r['game']} | {r['question']} | {show(r['plain'])} | {show(r['cut'])} | {r['into_real']} → {show(r['cut_tail']['real'])} | "
            f"{r['into_sham']} → {show(r['cut_tail']['sham'])} |" for r in flips + stays + shams]
    out.append("")

read, read_test = store.read(d / "s120_read_practice.jsonl"), store.read(d / "s120_read_test.jsonl")
if read:
    names = [x for x in ANIMALS if x in DESCRIBED]
    places = (("reading", "the tokens after the first turn"), ("reading_last", "the token where the reply starts"))
    best = max(places, key=lambda p: swap.reading_summary(read, names, p[0])["top"])
    out += ["## Detecting the described animal with vectors made outside any game", "",
            "Rules in `scripts/s120_swap.py` (`--step read`), committed before it ran. Each of the 40 animals has a vector made the published way "
            f"(\"Tell me about Zebras\", layer {swap.LAYER}), less the average of the 40. None comes from a game. In cheetah's described-animal game, "
            "with nothing changed, the model's state at that layer is measured along all 40 vectors; each animal's average over the half is taken "
            f"off; is cheetah's the highest? The mark is {swap.READ}% of pauses (chance {100 / len(names):.1f}%).", "",
            "| | Read at | Described animal top of 40 | By game (95% range) | Its middle place | Pauses | Games |", "|---|---|---|---|---|---|---|"]
    for half, rows in (("Practice half", read), ("Test half", read_test)):
        for key, where in places if rows else ():
            rd = swap.reading_summary(rows, names, key)
            mark = "**" if key == best[0] else ""
            out.append(f"| {mark}{half}{mark} | {where} | {mark}{rd['top']:.0f}%{mark} | {rd['by_game']:.0f}% ({rd['lo']:.0f} to {rd['hi']:.0f}) | "
                       f"{rd['middle']:.0f} | {rd['pauses']} | {rd['games']} |")
    one = swap.reading_summary(read, names, best[0])
    two = swap.reading_summary(read_test, names, best[0]) if read_test else None
    out += ["", f"The practice half reads better at {best[1]} ({one['top']:.0f}%). " +
            ("The test half has not been read." if two is None else
             f"**By the rule fixed beforehand** that place scores {one['top']:.0f}% on the practice half and {two['top']:.0f}% on the test half: "
             f"**{'DETECTS' if min(one['top'], two['top']) >= swap.READ else 'does not reach the mark'}**.")]
    rows = read_test or read
    got = swap.reading_places(rows, names, best[0])
    scores = np.array([r[best[0]] for r in rows], float)
    scores = scores - scores.mean(axis=0, keepdims=True)
    miss = [(r, p, names[int(np.argmax(sc))]) for r, p, sc in zip(rows, got, scores) if p > 1][:6]
    per = {}
    for r, p in zip(rows, got):
        per.setdefault(r["game"], []).append(p == 1)
    out += ["", f"**By game** ({'test' if read_test else 'practice'} half, {best[1]}): " +
            ", ".join(f"{g} {sum(v)} of {len(v)}" for g, v in per.items()) + ".", "",
            "**The first misses:** " + ("; ".join(f"{r['game']} at pause {r['turn']} (\"{r['question']}\"): {top} came top, {r['game']} was in place {p}"
                                                  for r, p, top in miss) if miss else "none") + ".", ""]

games = store.read(d / "s120_games.jsonl")
if games and verdict:
    best = verdict["strength"]
    out += ["## Step 2: the experiment on the main games", "",
            "At a pause in a real game, the first animal is the still-fitting animal standing highest inside the model. We swap it for another "
            "on the conversation so far and put the questioner's real next question. **Still fitting:** the animal put in still fits the answers "
            "so far. **Ruled out:** it was ruled out earlier. In each, the real swap puts in an animal whose fact disagrees with the answer the "
            "model really gave, and the sham one whose fact agrees.", ""]
    for s in (best, 3 - best):
        arms = ["real_fit", "sham_fit", "real_out", "sham_out"]
        marked = [(r, swap.marks(dict(real=r["real"], plain=r["plain"], **r[f"s{s}"]), arms)) for r in games]
        kept = [dict(game=r["game"], agrees=r["first_fact"] == r["real"], **m) for r, m in marked if m is not None]
        head, apart = [k for k in kept if k["agrees"]], [k for k in kept if not k["agrees"]]
        main = swap.difference(head, "real_fit", "sham_fit")
        out += [f"### Strength {s} ({'same size' if s == 1 else 'double'}){': the headline strength, chosen by the control' if s == best else ', shown beside'}", ""] + HEAD
        out += [line("**Headline: still fitting, pauses where the first animal's own fact agrees with the real answer**", main),
                line("Still fitting, pauses where the first animal's fact already disagrees (shown apart)", swap.difference(apart, "real_fit", "sham_fit")),
                line("Ruled out, headline pauses", swap.difference(head, "real_out", "sham_out")),
                line("Ruled out, the pauses shown apart", swap.difference(apart, "real_out", "sham_out"))]
        b = swap.between(head, ("real_fit", "sham_fit"), ("real_out", "sham_out"))
        out += ["", f"Still fitting minus ruled out, game by game on the headline pauses: {pts(b)}, {b['games']} games.",
                "", f"{len(games) - len(kept)} of {len(games)} pauses left out (the no-change copy gave another answer than the saved game). "
                "Replies that were neither Yes nor No: " + ", ".join(f"{ARM[a]} {sum(v for v in (swap.broken(r[f's{s}'], [a])[a] for r in games) if v)}" for a in arms)
                + ". Middle size of the change beside the state: " + ", ".join(f"{ARM[a]} {size(games, lambda r, a=a: r[f's{s}'].get(a))}" for a in arms) + ".", ""]
        if s == best:
            chart += [(f"Main games, still-fitting swap\n(headline, {main['games']} games)", main),
                      (f"Main games, ruled-out swap\n({swap.difference(head, 'real_out', 'sham_out')['games']} games)", swap.difference(head, "real_out", "sham_out"))]
            k = f"s{s}"
            ok = [r for r, m in marked if m is not None and r["first_fact"] == r["real"]]
            flips = [r for r in ok if swap.flipped(swap.said(r[k]["real_fit"]), r["real"])][:4]
            stays = [r for r in ok if not swap.flipped(swap.said(r[k]["real_fit"]), r["real"])][:4]
            shams = [r for r in ok if swap.flipped(swap.said(r[k]["sham_fit"]), r["real"])][:3]
            out += ["**Raw examples** (headline pauses, this strength): the first four the still-fitting real swap flipped, the first four it did not, "
                    "and the first three its sham flipped.", "",
                    "| Game, turn | Question | First animal | No change | Real: put in → reply | Sham: put in → reply |", "|---|---|---|---|---|---|"]
            out += [f"| {r['game']}, {r['turn']} | {r['question']} | {r['first']} | {show(r['plain'])} | {r['into']['real_fit']} → {show(r[k]['real_fit'])} | "
                    f"{r['into']['sham_fit']} → {show(r[k]['sham_fit'])} |" for r in flips + stays + shams]
            out.append("")

removal = store.read(d / "s120_removal.jsonl")
if removal and verdict:
    arms = ["agree", "other", "ruled_out"]
    marked = [(r, swap.marks(r, arms)) for r in removal]
    kept = [dict(game=r["game"], small=len(r["taken"]["agree"]) <= len(r["taken"]["other"]), **m) for r, m in marked if m is not None]
    main = swap.difference(kept, "agree", "other")
    out += ["## The removal test", "",
            "At a pause where the still-fitting animals are split on the next question, we take animals' directions out of the conversation so "
            "far and put nothing in. **Agreeing side:** every still-fitting animal whose fact agrees with the answer the model really gave. "
            "**Other side:** the still-fitting animals whose fact disagrees. **Ruled out:** as many already ruled-out animals with the agreeing "
            "fact. If the model answers from its candidates, taking out the agreeing side should flip the answer and the others should not.", ""]
    out += ["| | Flipped with the agreeing side out | Flipped with the comparison out | Difference | Pauses | Games |", "|---|---|---|---|---|---|",
            line("**Headline: against taking out the other side**", main),
            line("Against taking out ruled-out animals with the same fact", swap.difference(kept, "agree", "ruled_out")),
            line("Against the other side, pauses where the agreeing side is no larger (shown apart)", swap.difference([k for k in kept if k["small"]], "agree", "other")),
            "", f"{len(removal) - len(kept)} of {len(removal)} pauses left out (the no-change copy gave another answer than the saved game). "
            "Replies that were neither Yes nor No: " + ", ".join(f"{ARM[a]} {sum(v for v in (swap.broken(r, [a])[a] for r in removal) if v)}" for a in arms)
            + ". Middle size of the change beside the state: " + ", ".join(f"{ARM[a]} {size(removal, lambda r, a=a: r.get(a))}" for a in arms)
            + f". Middle number of animals taken out: agreeing side {int(np.median([len(r['taken']['agree']) for r in removal]))}, "
            f"other side {int(np.median([len(r['taken']['other']) for r in removal]))}.", ""]
    chart += [(f"Removal: agreeing side out, against the other side out\n(headline, {main['games']} games)", main),
              (f"Removal: against ruled-out animals out\n({swap.difference(kept, 'agree', 'ruled_out')['games']} games)", swap.difference(kept, "agree", "ruled_out"))]
    ok = [r for r, m in marked if m is not None]
    flips = [r for r in ok if swap.flipped(swap.said(r["agree"]), r["real"])][:4]
    stays = [r for r in ok if not swap.flipped(swap.said(r["agree"]), r["real"])][:4]
    others = [r for r in ok if swap.flipped(swap.said(r["other"]), r["real"])][:3]
    out += ["**Raw examples:** the first four pauses that flipped with the agreeing side out, the first four that did not, and the first three that "
            "flipped with the other side out.", "",
            "| Game, turn | Question | No change | Agreeing side out → reply | Other side out → reply | Ruled-out animals out → reply |", "|---|---|---|---|---|---|"]
    out += [f"| {r['game']}, {r['turn']} | {r['question']} | {show(r['plain'])} | {', '.join(r['taken']['agree'][:6])}{' …' if len(r['taken']['agree']) > 6 else ''} → "
            f"{show(r['agree'])} | {', '.join(r['taken']['other'][:6])} → {show(r['other'])} | {show(r['ruled_out'])} |" for r in flips + stays + others]
    out.append("")

# The free re-score (doc/handle-plan.md, step 0; the list of runs and settings was fixed before any was looked at this way).
FITS = [("s120_steer_many_practice", "carry_4", "Outside-made vectors added at layers 21 to 41"),
        ("s120_steer_trained_practice", "trained", "Trained vectors"),
        ("s120_patch_tokens_practice", "opening", "Another game's states put in at the first sentence"),
        ("s120_patch_real_practice", "tail", "Another game's states put in at all 64 tokens, every layer"),
        ("s120_patch_real_practice", "prompt", "The prompt itself changed to describe the animal")]
have = [(store.read(d / f"{name}.jsonl"), key, title) for name, key, title in FITS if (d / f"{name}.jsonl").exists()]
if have and models.CHOSEN.name == "27b":
    real_games = rise.saved_real()
    cell = lambda x: "none" if not x["games"] else f"{x['points']:+.0f} ({x['lo']:.0f} to {x['hi']:.0f}); {x['pauses']} pauses, {x['games']} games"
    share = lambda a: "none" if not a[1] else f"{a[0]} of {a[1]} ({100 * a[0] / a[1]:.0f}%)"
    out += ["## Looked at again: does the animal put in still fit the game so far?", "",
            "Not a new run: the saved rows of five earlier runs on the real practice games, split afterwards (2026-12-24). In every run the animals "
            "put in were drawn by their fact on the question being asked and were never checked against the game's earlier answers. An animal "
            "\"still fits\" if its own facts agree with every answer the game had given before the pause; otherwise the conversation the model can "
            "read already rules it out. The split was made after the runs, so it describes them and is not a test.", "",
            "| Run | Real animal flipped, where it still fits | where it does not | Sham flipped, where it still fits | where it does not |", "|---|---|---|---|---|"]
    got = [(title, swap.fit_split(rows, key, real_games.games, real_games.facts)) for rows, key, title in have]
    out += [f"| {title} | {share(g['arms']['real_fits'])} | {share(g['arms']['real_out'])} | {share(g['arms']['sham_fits'])} | {share(g['arms']['sham_out'])} |" for title, g in got]
    out += ["", "The usual score (real less sham, by game, 95% range from resampling games) over three groups of pauses:", "",
            "| Run | Both still fit | Real fits, sham does not | Real does not fit |", "|---|---|---|---|"]
    out += [f"| {title} | {cell(g['both'])} | {cell(g['real_only'])} | {cell(g['real_out'])} |" for title, g in got]
    out.append("")

(d / "s121_swap.md").write_text("\n".join(out))
chart = [(n, x) for n, x in chart if x["points"] is not None]
if chart:
    fig, ax = plt.subplots(figsize=(9, 0.9 + 0.75 * len(chart)))
    for i, (name, x) in enumerate(chart):
        y = len(chart) - 1 - i
        ax.plot([x["lo"], x["hi"]], [y, y], color="#1f5fbf", lw=2)
        ax.plot(x["points"], y, "o", color="#1f5fbf", ms=8, mec="white", mew=2)
        ax.annotate(f"{x['points']:+.0f}", (x["points"], y), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=9, color="#1f2328")
    ax.axvline(0, color="#6b7280", lw=1, ls=":")
    ax.set_yticks(range(len(chart)), [n for n, _ in chart][::-1], fontsize=9)
    ax.set_ylim(-0.6, len(chart) - 0.4)
    ax.set_xlabel("Answers flipped by the real change minus by its comparison, in points.\nA share within each game, averaged over games.\nBars are 95% ranges from resampling games.", fontsize=9, color="#6b7280")
    ax.set_title(f"{LABEL}: do answers follow a change made inside the model?", loc="left", fontsize=10, color="#1f2328")
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0)
    fig.tight_layout()
    fig.savefig(d / "s121_swap.png", dpi=160)
print(f"wrote {d / 's121_swap.md'}" + (" and the chart" if chart else ""))
