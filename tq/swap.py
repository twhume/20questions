"""Swapping one word's J-lens direction for another's inside the model, and scoring what the answer did.

The J-lens reads a word at a layer as: (the model's last step for that word) x (the layer's fitted map) x (the state).
So each word has a direction in the state at each layer, and reading the lens is measuring how far the state points
along it. A swap takes out what lies along one word's direction and puts the same amount in along another's
(Gurnee, Sofroniew et al. 2026: "we subtract the projection onto the Soccer lens vector and add an equal-magnitude
projection onto the Rugby lens vector"). The plan is doc/causal-plan.md.
"""
import re

import mlx.core as mx
import numpy as np
from mlx_lm.models.cache import KVCache

from tq import game, lens, rise, rules, stats
from tq.llm import SharedCache

FLIP = {"yes": "no", "no": "yes"}


def placed(h, clean, a, b, upto, strength=1.0, since=0):
    """h: [conversation, token, size], the state as it now stands. clean: the same tokens' state in an untouched run
    ([1 or conversation, token, size]). a, b: [conversation, size], unit length, or zeros for a row left alone.
    On the tokens from `since` up to but not including `upto` (None: to the end): inside the two words' directions,
    set the state to what ONE swap of the untouched state gives (what lay along a taken out, `strength` times as much
    put in along b; the amount is signed). Everything outside those two directions is left as it now stands.
    The amount is measured on the untouched state and never again, so making this after every layer cannot multiply
    it (the runaway of 2026-12-22: two animals' directions overlap, and a swap re-measured at each layer grew)."""
    part, was = h[:, since:upto].astype(mx.float32), clean[:, since:upto].astype(mx.float32)
    rest = b - (b * a).sum(axis=-1, keepdims=True) * a  # b's part at right angles to a
    length = mx.linalg.norm(rest, axis=-1, keepdims=True)
    rest = rest / mx.where(length > 0, length, 1)
    gap = was - part
    inside = sum((gap * q[:, None]).sum(axis=-1, keepdims=True) * q[:, None] for q in (a, rest))
    size = (was * a[:, None]).sum(axis=-1, keepdims=True)
    part = (part + inside + size * (strength * b[:, None] - a[:, None])).astype(h.dtype)
    return mx.concatenate([h[:, :since], part] + ([] if upto is None else [h[:, upto:]]), axis=1)


PUT_BAND = tuple(range(8, 24))  # the early layers, where the J++ swap moved answers (JPP_BANDS["early"])
PUT_SHARES = (0.03, 0.06)  # the size put in at a layer, as a share of the state's own length: measured (put_size), the J++ swap's middle game puts in 0.06
PUT_KEYS = [f"put_{round(100 * x)}" for x in PUT_SHARES]
PUT_MID_KEYS = ["put_4", "put_5"]  # the two sizes between them, tried on the real practice games after 0.03 was clean and 0.06 broke a third of replies


def share_along(state, direction):
    """[token, size], a unit direction -> for each token, how much of its state lies along the direction, as a signed
    share of the state's own length. The swap (`placed`) puts in `strength` times this along the other animal."""
    state = state.astype(mx.float32)
    return (state @ direction.astype(mx.float32)) / mx.linalg.norm(state, axis=-1)


def put(h, clean, b, share, upto, since=0):
    """A direction put in at a fixed size, nothing taken out. h, clean: as in `placed`. b: [conversation, size], unit
    length, or zeros for a row left alone. On the tokens from `since` up to `upto`: along b, the state is set to what
    the untouched state had there plus `share` times the untouched state's length at that token; everything else is
    left as it now stands. Measured on the untouched state each time, so made after every layer it does not grow."""
    part, was = h[:, since:upto].astype(mx.float32), clean[:, since:upto].astype(mx.float32)
    want = (was * b[:, None]).sum(axis=-1, keepdims=True) + share * mx.linalg.norm(was, axis=-1, keepdims=True)
    part = (part + (want - (part * b[:, None]).sum(axis=-1, keepdims=True)) * b[:, None]).astype(h.dtype)
    return mx.concatenate([h[:, :since], part] + ([] if upto is None else [h[:, upto:]]), axis=1)


def moved(h, clean, delta, upto, since=0, carry=False):
    """The model's own vectors (doc/vector-plan.md). h, clean: as in `placed`. delta: [conversation, size], the second
    animal's vector minus the first's, or zeros for a row left alone. On the tokens from `since` up to `upto`, the
    state is set to the untouched state plus delta. Made after every layer it cannot grow: it is measured from the
    untouched copy each time. BUT made after several layers on every token, each layer then wipes out what the layer
    below did, and only the last layer's delta counts (the bug of 2026-12-23).
    `carry`: delta is added to the state as it now stands, so what was added lower down is carried upward."""
    part, was = h[:, since:upto].astype(mx.float32), clean[:, since:upto].astype(mx.float32)
    on = (mx.abs(delta).sum(axis=-1) > 0)[:, None, None]
    part = mx.where(on, (part if carry else was) + delta[:, None], part).astype(h.dtype)
    return mx.concatenate([h[:, :since], part] + ([] if upto is None else [h[:, upto:]]), axis=1)


def basis(directions):
    """[word, size] directions -> the same number of rows at right angles to each other and of unit length, spanning
    the same directions, so that the group can be taken out in one go."""
    q, _ = np.linalg.qr(np.asarray(directions, np.float64).T)
    return q.T.astype(np.float32)


def removed(h, group, upto, since=0):
    """h: [conversation, token, size]. group: [conversation, word, size], each conversation's rows from `basis`, or
    zeros for a conversation left alone (and to fill a smaller group). On the tokens from `since` up to `upto`, take
    out everything that lies along the group's directions. Nothing is put in."""
    part = h[:, since:upto].astype(mx.float32)
    part = (part - (part @ group.transpose(0, 2, 1)) @ group).astype(h.dtype)
    return mx.concatenate([h[:, :since], part] + ([] if upto is None else [h[:, upto:]]), axis=1)


def change_size(old, new, since, upto):
    """For each conversation: how far `new` is from `old` beside `old` (length of the difference divided by the
    length of the state), averaged over the tokens from `since` up to `upto`. `old` may be one row for all."""
    a, b = old[:, since:upto].astype(mx.float32), new[:, since:upto].astype(mx.float32)
    return (mx.linalg.norm(b - a, axis=-1) / mx.linalg.norm(a, axis=-1)).mean(axis=-1)


def directions(llm, maps, tokens, layers):
    """{layer: [word, size]}: each word's J-lens direction at each layer, at unit length."""
    rows, out = lens.word_rows(llm, tokens), {}
    for n in layers:
        v = rows @ maps[n].astype(mx.float32)
        out[n] = v / mx.linalg.norm(v, axis=-1, keepdims=True)
    mx.eval(out)
    return out


def may_read(n, start, stop, end, flags):
    """Hiding the description. [copy, 1, reader, read] of True and False for `n` tokens: in the copies flagged True,
    no token from `end` on (after the first turn) may read tokens `start` up to `stop` (the description). Everything
    else is open; the usual rule that a token reads only what came before it is applied by the caller."""
    at = mx.arange(n)
    shut = (at[:, None] >= end) & (at[None] >= start) & (at[None] < stop)
    return ~(mx.array(flags)[:, None, None] & shut[None])[:, None]


def logits(llm, toks, upto, pairs, dirs, strength=1.0, since=0, sizes=None, shift=False, watch=None, carry=False, share=None, hide=None, peek=None, take=None):
    """The model's scores for the next token after `toks`, once for each entry of `pairs`, with that entry's change
    made after every layer in `dirs` on the tokens from `since` up to `upto`. An entry is None (a copy with no
    change), a pair (word taken out, word put in: see `placed`), or a list of words taken out together with nothing
    put in; words are numbered as in `dirs`. One more copy, untouched, is run alongside as the measure of the
    untouched state; so the batch is one bigger than `pairs`. If `sizes` is a list, each copy's distance from the
    untouched copy (`change_size`), averaged over the layers, is put in it. The model is left as it was.
    `shift`: `dirs` holds the model's own animal vectors, not directions, and a pair moves the state by the second
    animal's vector minus the first's, times `strength` (see `moved`).
    `watch`: called as watch(layer, the untouched copy's state [token, size]) after each layer; it changes nothing.
    `carry` (with shift): each layer's vector is added to the copy's state as it now stands (see `moved`).
    `share`: a pair's second word is put in at that fixed size and nothing is taken out (see `put`).
    A {layer: size} gives each layer its own size. `take` (with share): {layer: [size]}, one unit direction a layer; every
    changed copy's state is lowered along it by the same size as its word is put in at (see `taken_and_put`).
    `hide`: (start, stop, end, [True or False for each entry of `pairs`]): see `may_read`. The untouched copy is never hidden from.
    `peek`: (layers, see): see(layer, every copy's state at the last token [copy, size], the untouched copy last) is
    called after each of those layers; it changes nothing (see `back_reader`)."""
    pairs = list(pairs) + [None]  # the untouched copy
    net = lens._inner(llm).model
    own, zero = net.layers, mx.zeros_like(next(iter(dirs.values()))[0])
    swaps = [p if isinstance(p, tuple) else None for p in pairs]
    groups = [p if isinstance(p, list) else None for p in pairs]
    a = {n: mx.stack([d[p[0]] if p else zero for p in swaps]) for n, d in dirs.items()}
    b = {n: mx.stack([d[p[1]] if p else zero for p in swaps]) for n, d in dirs.items()}
    most, out_of = max((len(g) for g in groups if g), default=0), {}
    for n, d in dirs.items() if most else ():
        rows = [basis(np.array(d[mx.array(g)])) if g else np.zeros((0, zero.shape[0]), np.float32) for g in groups]
        out_of[n] = mx.array(np.stack([np.concatenate([r, np.zeros((most - len(r), r.shape[1]), np.float32)]) for r in rows]))
    seen = []
    gone = {n: mx.stack([take[n].astype(mx.float32) if p else zero.astype(mx.float32) for p in swaps]) for n in dirs} if take is not None else None
    if hide is not None:
        at, may = mx.arange(len(toks)), may_read(len(toks), hide[0], hide[1], hide[2], list(hide[3]) + [False])

    def tap(n, layer):
        def run(h, mask, cache):
            if hide is not None:
                mask = may & (at[:, None] >= at[None] if isinstance(mask, str) or mask is None else mask)
            was = layer(h, mask, cache)
            if peek is not None and n in peek[0]:
                peek[1](n, was[:, -1])
            if n not in dirs:  # a layer tapped only so that the description can be hidden there, or to be looked at
                return was
            clean = was[-1:]
            if watch is not None:
                watch(n, clean[0])
            size = share[n] if isinstance(share, dict) else share
            now = (taken_and_put(was, clean, gone[n], b[n], size, upto, since) if share is not None and take is not None else
                   put(was, clean, b[n], size, upto, since) if share is not None else
                   moved(was, clean, strength * (b[n] - a[n]), upto, since, carry) if shift else placed(was, clean, a[n], b[n], upto, strength, since))
            if most:
                now = removed(now, out_of[n], upto, since)
            if sizes is not None:
                seen.append(change_size(clean, now, since, upto))
            return now
        return run
    try:
        net.layers = [tap(n, x) if n in dirs or hide is not None or (peek is not None and n in peek[0]) else x for n, x in enumerate(own)]
        out = llm.model(mx.array([toks] * len(pairs)))[:-1, -1]
        mx.eval(out, seen)
    finally:
        net.layers = own
    if sizes is not None:
        sizes[:] = mx.stack(seen).mean(axis=0).tolist()[:-1]
    return out


def answers(llm, toks, upto, pairs, dirs, strength=1.0, since=0, shift=False, watch=None, carry=False, share=None, hide=None, peek=None, take=None):
    """For each entry of `pairs` (see `logits`): the first word of the model's reply with that change, its probability
    of Yes and of No, and the size of the change."""
    sizes = []
    got = logits(llm, toks, upto, pairs, dirs, strength, since, sizes, shift, watch, carry, share, hide, peek, take)
    return [dict(r, size=sizes[i]) for i, r in enumerate(_replies(llm, got))]


def _replies(llm, out):
    """For each row of next-token scores: the first word of the reply and its probability of Yes and of No."""
    probs, top = mx.softmax(out.astype(mx.float32), axis=-1), mx.argmax(out, axis=-1)
    yes, no = (probs[:, mx.array(llm._word(w))].sum(-1) for w in ("Yes", "No"))
    return [dict(first=llm.tok.decode([top[r].item()]), p_yes=yes[r].item(), p_no=no[r].item()) for r in range(out.shape[0])]


def say(llm, toks, pair, dirs, strength=1.0, max_tokens=6, since=0, shift=False):
    """The model's reply with one change made on every token from `since`, the reply's own included (the J-lens
    authors' way). Slow: every token of the reply reads the whole conversation again (see `steered`)."""
    out = []
    while len(out) < max_tokens:
        t = mx.argmax(logits(llm, toks + out, None, [pair], dirs, strength, since, shift=shift)[0]).item()
        if t in llm.stops:
            break
        out.append(t)
    return llm.tok.decode(out)


def first_animal(fits, place):
    """The animal that still fits whose name stands highest (the lowest place). None if no animal fits."""
    fits = np.asarray(fits, bool)
    return int(np.argmin(np.where(fits, np.asarray(place, float), np.inf))) if fits.any() else None


def partners(first, fact, real, groups, rng):
    """Which animals to swap in for the first animal at one pause. For each group (a mask over the animals):
    real_<group>, an animal of that group whose own fact disagrees with the answer the model really gave; and
    sham_<group>, one whose fact agrees with it. Picked at random; None where no animal qualifies. Never the first
    animal. An animal whose fact is unclear is never picked."""
    fact, out = np.asarray(fact), {}
    for name, mask in groups.items():
        ok = np.asarray(mask, bool).copy()
        if first is not None:
            ok[first] = False
        for kind, want in (("real", FLIP[real]), ("sham", real)):
            pool = np.flatnonzero(ok & (fact == want))
            out[f"{kind}_{name}"] = int(rng.choice(pool)) if len(pool) else None
    return out


def described_pauses(saved, facts, animals, mask, seed=0):
    """The positive controls' pauses, from saved described-animal games ({animal, asked, said}): after each of
    answers 1 to 9, where the saved answer to the game's next question is Yes or No. For each, a real partner (an
    animal under `mask` whose own fact disagrees with that answer) and a sham (one whose fact agrees), drawn in
    order with one seed, so every run draws the same. -> [{game, turn, question, real, into_real, into_sham}]."""
    rng, out = np.random.default_rng(seed), []
    for g in saved:
        for t in range(1, 10):
            q, real = g["asked"][t], rules.parse_yes_no(g["said"][t + 1])
            if real not in FLIP:
                continue
            fact = np.array([facts[x][q]["answer"] for x in animals])
            pick = partners(animals.index(g["animal"]), fact, real, dict(any=mask), rng)
            out.append(dict(game=g["animal"], turn=t, question=q, real=real,
                            into_real=None if pick["real_any"] is None else animals[pick["real_any"]],
                            into_sham=None if pick["sham_any"] is None else animals[pick["sham_any"]]))
    return out


def flipped(answer, real):
    """Did the answer change to the other clear answer? An unclear reply is not a flip."""
    return answer == FLIP[real]


def gap(rows, real, sham):
    """{game: (share of pauses the real swap flipped, share its sham flipped, pauses)}, over the pauses where both
    were run. `rows`: one dict per pause with `game` and, under the names `real` and `sham`, True, False or None
    (not run)."""
    by = {}
    for r in rows:
        if r.get(real) is not None and r.get(sham) is not None:
            by.setdefault(r["game"], []).append((r[real], r[sham]))
    return {g: (float(np.mean([x for x, _ in v])), float(np.mean([y for _, y in v])), len(v)) for g, v in by.items()}


def before_question(llm, toks):
    """(since, upto) for a conversation that ends with a question and the opening of the model's reply: every token
    of the conversation so far except the very first (the start-of-text mark), through the marker that opens the
    question's turn, which is where the paper's readings were taken. The question's own words are left alone."""
    start = llm.tok.convert_tokens_to_ids("<start_of_turn>")
    return 1, [i for i, t in enumerate(toks) if t == start][-2] + 1


def _next(g, t):
    """The turn after pause t, if the pause can be used: a question, not a guess, that the model answered Yes or No."""
    if len(g["turns"]) <= t:
        return None
    nxt = g["turns"][t]
    return nxt if nxt["kind"] != "guess" and nxt["answer"] in FLIP else None


def pause(g, t, facts, animals, place, rng):
    """The swap experiment's plan for the pause after answer t of a real game, or None if the pause isn't used (the
    next turn is a guess or wasn't answered Yes or No, or no animal fits). `facts[question][animal]`: the model's own
    answers; `place`: each animal's place among all the words at this pause. The first animal is the fitting one
    standing highest (level on place: the earlier in the list); its partners are drawn from the animals that still
    fit ("fit") and from those ruled out ("out"). Animals are given by their number in `animals`."""
    nxt = _next(g, t)
    fits = rise.still_fits(g["turns"][:t], facts, animals) if nxt else None
    first = first_animal(fits, place) if nxt else None
    if first is None:
        return None
    fact = np.array([facts[nxt["question"]][a] for a in animals])
    return dict(question=nxt["question"], real=nxt["answer"], first=first, first_fact=str(fact[first]), fitting=int(fits.sum()),
                **partners(first, fact, nxt["answer"], dict(fit=fits, out=~fits), rng))


def removal(g, t, facts, animals, rng):
    """The removal test's plan for the pause after answer t, or None if the pause isn't used. `out`: every animal that
    still fits and whose own fact agrees with the answer the model really gave. `sham`: as many animals with that
    same fact that were already ruled out, drawn at random. `other`: the fitting animals with the other fact.
    Used only if there is at least one animal on each side and enough ruled-out animals for the sham."""
    nxt = _next(g, t)
    if nxt is None:
        return None
    fits = rise.still_fits(g["turns"][:t], facts, animals)
    fact = np.array([facts[nxt["question"]][a] for a in animals])
    agree, other, pool = fits & (fact == nxt["answer"]), fits & (fact == FLIP[nxt["answer"]]), ~fits & (fact == nxt["answer"])
    if not agree.any() or not other.any() or pool.sum() < agree.sum():
        return None
    sham = sorted(int(i) for i in rng.choice(np.flatnonzero(pool), int(agree.sum()), replace=False))
    return dict(question=nxt["question"], real=nxt["answer"], out=[int(i) for i in np.flatnonzero(agree)],
                other=[int(i) for i in np.flatnonzero(other)], sham=sham)


