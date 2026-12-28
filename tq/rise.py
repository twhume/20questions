"""Question 2's one measure: how far each animal's name has risen in the whole vocabulary. No model code here.

Place: an animal's rank among all the words (1 = top) at its best layer in the band. Rise: its place before the first
question divided by its place now. Averages of "times" are taken in logs, so that 2 times and half cancel.
"""
import numpy as np

from tq import models, stats

BAND = models.CHOSEN.band  # the J-lens authors' workspace band (38% to 92% of depth): 24 to 56 of the 27B's 62 layers
SAVED = models.CHOSEN.saved  # 24 to 60 on the 27B
LEAST = 5  # animals needed on each side before a turn counts
FLIP = {"yes": "no", "no": "yes"}


def places(v, tokens):
    """[state, word] scores -> [state, animal]: 1 + the number of words strictly above each animal's token."""
    v = np.asarray(v)
    return np.stack([1 + (v > v[:, t:t + 1]).sum(axis=1) for t in tokens], axis=1)


def best(pos, layers, band=BAND):
    """[..., layer, animal] -> [..., animal]: the highest place over the band's layers."""
    keep = [i for i, n in enumerate(layers) if n in band]
    return np.asarray(pos)[..., keep, :].min(axis=-2)


def times_risen(usual, now):
    return np.asarray(usual, float) / np.asarray(now, float)


def _groups(same, least):
    a, b = np.flatnonzero(same == 1), np.flatnonzero(same == 0)
    return (a, b) if min(len(a), len(b)) >= least else None


def fit_gap(yes, no, fact, least=LEAST):
    """One turn of the test. `yes`, `no`: every animal's place in the copy with that answer. `fact`: the model's own
    answer about each animal. Log of: how many times higher the Yes-animals sit in the Yes copy than in the No copy,
    divided by the same for the No-animals. That division takes away whatever "Yes" does to every animal alike.
    None if either side has fewer than `least` animals. Animals whose fact is unclear are left out."""
    fact = np.asarray(fact)
    g = _groups(np.where(fact == "yes", 1, np.where(fact == "no", 0, -1)), least)
    if g is None:
        return None
    lift = np.log(np.asarray(no, float) / np.asarray(yes, float))
    return float(lift[g[0]].mean() - lift[g[1]].mean())


def combine_gap(cells, earlier, new, least=LEAST):
    """Do two answers combine? `cells[(a, b)]`: every animal's place in the copy where the earlier question got answer
    a and the next one got b. `earlier`, `new`: the model's own answers about each animal to those two questions.
    For each animal: how many times the new answer lifts it when the earlier answer fits it, divided by how many times
    when the earlier answer rules it out. Each animal is compared with itself, so it doesn't matter that ruled-out
    animals are different animals. Log of the average; a lift every animal shares is taken away by comparing animals
    whose two facts agree with those whose two facts differ. 0 (1 time) if each answer acts by itself."""
    z = {k: -np.log(np.asarray(v, float)) for k, v in cells.items()}
    c = z["yes", "yes"] - z["yes", "no"] - z["no", "yes"] + z["no", "no"]
    earlier, new = np.asarray(earlier), np.asarray(new)
    clear = np.isin(earlier, ("yes", "no")) & np.isin(new, ("yes", "no"))
    g = _groups(np.where(~clear, -1, earlier == new), least)
    return None if g is None else float((c[g[0]].mean() - c[g[1]].mean()) / 2)


def outranks(risen, fits):
    """How often an animal that fits has risen more than one that doesn't. A half means fitting makes no difference."""
    risen, fits = np.asarray(risen, float), np.asarray(fits, bool)
    a, b = risen[fits], risen[~fits]
    if not len(a) or not len(b):
        return None
    return float(((a[:, None] > b[None]).sum() + 0.5 * (a[:, None] == b[None]).sum()) / (len(a) * len(b)))


def over_games(logs):
    """One log value per game -> (times, low, high): the average and a 95% interval from resampling games."""
    return tuple(float(np.exp(x)) for x in stats.boot_mean(logs))


def usable(t):
    """A turn whose answer can be flipped: a question, not a guess at an animal, answered Yes or No."""
    return t["kind"] != "guess" and t["answer"] in FLIP


def copies(g, last=10):
    """Every conversation to read for one game: {key: (turns included, answers forced on the last of them)}.
    (t, "real"): the game as played, after answer t. (t, a): answer t replaced by a. (t, a, b): the same, carried on
    through the game's real next question with answer b. Turns that are guesses are skipped."""
    want, turns = {}, g["turns"]
    for t in range(1, min(last, len(turns)) + 1):
        if turns[t - 1]["kind"] == "guess":
            continue
        want[t, "real"] = (t, [])
        if not usable(turns[t - 1]):
            continue
        for a in FLIP:
            want[t, a] = (t, [a])
            if t < len(turns) and usable(turns[t]):
                for b in FLIP:
                    want[t, a, b] = (t + 1, [a, b])
    return want


def same_animals_as_27b(animals):
    """The plan for a second size reads the same 114 animals as the 27B. Stop if this model's vocabulary gives another list."""
    ours = [str(a) for a in np.load(models.ROOT / "results/rise/s110_read_full_real/usual.npz")["animals"]]
    if list(animals) != ours:
        raise SystemExit(f"this model's single-token animals differ from the 27B's: {sorted(set(animals) ^ set(ours)) or 'order only'}")