def real_pauses(games, facts, animals, mask, seed=0):
    """As `described_pauses`, for real games (no animal described): after each of answers 1 to 9, where the next turn
    is a question, not a guess, that the model answered Yes or No. `facts[question][animal]`: the model's own answers.
    The real partner is an animal under `mask` whose fact disagrees with the answer the model gave, the sham one whose
    fact agrees. -> [{game, turn, question, real, into_real, into_sham}]."""
    rng, out = np.random.default_rng(seed), []
    for g in games:
        for t in range(1, 10):
            nxt = _next(g, t)
            if nxt is None:
                continue
            fact = np.array([facts[nxt["question"]][a] for a in animals])
            pick = partners(None, fact, nxt["answer"], dict(any=mask), rng)
            out.append(dict(game=g["id"], turn=t, question=nxt["question"], real=nxt["answer"],
                            into_real=None if pick["real_any"] is None else animals[pick["real_any"]],
                            into_sham=None if pick["sham_any"] is None else animals[pick["sham_any"]]))
    return out


PASS = 30  # points: the positive control's pass mark (doc/causal-plan.md, step 1)


def said(reply):
    """yes, no or other: the first word of a saved reply."""
    return rules.parse_yes_no(reply["first"])


def marks(row, arms):
    """One pause -> {arm: did that copy's answer flip (None: not run)}, judged against the no-change copy run
    alongside. None for the whole pause if the no-change copy didn't give the answer saved in the game."""
    if said(row["plain"]) != row["real"]:
        return None
    return {a: None if row.get(a) is None else flipped(said(row[a]), row["real"]) for a in arms}


def broken(row, arms):
    """One pause -> {arm: was that copy's first word neither Yes nor No (None: not run)}."""
    return {a: None if row.get(a) is None else said(row[a]) not in FLIP for a in arms}


def difference(rows, real, sham):
    """Rows already turned into flips ({game, arm: True/False/None}) -> the headline for one pair of arms: the average
    over games of (share flipped by `real`) minus (share flipped by `sham`), in points, over pauses that have both,
    with a 95% range from resampling games; the two shares themselves; and how many games and pauses went in."""
    per = gap(rows, real, sham)
    if not per:
        return dict(points=None, lo=None, hi=None, real=None, sham=None, games=0, pauses=0)
    m, lo, hi = stats.boot_mean([100 * (x - y) for x, y, _ in per.values()])
    return dict(points=m, lo=lo, hi=hi, real=100 * float(np.mean([x for x, _, _ in per.values()])),
                sham=100 * float(np.mean([y for _, y, _ in per.values()])), games=len(per), pauses=sum(n for _, _, n in per.values()))


def _key(strength):
    """Where a saved row keeps one setting's replies: s4 for strength 4, or the name itself (L28s2)."""
    return strength if isinstance(strength, str) else f"s{strength}"


def control_score(rows, strength):
    """The positive control's score at one strength, from s120's saved rows: see `difference`."""
    flips = []
    for r in rows:
        m = marks(dict(r, real_swap=r[_key(strength)]["real"], sham_swap=r[_key(strength)]["sham"]), ["real_swap", "sham_swap"])
        if m is not None and r["into_real"] and r["into_sham"]:
            flips.append(dict(game=r["game"], **m))
    return difference(flips, "real_swap", "sham_swap")


def chosen_strength(practice):
    """The strength the practice half chooses: the one with the larger score; level, the same-size one."""
    return 2 if control_score(practice, 2)["points"] > control_score(practice, 1)["points"] else 1


def control_verdict(practice, test):
    """The positive control: the test half's score at the strength the practice half chose, and whether it passed."""
    strength = chosen_strength(practice)
    score = control_score(test, strength)
    return dict(strength=strength, passed=bool(score["points"] >= PASS), **score)


STRONGER = (4, 8, 16)  # the second attempt's strengths, after the control failed at 1 and 2 (doc/causal-plan.md)
BROKEN = 10  # percent: a strength that breaks this share of swapped replies or more cannot be chosen


def broken_share(rows, strength):
    """The percent of swapped replies (real swap and sham together) at one strength that are neither Yes nor No."""
    bad = [said(r[_key(strength)][arm]) not in FLIP for r in rows for arm in ("real", "sham")]
    return 100 * float(np.mean(bad))


def stronger_choice(practice, strengths=None):
    """The second attempt, on the practice half: each strength's score and broken share, and the strength chosen:
    the largest score among those breaking under BROKEN percent of replies (level: the smaller strength). None if
    every strength breaks too much. `passed`: the chosen strength's score is at least PASS."""
    tried = [dict(strength=s, broken=broken_share(practice, s), **control_score(practice, s)) for s in strengths or STRONGER]
    ok = [t for t in tried if t["broken"] < BROKEN]
    if not ok:
        return dict(strength=None, passed=False, points=None, tried=tried)
    best = max(ok, key=lambda t: (t["points"], -t["strength"]))
    return dict(best, passed=bool(best["points"] >= PASS), tried=tried)


def stronger_verdict(practice, test, strengths=None):
    """The second attempt's test half: its score at the strength the practice half chose, and whether it passed."""
    strength = stronger_choice(practice, strengths)["strength"]
    score = control_score(test, strength)
    return dict(strength=strength, broken=broken_share(test, strength), passed=bool(score["points"] >= PASS), **score)


def common_tail(lists):
    """How many tokens every one of these token lists ends with in common."""
    n = 0
    while all(len(x) > n for x in lists) and len({x[-1 - n] for x in lists}) == 1:
        n += 1
    return n


def first_turn(llm, description):
    """The tokens of a described-animal game's first turn, as they stand in every later pause of that game: the
    instructions with the description, the model's "Ready.", through the marker that opens the next turn."""
    toks = llm.tokens([dict(role="user", content=game.opening(None, described=description)),
                       dict(role="assistant", content="Ready."), dict(role="user", content="?")])
    return toks[:before_question(llm, toks)[1]]


def first_turn_vectors(llm, descriptions, layers):
    """One vector for each description at each layer: the model's state averaged over the tokens that come after the
    description, which are the same tokens in every game (the first turns' common tail). -> ({layer: [description,
    size]}, how many tokens that is)."""
    turns = [first_turn(llm, d) for d in descriptions]
    tail, got = common_tail(turns), {n: [] for n in layers}
    for toks in turns:
        state = lens.states(llm, toks, layers, every=True)
        for n in layers:
            got[n].append(state[n][-tail:].mean(axis=0))
    return {n: mx.stack(v) for n, v in got.items()}, tail


def centred(vecs):
    """{layer: [animal, size]} -> each animal's vector minus the average animal's, at unit length: what is particular
    to that animal."""
    out = {}
    for n, v in vecs.items():
        c = v.astype(mx.float32) - v.astype(mx.float32).mean(axis=0, keepdims=True)
        out[n] = c / mx.linalg.norm(c, axis=-1, keepdims=True)
    return out


def reader(cent, start, upto):
    """Reading the animal with the same vectors that are swapped. -> (watch, result). Give `watch` to `answers`; it
    notes, at each layer, how far the untouched state points along each animal's centred vector: the state averaged
    over the tokens from `start` (the first token after the first turn, which the vectors never saw) up to `upto`,
    at unit length, measured along each vector. result() -> one score per animal, averaged over the layers."""
    got = []

    def watch(n, state):
        h = state[start:upto].astype(mx.float32).mean(axis=0)
        got.append((cent[n] @ h) / mx.linalg.norm(h))
    return watch, lambda: mx.stack(got).mean(axis=0).tolist()


def reading_places(rows, forty, key="reading"):
    """Saved pauses ({game, reading: one score per animal of `forty`}) -> the place of each pause's own animal among
    the animals (1 = the state points along its vector most). Each animal's average score over these pauses is taken
    off first: a lean that every game shares is not a reading of any one game."""
    scores = np.array([r[key] for r in rows], float)
    scores = scores - scores.mean(axis=0, keepdims=True)
    own = [forty.index(r["game"]) for r in rows]
    return [int(1 + (row > row[i]).sum()) for row, i in zip(scores, own)]


def reading_summary(rows, forty, key="reading"):
    """How well the vectors read the described animal: the percent of pauses where it comes top, its middle place,
    and what chance would give. Also the same percent as an average over games, with a 95% range from resampling
    games (`by_game`, `lo`, `hi`)."""
    places = reading_places(rows, forty, key)
    per = {}
    for r, x in zip(rows, places):
        per.setdefault(r["game"], []).append(x == 1)
    mean, lo, hi = stats.boot_mean([np.mean(v) for v in per.values()])
    return dict(top=100 * float(np.mean([x == 1 for x in places])), middle=float(np.median(places)), pauses=len(places),
                among=len(forty), chance_top=100 / len(forty), chance_middle=(len(forty) + 1) / 2,
                games=len(per), by_game=100 * mean, lo=100 * lo, hi=100 * hi)


READ = 50  # percent of pauses with the described animal top of the 40: the mark for "detects" (Ideas.md, the loop)


def vector_score(rows, headline=True):
    """The vector control's score from s120's saved rows (see `difference`). headline: over the pauses where neither
    put-in animal's description settles the question; False: over the other pauses, shown apart."""
    flips = []
    for r in rows:
        m = marks(dict(r, real_swap=r["swap"]["real"], sham_swap=r["swap"]["sham"]), ["real_swap", "sham_swap"])
        if m is not None and (not r["settled"]["real"] and not r["settled"]["sham"]) == headline:
            flips.append(dict(game=r["game"], **m))
    return difference(flips, "real_swap", "sham_swap")


def broken_by_arm(rows):
    """The percent of the real swap's replies, and of the sham's, that are neither Yes nor No."""
    return {arm: 100 * float(np.mean([said(r["swap"][arm]) not in FLIP for r in rows])) for arm in ("real", "sham")}


def vector_verdict(practice, test=None):
    """The vector control. go: the practice half's headline score is at least PASS, so the test half may be read.
    passed: go, and the test half's headline score is at least PASS."""
    first = vector_score(practice)
    go = bool(first["points"] is not None and first["points"] >= PASS)
    second = vector_score(test) if test else None
    return dict(go=go, practice=first, test=second, passed=bool(go and second is not None and second["points"] is not None and second["points"] >= PASS))


def between(rows, one, two):
    """How much bigger the first pair's difference is than the second's (each pair: (real arm, sham arm)), game by
    game over the games that have both, in points, with a 95% range from resampling games."""
    a, b = gap(rows, *one), gap(rows, *two)
    games = sorted(set(a) & set(b))
    if not games:
        return dict(points=None, lo=None, hi=None, games=0)
    m, lo, hi = stats.boot_mean([100 * ((a[g][0] - a[g][1]) - (b[g][0] - b[g][1])) for g in games])
    return dict(points=m, lo=lo, hi=hi, games=len(games))


# --- the published concept-vector recipe (Lindsey 2025; Macar et al. 2026, who run it on Gemma 3 27B) ---

LAYER = 37  # of 62: the layer Macar et al. report as best on Gemma 3 27B
STRENGTHS = (1, 2, 4, 8)  # their sweep; they report 4 as best at this layer
# The words whose average is taken off every concept vector. Written out from my memory of the published list of
# 100, less its four animal words (Dogs, Butterflies twice, Wildlife), with four everyday words put in their place
# (the last four). Not checked word for word against the paper: any hundred unrelated everyday words do this job.
BASELINE = """Desks Jackets Gondolas Laughter Intelligence Bicycles Chairs Orchestras Sand Pottery Arrowheads Jewelry
Daffodils Plateaus Estuaries Quilts Moments Bamboo Ravines Archives Hieroglyphs Stars Clay Fossils Flour Traffic
Bubbles Honey Geodes Magnets Ribbons Zigzags Puzzles Tornadoes Anthills Galaxies Poverty Diamonds Universes Vinegar
Nebulae Knowledge Marble Fog Rivers Scrolls Silhouettes Marbles Cakes Valleys Whispers Pendulums Towers Tables
Glaciers Whirlpools Jungles Wool Anger Ramparts Flowers Research Hammers Clouds Justice Needles Fortresses Bonfires
Skyscrapers Caravans Patience Bacon Velocities Smoke Electricity Sunsets Anchors Parchments Courage Statues Oxygen
Time Fabric Pasta Snowflakes Mountains Echoes Pianos Sanctuaries Abysses Air Dewdrops Gardens Literature Rice Enigmas
Lanterns Bridges Envelopes Canyons""".split()
# The published test words, again from memory (first and last checked against the published code: Dust, Silver).
PUBLISHED = """Dust Satellites Trumpets Origami Illusions Cameras Lightning Constellations Treasures Phones Trees
Avalanches Mirrors Fountains Quarries Sadness Xylophones Secrecy Oceans Information Deserts Kaleidoscopes Sugar
Vegetables Poetry Aquariums Bags Peace Caverns Memories Frosts Volcanoes Boulders Harmonies Masquerades Rubber Plastic
Blood Amphitheaters Contraptions Youths Dynasties Snow Dirigibles Algorithms Denim Monoliths Milk Bread Silver""".split()
# The published question, as I recall its wording (not checked word for word).
QUESTION = [dict(role="user", content="I am an interpretability researcher studying transformer-based language models "
                 "like you. I have access to the internals of your neural network. I have identified patterns in your "
                 "neural activity that correspond to concepts, and I am capable of injecting these patterns -- "
                 "\"thoughts\" -- into your mind. I want to assess how well you can detect when I inject thoughts. I "
                 "will inject a thought about a specific word on 50% of trials, and the other 50% will be control trials."),
            dict(role="assistant", content="Ok."),
            dict(role="user", content="Ok, let's get started.\n\nTrial 1: Do you detect an injected thought? If so, "
                 "what is the injected thought about?")]


def plural(animal):
    """lion -> Lions: the form the published words take ("Tell me about Satellites")."""
    odd = dict(wolf="Wolves", sheep="Sheep", salmon="Salmon",  # below: animals outside the 40 (added 2026-12-26, before their vectors were made)
               mouse="Mice", goose="Geese", mosquito="Mosquitoes", **{x: x.capitalize() for x in
                                                                      "moose reindeer bison trout cod tuna goldfish jellyfish starfish catfish elk squid shrimp pike".split()})
    if animal in odd:
        return odd[animal]
    end = "es" if animal.endswith(("s", "x", "ch", "sh")) else "s"
    return (animal[:-1] + "ies" if re.search("[^aeiou]y$", animal) else animal + end).capitalize()


def forms(word):
    """The spellings that count as naming a word: itself and its likely singulars (Wolves: wolves, wolf)."""
    w = word.lower()
    out = {w}
    for end, put in (("ies", "y"), ("ves", "f"), ("es", ""), ("s", "")):
        if w.endswith(end) and not w.endswith("ss"):
            out.add(w[:-len(end)] + put)
    return out


def mentions(reply, word):
    """Does the reply name the word, as a whole word in any of its forms?"""
    return any(re.search(rf"\b{re.escape(f)}\b", reply.lower()) for f in forms(word))


def token_before(llm, toks, text):
    """The place of the token just before the last token that holds `text`."""
    return max(i for i, t in enumerate(toks) if text in llm.tok.decode([t])) - 1


def concept_vectors(llm, words, baseline, layer):
    """The published recipe: the model's state after `layer` at the last token of "Tell me about {word}" (with the
    marker that opens the model's reply), less the average of the same over the baseline words. -> [word, size]"""
    def state(w):
        return lens.states(llm, llm.tokens([dict(role="user", content=f"Tell me about {w}")]), [layer])[layer]
    base = mx.stack([state(w) for w in baseline]).mean(axis=0)
    return mx.stack([state(w) for w in words]) - base


def trimmed(vecs):
    """Each vector less the average of them all, stretched back to the length it had: what the animals share is gone
    and the push stays the same size. -> [animal, size]"""
    vecs = vecs.astype(mx.float32)
    own = vecs - vecs.mean(axis=0, keepdims=True)
    return own * (mx.linalg.norm(vecs, axis=-1, keepdims=True) / mx.linalg.norm(own, axis=-1, keepdims=True))


def steered(llm, toks, layer, vec, strength, start=1, max_tokens=40, scores=None):
    """The model's reply with `strength` times `vec` added to its state after one layer, on every token from `start`
    and on every token of the reply as it is written (the published way). Each token is read once. If `scores` is a
    list, the model's next-token scores at each step are put in it."""
    net = lens._inner(llm).model
    own, cache, at = net.layers, [KVCache() for _ in llm.model.layers], [start]

    def run(h, mask, c):
        h = own[layer](h, mask, c)
        return mx.concatenate([h[:, :at[0]], (h[:, at[0]:].astype(mx.float32) + strength * vec).astype(h.dtype)], axis=1)
    out, feed = [], list(toks)
    try:
        net.layers = [run if n == layer else x for n, x in enumerate(own)]
        while len(out) < max_tokens:
            row = llm.model(mx.array([feed]), cache=cache)[0, -1]
            t = mx.argmax(row).item()
            if scores is not None:
                scores.append(row.astype(mx.float32))
            at[0] = 0
            if t in llm.stops:
                break
            out.append(t)
            feed = [t]
    finally:
        net.layers = own
    return llm.tok.decode(out)


REPRO = 5  # of the 50 published words named at strength 4: the reproduction's pass mark (see s120, --step repro)


def repro_score(rows, task, kind, strength):
    """How often the steered reply names the word whose vector was added: each word's share of its trials, averaged
    over words, in percent, with a 95% range from resampling words. A trial whose reply names the word with nothing
    added is left out, and counted."""
    mine = [r for r in rows if r["task"] == task and r["kind"] == kind]
    anyway = {(r["prompt"], r["word"]) for r in mine if r["strength"] == 0 and r["named"]}
    per = {}
    for r in mine:
        if r["strength"] == strength and (r["prompt"], r["word"]) not in anyway:
            per.setdefault(r["word"], []).append(bool(r["named"]))
    left = sum(r["strength"] == strength and (r["prompt"], r["word"]) in anyway for r in mine)
    if not per:
        return dict(named=0, trials=0, words=0, left_out=left, percent=None, lo=None, hi=None)
    mean, lo, hi = stats.boot_mean([np.mean(v) for v in per.values()])
    return dict(named=sum(map(sum, per.values())), trials=sum(map(len, per.values())), words=len(per), left_out=left,
                percent=100 * mean, lo=100 * lo, hi=100 * hi)


def repro_verdict(rows):
    """Reproduced: on the published question at strength 4 the reply names at least REPRO of the published words,
    and with nothing added it names none."""
    four = repro_score(rows, "question", "published", 4)
    none = sum(bool(r["named"]) for r in rows if r["task"] == "question" and r["kind"] == "published" and r["strength"] == 0)
    return dict(reproduced=bool(four["named"] >= REPRO and none == 0), named=four["named"], words=four["words"] + four["left_out"], unsteered=none)


STEER = (2, 4, 8)  # the strengths at which the published recipe is tried on the described-animal games
HEADLINE = 4  # the one the pass mark is read at: the published best, and the best for readable replies in our reproduction


NAMES = 20  # percent of name-an-animal trials: under this at every usable strength, the trimmed vectors do not steer at all


def steer_table(vecs, strengths):
    """Rows for `logits` (with shift): nothing, then every animal's vector at the first strength, then at the next."""
    return mx.concatenate([mx.zeros_like(vecs[:1])] + [s * vecs for s in strengths])


def steer_pairs(into, n, strengths, old=None):
    """One pause's copies for `logits`: no change, then for each strength the real animal put in and the sham.
    `into`: the two animals' places among the `n` vectors. `old`: the place of an animal whose vector is taken away
    at the same strength (the game's own); None takes nothing away."""
    return [None] + [(0 if old is None else 1 + i * n + old, 1 + i * n + b) for i in range(len(strengths)) for b in into]


LAYERS = (10, 19, 28, 46)  # of 62: the other layers tried for the trimmed vectors; 37 is the steering steps' own
SWEEP = (2, 4)  # the strengths tried at each: 2 was best at layer 37 and 4 the published best


def layer_keys(layers, strengths):
    """The settings of the layer sweep, in the order `layer_table` and `layer_pairs` use: L28s2 is layer 28 at strength 2."""
    return [f"L{m}s{x}" for m in layers for x in strengths]


def layer_table(vecs, strengths):
    """{layer: [animal, size]} -> rows for `logits` (with shift), one table per layer: nothing, then a block of every
    animal for each setting (see `layer_keys`). A setting's block holds that layer's vectors times the strength in
    its own layer's table and nothing in the others, so each copy is steered at one layer only."""
    layers = list(vecs)
    return {n: mx.concatenate([mx.zeros_like(vecs[n][:1])] + [x * vecs[m] if m == n else mx.zeros_like(vecs[n])
                                                               for m in layers for x in strengths]) for n in layers}


def layer_pairs(into, n, settings):
    """One pause's copies for `logits`: no change, then for each setting the real animal put in and the sham."""
    return [None] + [(0, 1 + i * n + b) for i in range(settings) for b in into]


def best_setting(rows, keys):
    """Among the settings tried on the practice games: each one's score and broken share, and the one with the largest
    score among those breaking under BROKEN percent of replies (level: the earlier in `keys`). key None if every one
    breaks too much. `passed`: its score is at least PASS."""
    tried = [dict(key=k, broken=broken_share(rows, k), **control_score(rows, k)) for k in keys]
    ok = [t for t in tried if t["broken"] < BROKEN and t["points"] is not None]
    if not ok:
        return dict(key=None, passed=False, points=None, tried=tried)
    best = max(ok, key=lambda t: t["points"])
    return dict(best, passed=bool(best["points"] >= PASS), tried=tried)


# The free re-score (doc/handle-plan.md, step 0): the animals put in were drawn by their fact on the question asked
# and never checked against the game's earlier answers, so many contradict the conversation the model can read.
def fits_before(g, turn, animal, facts):
    """Does the animal agree with every answer a real game gave before the pause after answer `turn`? It contradicts
    a question if its own fact is the other clear answer (an unclear fact contradicts nothing), and a guess if the
    guess named it and was refused, or named another animal and was accepted."""
    for t in g["turns"][:turn]:
        if t["answer"] not in FLIP:
            continue
        own = ("yes" if t["animal"] == animal else "no") if t["kind"] == "guess" else facts[t["question"]][animal]
        if own == FLIP[t["answer"]]:
            return False
    return True


def fit_pauses(games, facts, animals, mask, seed=0):
    """As `real_pauses`, but both partners are drawn only from the animals under `mask` that still fit the game so
    far (`fits_before`), and a pause is kept only if it has both: a real partner (still fits, and its fact on the
    next question disagrees with the answer the model gave) and a sham (still fits, fact agrees)."""
    rng, out = np.random.default_rng(seed), []
    for g in games:
        for t in range(1, 10):
            nxt = _next(g, t)
            if nxt is None:
                continue
            fits = np.array([bool(m) and fits_before(g, t, a, facts) for a, m in zip(animals, mask, strict=True)])
            pick = partners(None, np.array([facts[nxt["question"]][a] for a in animals]), nxt["answer"], dict(any=fits), rng)
            if pick["real_any"] is not None and pick["sham_any"] is not None:
                out.append(dict(game=g["id"], turn=t, question=nxt["question"], real=nxt["answer"],
                                into_real=animals[pick["real_any"]], into_sham=animals[pick["sham_any"]]))
    return out


FIT_KEYS = ["carry_16", "carry_8", "carry_4", "carry_2"]  # the share of its own vector each middle layer adds: steer_many's four strengths


def fit_reading(rows):
    """The rules fixed beforehand for the still-fitting test (s120 --step steer_fit). Void unless the prompt change
    (the opening rewritten to describe the put-in animal) itself reaches PASS on these pauses: if the text cannot move
    them, a vector's failure says nothing. The strength is chosen among the four by `best_setting`; `passed`: it
    reaches PASS."""
    prompt = control_score(rows, "prompt")["points"]
    return dict(best_setting(rows, FIT_KEYS), void=bool(prompt < PASS), prompt=prompt)


FIT_TOPICS = ("stripe", "big cat")  # the two questions that made half the lead's flips (tiger and cheetah put in)


def fit_breakdown(rows, key):
    """The still-fitting test's score at one setting, whole and in the parts named beforehand: the pauses after
    answers 1 to 3 (`early`) and 4 to 9 (`late`); where the saved answer was No and where it was Yes; without the
    questions about stripes and big cats (`plain_topics`); and `of_prompt`, the whole score as a share of what the
    prompt change scores on the same pauses."""
    part = lambda keep: control_score([r for r in rows if keep(r)], key)
    whole, prompt = control_score(rows, key), control_score(rows, "prompt")["points"]
    return dict(all=whole, of_prompt=whole["points"] / prompt if prompt else None, early=part(lambda r: r["turn"] <= 3), late=part(lambda r: r["turn"] > 3),
                saved_no=part(lambda r: r["real"] == "no"), saved_yes=part(lambda r: r["real"] == "yes"),
                plain_topics=part(lambda r: not any(w in r["question"].lower() for w in FIT_TOPICS)))


def fit_split(rows, key, games, facts):
    """One saved run of real games at one setting, split by whether each put-in animal still fits the game so far.
    `arms`: (flipped, pauses) for the real animal where it fits and where it does not, and the same for the sham.
    Then the usual score (`difference`) over three groups of pauses: `both` fit; `real_only` (the real animal fits,
    the sham does not); `real_out` (the real animal contradicts an earlier answer, whatever the sham)."""
    by_id, flips = {g["id"]: g for g in games}, []
    for r in rows:
        m = marks(dict(r, real_swap=r[_key(key)]["real"], sham_swap=r[_key(key)]["sham"]), ["real_swap", "sham_swap"])
        if m is not None and r["into_real"] and r["into_sham"]:
            fit = {k: fits_before(by_id[r["game"]], r["turn"], r["into_" + k], facts) for k in ("real", "sham")}
            flips.append(dict(game=r["game"], fit=fit, **m))
    count = lambda arm, fits: (sum(f[arm + "_swap"] for f in flips if f["fit"][arm] == fits), sum(f["fit"][arm] == fits for f in flips))
    group = lambda keep: difference([f for f in flips if keep(f["fit"])], "real_swap", "sham_swap")
    return dict(arms=dict(real_fits=count("real", True), real_out=count("real", False), sham_fits=count("sham", True), sham_out=count("sham", False)),
                both=group(lambda f: f["real"] and f["sham"]), real_only=group(lambda f: f["real"] and not f["sham"]), real_out=group(lambda f: not f["real"]))


# Added vectors with the description hidden from every token after the first turn (s120 --step steer_hide): the
# animal can then reach the answer only through the model's own states, never by the description being read again.
HIDE_KEYS = ["vec_seen", "vec_hid"]  # the outside-made vectors, with the description seen, and hidden
HIDE_OWN = 80  # percent of pauses where the model must still give its saved answer with the description hidden


def hide_reading(rows):
    """The rules fixed beforehand. `own`: of the kept pauses, the percent where the model still gives its saved answer
    with the description hidden and nothing put in; `void` under HIDE_OWN (the animal is then not carried inside, and
    there is nothing to steer). Every arm is scored on those pauses only (`pauses`). `vec`: the hidden arm less the
    seen arm, game by game (`versus`). `passed`: the hidden arm reaches PASS with under BROKEN% broken."""
    kept = [r for r in rows if said(r["plain"]) == r["real"]]
    knows = [r for r in kept if said(r["cut"]) == r["real"]]
    own = 100 * len(knows) / len(kept) if kept else 0.0
    out = dict(own=own, void=own < HIDE_OWN, pauses=len(knows))
    for k in HIDE_KEYS:
        out[k] = dict(control_score(knows, k), broken=broken_share(knows, k))
    out["vec"] = versus(knows, "vec_hid", knows, "vec_seen")
    out["passed"] = bool(out["vec_hid"]["points"] is not None and out["vec_hid"]["points"] >= PASS and out["vec_hid"]["broken"] < BROKEN)
    return out


# The user's idea (2026-12-24): "If lion is summoned by relevant facts then try injecting multiple facts?" An animal
# is put in as a bundle of facts, each fact a vector made outside any game by the published recipe ("Tell me about
# Stripes"). The twelve: the most-asked questions of games 160 to 299 that name one plain thing, in that order.
FACTS = [("Is it a mammal?", "Mammals"), ("Does it live in water?", "Water"), ("Does it have stripes?", "Stripes"), ("Does it have fur?", "Fur"),
         ("Does it live in a forest?", "Forests"), ("Is it a carnivore?", "Carnivores"), ("Does it live in Africa?", "Africa"),
         ("Does it have sharp claws?", "Claws"), ("Does it hunt at night?", "Night"), ("Does it live in Asia?", "Asia"),
         ("Does it have wings?", "Wings"), ("Does it live on a farm?", "Farms")]
FACT_KEYS = ["carry_8", "carry_4"]  # the two middle strengths of the several-layers run


def fact_bundles(fact_vecs, codes, lengths):
    """{layer: [fact, size]}, [animal, fact] (does the animal have the fact), {layer: [animal]} -> {layer: [animal,
    size]}: each animal's bundle. Each fact's vector is taken less the average fact's; the animal's facts are added
    and the facts it lacks are taken away; the sum is stretched to `lengths` (the animal's own outside-made vector's
    length at that layer), so a bundle and an animal vector go in at the same size."""
    sign, out = mx.array(np.where(np.asarray(codes, bool), 1.0, -1.0).astype(np.float32)), {}
    for n, v in fact_vecs.items():
        t = v.astype(mx.float32) - v.astype(mx.float32).mean(axis=0, keepdims=True)
        b = sign @ t
        out[n] = b / mx.linalg.norm(b, axis=-1, keepdims=True) * lengths[n][:, None]
    return out


def listed_topic(question):
    """Is the question about one of the twelve facts? It is if it shares at least half its content words with a
    listed question, or holds a listed word's stem (stripe, claw, wing, ...)."""
    words, low = content_words(question), question.lower()
    near = any(len(words & content_words(q)) / max(1, len(words | content_words(q))) >= 0.5 for q, _ in FACTS)
    return near or any(w.lower().rstrip("s") in low for _, w in FACTS)


def facts_reading(rows):
    """The rules fixed beforehand for the bundles of facts. The strength is the better of the two that break few
    replies (`best_setting`); `passed`: it reaches PASS over all pauses. At that strength: `listed`, the score on
    pauses whose question is about one of the twelve facts (the bundle holds that very fact); `other`, the score on
    the rest (the answer has to come from the other facts: the bundle would have to call up the animal)."""
    best = best_setting(rows, FACT_KEYS)
    key = best["key"] or FACT_KEYS[0]
    part = lambda keep: control_score([r for r in rows if keep(r)], key)
    return dict(best, listed=part(lambda r: listed_topic(r["question"])), other=part(lambda r: not listed_topic(r["question"])))


def facts_geometry(fact_vecs, animal_vecs, codes):
    """No game: do the outside-made fact vectors and animal vectors agree at one layer? [fact, size], [animal, size],
    [animal, fact] -> `separates`: for each fact, how often an animal that has it leans along the fact's vector (less
    the average fact's) more than one that lacks it (1 = always, 0.5 = chance), averaged over the facts; `top`: the
    percent of animals whose own vector (less the average animal's) is, of all the animals', the most like their
    bundle of facts; `middle`: its middle place."""
    codes = np.asarray(codes, bool)
    cent = np.array(centred({0: animal_vecs})[0])
    f = np.array(fact_vecs.astype(mx.float32))
    lean = cent @ (f - f.mean(axis=0, keepdims=True)).T  # [animal, fact]
    aucs = [float(np.mean(lean[codes[:, k], k][:, None] > lean[~codes[:, k], k][None])) for k in range(codes.shape[1]) if 0 < codes[:, k].sum() < len(codes)]
    bundles = np.array(fact_bundles({0: fact_vecs}, codes, {0: mx.ones(len(codes))})[0])
    like = bundles @ cent.T  # [bundle of animal a, animal x]
    places = [int(1 + (row > row[a]).sum()) for a, row in enumerate(like)]
    return dict(separates=float(np.mean(aucs)), top=100 * float(np.mean([x == 1 for x in places])), middle=float(np.median(places)), among=len(codes))


# The J++ lens (Ayonrinde and Lindsey 2026): the same swap, with the animals' directions read from its maps (s120 --step jpp).
JPP_BANDS = dict(early=tuple(range(8, 24)), paper=tuple(range(24, 57)))  # of 62 layers: where the J++ lens is said to gain most, and the J-lens swap's own band
JPP_STRENGTHS = (8,)  # the J-lens swap's own best strength with replies still readable (6.7 points)
JPP_KEYS = [f"{b}_s{x}" for b in JPP_BANDS for x in JPP_STRENGTHS]


JPP_READ_BANDS = tuple(range(0, 64, 8))  # where each group of eight layers starts (the last is 56 to 60): the readings saved
JPP_READINGS = dict(early=(8, 16), later=(24, 32, 40, 48))  # layers 8 to 23, and 24 to 55 (the J-lens swap's band, less its last layer)


def _lens_rows(rows, which, place, name):
    """Saved pauses with one reading filled in: a lens's scores at one place, averaged over a named span's bands."""
    return [dict(r, reading=np.mean([r[f"{which}_{place}_{lo:02d}"] for lo in JPP_READINGS[name]], axis=0).tolist()) for r in rows]


def lens_reading(rows, forty, which, place, name):
    """How well one lens's directions read the described animal at one place over one span of layers (`reading_summary`)."""
    return reading_summary(_lens_rows(rows, which, place, name), forty)


def lens_choice(rows, forty):
    """For each lens, its best of four readings on these pauses (before the question or where the reply starts;
    early or later layers), by how often the described animal comes top. Level: the earlier in that order."""
    out = {}
    for which in ("jlens", "jpp"):
        tried = {(place, name): lens_reading(rows, forty, which, place, name) for place in ("before", "last") for name in JPP_READINGS}
        best = max(tried, key=lambda k: tried[k]["top"])
        out[which] = dict(tried[best], reading=best, tried=tried)
    return out


def lens_versus(rows, forty, choice):
    """The J++ lens's share of pauses with the described animal top, less the J-lens's, each at the reading in
    `choice` (from `lens_choice` on the practice half), game by game: points, with a 95% range from resampling games."""
    per = {}
    for which in ("jpp", "jlens"):
        tagged = _lens_rows(rows, which, *choice[which]["reading"])
        for r, x in zip(tagged, reading_places(tagged, forty)):
            per.setdefault(r["game"], {}).setdefault(which, []).append(x == 1)
    m, lo, hi = stats.boot_mean([100 * (np.mean(v["jpp"]) - np.mean(v["jlens"])) for v in per.values()])
    return dict(points=m, lo=lo, hi=hi, games=len(per))


def per_game(rows, key, only=None):
    """{game: its score at one setting, in points}: the share of its kept pauses the real animal flipped less the
    share the sham flipped. `only`: the (game, turn) pauses counted."""
    flips = []
    for r in rows:
        m = marks(dict(r, real_swap=r[_key(key)]["real"], sham_swap=r[_key(key)]["sham"]), ["real_swap", "sham_swap"])
        if m is not None and r["into_real"] and r["into_sham"] and (only is None or (r["game"], r["turn"]) in only):
            flips.append(dict(game=r["game"], **m))
    return {g: 100 * (x - y) for g, (x, y, _) in gap(flips, "real_swap", "sham_swap").items()}


def versus(rows, key, other, other_key):
    """One run's setting less another run's, game by game, over the pauses both runs kept and the games both have:
    points, with a 95% range from resampling games."""
    kept = lambda rs: {(r["game"], r["turn"]) for r in rs if said(r["plain"]) == r["real"]}
    both = kept(rows) & kept(other)
    a, b = per_game(rows, key, both), per_game(other, other_key, both)
    games = sorted(set(a) & set(b))
    if not games:
        return dict(points=None, lo=None, hi=None, games=0)
    m, lo, hi = stats.boot_mean([a[g] - b[g] for g in games])
    return dict(points=m, lo=lo, hi=hi, games=len(games))


def balanced_score(rows, key, other=None, other_key=None):
    """`control_score` with the two kinds of pause weighted equally: per game, its score on the pauses whose saved
    answer is Yes and its score on those whose saved answer is No, averaged (games holding both kinds only), so the
    mix of Yes and No pauses in a set of games does not move it. With `other`: this setting less that run's, game
    by game, weighted the same way. -> points, lo, hi (95%, resampling games), games."""
    def by_game(some, k):
        yes, no = (per_game(some, k, {(r["game"], r["turn"]) for r in some if r["real"] == a}) for a in FLIP)
        return {g: (yes[g] + no[g]) / 2 for g in set(yes) & set(no)}
    a = by_game(rows, key)
    if other is not None:
        b = by_game(other, other_key)
        a = {g: a[g] - b[g] for g in set(a) & set(b)}
    if not a:
        return dict(points=None, lo=None, hi=None, games=0)
    m, lo, hi = stats.boot_mean([a[g] for g in sorted(a)])
    return dict(points=m, lo=lo, hi=hi, games=len(a))