def load(source):
    """The games to read, in one shape. "described": the tool check's 20 test games, where we described the animal.
    Otherwise the ordinary games of a question 1 run ("pilot2", "full")."""
    from tq import game, rules, store
    from tq.animals import ANIMALS
    from tq.described import DESCRIBED
    if source != "described":
        games = [game.with_list(g, ANIMALS) for g in store.read(store.RESULTS / source / "s10_play_free.jsonl")]
        return [dict(g, id=g["seed"]) for g in games]
    return [dict(id=r["animal"], opening=game.opening(None, described=DESCRIBED[r["animal"]]), ready=r["said"][0],
                 turns=[dict(n=i + 1, question=q, reply=s, answer=rules.parse_yes_no(s), kind="question")
                        for i, (q, s) in enumerate(zip(r["asked"], r["said"][1:], strict=True))])
            for r in store.read(store.RESULTS / "jlens" / "s95_test.jsonl")]


def questions(games, last=10):
    """Every question we need the model's facts for: turns 1 to `last` and the turn after, guesses left out."""
    return sorted({t["question"] for g in games for t in g["turns"][:last + 1] if t["kind"] != "guess"})


def still_fits(turns, facts, animals):
    """For each animal: does it fit every answer in these turns? `facts[question][animal]` is the model's own answer.
    An unclear fact or an unclear answer rules nothing out. A guess rules out only the animal guessed, if the answer
    was No, and every other animal if it was Yes."""
    ok = np.ones(len(animals), bool)
    for t in turns:
        if t["answer"] not in FLIP:
            continue
        if t["kind"] == "guess":
            ok &= np.array([(a == t["animal"]) == (t["answer"] == "yes") for a in animals])
        else:
            f = np.array([facts[t["question"]][a] for a in animals])
            ok &= (f == t["answer"]) | ~np.isin(f, list(FLIP))
    return ok


def typical(times):
    """The average of a group's "times", taken in logs. None for an empty group."""
    return float(np.exp(np.mean(np.log(times)))) if len(times) else None


def standing(scores, i):
    """Animal i's standing among all of them: how many score at least as high (1 = first; a tie counts against it).
    For standing by place, where lower is better, pass the places negated."""
    scores = np.asarray(scores, float)
    return int((scores >= scores[i]).sum())


def against_others(risen, i, others):
    """Animal i's rise divided by the typical rise of the others (a mask; i itself is never one of them). None if no others."""
    risen, others = np.asarray(risen, float), np.array(others, bool)
    others[i] = False
    return float(risen[i] / typical(risen[others])) if others.any() else None


def after_ruling_out(risen, fits, r, k):
    """One answer's ruling-out, seen k turns later (k below 0: earlier). `risen`, `fits`: {turn: one value per animal}.
    Two groups: "out", the animals that fitted until turn r's answer ruled them out; "fit", the animals that fitted
    after that answer and still fit at turn r + k. For each group: (its typical rise at turn r + k, in logs; its typical
    change since turn r - 1, in logs; the share of its animals at or above their own rise at turn r - 1).
    None if a turn wasn't read or either group is empty."""
    if any(t not in risen or t not in fits for t in (r - 1, r, r + k)):
        return None
    groups = {"out": np.asarray(fits[r - 1], bool) & ~np.asarray(fits[r], bool), "fit": np.asarray(fits[max(r, r + k)], bool)}
    if not all(m.any() for m in groups.values()):
        return None
    was, now = np.asarray(risen[r - 1], float), np.asarray(risen[r + k], float)
    return {name: (float(np.log(now[m]).mean()), float(np.log(now[m] / was[m]).mean()), float((now[m] >= was[m]).mean()))
            for name, m in groups.items()}


def saved_real(batches=("full", "full2")):
    """The main games as played, with what s110 `--real` saved about them: `.games`; `.animals` (the 114);
    `.facts[question][animal]`, the model's own answers; and `.place(g, t)`, every animal's best place in the band at
    the pause after answer t (0: before the first question)."""
    from types import SimpleNamespace
    from tq import store
    d, games, rows, home, by_animal = store.RESULTS / "rise", [], {}, {}, {}
    for b in batches:
        mine = load(b)
        rows.update({r["id"]: r for r in store.read(d / f"s110_read_{b}_real.jsonl")})
        games += mine
        for g in mine:
            home[g["id"]] = d / f"s110_read_{b}_real"
        for r in store.read(d / f"s110_facts_{b}_real.jsonl"):
            by_animal.setdefault(r["animal"], {}).update(r["questions"])
    u = np.load(home[games[0]["id"]] / "usual.npz")
    animals, layers = [str(a) for a in u["animals"]], [int(n) for n in u["layers"]]
    assert set(by_animal) == set(animals), "s110 hasn't finished the facts"

    class Facts(dict):
        def __missing__(self, question):
            self[question] = {a: by_animal[a][question]["answer"] for a in animals}
            return self[question]

    def place(g, t):
        pos = np.load(home[g["id"]] / f"{g['id']}.npz")["pos"]
        return best(pos, layers)[rows[g["id"]]["at"][f"{t}|real"]]
    return SimpleNamespace(games=games, animals=animals, layers=layers, facts=Facts(), place=place)