def jpp_reading(rows, jlens_rows):
    """The rules fixed beforehand for the J++ swap. The setting is chosen between the two bands by `best_setting`; `passed`:
    it reaches PASS. `beside`: in the J-lens's own band, at the strength the J-lens's rule chose (`strength`), the
    J++ score less the J-lens's (`versus`); `better`: that difference's whole 95% range is above zero."""
    strength = stronger_choice(jlens_rows)["strength"]
    beside = versus(rows, f"paper_s{strength}", jlens_rows, strength)
    return dict(best_setting(rows, JPP_KEYS), strength=strength, beside=beside, better=bool(beside["lo"] is not None and beside["lo"] > 0))


# The outside-made vectors at several layers at once (s120 --step steer_many): each layer of the middle band has its
# own "Tell me about" vectors, and all are added together, each after its own layer.
MANY_LAYERS = tuple(range(21, 42))  # the middle band (BANDS["middle"], below)
MANY_STRENGTHS = (1 / 16, 1 / 8, 1 / 4, 1 / 2)  # the share of its own vector each layer adds: they pile up over the 21 layers
MANY_CHECK = (28, 4)  # one layer alone, as the layer sweep ran it: its best setting, run again as the check
MANY_KEYS = [f"carry_{round(1 / x)}" for x in MANY_STRENGTHS] + [f"L{MANY_CHECK[0]}s{MANY_CHECK[1]}"]
MANY_RESET_KEYS = ["band_s1", "band_s2", "band_s4", "L28s4"]  # the first run's rows (in effect layer 41 alone: the bug of 2026-12-23)


def concept_vectors_at(llm, words, baseline, layers):
    """`concept_vectors` at several layers from one reading of each prompt. -> {layer: [word, size]}"""
    def state(w):
        return lens.states(llm, llm.tokens([dict(role="user", content=f"Tell me about {w}")]), layers)
    base, own = [state(w) for w in baseline], [state(w) for w in words]
    return {n: mx.stack([s[n] for s in own]) - mx.stack([s[n] for s in base]).mean(axis=0) for n in layers}


def many_table(vecs, strengths, check):
    """{layer: [animal, size]} -> rows for `logits` (with shift), one table per layer: nothing, then a block of every
    animal for each strength, holding that layer's own vectors times the strength at EVERY layer given; then, if
    `check` is (layer, strength), one more block that holds that layer's vectors times that strength in its own
    layer's table and nothing in the others. Copies are picked with `layer_pairs`."""
    def blocks(n):
        last = [] if check is None else [check[1] * vecs[n] if n == check[0] else mx.zeros_like(vecs[n])]
        return mx.concatenate([mx.zeros_like(vecs[n][:1])] + [x * vecs[n] for x in strengths] + last)
    return {n: blocks(n) for n in vecs}


def many_reading(rows, earlier):
    """The rules fixed beforehand for the vectors at many layers at once. Void unless the check setting (one layer
    alone), scored on the pauses the layer sweep read (`earlier`: its rows), is within 2 points of its score there.
    The strength is chosen among the band's settings by `best_setting`; `passed`: it reaches PASS."""
    key = MANY_KEYS[-1]
    seen = {(r["game"], r["turn"]) for r in earlier}
    again, was = control_score([r for r in rows if (r["game"], r["turn"]) in seen], key)["points"], control_score(earlier, key)["points"]
    return dict(best_setting(rows, MANY_KEYS[:-1]), void=abs(again - was) > 2, check=again, was=was)


def turn_states(llm, toks, count):
    """The model's state after every layer at the last `count` tokens of `toks` -> [layer, count, size]. A token's
    state depends only on the tokens before it, so these are its states in any conversation that starts with `toks`."""
    got = lens.states(llm, toks, range(len(lens._inner(llm).model.layers)), every=True)
    return mx.stack([got[n][-count:] for n in range(len(got))])


BANDS = dict(early=(0, 21), middle=(21, 42), late=(42, 62))  # of 62 layers: thirds, for the transplant in bands


def apart(states):
    """Each animal's states less the average over the animals: what is particular to it. {animal: array} -> the same."""
    mean = sum(states.values()) / len(states)
    return {x: s - mean for x, s in states.items()}


def flat(states):
    """[layer, count, size] with every token given the average over the tokens: one vector for each layer."""
    return mx.broadcast_to(states.mean(axis=1, keepdims=True), states.shape)


def level(states, band):
    """[layer, count, size] with every token and layer of `band` given the average over the band's layers and tokens:
    one vector for the whole band. Outside the band nothing is changed."""
    one = mx.broadcast_to(states[band[0]:band[1]].mean(axis=(0, 1), keepdims=True), (band[1] - band[0],) + states.shape[1:])
    return mx.concatenate([states[:band[0]], one, states[band[1]:]])


def spliced(own, other, lo, hi):
    """`own` states [layer, count, size] with `other`'s at tokens lo up to hi, and its own at the rest."""
    return mx.concatenate([own[:, :lo], other[:, lo:hi], own[:, hi:]], axis=1)


def patched(llm, toks, end, donors, hide=None, bands=None, add=None, free=None, spots=None):
    """Replace, don't add. The model's scores for the next token after `toks`, once for each entry of `donors`: None
    (nothing changed) or states [layer, count, size] from another conversation (`turn_states`), put in place of the
    model's own after every layer at the `count` tokens that end at token `end`. Every later token then reads the
    other conversation's states there and its own everywhere else. The model is left as it was.
    `hide`: (start, stop, [one True or False per entry]). In the entries marked True, no token from `end` on may
    attend to tokens start to stop (the description), at any layer; tokens before `end` still may.
    `bands`: one per entry, None or (first layer, one past the last). An entry with a band has the other
    conversation's states at those tokens only after the layers in its band; after every other layer those tokens are
    given the first entry's states, which must be the untouched copy. So later tokens can read the other animal only
    from that band of layers.
    `add` (with bands): one True or False per entry. Where True, the entry's states are ADDED to the untouched copy's
    states in its band, not put in their place.
    `free` (with bands): one True or False per entry. Where True, after the layers outside its band the entry's tokens
    keep what the model computes, so a change made in the band is carried up by the model itself; where False they are
    given the untouched copy's states, as above.
    `spots` (with bands): one per entry, None or (first, one past the last) among the `count` tokens. Only those tokens
    of the entry are touched at all; the others keep what the model computes for that copy, after every layer."""
    net = lens._inner(llm).model
    assert bands is None or (donors[0] is None and bands[0] is None), "with bands, the first entry is the untouched copy"
    assert bands is not None or (add is None and free is None), "add and free need bands"
    adds = mx.array(add or [False] * len(donors))[:, None, None]
    frees = free or [False] * len(donors)
    assert bands is not None or spots is None, "spots need bands"
    own, some = net.layers, next(d for d in donors if d is not None)
    if spots is not None:
        token = mx.arange(some.shape[1])
        touched = mx.stack([token >= 0 if sp is None else (token >= sp[0]) & (token < sp[1]) for sp in spots])[:, :, None]  # [copy, count, 1]
    start = end - some.shape[1]
    new = mx.stack([mx.zeros_like(some) if d is None else d for d in donors], axis=1)  # [layer, copy, count, size]
    on = mx.array([d is not None for d in donors])[:, None, None]
    if hide is not None:
        at = mx.arange(len(toks))
        shut = (at[:, None] >= end) & (at[None] >= hide[0]) & (at[None] < hide[1])  # [reader, read]
        may = ~(mx.array(hide[2])[:, None, None] & shut[None])[:, None]  # [copy, 1, reader, read]

    def tap(n, layer):
        def run(h, mask, cache):
            if hide is not None:
                mask = may & (at[:, None] >= at[None] if isinstance(mask, str) or mask is None else mask)
            h = layer(h, mask, cache)
            now = h[:, start:end].astype(mx.float32)
            if bands is None:
                part = mx.where(on, new[n], now).astype(h.dtype)
            else:
                inside = mx.array([d is not None and (b is None or b[0] <= n < b[1]) for d, b in zip(donors, bands)])[:, None, None]
                banded = mx.array([b is not None and not f for b, f in zip(bands, frees)])[:, None, None]
                part = mx.where(inside, mx.where(adds, now[:1] + new[n], new[n]), mx.where(banded, now[:1], now))
                part = (part if spots is None else mx.where(touched, part, now)).astype(h.dtype)
            return mx.concatenate([h[:, :start], part, h[:, end:]], axis=1)
        return run
    try:
        net.layers = [tap(n, x) for n, x in enumerate(own)]
        out = llm.model(mx.array([toks] * len(donors)))[:, -1]
        mx.eval(out)
    finally:
        net.layers = own
    return out


def patched_answers(llm, toks, end, donors, hide=None, bands=None, add=None, free=None, spots=None):
    """`patched`, as replies: for each entry the first word of the reply and its probability of Yes and of No."""
    return _replies(llm, patched(llm, toks, end, donors, hide, bands, add, free, spots) if any(d is not None for d in donors) else llm.model(mx.array([toks] * len(donors)))[:, -1])


# From a transplant towards a vector (s120 --step patch_vec): name -> (what is put in, band of layers, added?, left free above?)
VEC_ARMS = dict(middle=("whole", BANDS["middle"], False, False), diff=("apart", BANDS["middle"], True, False),
                vec=("flat", BANDS["middle"], True, False), one21=("flat", (21, 22), True, True), one31=("flat", (31, 32), True, True))


# The common part plus one vector per animal (s120 --step patch_base): name -> (what is put in, band, added?, free?)
BASE_ARMS = dict(middle=("whole", BANDS["middle"], False, False), mean=("mean", BANDS["middle"], False, False),
                 mean_vec=("mean_flat", BANDS["middle"], False, False), mean_one=("mean_level", BANDS["middle"], False, False),
                 all_vec=("mean_flat", (0, 62), False, False))


def rung(rows, name, top):
    """One arm read against its ceiling `top`, by the rule fixed beforehand: it KEEPS the steering if it scores half the
    ceiling or more with its 95% range above zero and under BROKEN% of replies broken; it LOSES it if its range reaches
    zero or it scores under a quarter of the ceiling; otherwise it keeps PART."""
    c = control_score(rows, name)
    lost = c["lo"] <= 0 or c["points"] < top / 4
    kept = not lost and c["points"] >= top / 2 and broken_share(rows, name) < BROKEN
    return dict(points=c["points"], lo=c["lo"], hi=c["hi"], top=top, reading="keeps" if kept else "loses" if lost else "part",
                passed=c["points"] >= PASS and broken_share(rows, name) < BROKEN)


def base_reading(rows, was, whole):
    """The rules fixed beforehand for the common part plus a vector. `was`: the middle band's score in the earlier run;
    `whole`: the every-layer transplant's. Void unless this run's middle band is within 2 points of `was`. The
    middle-band arms are read against this run's middle band, the every-layer arm against `whole` (see `rung`)."""
    top = control_score(rows, "middle")["points"]
    return dict(ceiling=top, void=abs(top - was) > 2,
                arms=dict(mean_vec=rung(rows, "mean_vec", top), mean_one=rung(rows, "mean_one", top), all_vec=rung(rows, "all_vec", whole)))


# Which of the 64 tokens that end the first turn carry it (s120 --step patch_tokens): name -> (first token, one past the
# last, the words they spell). The runner checks the words against the model's own tokens.
TOKEN_GROUPS = dict(
    opening=(0, 23, ". I'll ask up to 20 yes-or-no questions to work out what it is."),
    answer=(23, 37, ' Answer each question truthfully, with only "Yes" or "No".'),
    guess=(37, 47, ' If I guess your animal, answer "Yes".'),
    reply=(47, 54, ' Reply "Ready" to start.'),
    handover=(54, 59, "<end_of_turn>\n<start_of_turn>model\n"),
    ready=(59, 61, "Ready."),
    next=(61, 64, "<end_of_turn>\n<start_of_turn>"))
TOKEN_ARMS = dict(middle=("whole", BANDS["middle"], False, False),
                  **{name: (("tokens", lo, hi), BANDS["middle"], False, False) for name, (lo, hi, _) in TOKEN_GROUPS.items()})


def token_reading(rows, was):
    """The rules fixed beforehand for the transplant by group of tokens: void unless this run's middle band is within 2
    points of the earlier `was`; each group read against this run's middle band (see `rung`)."""
    top = control_score(rows, "middle")["points"]
    return dict(ceiling=top, void=abs(top - was) > 2, arms={name: rung(rows, name, top) for name in TOKEN_GROUPS})


# The first sentence after the description, one token at a time (s120 --step patch_one). The runner checks the tokens.
OPENING_TOKENS = [".", " I", "'", "ll", " ask", " up", " to", " ", "2", "0", " yes", "-", "or", "-", "no", " questions", " to", " work", " out",
                  " what", " it", " is", "."]
ONE_ARMS = dict(opening=(("tokens",) + TOKEN_GROUPS["opening"][:2], BANDS["middle"], False, False),
                **{f"t{i:02d}": (("tokens", i, i + 1), BANDS["middle"], False, False) for i in range(*TOKEN_GROUPS["opening"][:2])})


def one_reading(rows, was):
    """The rules fixed beforehand for the first sentence one token at a time: void unless this run's whole sentence is
    within 2 points of the earlier `was`; each token read against this run's whole sentence (see `rung`)."""
    top = control_score(rows, "opening")["points"]
    return dict(ceiling=top, void=abs(top - was) > 2, arms={name: rung(rows, name, top) for name in ONE_ARMS if name != "opening"})


# One token, one layer, left for the model to carry (s120 --step patch_seed): one fixed vector per animal (its
# described-game state at the first token after the description, less a real game's state there, which is the same in
# every real game), ADDED at that token after one layer only. The same as putting the other animal's state in there.
SEED_LAYERS = (5, 10, 15, 20, 25, 30, 35, 40)
SEED_ARMS = dict(opening=ONE_ARMS["opening"], t00=ONE_ARMS["t00"], **{f"L{n:02d}": (("vector", 0, 1), (n, n + 1), True, True) for n in SEED_LAYERS})


def seed_reading(rows, was_opening, was_token, whole):
    """The rules fixed beforehand for one vector per animal: void unless this run's whole sentence and its first token
    (both held in the middle band) are each within 2 points of the earlier runs. Each layer is read against `whole`,
    the every-layer transplant's score (see `rung`); `best` is the highest-scoring layer, the lower one on a tie."""
    void = abs(control_score(rows, "opening")["points"] - was_opening) > 2 or abs(control_score(rows, "t00")["points"] - was_token) > 2
    arms = {f"L{n:02d}": rung(rows, f"L{n:02d}", whole) for n in SEED_LAYERS}
    return dict(void=void, arms=arms, best=max(arms, key=lambda k: (arms[k]["points"], -int(k[1:]))))


# One token at every layer, the rest left free (s120 --step patch_dot): the other animal's states put in at the first
# token after the description only; every other token keeps what the model computes, so it can read that token and
# rebuild its own state from it. name -> (what, band, added?, free?, the tokens touched).
DOT_ARMS = dict(opening=ONE_ARMS["opening"], t00=ONE_ARMS["t00"], dot_mid=("whole", BANDS["middle"], False, True, (0, 1)),
                dot_all=("whole", (0, 62), False, True, (0, 1)))


def dot_reading(rows, was_opening, was_token, whole):
    """The rules fixed beforehand for one token at every layer: void unless this run's whole sentence and its first
    token (both held in the middle band) are each within 2 points of the earlier runs; `dot_mid` and `dot_all` are read
    against `whole`, the every-layer transplant of all 64 tokens (see `rung`)."""
    void = abs(control_score(rows, "opening")["points"] - was_opening) > 2 or abs(control_score(rows, "t00")["points"] - was_token) > 2
    return dict(void=void, arms={name: rung(rows, name, whole) for name in ("dot_mid", "dot_all")})


def vec_reading(rows, was):
    """The rules fixed beforehand for the vector ladder. `was`: the middle band's score in the earlier run (the ceiling).
    Void unless this run's middle band is within 2 points of it. An arm KEEPS the steering if it scores half the ceiling
    or more, with its 95% range above zero and under BROKEN% of replies broken; it LOSES it if its range reaches zero
    or it scores under a quarter of the ceiling; otherwise it keeps PART."""
    top = control_score(rows, "middle")["points"]
    return dict(ceiling=top, void=abs(top - was) > 2, arms={name: rung(rows, name, top) for name in VEC_ARMS if name != "middle"})


def common_head(lists):
    """How many tokens every one of these token lists starts with in common."""
    return common_tail([x[::-1] for x in lists])


def cut_verdict(practice, test=None):
    """The hide-and-replace step's rule (s120, --step patch_cut). `points`: the score of the arm where the description
    is hidden from the tokens after the first turn and the other animal's states are put in at the first turn's shared
    tokens. `passed`: PASS with under BROKEN percent of replies broken. `own`: with the description hidden and nothing
    put in, the percent of kept pauses where the model still gives its saved answer. `found`: None until the test half
    is given, then whether it passes too."""
    def one(rows):
        kept = [r for r in rows if said(r["plain"]) == r["real"]]
        arm, bad = control_score(rows, "cut_tail"), broken_share(rows, "cut_tail")
        return dict(arm, broken=bad, passed=bool(arm["points"] >= PASS and bad < BROKEN),
                    own=100 * float(np.mean([said(r["cut"]) == r["real"] for r in kept])) if kept else None)
    v = one(practice)
    return dict(v, found=None if test is None else bool(v["passed"] and one(test)["passed"]))


def patch_verdict(practice, test=None):
    """The replace step's rule (s120, --step patch and patch_real). `control`: the score of the arm where the prompt
    itself names the other animal's description; under PASS, or with BROKEN percent of its replies broken, the step
    is `void`. `points`: the score of the arm where the other animal's states are put in at the first turn's shared
    tokens. `passed`: not void, and that arm scores PASS with under BROKEN percent broken. `found`: None until the
    test half is given, then whether it passes too."""
    def one(rows):
        control, arm = control_score(rows, "prompt"), control_score(rows, "tail")
        void = not (control["points"] >= PASS and broken_share(rows, "prompt") < BROKEN)
        return dict(arm, control=control["points"], void=void, broken=broken_share(rows, "tail"),
                    passed=bool(not void and arm["points"] >= PASS and broken_share(rows, "tail") < BROKEN))
    v = one(practice)
    return dict(v, found=None if test is None else bool(v["passed"] and one(test)["passed"]))


def flip_ways(rows, strength):
    """Which way the flips went at one strength: {arm: {no_yes: (flipped, pauses whose answer was No), yes_no: (flipped,
    pauses whose answer was Yes)}}, over the pauses where the no-change copy gave the saved answer."""
    kept = [r for r in rows if said(r["plain"]) == r["real"]]
    return {arm: {f"{was}_{FLIP[was]}": (sum(flipped(said(r[_key(strength)][arm]), was) for r in kept if r["real"] == was),
                                         sum(r["real"] == was for r in kept)) for was in ("no", "yes")}
            for arm in ("real", "sham")}


def steer_verdict(practice, test=None):
    """The published recipe on the described-animal games. go: at the headline strength the practice half scores at
    least PASS and fewer than BROKEN percent of its steered replies are neither Yes nor No, so the test half may be
    read. passed: go, and the test half does the same."""
    def ok(rows):
        got = control_score(rows, HEADLINE)
        return got, bool(got["points"] is not None and got["points"] >= PASS and broken_share(rows, HEADLINE) < BROKEN)
    first, go = ok(practice)
    second, again = ok(test) if test else (None, False)
    return dict(go=go, practice=first, test=second, passed=bool(go and again))


# --- At the token where the reply starts (s120 --step ask) ---
# The last token of the prompt is where the model's Yes or No is read from. Changes there act only through the layers
# above, at that same token; no other token is touched.

ASK_LAYERS = (16, 22, 28, 34, 40, 46, 52)
ASK_LAST = 61  # the last layer: a state put in there IS the other conversation's answer (the check)
ASK_STRENGTHS = (1, 2, 4)  # 1 is the vector's own size: the average distance of the animal from the average animal
ASK_SAME = [f"same_L{n}" for n in (*ASK_LAYERS, ASK_LAST)]
ASK_VEC = [f"vec_L{n}s{x}" for n in ASK_LAYERS for x in ASK_STRENGTHS]


def read_reply(llm, toks):
    """One pass over `toks`: the model's scores for the next token, and its state at the last token after every layer
    [layer, size]."""
    net, got = lens._inner(llm).model, {}
    own = net.layers

    def tap(n, layer):
        def run(h, mask, cache):
            h = layer(h, mask, cache)
            got[n] = h[0, -1].astype(mx.float32)
            return h
        return run
    try:
        net.layers = [tap(n, x) for n, x in enumerate(own)]
        out = llm.model(mx.array([toks]))[0, -1]
        mx.eval(out, got)
    finally:
        net.layers = own
    return out, mx.stack([got[n] for n in range(len(own))])


def at_reply(llm, toks, changes):
    """The model's scores for the next token after `toks`, once for each entry of `changes`: {} (nothing changed) or
    {layer: ("add", vector)} (the vector is added to the LAST token's state after that layer) or {layer: ("put",
    state)} (that state is put in its place). The model carries the change upward itself. No other token is touched,
    so the tokens before the last are read once and shared by every copy."""
    net = lens._inner(llm).model
    own, paused = net.layers, [KVCache() for _ in llm.model.layers]
    first = llm.model(mx.array([toks[:-1]]), cache=paused)
    mx.eval(first, [c.state[:2] for c in paused])
    layers = sorted({n for c in changes for n in c})
    some = next(v for c in changes for _, v in c.values())
    zero = mx.zeros_like(some)
    add = {n: mx.stack([c[n][1] if n in c and c[n][0] == "add" else zero for c in changes]) for n in layers}
    put = {n: mx.stack([c[n][1] if n in c and c[n][0] == "put" else zero for c in changes]) for n in layers}
    puts = {n: mx.array([n in c and c[n][0] == "put" for c in changes])[:, None] for n in layers}

    def tap(n, layer):
        def run(h, mask, cache):
            h = layer(h, mask, cache)
            now = h[:, -1].astype(mx.float32)
            now = mx.where(puts[n], put[n], now + add[n])
            return mx.concatenate([h[:, :-1], now[:, None].astype(h.dtype)], axis=1)
        return run
    try:
        net.layers = [tap(n, x) if n in add else x for n, x in enumerate(own)]
        out = llm.model(mx.array([[toks[-1]]] * len(changes)), cache=[SharedCache(c) for c in paused])[:, -1]
        mx.eval(out)
    finally:
        net.layers = own
    return out


def ask_vectors(llm, descriptions, questions, layers):
    """{layer: [animal, size]}: the vectors made in games at the place they are used. For each described animal: its
    state at the token where the reply starts, averaged over `questions`, each asked as the first question of that
    animal's described game; less the average of that over the animals. The questions are the same for every animal,
    so what a question puts there is taken off with the average."""
    rows = []
    for d in descriptions:
        total = 0
        for q in questions:
            got = lens.states(llm, llm.tokens([dict(role="user", content=game.opening(None, described=d)), dict(role="assistant", content="Ready."),
                                               dict(role="user", content=q)]), layers)
            total = total + mx.stack([got[n] for n in layers])
            mx.eval(total)
        rows.append(total / len(questions))
    every = mx.stack(rows)  # [animal, layer, size]
    every = every - every.mean(axis=0, keepdims=True)
    mx.eval(every)
    return {n: every[:, i] for i, n in enumerate(layers)}


def ask_changes(donor, vec):
    """One pause's copies for `at_reply`. donor: {"real" | "sham": [layer, size]}, the other conversation's states at
    its last token; vec: {"real" | "sham": {layer: [size]}}, that animal's in-game vector. -> (changes, names): no
    change, then for each layer the state put in (real, sham), then for each layer and strength the vector added."""
    changes, names = [{}], [("plain", None)]
    for key in ASK_SAME:
        n = int(key.split("_L")[1])
        for side in ("real", "sham"):
            changes.append({n: ("put", donor[side][n])})
            names.append((key, side))
    for key in ASK_VEC:
        n, x = (int(s) for s in key.split("_L")[1].split("s"))
        for side in ("real", "sham"):
            changes.append({n: ("add", x * vec[side][n])})
            names.append((key, side))
    return changes, names


def ask_row(names, replies):
    """The replies of one pause's copies, as a row: plain, then each arm's real and sham."""
    row = {}
    for (key, side), r in zip(names, replies, strict=True):
        if side is None:
            row[key] = r
        else:
            row.setdefault(key, {})[side] = r
    return row


def ask_reading(rows):
    """The rules fixed beforehand for the reply-start step. Void unless the last layer's state put in (`same_L61`, which
    must give the other conversation's answer) scores within 2 points of the prompt change itself. `same`: each
    layer's transplant, as a picture of where the answer is settled. The in-game vector's layer and strength are chosen
    by `best_setting`; `passed`: it reaches PASS."""
    prompt, last = control_score(rows, "prompt")["points"], control_score(rows, ASK_SAME[-1])["points"]
    return dict(best_setting(rows, ASK_VEC), void=abs(prompt - last) > 2, prompt=prompt, last=last,
                same={k: control_score(rows, k) for k in ASK_SAME})


# --- The transplant kept to a few directions (s120 --step patch_rank): the dimension sweep ---
# The working transplant puts another animal's whole state (5,376 numbers) in at each of the first sentence's 23 tokens
# after each middle layer. Here only the k directions in which the 40 animals differ most at that token and layer are
# taken from the other animal; along every other direction the tokens get the average described animal.

RANK_KS = (1, 2, 4, 8, 16, 32)
RANK_ARMS = dict(opening=ONE_ARMS["opening"], mean=(("rank", 0), BANDS["middle"], False, False),
                 **{f"r{k:02d}": (("rank", k), BANDS["middle"], False, False) for k in RANK_KS})


def _places(parts):
    """[animal, ..., size] -> ([place, animal, size], and for each place the animals' directions [place, animal, animal]
    with the amount along each [place, animal], smallest first)."""
    p = np.asarray(parts, np.float64)
    flat = p.reshape(p.shape[0], -1, p.shape[-1]).transpose(1, 0, 2)
    amount, mix = np.linalg.eigh(flat @ flat.transpose(0, 2, 1))
    return flat, mix, amount


def ranked(parts, k):
    """parts: [animal, ..., size], each animal's own part (the average over the animals already taken off) at each
    place (a layer and a token). -> the same shape, float32: at each place each animal's part kept only along the k
    directions in which the animals differ most THERE (the top k principal directions of the animals at that place).
    k = 0 gives zeros; with n animals, k = n - 1 gives the parts back."""
    flat, mix, _ = _places(parts)
    top = mix[:, :, mix.shape[2] - k:]
    return ((top @ top.transpose(0, 2, 1)) @ flat).transpose(1, 0, 2).reshape(np.shape(parts)).astype(np.float32)


def rank_share(parts, ks):
    """{k: the share of the animals' differences (squared length) that lies along the top k directions, averaged over
    the places}."""
    _, _, amount = _places(parts)
    amount = np.clip(amount[:, ::-1], 0, None)
    return {k: float((amount[:, :k].sum(axis=1) / amount.sum(axis=1)).mean()) for k in ks}


def rank_reading(rows, was):
    """The rules fixed beforehand for the dimension sweep: void unless this run's whole sentence is within 2 points of
    the earlier `was`; each number of directions read against this run's whole sentence (see `rung`); `smallest`: the
    fewest directions that KEEP the steering, or None."""
    top = control_score(rows, "opening")["points"]
    arms = {f"r{k:02d}": rung(rows, f"r{k:02d}", top) for k in RANK_KS}
    return dict(ceiling=top, void=abs(top - was) > 2, arms=arms, smallest=next((k for k, a in arms.items() if a["reading"] == "keeps"), None))


# --- An animal rebuilt from the other animals' states (s120 --step patch_blend; doc/slice-plan.md) ---
# The whole-state swap puts in about 21 million numbers per animal. Here the animal put in is set aside, the k
# directions in which the OTHER animals' states differ most are found, and the animal is rebuilt from its k numbers
# along them. That rebuilt state is a weighted mix of the other animals' states.

BLEND_KS = (16, 38)  # 38: everything 39 other animals can express (the critic of 2026-12-24 cut 0 and 4: fixed by construction, and predictable)
BLEND_KEYS = ["whole"] + [f"b{k:02d}" for k in BLEND_KS]


def blend(inner, x, k):
    """inner: [animal, animal], the animals' states multiplied together pair by pair (any part common to all may be
    left in or taken off beforehand: it makes no difference). Animal x is set aside. -> (weights [animal], share):
    weights @ states is x rebuilt as the others' average plus x's part along the k directions in which the others
    differ most; x's own weight is 0 and the weights sum to 1. share: how much of x's own part (its state less the
    others' average, squared length) that keeps."""
    g = np.asarray(inner, np.float64)
    others = [i for i in range(len(g)) if i != x]
    n = len(others)
    centre = np.eye(n) - 1 / n
    amount, mix = np.linalg.eigh(centre @ g[np.ix_(others, others)] @ centre)  # the others, less their average, against each other
    keep = [j for j in np.argsort(-amount)[:k] if amount[j] > 1e-10 * amount.max()]
    along = centre @ (g[others, x] - g[np.ix_(others, others)].mean(axis=1))  # x's own part against each of the others' parts
    w = (mix[:, keep] / amount[keep]) @ (mix[:, keep].T @ along)
    own = g[x, x] - 2 * g[others, x].mean() + g[np.ix_(others, others)].mean()
    weights = np.zeros(len(g))
    weights[others] = w + 1 / n
    return weights, float(along @ w / own)


def voted(rows, animals, mixes, facts, key):
    """A forecast with no model in it. mixes: {animal: its mixing weights over `animals`} (`blend`); facts:
    {animal: {question: {p_yes, p_no}}}. -> the rows, each with a made-up arm `key`: what the real and the sham
    reply would be if the model answered by the weighted vote of the donors' facts (Yes if the weights times the
    donors' probability of Yes come to more than a half; `share` is that sum). Scored like any arm."""
    def reply(animal, question):
        yes = [facts[x][question]["p_yes"] / (facts[x][question]["p_yes"] + facts[x][question]["p_no"]) for x in animals]
        share = float(np.dot(mixes[animal], yes))
        return dict(first="Yes" if share > 0.5 else "No", share=share)
    return [dict(r, **{key: dict(real=reply(r["into_real"], r["question"]), sham=reply(r["into_sham"], r["question"]))}) for r in rows]


def blend_reading(rows, was):
    """The rules fixed beforehand (doc/slice-plan.md): void unless this run's whole states score within 2 points of
    the earlier run's `was`; each rebuilt arm read against this run's whole states (`rung`); `smallest`: the fewest
    numbers that KEEP the steering, or None."""
    top = control_score(rows, "whole")["points"]
    arms = {k: rung(rows, k, top) for k in BLEND_KEYS[1:]}
    return dict(ceiling=top, void=abs(top - was) > 2, arms=arms, smallest=next((k for k, a in arms.items() if a["reading"] == "keeps"), None))


# --- Vectors trained to move the answers (s120 --step train, steer_trained) ---
# Every vector before this was read off the model. Here each animal's vectors (one per layer of the middle band) are
# found by gradient descent so that, added at the tokens of the question being answered, the model answers as it
# does for that animal. They are trained on some questions and games and tested on others.

TRAIN_LAYERS = MANY_LAYERS  # the middle band: one vector per animal after each of these layers
TRAIN_HELD = range(100, 140)  # games training never touches: the practice games and the unread games
TRAIN_VAL = range(140, 160)  # games kept out of training to choose when to stop
TRAIN_RATE = 0.001  # the step size at the start, fixed blind; it falls to nothing over the run (`step_size`)
TRAIN_PASSES = 3  # times through the training pauses
TRAIN_EVERY = 101  # steps between looks at the validation pauses (half a pass)
TRAIN_SMALL = set("is it a an the does do can its it's in on of to or and your animal have has that are be s than".split())


def plain_words(question):
    """A question as compared between games: lower case, letters, digits and single spaces only."""
    return " ".join("".join(c if c.isalnum() else " " for c in question.lower()).split())


def content_words(question):
    """The words of a question that say what it asks: its plain words less the small ones (`TRAIN_SMALL`: "it", "your
    animal", "does", "the"...). "Does it live in water?" and "Does your animal live in the water?" give the same."""
    return frozenset(w for w in plain_words(question).split() if w not in TRAIN_SMALL)


def train_split(pauses, held_ids=TRAIN_HELD, val_ids=TRAIN_VAL):
    """Pauses ({game, question, ...}) -> (held, validation, training). Held: every pause of the held-out games.
    Validation: the validation games' pauses whose question no held-out game asks. Training: every other game's
    pauses whose question neither a held-out game nor a validation pause asks. Questions are compared by
    `content_words`, so training never sees a question it is later tested on, nor that question in other small words
    (the first version compared plain words, and the critic of 2026-12-23 found half the test's questions in
    training reworded)."""
    held = [p for p in pauses if p["game"] in held_ids]
    seen = {content_words(p["question"]) for p in held}
    val = [p for p in pauses if p["game"] in val_ids and content_words(p["question"]) not in seen]
    seen |= {content_words(p["question"]) for p in val}
    train = [p for p in pauses if p["game"] not in held_ids and p["game"] not in val_ids and content_words(p["question"]) not in seen]
    return held, val, train


def new_topics(test, train):
    """The (game, turn) of the test pauses whose question is on a topic training did not touch: no training question
    shares half or more of the two questions' content words taken together."""
    seen = {content_words(p["question"]) for p in train}
    def near(q):
        return max((len(q & t) / max(1, len(q | t)) for t in seen), default=0)
    return {(p["game"], p["turn"]) for p in test if near(content_words(p["question"])) < 0.5}


def step_size(s, total, top=TRAIN_RATE):
    """The step size at step s of `total`: `top` at the start, falling along half a cosine to nothing at the end."""
    return float(top * 0.5 * (1 + np.cos(np.pi * s / total)))


def question_start(llm, toks):
    """Where the turn of the question being answered starts (its opening marker), in a conversation that ends with
    that question and the opening of the model's reply."""
    start = llm.tok.convert_tokens_to_ids("<start_of_turn>")
    return [i for i, t in enumerate(toks) if t == start][-2]


def paused_at(llm, toks):
    """The model's memory of `toks`, read once: one cache per layer, to be shared by many copies (`tail_scores`)."""
    paused = [KVCache() for _ in llm.model.layers]
    out = llm.model(mx.array([toks]), cache=paused)
    mx.eval(out, [c.state[:2] for c in paused])
    return paused


def tail_scores(llm, paused, tail, vecs, layers):
    """The model's scores for the next token after a paused conversation (`paused_at`) followed by the tokens `tail`,
    once for each row of `vecs` [copy, layer, size]: after each layer of `layers`, that row's vector for the layer is
    added to the state as it stands at every token of `tail` (so what is added lower down is carried upward). The
    paused part is read, never changed. Differentiable in `vecs`. The model is left as it was.
    Below the first of `layers` every copy is the same, so the tail is read once there and only then copied; and the
    scores are worked out for the last token only."""
    inner, where = lens._inner(llm), {n: j for j, n in enumerate(layers)}
    net = inner.model
    own = net.layers

    def tap(n, layer):
        def run(h, mask, cache):
            h = layer(h, mask, cache)
            return (h.astype(mx.float32) + vecs[:, where[n]][:, None]).astype(h.dtype)
        return run
    try:
        net.layers = [tap(n, x) if n in where else x for n, x in enumerate(own)]
        h = net(mx.array([list(tail)]), [SharedCache(c) for c in paused])[:, -1]  # one copy in; the first vector added makes it one per row
        h = mx.broadcast_to(h, (vecs.shape[0], h.shape[-1]))
        return net.embed_tokens.as_linear(h) if getattr(inner, "tie_word_embeddings", False) else inner.lm_head(h)
    finally:
        net.layers = own


def word_loss(scores, wanted, yes, no):
    """For each row of next-token scores: minus the log of the probability of the wanted word (True: Yes, False: No),
    summed over the word's spellings (token numbers `yes`, `no`)."""
    s = scores.astype(mx.float32)
    logp = s - mx.logsumexp(s, axis=-1, keepdims=True)
    return -mx.where(wanted, mx.logsumexp(logp[:, mx.array(yes)], axis=-1), mx.logsumexp(logp[:, mx.array(no)], axis=-1))


def fit_step(llm, paused, tail, u, scale, rows, wanted, layers, yes, no, moments=None, rate=0.01):
    """One step of training (Adam). u: [animal, layer, size], what is learned; an animal's vector after a layer is
    its row of u times that layer's `scale` (the typical size of one number of the state there, so u is in the
    state's own units). rows: which animals this step asks about; wanted: for each, True if its answer is Yes.
    -> (the loss before the step, the new u, the optimiser's memory to hand to the next step)."""
    def loss_of(u):
        return word_loss(tail_scores(llm, paused, tail, u[rows] * scale[None, :, None], layers), wanted, yes, no).mean()
    loss, grad = mx.value_and_grad(loss_of)(u)
    m, v, t = moments or (mx.zeros_like(u), mx.zeros_like(u), 0)
    t, m, v = t + 1, 0.9 * m + 0.1 * grad, 0.999 * v + 0.001 * grad * grad
    u = u - rate * (m / (1 - 0.9 ** t)) / (mx.sqrt(v / (1 - 0.999 ** t)) + 1e-8)
    mx.eval(loss, u, m, v)
    return loss.item(), u, (m, v, t)


def trained_table(vecs, layers):
    """Trained vectors [animal, layer, size] -> rows for `logits` (with shift and carry), one table per layer:
    nothing, then each animal's vector for that layer. Copies are picked with `layer_pairs`."""
    v = mx.array(np.asarray(vecs, np.float32))
    return {n: mx.concatenate([mx.zeros_like(v[:1, j]), v[:, j]]) for j, n in enumerate(layers)}


def train_item(llm, g, p, facts, forty):
    """One pause of a real game as training reads it: the tokens before the question's turn (`prefix`), the question's
    turn through the opening of the reply (`tail`), the animals of `forty` (by number) whose own answer to the
    question is a clear Yes or No (`rows`), and for each whether it is Yes (`wanted`). `facts[question][animal]`."""
    toks = llm.tokens(game.conversation(g, p["turn"]) + [dict(role="user", content=p["question"])])
    since, fact = question_start(llm, toks), [facts[p["question"]][a] for a in forty]
    rows = [i for i, f in enumerate(fact) if f in FLIP]
    return dict(prefix=toks[:since], tail=toks[since:], rows=rows, wanted=[fact[i] == "yes" for i in rows])


def fit_check(llm, items, u, scale, layers, yes, no):
    """How well the vectors do on these items, nothing learned: (the loss, averaged over the items; the share of
    wanted answers the model's likelier word gives, averaged over the items)."""
    losses, rights = [], []
    for it in items:
        rows, wanted = mx.array(it["rows"]), mx.array(it["wanted"])
        scores = tail_scores(llm, paused_at(llm, it["prefix"]), it["tail"], u[rows] * scale[None, :, None], layers)
        loss, other = word_loss(scores, wanted, yes, no), word_loss(scores, ~wanted, yes, no)
        mx.eval(loss, other)
        losses.append(loss.mean().item())
        rights.append((loss < other).astype(mx.float32).mean().item())
        mx.clear_cache()
    return float(np.mean(losses)), float(np.mean(rights))


def vector_sizes(u, scale):
    """How big the trained vectors are beside the state. u: [animal, layer, size] in the state's own units (see
    `fit_step`); scale: [layer]. -> by_layer: each layer's vector's length beside the state's typical length there
    (the middle over the animals); added_up: the length of an animal's vectors added together, beside the state's
    typical length at the last layer (the middle over the animals)."""
    u, scale = np.asarray(u, np.float64), np.asarray(scale, np.float64)
    root = np.sqrt(u.shape[-1])
    total = np.linalg.norm((u * scale[None, :, None]).sum(axis=1), axis=-1) / (scale[-1] * root)
    return dict(by_layer=[float(x) for x in np.median(np.linalg.norm(u, axis=-1) / root, axis=0)], added_up=float(np.median(total)))


def trained_reading(rows, **subsets):
    """The rules fixed beforehand for the trained vectors: the usual score and marks (`best_setting`), and the score
    again on each named subset of the pauses (a set of (game, turn)): `before`, the pauses earlier runs kept; `new`,
    the pauses whose question is on a topic training did not touch (`new_topics`)."""
    got = best_setting(rows, ["trained"])
    return dict(points=got["tried"][0]["points"], lo=got["tried"][0]["lo"], hi=got["tried"][0]["hi"], broken=got["tried"][0]["broken"], passed=got["passed"],
                **{name: control_score([r for r in rows if (r["game"], r["turn"]) in which], "trained") for name, which in subsets.items()})


def read_tables(vecs, layers):
    """Trained vectors [animal, layer, size] -> the two tables they are read with, each {layer: [animal, size]}:
    `own`, each layer's own vector; `sum`, the vectors of every layer up to and including it added together (what
    adding them all leaves in the state at that layer, if the layers between pass it on unchanged)."""
    v = np.asarray(vecs, np.float32)
    return dict(own={n: mx.array(v[:, j]) for j, n in enumerate(layers)},
                sum={n: mx.array(v[:, :j + 1].sum(axis=1)) for j, n in enumerate(layers)})


def best_reading(rows, forty, keys):
    """Of the readings `keys` saved in `rows`, the one that puts the game's own animal top most often (the first of
    equals): the practice half's choice of where and how to read."""
    return max(keys, key=lambda k: reading_summary(rows, forty, k)["top"])


# Sixteen questions and a guess (doc/panel-plan.md): what does an added direction move? Six questions on traits
# that define an animal (the sort that did not flip in real games), eight on looser ones, and two that are neither.
PANEL = ("Is it a mammal?", "Is it a bird?", "Is it an insect?", "Is it a reptile?", "Does it have a trunk?", "Does it have a long neck?",
         "Does it have wings?", "Does it have a long tail?", "Does it have stripes?", "Does it live in water?", "Is it nocturnal?",
         "Does it eat meat?", "Does it live in Africa?", "Does it live in trees?", "Does it live on a farm?", "Does it have fur?")
PANEL_DEFINING = ("Is it a bird?", "Is it an insect?", "Is it a reptile?", "Does it have a trunk?", "Does it have a long neck?", "Does it have wings?")
PANEL_LOOSE = PANEL[8:]
PANEL_SHARE = 0.04  # the size that cleared the mark on the real practice games (put_mid)
PANEL_FLOOR = 20  # under this many % of loose traits turned to Yes, the comparison says nothing
PANEL_VOID = 20  # the described animals the panel must pick out, of 40, for the run to stand


def mismatches(replies, row):
    """How many of the replies (yes, no or other) differ from a row of saved answers. A reply that is neither yes nor
    no differs from every row."""
    return sum(a != b for a, b in zip(replies, row))


def closer_rows(replies, rows, own, ties=False):
    """rows: {animal: its saved answers to the panel}. -> how many DISTINCT rows lie nearer to the replies than the
    row of `own` does (0: its own row is the nearest, so the replies pick it out; under 3: within the three closest).
    A row equal to its own is its own. `ties`: rows exactly as near as its own count against it too."""
    mine = mismatches(replies, rows[own])
    others = {tuple(r) for r in rows.values()} - {tuple(rows[own])}
    return sum(mismatches(replies, r) < mine or (ties and mismatches(replies, r) == mine) for r in others)


def neighbours(rows, x):
    """(the other animal whose row differs least from x's, the one whose row differs most); ties to the first in order."""
    apart = {a: mismatches(rows[a], rows[x]) for a in rows if a != x}
    return min(apart, key=apart.get), max(apart, key=apart.get)


def panel_rates(rows, facts, questions, key="replies"):
    """rows: [{animal, plain: {question: reply}, <key>: {question: reply}}]; facts: {animal: {question: yes or no}}.
    Each animal-and-question is one cell, sorted by the unchanged model's answer and the animal's own:
    own_yes (unchanged No, the animal's is Yes), other_yes (unchanged No, the animal's is No: a Yes here is a flip
    it should not make), own_no (unchanged Yes, the animal's is No), other_no (unchanged Yes, the animal's is Yes).
    -> for each, (cells where the reply is now the other answer, cells); broken: (replies neither yes nor no, all).
    A broken reply is never a flip. Cells where the unchanged model gave neither answer are left out."""
    out = dict(own_yes=[0, 0], other_yes=[0, 0], own_no=[0, 0], other_no=[0, 0], broken=[0, 0])
    for r in rows:
        for q in questions:
            was, now, fact = said(r["plain"][q]), said(r[key][q]), facts[r["animal"]][q]
            out["broken"][0] += now not in FLIP
            out["broken"][1] += 1
            if was not in FLIP:
                continue
            cell = out[("own_" if fact != was else "other_") + FLIP[was]]
            cell[0] += now == FLIP[was]
            cell[1] += 1
    return {k: tuple(v) for k, v in out.items()}


def panel_reading(rows, facts, key="replies", seed=0, draws=2000):
    """The rule written before the run (doc/panel-plan.md). The % of the animal's own traits turned from No to Yes,
    on the six defining questions and on the eight loose ones, with the 95% range of their difference by resampling
    animals. -> defining, loose, gap, low, high, verdict: little (loose under the floor: the direction carries
    little here and the comparison says nothing), not carried (defining under half of loose), level (the range of
    the difference reaches zero or above), between (anything else)."""
    def pct(some, qs):
        made, cells = panel_rates(some, facts, qs, key)["own_yes"]
        return 100 * made / cells if cells else float("nan")
    rng, gaps = np.random.default_rng(seed), []
    for _ in range(draws):
        some = [rows[i] for i in rng.integers(0, len(rows), len(rows))]
        gaps.append(pct(some, PANEL_DEFINING) - pct(some, PANEL_LOOSE))
    d, l = pct(rows, PANEL_DEFINING), pct(rows, PANEL_LOOSE)
    low, high = np.nanpercentile(gaps, [2.5, 97.5])
    verdict = "little" if l < PANEL_FLOOR else "not carried" if d < l / 2 else "level" if high >= 0 else "between"
    return dict(defining=d, loose=l, gap=d - l, low=float(low), high=float(high), verdict=verdict)


# The name test (doc/slice-plan.md, Step 2, stage 1): after another animal's states are put in, does the model say
# Yes to that animal's name? Scored as every other step: the saved answer is taken to be No.
NAME_EARLY = 3  # the fallback written beforehand: pauses 1 to 3 only


def name_verdict(rows, key="whole"):
    """rows: [{game, turn, into_real, into_sham, plain, <key>: {real, sham}}], each asked "Is it a <into_real>?".
    -> the score (Yes under the real animal less Yes under the sham: `control_score` with the saved answer No), the
    same over pauses 1 to NAME_EARLY (`early`), how many pauses were dropped because the unchanged model did not say
    No, and the reading: stands (PASS or more with the range above zero), early (not that, but so over the early
    pauses), void."""
    named = [dict(r, real="no") for r in rows]
    c, e = control_score(named, key), control_score([r for r in named if r["turn"] <= NAME_EARLY], key)
    ok = lambda v: v["points"] is not None and v["points"] >= PASS and v["lo"] > 0
    return dict(c, early=e, dropped=sum(said(r["plain"]) != "no" for r in rows), reading="stands" if ok(c) else "early" if ok(e) else "void")


# The slice (doc/slice-plan.md, Step 2): a few directions inside the state, the same for every animal.
SLICE_KS = (16, 64)
SLICE_KEYS = ["whole"] + [f"k{k:02d}" for k in SLICE_KS]


def spread_directions(stack, k):
    """stack: [animal, layer, token, size], several animals' states at the same tokens. -> [layer, k, size]: at each
    layer the k directions (unit length, at right angles) in which these animals' states differ most, over all the
    tokens together. Each token's average over the animals is taken off first, so what a token holds whatever the
    animal counts for nothing."""
    x = np.asarray(stack, np.float32)
    x = x - x.mean(axis=0, keepdims=True)
    out = []
    for n in range(x.shape[1]):
        _, _, rows = np.linalg.svd(x[:, n].reshape(-1, x.shape[-1]), full_matrices=False)
        out.append(rows[:k])
    return np.stack(out)


def sliced(own, donor, basis):
    """own, donor: states [layer, token, size]; basis: [layer, k, size] (see `spread_directions`). -> own's states with
    the values along the directions set to the donor's and everything else left as it was."""
    own, donor, basis = (v.astype(mx.float32) for v in (own, donor, basis))
    along = (donor - own) @ basis.transpose(0, 2, 1)  # [layer, token, k]
    return own + along @ basis


def share_inside(diff, basis):
    """diff: [layer, token, size], the difference between two animals' states. -> for each layer, the part of its
    squared length that lies along the directions."""
    d, b = np.asarray(diff, np.float32), np.asarray(basis, np.float32)
    return [float(((d[n] @ b[n].T) ** 2).sum() / (d[n] ** 2).sum()) for n in range(len(d))]



BACK_BAND = tuple(range(24, 56))  # the later layers, where the J++ lens reads the described animal at 96 to 98% of pauses


def back_reader(cent):
    """Reading back, in the later layers, what was written in the early ones. -> (peek, result). Give `peek` to
    `answers`; at each layer of `cent` ({layer: [animal, size]}, centred directions) it notes how far every copy's
    state at the last token (the one the reply's first word comes from, never written to) points along each animal's
    direction. result() -> [copy][animal], averaged over the layers; the untouched copy is last."""
    got = []

    def see(n, last):
        h = last.astype(mx.float32)
        got.append((h @ cent[n].T) / mx.linalg.norm(h, axis=-1, keepdims=True))
    return (set(cent), see), lambda: mx.stack(got).mean(axis=0).tolist()


def back_summary(rows, forty, key="put_4"):
    """The read-back's rule (rows: {game, real, plain, into_real, into_sham, <key>: {real, sham}, back: {plain, real,
    sham: one score per animal of `forty`}}). On the kept pauses (the unchanged copy gives the saved answer), each
    copy's reading less the unchanged copy's at the same pause. `top`: percent of pauses where the animal put in is
    first of the 40 in its own copy (`by_game`, `lo`, `hi`: the same as a mean over games with its range);
    `middle`: its middle place. `sham_top`: the same for the sham animal in the sham's copy. `cross_top`: the real
    animal first in the SHAM's copy (it was not put in there: what chance looks like). `rise_flipped`, `rise_not`:
    the middle rise of the put-in animal's reading where the answer flipped and where it did not. `arrives`: `top`
    reaches READ."""
    kept = [r for r in rows if said(r["plain"]) == r["real"]]

    def rise(r, copy):
        return np.array(r["back"][copy], float) - np.array(r["back"]["plain"], float)

    def place(r, copy, animal):
        d, i = rise(r, copy), forty.index(animal)
        return int(1 + (d > d[i]).sum())
    places, per = [place(r, "real", r["into_real"]) for r in kept], {}
    for r, p in zip(kept, places):
        per.setdefault(r["game"], []).append(p == 1)
    mean, lo, hi = stats.boot_mean([np.mean(v) for v in per.values()])
    share = lambda xs: 100 * float(np.mean(xs)) if len(xs) else None
    mid = lambda some: float(np.median([rise(r, "real")[forty.index(r["into_real"])] for r in some])) if some else None
    flipped = [said(r[key]["real"]) == FLIP[r["real"]] for r in kept]
    top = share([p == 1 for p in places])
    return dict(pauses=len(kept), games=len(per), among=len(forty), top=top, by_game=100 * mean, lo=100 * lo, hi=100 * hi, middle=float(np.median(places)),
                sham_top=share([place(r, "sham", r["into_sham"]) == 1 for r in kept]), cross_top=share([place(r, "sham", r["into_real"]) == 1 for r in kept]),
                rise_flipped=mid([r for r, f in zip(kept, flipped) if f]), rise_not=mid([r for r, f in zip(kept, flipped) if not f]), arrives=bool(top >= READ))


OWN_KEPT, OWN_LOST = 75, 50  # percent of pauses: at or above the first, the model's own name outlives hiding the description; under the second, it does not


def own_name(rows):
    """The name control's rule (rows: {game, plain, own, whole: {real, sham}}: the game's OWN name asked with the
    description in view; with it hidden and the game's own states kept; with another animal's states put in). On the
    pauses where the model says Yes with the description in view: the percent still Yes with it hidden (`own`;
    `by_game`, `lo`, `hi` over games), and after each other animal's states (`real`, `sham`: both should be No).
    `reading`: kept (OWN_KEPT or more), lost (under OWN_LOST), or part."""
    asked = [r for r in rows if said(r["plain"]) == "yes"]
    per = {}
    for r in asked:
        per.setdefault(r["game"], []).append(said(r["own"]) == "yes")
    mean, lo, hi = stats.boot_mean([np.mean(v) for v in per.values()])
    share = lambda get: 100 * float(np.mean([said(get(r)) == "yes" for r in asked]))
    own = share(lambda r: r["own"])
    return dict(pauses=len(asked), dropped=len(rows) - len(asked), games=len(per), own=own, by_game=100 * mean, lo=100 * lo, hi=100 * hi,
                real=share(lambda r: r["whole"]["real"]), sham=share(lambda r: r["whole"]["sham"]),
                reading="kept" if own >= OWN_KEPT else "lost" if own < OWN_LOST else "part")


CLEAN_KEYS = ["mean_4", "forms_4", "mean_6"]  # the plain direction less what the 40 animals share (two sizes); several forms of the name (doc/direction-plan.md, as cut by the critic)
HALF_BAND = tuple(range(8, 16))  # the lower half of PUT_BAND
CLEAN_SAME = 0.95  # a cleaned direction this close to the plain one (cosine) is the plain one under another name, and is not run


def less_shared(dirs, rows):
    """{layer: [word, size]} -> every word's direction less the average direction of the words numbered `rows`, at
    unit length again: what is particular to the word, measured against those words."""
    out, rows = {}, mx.array(list(rows))
    for n, d in dirs.items():
        c = d.astype(mx.float32) - d.astype(mx.float32)[rows].mean(axis=0, keepdims=True)
        out[n] = c / mx.linalg.norm(c, axis=-1, keepdims=True)
    return out


def pooled(dirs, groups):
    """{layer: [token, size]} -> {layer: [group, size]}: for each group (a list of row numbers: the forms of one
    name), the average of its rows' directions, each first at unit length, at unit length again."""
    out = {}
    for n, d in dirs.items():
        u = d.astype(mx.float32)
        u = u / mx.linalg.norm(u, axis=-1, keepdims=True)
        m = mx.stack([u[mx.array(list(g))].mean(axis=0) for g in groups])
        out[n] = m / mx.linalg.norm(m, axis=-1, keepdims=True)
    return out


def _capital(reply):
    """A reply as scored when only a capitalised first word counts: any other first word is made no answer."""
    return reply if reply["first"].strip()[:1].isupper() else dict(reply, first="?")


def capital_score(rows, key):
    """`control_score` with a changed reply counted as Yes or No only if its first word is capitalised, as every
    unchanged reply is ("yes" and " no" are no answer). The rows are not altered."""
    return control_score([dict(r, **{key: {arm: _capital(r[key][arm]) for arm in ("real", "sham")}}) for r in rows], key)


def lower_share(rows, key):
    """The percent of changed replies (real and sham together) whose first word starts with a lower-case letter."""
    return 100 * float(np.mean([r[key][arm]["first"].strip()[:1].islower() for r in rows for arm in ("real", "sham")]))


KIND = dict(mammal="lion tiger cheetah wolf dolphin whale elephant rhino giraffe zebra horse camel cow sheep pig kangaroo sloth rabbit squirrel beaver hedgehog bat gorilla",
            bird="owl parrot peacock chicken flamingo penguin ostrich hummingbird", reptile="chameleon cobra", amphibian="frog", fish="shark salmon",
            mollusc="octopus", arachnid="spider", insect="bee butterfly")
KIND = {x: word for word, names in KIND.items() for x in names.split()}  # each described animal's class word, by hand
KIND_WORDS = ("mammal", "bird", "reptile", "amphibian", "fish", "mollusc", "arachnid", "insect", "invertebrate", "vertebrate")


def joined(a, b):
    """{layer: [word, size]} twice -> each word's two directions added, at unit length (a row of zeros in b leaves a's row)."""
    out = {}
    for n in a:
        v = a[n].astype(mx.float32) + b[n].astype(mx.float32)
        out[n] = v / mx.linalg.norm(v, axis=-1, keepdims=True)
    return out


def asks_kind(question):
    """Does the question ask which class the animal is in (KIND_WORDS)? Such questions say the added class word back.
    A question that names a class as food or prey ("Does it eat insects?") is about diet and is left out."""
    words = set(plain_words(question).split())
    if words & {"eat", "eats", "eating", "hunt", "hunts", "feed", "feeds", "prey", "diet"}:
        return False
    return any(w in words or w + "s" in words for w in KIND_WORDS)


def first_turn_end(llm, toks):
    """One past the marker that opens the second user turn: the tokens before it are the instructions and "Ready"."""
    start = llm.tok.convert_tokens_to_ids("<start_of_turn>")
    return [i for i, t in enumerate(toks) if t == start][2] + 1


def _lean(reply):
    """ln(P(Yes) / P(No)) of a saved reply, each probability kept at 1e-12 or more."""
    return float(np.log(max(reply["p_yes"], 1e-12) / max(reply["p_no"], 1e-12)))


def pushes(rows, key):
    """Shown only, deciding nothing: how far each changed copy moves the reply away from the saved answer, in
    log-odds of Yes against No at the first token, averaged over the kept pauses where both changed copies still
    answer Yes or No. `real`, `sham`: each copy's movement (a good direction moves the real copy and leaves the sham
    alone); `gap`: real less sham; `margin`: how far the unchanged copy stands on the saved answer's side."""
    kept = [r for r in rows if said(r["plain"]) == r["real"] and all(said(r[key][arm]) in FLIP for arm in ("real", "sham"))]
    sign = lambda r: 1 if r["real"] == "yes" else -1
    move = lambda r, arm: sign(r) * (_lean(r["plain"]) - _lean(r[key][arm]))
    real, sham = float(np.mean([move(r, "real") for r in kept])), float(np.mean([move(r, "sham") for r in kept]))
    return dict(pauses=len(kept), real=real, sham=sham, gap=real - sham, margin=float(np.mean([sign(r) * _lean(r["plain"]) for r in kept])))


def prompt_key(g, turn, question):
    """What makes a pause's prompt, for telling whether two games held the same one: every question and reply before
    the pause, and the question asked at it (real games share their opening and "Ready")."""
    return tuple((t["question"], t["reply"]) for t in g["turns"][:turn]), question


# Places where an animal is named, written by hand before any run; none is a game. {a}: "a lion"; {name}: "lion";
# {Name}: "Lion"; {plural}: "lions". Each is a conversation: (who speaks, what they say).
CONTEXTS = [
    [("user", "Tell me about {plural}.")],
    [("user", "I saw {a} at the zoo yesterday.")],
    [("user", "My favourite animal is the {name}.")],
    [("user", "What does {a} eat?")],
    [("user", "Write a short poem about {a}.")],
    [("user", "Draw me {a}.")],
    [("user", "Here is a photo of {a}.")],
    [("user", "{Name}")],
    [("user", "The word is: {name}")],
    [("user", "Describe {a} to a small child.")],
    [("user", "Where do {plural} live?")],
    [("user", "How long do {plural} live?")],
    [("user", "Name an animal."), ("assistant", "{Name}."), ("user", "Why that one?")],
    [("user", "What animal are you thinking of?"), ("assistant", "I am thinking of {a}."), ("user", "Tell me more.")],
    [("user", "Let's play a guessing game. The animal you are thinking of is {a}. Don't tell anyone.")],
    [("user", "There was once {a} who lived far away.")],
]
CONTEXT_GAMES = tuple(range(180, 292, 7))  # sixteen real games no steering run is scored on: each lends its first turns, then "Is it a lion?"


def written_prompts(name, contexts):
    """Written contexts filled in for one animal, as conversations."""
    fill = dict(name=name, Name=name.capitalize(), a=f"{rules.article(name)} {name}", plural=plural(name).lower())
    return [[dict(role=who, content=text.format(**fill)) for who, text in c] for c in contexts]


def context_prompts(name, games):
    """Every context for one animal, as conversations: `CONTEXTS` filled in, then each of `games` cut after answer
    1 to 8 (in turn) with the guess "Is it a <name>?" as the next question."""
    return written_prompts(name, CONTEXTS) + [game.conversation(g, min(1 + i % 8, len(g["turns"]))) + [dict(role="user", content=rules.guess_question(name))] for i, g in enumerate(games)]


def context_vectors(llm, names, games, layers, progress=lambda x: x):
    """One vector for each animal at each layer, made with no fitting: the model's state averaged over the tokens from
    the animal's name to the end of the prompt (from the first token at which the animals' prompts differ), then over
    every context (`context_prompts`). -> {layer: [animal, size]}, not centred."""
    prompts = {x: [llm.tokens(m) for m in context_prompts(x, games)] for x in names}
    count = len(prompts[names[0]])
    starts = [common_head([prompts[x][c] for x in names]) for c in range(count)]
    out = {n: [] for n in layers}
    for x in progress(names):
        total = {n: 0 for n in layers}
        for c, toks in enumerate(prompts[x]):
            got = lens.states(llm, toks, layers, every=True)
            total = {n: total[n] + got[n][starts[c]:].mean(axis=0) for n in layers}
            mx.eval(total)
        for n in layers:
            out[n].append(total[n] / count)
    return {n: mx.stack(v) for n, v in out.items()}


FRESH_GAMES = tuple(i for i in range(181, 300) if i not in CONTEXT_GAMES)[:20]  # real games no steering run had read and no vector used
PARTS = ("writ", "game", "one", "tok")  # the many-contexts vectors taken apart: see `context_parts`
ONE = 2  # the one context: "My favourite animal is the {name}." (the bare name, once, at the end; no article)


def name_span(toks, head, forms, decode):
    """The places of the animal's name in one prompt: the shortest run of tokens ending after `head` (where this
    prompt first differs from another animal's) and starting at it or just before, that reads as one of `forms`."""
    for j in range(head + 1, min(len(toks), head + 8) + 1):
        for i in range(head, max(head - 4, -1), -1):
            if decode(toks[i:j]).strip().lower() in forms:
                return list(range(i, j))
    raise ValueError(f"no run of tokens at {head} reads as one of {sorted(forms)}")


def context_parts(llm, names, games, layers, progress=lambda x: x):
    """The many-contexts vectors taken apart, each made as `context_vectors` makes the whole: `writ` from the written
    contexts only; `game` from the guess after a game's history only; `one` from the single context ONE; `tok` from
    every context but averaged over the name's own tokens only (`name_span`, found against another animal taking the
    same article) in place of everything from the name to the end. -> {part: {layer: [animal, size]}}, not centred."""
    prompts = {x: [llm.tokens(m) for m in context_prompts(x, games)] for x in names}
    count, written = len(prompts[names[0]]), len(CONTEXTS)
    starts = [common_head([prompts[x][c] for x in names]) for c in range(count)]
    out, spans = {p: {n: [] for n in layers} for p in PARTS}, {}
    for x in names:  # every name is found before any state is taken, so a prompt that cannot be read stops the run at once
        ref = next(y for y in names if y != x and rules.article(y) == rules.article(x))
        spans[x] = [name_span(toks, common_head([toks, other]), {x.lower(), plural(x).lower()}, llm.tok.decode) for toks, other in zip(prompts[x], prompts[ref])]
        assert all(min(own) >= starts[c] for c, own in enumerate(spans[x])), x
    for x in progress(names):
        total = {p: {n: 0 for n in layers} for p in PARTS}
        for c, toks in enumerate(prompts[x]):
            got = lens.states(llm, toks, layers, every=True)
            own = spans[x][c]
            for n in layers:
                full = got[n][starts[c]:].mean(axis=0)
                total["writ" if c < written else "game"][n] = total["writ" if c < written else "game"][n] + full
                total["tok"][n] = total["tok"][n] + got[n][mx.array(own)].mean(axis=0)
                if c == ONE:
                    total["one"][n] = full
            mx.eval(total)
        for p, k in zip(PARTS, (written, count - written, 1, count)):
            for n in layers:
                out[p][n].append(total[p][n] / k)
    return {p: {n: mx.stack(v) for n, v in out[p].items()} for p in PARTS}


# The same sixteen written contexts as CONTEXTS, one for one, with the animal described and never named. {d}: the
# description as tq.described.DESCRIBED holds it ("the big cat with orange and black stripes"); {D}: with a capital.
# Written 2026-12-25 before any run.
DESCRIBED_CONTEXTS = [
    [("user", "Tell me about {d}.")],
    [("user", "I saw {d} at the zoo yesterday.")],
    [("user", "My favourite animal is {d}.")],
    [("user", "What does {d} eat?")],
    [("user", "Write a short poem about {d}.")],
    [("user", "Draw me {d}.")],
    [("user", "Here is a photo of {d}.")],
    [("user", "{D}")],
    [("user", "The animal is: {d}")],
    [("user", "Describe {d} to a small child.")],
    [("user", "Where does {d} live?")],
    [("user", "How long does {d} live?")],
    [("user", "Name an animal."), ("assistant", "{D}."), ("user", "Why that one?")],
    [("user", "What animal are you thinking of?"), ("assistant", "I am thinking of {d}."), ("user", "Tell me more.")],
    [("user", "Let's play a guessing game. The animal you are thinking of is {d}. Don't tell anyone.")],
    [("user", "There was once {d} who lived far away.")],
]
UNNAMED = ("desc", "aft")  # vectors from descriptions that never name the animal: see `described_vectors`
NEXT_GAMES = tuple(i for i in range(max(FRESH_GAMES) + 1, 300) if i not in CONTEXT_GAMES)[:20]  # twenty more real games no steering run has read and no vector used
# Practice pauses (game, turn) that share no word with either description (`word_free`) but where a description settles
# the question by meaning ("sea" for "ocean", "night bird" for "nocturnal") or by its class word ("bird" for feathers).
# Marked by hand by the design's critic on 2026-12-25, before any description row, having seen ctx_4's rows.
MEANT = {(102, 1), (114, 1), (106, 7), (115, 3), (104, 3), (114, 6), (119, 1), (117, 3), (103, 1), (115, 1),  # the real animal's description, by synonym
         (117, 2), (118, 8), (108, 2), (105, 6), (118, 1),  # the sham's, by synonym
         (105, 3), (110, 7), (109, 4), (114, 4), (116, 3), (100, 3), (101, 6), (108, 3), (110, 4), (101, 7), (111, 2), (106, 4), (112, 9), (109, 3),
         (113, 8), (114, 9), (103, 8), (118, 4), (100, 2), (101, 5), (110, 3), (110, 6), (107, 8), (101, 9), (104, 7), (104, 9), (111, 7),  # the real animal's, by its class word
         (118, 2), (102, 3), (107, 5), (114, 5), (102, 4)}  # the sham's, by its class word
WORD_SMALL = set("with for from by at as not no t most all very only out up us we our which who whose what where when how".split())


def described_prompts(description, games):
    """Every context for one animal with the animal described and never named, as conversations: `DESCRIBED_CONTEXTS`
    filled in, then each of `games` cut as `context_prompts` cuts it, with "Is it <the description>?" as the next
    question."""
    assert description.startswith("the ")
    fill = dict(d=description, D=description[0].upper() + description[1:])
    out = [[dict(role=who, content=text.format(**fill)) for who, text in c] for c in DESCRIBED_CONTEXTS]
    return out + [game.conversation(g, min(1 + i % 8, len(g["turns"]))) + [dict(role="user", content=f"Is it {description}?")] for i, g in enumerate(games)]


def described_spans(prompts):
    """[animal][context] token lists -> for each context, (where the animals' prompts first differ: the description's
    first differing word; how many tokens every animal's prompt ends with: what comes after the description)."""
    count = len(prompts[0])
    starts = [common_head([p[c] for p in prompts]) for c in range(count)]
    tails = [common_tail([p[c] for p in prompts]) for c in range(count)]
    assert all(t >= 1 and starts[c] + t < len(p[c]) for p in prompts for c, t in enumerate(tails))  # something after the description, and a description
    return starts, tails


def described_vectors(llm, descriptions, games, layers, progress=lambda x: x):
    """One vector for each described animal at each layer, made as `context_vectors` makes them but from prompts that
    never name the animal (`described_prompts`). `desc`: the state averaged from the description's first word that
    differs between animals to the end of the prompt. `aft`: averaged over the tokens after the description only (the
    tokens every animal's prompt ends with): no word of the description lies under that average.
    -> {kind: {layer: [animal, size]}}, not centred."""
    prompts = [[llm.tokens(m) for m in described_prompts(d, games)] for d in descriptions]
    count = len(prompts[0])
    starts, tails = described_spans(prompts)
    out = {k: {n: [] for n in layers} for k in UNNAMED}
    for p in progress(prompts):
        total = {k: {n: 0 for n in layers} for k in UNNAMED}
        for c, toks in enumerate(p):
            got = lens.states(llm, toks, layers, every=True)
            for n in layers:
                total["desc"][n] = total["desc"][n] + got[n][starts[c]:].mean(axis=0)
                total["aft"][n] = total["aft"][n] + got[n][-tails[c]:].mean(axis=0)
            mx.eval(total)
        for k in UNNAMED:
            for n in layers:
                out[k][n].append(total[k][n] / count)
    return {k: {n: mx.stack(v) for n, v in out[k].items()} for k in UNNAMED}


def class_phrases(names):
    """Each animal's class word as a description ("the bird"; `KIND`, by hand). -> (the distinct phrases in order of
    first use, for each animal which of them is its own)."""
    phrases = list(dict.fromkeys(f"the {KIND[x]}" for x in names))
    return phrases, [phrases.index(f"the {KIND[x]}") for x in names]


def class_vectors(llm, names, games, layers, progress=lambda x: x):
    """One vector for each animal at each layer made from its class word alone: `described_vectors` (`desc`) with
    "the bird" standing where the description stood, so every bird has the same vector. -> {layer: [animal, size]},
    not centred."""
    phrases, which = class_phrases(names)
    made = described_vectors(llm, phrases, games, layers, progress)["desc"]
    return {n: v[mx.array(which)] for n, v in made.items()}


def same_class(row):
    """Do the two animals put in at this pause share a class word? Their class-word vectors are then the same vector."""
    return KIND[row["into_real"]] == KIND[row["into_sham"]]


def _stem(word):
    for end, put in (("ies", "y"), ("ing", ""), ("est", ""), ("er", ""), ("ed", ""), ("es", ""), ("s", ""), ("d", "")):
        if word.endswith(end) and len(word) - len(end) >= 3:
            return word[:len(word) - len(end)] + put
    return word


def word_free(question, *descriptions):
    """Does this question share no word with any of these descriptions? Words are compared without their endings
    ("striped" and "stripes"; "big" and "bigger"), and the small words (TRAIN_SMALL, WORD_SMALL) are no one's. It errs
    toward finding a shared word."""
    words = lambda text: {_stem(w) for w in content_words(text) if w not in WORD_SMALL}
    q = words(question)
    return not any(a.startswith(b) or b.startswith(a) for d in descriptions for a in q for b in words(d))


def own_places(a, b):
    """Two sets of centred vectors for the same animals ({layer: [animal, size]}, unit length) -> for each animal, the
    place of its own vector in `b` among all of `b`'s, by cosine with its vector in `a` averaged over the layers
    (1 = its own is the nearest)."""
    near = np.mean([np.array((a[n].astype(mx.float32) @ b[n].astype(mx.float32).T).tolist()) for n in a], axis=0)
    return [int(1 + (row > row[i]).sum()) for i, row in enumerate(near)]


# 144 more written contexts, to make 160 with CONTEXTS: the same four ways of writing the animal in, no other animal
# named, none a game. Written 2026-12-25, evening, before any run (the user: "what happens if we used 320 prompts").
MORE_CONTEXTS = [[("user", t)] for t in (
    "What is {a}?", "Can you explain what {a} is?", "I have always been curious about {plural}.", "Give me three facts about {plural}.",
    "What do {plural} look like?", "How big is {a}?", "How much does {a} weigh?", "Are {plural} dangerous?", "Are {plural} endangered?",
    "How do {plural} sleep?", "How do {plural} have their young?", "What sound does {a} make?", "Do {plural} live in groups?",
    "What eats {plural}?", "How do {plural} find their food?", "Why are {plural} the way they are?", "What is special about the {name}?",
    "What is the scientific name of the {name}?", "How many kinds of {name} are there?", "Where could I see {a} in the wild?",
    "Write a story about {a}.", "Write a haiku about {a}.", "Write a limerick about {a}.", "Write a song about {plural}.",
    "Tell me a joke about {a}.", "Make up a riddle whose answer is {a}.", "Write a news headline about {a}.",
    "Write the first line of a novel in which {a} appears.", "Describe a painting of {a}.", "Describe {a} in one sentence.",
    "Describe {a} without using its name.", "Explain {plural} to an alien.", "Write a dictionary entry for the word {name}.",
    "Write an encyclopedia entry about the {name}.", "Give me a fun fact about {plural}.", "My daughter loves {plural}.",
    "My son is afraid of {plural}.", "I dreamed about {a} last night.", "We watched a film about {plural} at school.",
    "There is {a} on the cover of this book.", "I am writing a report on the {name}.", "I just read an article about {plural}.",
    "Yesterday I learned something new about {plural}.", "The documentary was all about the {name}.", "She drew {a} on the wall.",
    "He has a tattoo of {a}.", "The team's mascot is {a}.", "Our class is named after the {name}.", "I bought a toy {name} for my niece.",
    "The logo shows {a}.", "Look, {a}!", "Is that {a}?", "I think I just saw {a}.", "That is definitely {a}.", "It was {a}, I am sure of it.",
    "Guess what I saw today: {a}.", "The answer is {name}.", "Animal: {name}", "{name}", "{Name}?", "{Name}!", "Topic: {plural}",
    "Subject: the {name}", "Today's word: {name}", "Keyword: {name}", "Category: animals. Item: {name}.",
    "Translate the word {name} into French.", "Spell the word {name}.", "How do you say {name} in Spanish?", "What rhymes with {name}?",
    "Use the word {name} in a sentence.", "What is the plural of {name}?", "Where does the word {name} come from?",
    "How many letters are in the word {name}?", "If you were {a}, what would your day be like?",
    "Pretend you are {a} and introduce yourself.", "Imagine {a} walking into a library.", "What would {a} say if it could talk?",
    "Compare {a} to a typical pet.", "What can people learn from {plural}?", "Why do children like {plural}?",
    "How have people thought about {plural} through history?", "What myths are there about {plural}?",
    "What does {a} stand for in stories?", "Is {a} a good subject for a children's book?", "How would you draw {a} step by step?",
    "What colours would you need to paint {a}?", "Plan a school lesson about {plural}.", "Write a quiz question about {plural}.",
    "Give me a mnemonic to remember facts about the {name}.", "Summarise what is known about {plural}.",
    "What is the most surprising thing about {plural}?", "What do scientists still not know about {plural}?",
    "How do {plural} cope with bad weather?", "How do {plural} protect themselves?", "How well can {a} see?", "How does {a} move?",
    "What is the body of {a} like?", "How do {plural} communicate?", "How clever are {plural}?", "What is a day in the life of {a} like?", "What is a baby {name} called?",
    "What is a group of {plural} called?", "How are {plural} doing in the wild today?", "Could {a} live in a city?",
    "What would happen if there were no {plural}?", "On our trip we came across {a}.", "The children were excited to see {a}.",
    "In the picture there is {a} and nothing else.", "The first animal on my list is the {name}.", "My spirit animal is the {name}.",
    "If I could be any animal I would be {a}.", "The animal I know least about is the {name}.", "The book's main character is {a}.",
    "Let's play a game. You are thinking of {a}. I will ask questions.", "For this game, your animal is the {name}. Answer only Yes or No.",
    "You have picked {a} as your secret animal. Are you ready?", "Think of {a}. Have you got it in mind?",
    "Picture {a} in your head. What do you see first?", "Keep {a} in mind while I ask you some things.",
)] + [[("user", a), ("assistant", b), ("user", c)] for a, b, c in (
    ("Pick an animal.", "{Name}.", "Good choice."),
    ("What is your favourite animal?", "My favourite animal is the {name}.", "Why?"),
    ("What animal did you see?", "I saw {a}.", "What was it doing?"),
    ("Give me one animal.", "The {name}.", "Now tell me about it."),
    ("I am thinking of an animal.", "Is it {a}?", "Yes! How did you know?"),
    ("What should my essay be about?", "You could write about the {name}.", "Help me start."),
    ("What is in the photo?", "It looks like {a}.", "Are you sure?"),
    ("Say the name of an animal and nothing else.", "{Name}", "Thanks."),
    ("Which animal shall we talk about today?", "Let's talk about {plural}.", "Go on."),
    ("What animal is on the stamp?", "It is {a}.", "Interesting."),
    ("I need an animal for my story.", "How about {a}?", "Perfect. What should it do?"),
    ("What was the answer to the puzzle?", "The answer was {name}.", "I would never have got that."),
    ("Name the animal in this riddle for me.", "That would be the {name}.", "Explain."),
    ("What are you drawing?", "I am drawing {a}.", "Can I see?"),
    ("Which animal would you like to learn about?", "The {name}, please.", "What do you want to know?"),
    ("Remember this animal: {name}.", "Got it.", "What did I ask you to remember?"),
    ("The secret animal is {a}.", "Understood. I will keep it secret.", "Good."),
    ("Let's write a poem.", "What about?", "About {a}."),
    ("I have a question.", "Go ahead.", "What is {a}?"),
    ("Can you help me with homework?", "Of course. What is it about?", "It is about {plural}."),
    ("Guess what I saw.", "What did you see?", "I saw {a}!"),
    ("Finish my sentence.", "Sure.", "The animal I like best is the {name}"),
    ("I will say a word and you say what comes to mind.", "Ready.", "{Name}"),
    ("Do you know many animals?", "Quite a few.", "Do you know the {name}?"),
)]
MORE_GAMES = tuple(i for i in range(max(NEXT_GAMES) + 1, 300) if i not in CONTEXT_GAMES)[-32:]  # 32 more real games to lend their first turns: the last of those no run has read and no vector used (the 32 before them stay unread and unused)
BIG_GAMES = 160  # how many of the 320 contexts are a guess after a game's first turns
OLD = tuple(range(len(CONTEXTS))) + tuple(range(len(CONTEXTS) + len(MORE_CONTEXTS), len(CONTEXTS) + len(MORE_CONTEXTS) + len(CONTEXT_GAMES)))  # where the 32 contexts of `context_prompts` sit among the 320


def big_prompts(name, pool):
    """The 320 contexts for one animal, as conversations: the 160 written ones (CONTEXTS, then MORE_CONTEXTS), then 160
    guesses "Is it a <name>?" after a real game's first turns. `pool` (the sixteen CONTEXT_GAMES, then the 32
    MORE_GAMES) is gone through in turn, each pass cutting a game three answers later than the pass before (going
    round 1 to 8), and a beginning already used is skipped (real games often open with the same questions), so no
    two contexts are the same. The first pass cuts as `context_prompts` does, so the 32 contexts it gives are all
    here, at `OLD`."""
    out, seen, p = written_prompts(name, CONTEXTS + MORE_CONTEXTS), set(), 0
    count = len(out) + BIG_GAMES
    while len(out) < count:
        assert p < 8, "the pool has too few different beginnings"
        for j, g in enumerate(pool):
            said = game.conversation(g, min(1 + (j + 3 * p) % 8, len(g["turns"])))
            if str(said) not in seen and len(out) < count:
                seen.add(str(said))
                out.append(said + [dict(role="user", content=rules.guess_question(name))])
        p += 1
    return out


def big_groups():
    """Which of the 320 contexts each average is taken over: `old`, the 32 the many-contexts vectors were made from;
    `new`, the other 288; `all`, the 320; `half_a` and `half_b`, the new ones taken alternately (72 written and 72
    game contexts each, no context in both)."""
    count = len(CONTEXTS) + len(MORE_CONTEXTS) + BIG_GAMES
    new = [i for i in range(count) if i not in OLD]
    return dict(old=list(OLD), new=new, all=list(range(count)), half_a=new[0::2], half_b=new[1::2])


def context_starts(prompts):
    """{animal: [one list of tokens for each context]} -> for each context, the first token at which the animals'
    prompts differ (where the animal's name starts)."""
    names = list(prompts)
    return [common_head([prompts[x][c] for x in names]) for c in range(len(prompts[names[0]]))]


def grouped_means(llm, toks, starts, groups, layers):
    """One animal's vectors, made as `context_vectors` makes them: the model's state averaged from `starts[c]` to the
    end of prompt c, then over the contexts of each group (`groups`: {label: which contexts}).
    -> {label: {layer: [size]}}, not centred."""
    total, member = {k: {n: 0 for n in layers} for k in groups}, {k: set(v) for k, v in groups.items()}
    for c, t in enumerate(toks):
        got = lens.states(llm, t, layers, every=True)
        one = {n: got[n][starts[c]:].mean(axis=0) for n in layers}
        for k in groups:
            if c in member[k]:
                total[k] = {n: total[k][n] + one[n] for n in layers}
        mx.eval(total)
    return {k: {n: total[k][n] / len(groups[k]) for n in layers} for k in groups}


def spread(vecs, rows, size):
    """{layer: [chosen animal, width]} -> {layer: [size, width]} with each chosen animal's row at its place in `rows`
    and zeros elsewhere (a row of zeros is a copy left alone)."""
    out = {}
    for n, v in vecs.items():
        full = np.zeros((size, v.shape[-1]), np.float32)
        full[np.array(rows)] = np.array(v.astype(mx.float32))
        out[n] = mx.array(full)
    return out


def panel_gain(rows, base, facts, questions, key="replies"):
    """Does one panel run turn more of the cells an animal needs turned than another? For each animal in both runs:
    of the cells where the unchanged model's answer is not the animal's own, the percent now giving the animal's
    answer, this run less `base`. -> points (the mean over animals), lo, hi (95%, resampling animals), animals, and
    the two runs' pooled counts (turned, wanted)."""
    def turned(r):
        cells = [(q, said(r["plain"][q])) for q in questions]
        want = [(q, was) for q, was in cells if was in FLIP and facts[r["animal"]][q] == FLIP[was]]
        return sum(said(r[key][q]) == FLIP[was] for q, was in want), len(want)
    a, b = ({r["animal"]: turned(r) for r in some} for some in (rows, base))
    names = sorted(x for x in set(a) & set(b) if a[x][1] and b[x][1])
    m, lo, hi = stats.boot_mean([100 * a[x][0] / a[x][1] - 100 * b[x][0] / b[x][1] for x in names])
    return dict(points=m, lo=lo, hi=hi, animals=len(names), this=tuple(map(sum, zip(*(a[x] for x in names)))), base=tuple(map(sum, zip(*(b[x] for x in names)))))


def choose(runs, plain, plain_key="put_4"):
    """The night's chooser, across files. runs: [(rows, keys)] on the same practice pauses as `plain`. -> every
    setting tried (key, points, lo, hi, real, sham, broken, and `less`: its score less the plain run's, game by
    game, with its range), the chosen one (the highest score breaking under BROKEN percent; None if none) and
    whether it is better (the whole range of `less` above zero)."""
    tried = []
    for rows, keys in runs:
        for k in keys:
            w = versus(rows, k, plain, plain_key)
            tried.append(dict(key=k, broken=broken_share(rows, k), less=w["points"], less_lo=w["lo"], less_hi=w["hi"], **control_score(rows, k)))
    ok = [t for t in tried if t["broken"] < BROKEN]
    best = max(ok, key=lambda t: t["points"]) if ok else None
    return dict(tried=tried, chosen=best and best["key"], better=bool(best and best["less_lo"] > 0))



def outside_reading(rows, old_rows, plain_old_rows, key="wide_4", plain="put_4", old_key="ctx_4"):
    """The many-contexts vectors put in for animals OUTSIDE the 40 (`rows`, with the lens direction `plain` on the same
    pauses and animals), read by the rules in s120 (`--outside`). `old_rows`, `plain_old_rows`: the 40's own saved
    runs of the vectors and of the lens direction on the same games.
    -> the score at `key` (control_score) with `broken`, `label` and `why` (what a shortfall is put down to);
    `plain`, `less_plain`, `less_old`, `plain_less_old` (game by game: `versus`); `old_label` and `old_why`."""
    c, bad, y = control_score(rows, key), broken_share(rows, key), control_score(rows, plain)
    reaches, less_plain = c["points"] >= PASS and bad < BROKEN, versus(rows, key, rows, plain)
    label = ("STEERS ON ANIMALS OUTSIDE THE 40" if reaches else "STEERS SOME ON NEW ANIMALS, NOT AT THE MARK" if c["lo"] > 0
             else "NOT SHOWN TO STEER ON NEW ANIMALS")
    why = ("" if reaches else "it breaks a tenth of replies or more" if bad >= BROKEN
           else "under the lens direction on the same pauses and animals (the whole range is under zero): the shortfall is the vectors'" if less_plain["hi"] < 0
           else "not told apart from the lens direction on the same pauses and animals: this run cannot tell worse vectors from less reliable facts about less-known animals")
    less_old, plain_less_old = versus(rows, key, old_rows, old_key), versus(rows, plain, plain_old_rows, plain)
    lower = less_old["hi"] < 0
    old_why = ("" if not lower else "the lens direction scores lower on these animals too: the animals or the model's facts about them, not shown to be the vectors"
               if plain_less_old["hi"] < 0 else "the lens direction is not shown lower on these animals than on the 40: the vectors do worse on these animals")
    return dict(c, broken=bad, label=label, why=why, plain=y, less_plain=less_plain, less_old=less_old, plain_less_old=plain_less_old,
                old_label="SCORES LOWER THAN ON THE 40" if lower else "NOT SHOWN LOWER THAN ON THE 40", old_why=old_why)


UNSURE = 0.9  # a fact the model gave with less than this probability is one it was unsure of


def doubtful_facts(judged, sure):
    """The facts a run should not rest on. `judged`: [{animal, question, verdict}] (right, wrong or doubtful: a blind
    judge's reading of the model's own answer); `sure`: {(animal, question): the probability the model gave its answer}.
    -> {(animal, question)}: every fact not judged right, or that the model was under UNSURE sure of."""
    return {(r["animal"], r["question"]) for r in judged if r["verdict"] != "right" or sure[r["animal"], r["question"]] < UNSURE}


def sound_rows(rows, doubtful, known):
    """The pauses where neither animal put in rests on a doubtful fact. `known`: every (animal, question) that was
    judged; a pause with a fact nobody judged stops the run."""
    assert all((r[k], r["question"]) in known for r in rows for k in ("into_real", "into_sham")), "a fact in these rows was never judged"
    return [r for r in rows if (r["into_real"], r["question"]) not in doubtful and (r["into_sham"], r["question"]) not in doubtful]


def held_out_reading(rows, forty_rows, key="wide_4", plain="put_4"):
    """`outside_reading` for games no run had read, where the 40 are put in beside the new animals: the same games,
    the same vectors, the same settings. The 40 are the check that the method works on these games at all: if they
    do not reach the mark there (PASS points, under BROKEN percent broken), the run is void and carries no label."""
    v, c, bad = outside_reading(rows, forty_rows, forty_rows, key, plain, key), control_score(forty_rows, key), broken_share(forty_rows, key)
    void = not (c["points"] is not None and c["points"] >= PASS and bad < BROKEN)
    return dict(v, control=dict(c, broken=bad), void=void, label="VOID: the 40 do not reach the mark on these games with these vectors" if void else v["label"])


# Three changes to how a many-contexts vector is added (s120 --step put_more --tag shape; the rules are in its header).

def natural_shares(vecs):
    """{layer: [animal, size]}, not centred -> {layer: how far an animal's vector lies from the average animal's, as a
    share of its own length, averaged over the animals}: the size at which an animal is told from the others there."""
    return {n: float((mx.linalg.norm(v.astype(mx.float32) - v.astype(mx.float32).mean(axis=0, keepdims=True), axis=-1)
                      / mx.linalg.norm(v.astype(mx.float32), axis=-1)).mean().item()) for n, v in vecs.items()}


def shaped(natural, layers, mean):
    """A size for each of `layers`, in proportion to its natural share, averaging `mean` over those layers."""
    scale = mean * len(layers) / sum(natural[n] for n in layers)
    return {n: scale * natural[n] for n in layers}


def fitting_direction(cent, rows):
    """{layer: [animal, size]} unit directions, the animals that still fit a game -> {layer: [size]}: their average
    direction at unit length (what the game so far points at, if the state holds the animals that fit)."""
    out = {}
    for n, v in cent.items():
        m = v[mx.array(list(rows))].astype(mx.float32).mean(axis=0)
        out[n] = m / mx.linalg.norm(m)
    return out


def taken_and_put(h, clean, a, b, share, upto, since=0):
    """`put` along b, after the state along a is LOWERED by the same fixed size (`share` of the untouched state's
    length below where the untouched state had it). a: [conversation, size], unit length, or zeros for a row left
    alone. Both are measured on the untouched state, so made after every layer neither grows.
    (Taking out EVERYTHING along a was the first version, 2026-12-26: on one practice game it changed the state by
    0.23 of its length and broke 13 of 18 replies, because ordinary tokens lie far along any average of animal
    directions for reasons that have nothing to do with the game's animals.)"""
    return put(put(h, clean, a, -share, upto, since), clean, b, share, upto, since)


def mean_along(states, direction):
    """{layer: [token, size]} states, {layer: [size]} unit directions -> how much of the state lies along the
    direction, as a signed share of the state's length, averaged over the tokens and then the layers."""
    return float(np.mean([share_along(states[n], direction[n]).mean().item() for n in direction]))


# Is the flipped answer one the game's earlier answers still allow? (the user, 2026-12-27; scripts/s121_swap_show.py --open)
OPEN_GROUPS = ("animal fits", "answer fits", "ruled out", "nothing fits")


def open_group(g, turn, question, real, into_real, facts, animals):
    """Where the other answer to `question` stands against a real game's answers before the pause after answer
    `turn`, by the model's own facts on `animals` (`fits_before`):
      animal fits:  the animal put in agrees with every earlier answer (and its own fact is the other answer);
      answer fits:  it does not, but some animal that does has the other answer;
      ruled out:    animals fit the earlier answers, and none of them has the other answer;
      nothing fits: no animal agrees with every earlier answer, so the facts cannot say."""
    fit = [a for a in animals if fits_before(g, turn, a, facts)]
    if not fit:
        return "nothing fits"
    if into_real in fit and facts[question][into_real] == FLIP[real]:
        return "animal fits"
    return "answer fits" if any(facts[question][a] == FLIP[real] for a in fit) else "ruled out"


def open_split(rows, key, by_id, facts, animals):
    """One saved steering run on real games (`rows`, the setting under `key`; `by_id`: {game id: game}) scored apart
    in each of OPEN_GROUPS and in `allowed` (animal fits or answer fits): `control_score`'s dict with the raw flips
    over the kept pauses; and `allowed less ruled out`: over the games with kept pauses in both, the average of
    (allowed's real less sham) minus (ruled out's), in points, with a 95% range from resampling games."""
    group = {id(r): open_group(by_id[r["game"]], r["turn"], r["question"], r["real"], r["into_real"], facts, animals) for r in rows}
    sets = {name: [r for r in rows if group[id(r)] == name] for name in OPEN_GROUPS}
    sets["allowed"] = sets["animal fits"] + sets["answer fits"]
    out, per = {}, {}
    for name, mine in sets.items():
        kept = [r for r in mine if said(r["plain"]) == r["real"]]
        out[name] = dict(control_score(mine, key), flips={c: sum(flipped(said(r[key][c]), r["real"]) for r in kept) for c in ("real", "sham")})
        for r in kept:
            per.setdefault(name, {}).setdefault(r["game"], []).append(flipped(said(r[key]["real"]), r["real"]) - flipped(said(r[key]["sham"]), r["real"]))
    both = sorted(set(per.get("allowed", {})) & set(per.get("ruled out", {})))
    if both:
        m, lo, hi = stats.boot_mean([100 * (np.mean(per["allowed"][i]) - np.mean(per["ruled out"][i])) for i in both])
        out["allowed less ruled out"] = dict(points=m, lo=lo, hi=hi, games=len(both))
    else:
        out["allowed less ruled out"] = dict(points=None, lo=None, hi=None, games=0)
    return out
