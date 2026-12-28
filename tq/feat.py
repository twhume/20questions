"""Feature dictionaries on the model's state: a published list of directions for one layer, trained so that a state
is rebuilt as the sum of a few of them (a sparse autoencoder). Here: read a state as features, and set a feature to a
chosen value. The dictionaries are Gemma Scope 2's for Gemma 3 27B, the chat version (Google DeepMind, CC-BY-4.0).
They are downloaded data: numbers only (safetensors), never code."""
import hashlib
import json
import os
from pathlib import Path

import mlx.core as mx
import numpy as np

from tq import lens, stats, swap

REPO = "google/gemma-scope-2-27b-it"  # on Hugging Face; folder resid_post: the state after a layer
HOME = Path(os.environ.get("TQ_GSCOPE", Path.home() / "20q" / "gscope"))  # where the files sit; not in the repository
DICTS = {  # layer (counted from 0, as tq.lens.states counts): (folder, sha256 of its params.safetensors as published)
    16: ("layer_16_width_65k_l0_medium", "438ba105cbca254d530d8829a7a31a68a467a161b5902ddaf9c24de680a6688a"),
    31: ("layer_31_width_65k_l0_medium", "0526d3814d16a9d76ab89c5a7a97a9379bf81925da0941a0b6eb518b463e7cda"),
    40: ("layer_40_width_65k_l0_medium", "74b9185f0360f4931f386e95615b58e05d9626ee2197fef929f6b84c108a582f"),
}
KEYS = ("w_enc", "b_enc", "threshold", "w_dec", "b_dec")
SELECTIVE = 2  # a feature is an animal's own if it fires this many times as strongly for it as for any other animal


def load(layer):
    """One layer's dictionary: {w_enc [size, width], b_enc [width], threshold [width], w_dec [width, size], b_dec [size]}.
    Refused unless the file is the published one (its checksum)."""
    path, digest = HOME / DICTS[layer][0] / "params.safetensors", hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            digest.update(block)
    assert digest.hexdigest() == DICTS[layer][1], f"{path}: the checksum is not the published file's"
    d = mx.load(str(path))
    assert set(d) == set(KEYS) and d["w_enc"].shape == d["w_dec"].shape[::-1], f"not the layout expected: { {k: v.shape for k, v in d.items()} }"
    return {k: d[k].astype(mx.float32) for k in KEYS}


def trained(layer):
    """The number of features a token the dictionary was trained to use (its config.json's l0)."""
    return json.loads((HOME / DICTS[layer][0] / "config.json").read_text())["l0"]


def features(d, h):
    """States [.., size] -> how strongly each feature is present [.., width]: the state read along the feature's
    reading direction, plus its offset; nought unless that is over the feature's threshold."""
    pre = h.astype(mx.float32) @ d["w_enc"] + d["b_enc"]
    return mx.maximum(pre, 0) * (pre > d["threshold"])  # as published: no scaling of the state, no offset taken off first


def rebuilt(d, acts):
    """Features [.., width] -> the state they add up to [.., size]."""
    return acts @ d["w_dec"] + d["b_dec"]


def explained(h, back):
    """The share of the states' spread (around their average over the tokens) that the rebuilt states account for:
    1 is a perfect rebuild, 0 is no better than giving the average state every time. h, back: [token, size]."""
    h, back = h.astype(mx.float32), back.astype(mx.float32)
    return 1.0 - (((h - back) ** 2).sum() / ((h - h.mean(axis=0, keepdims=True)) ** 2).sum()).item()


def tally(acts):
    """One prompt's features over the tokens counted [token, width] -> {mean: the average over those tokens, total,
    fired: on how many of them the feature was present}, as numpy [width] each."""
    return dict(mean=np.array(acts.mean(axis=0)), total=np.array(acts.sum(axis=0)), fired=np.array((acts > 0).sum(axis=0)))


def natural(tallies):
    """A feature's natural size [width]: its average strength over the tokens where it was present at all, across
    the prompts; nought for a feature that never was."""
    total, fired = sum(t["total"] for t in tallies), sum(t["fired"] for t in tallies)
    return np.where(fired > 0, total / np.maximum(fired, 1), 0.0)


def own_features(acts):
    """acts [animal, width]: each feature's average strength over an animal's prompts. For each animal, its own
    feature: the one that most exceeds its average over the OTHER animals. -> [{feature, own: its strength for
    this animal, others: its average over the others, next: the strongest other animal's, next_animal,
    selective: own is at least SELECTIVE times next}]."""
    acts, out = np.asarray(acts, float), []
    for a in range(len(acts)):
        rest = np.delete(acts, a, axis=0)
        f = int(np.argmax(acts[a] - rest.mean(axis=0)))
        nxt = int(np.argmax(rest[:, f]))
        out.append(dict(feature=f, own=float(acts[a, f]), others=float(rest[:, f].mean()), next=float(rest[nxt, f]),
                        next_animal=nxt + (nxt >= a), selective=bool(acts[a, f] >= SELECTIVE * rest[nxt, f])))
    return out


def reading(rows, forty, key, level=True, present=True, only=None):
    """How well a reading picks out each game's own animal. rows: saved pauses {game, <key>: one score for each animal
    of `forty`}. A pause counts when its own animal is STRICTLY first of the animals (a tie does not count) and, with
    `present`, its own score is above nought as saved (a feature that is silent reads nothing; without this rule a
    row of noughts would be "first"). `level`: each animal's average score over all the pauses is taken off before
    the animals are compared (as tq.swap.reading_places does). `only`: the games counted. -> {top: percent of pauses,
    silent: percent where the own animal's score as saved is not above nought, pauses, games, by_game, lo, hi: the
    same percent as an average over games with a 95% range from resampling games, chance}."""
    scores = np.array([r[key] for r in rows], float)
    own = [forty.index(r["game"]) for r in rows]
    raw = np.array([s[i] for s, i in zip(scores, own)])
    if level:
        scores = scores - scores.mean(axis=0, keepdims=True)
    top = [bool(s[i] > np.delete(s, i).max()) and bool(v > 0 or not present) for s, i, v in zip(scores, own, raw)]
    kept = [j for j, r in enumerate(rows) if only is None or r["game"] in only]
    per = {}
    for j in kept:
        per.setdefault(rows[j]["game"], []).append(top[j])
    mean, lo, hi = stats.boot_mean([float(np.mean(v)) for v in per.values()])
    return dict(top=100 * float(np.mean([top[j] for j in kept])), silent=100 * float(np.mean([raw[j] <= 0 for j in kept])), pauses=len(kept),
                games=len(per), by_game=100 * mean, lo=100 * lo, hi=100 * hi, chance=100 / len(forty))


def auc(yes, no):
    """The chance that a unit with the attribute scores above a unit without it (a tie counts half): 1 tells them
    apart perfectly, 0.5 not at all. None if either group is empty."""
    yes, no = np.asarray(yes, float), np.asarray(no, float)
    if not len(yes) or not len(no):
        return None
    return float(((yes[:, None] > no[None]).sum() + 0.5 * (yes[:, None] == no[None]).sum()) / (len(yes) * len(no)))


def attribute_feature(acts, has):
    """acts [animal, width]: each feature's average strength over an animal's prompts; has [animal]: which animals
    have the attribute. -> the feature whose average over the animals with it most exceeds its average over those
    without: {feature, yes: its average over the animals with, no: over those without}."""
    acts, has = np.asarray(acts, float), np.asarray(has, bool)
    yes, no = acts[has].mean(axis=0), acts[~has].mean(axis=0)
    f = int(np.argmax(yes - no))
    return dict(feature=f, yes=float(yes[f]), no=float(no[f]))


def partner(q, candidates, corr):
    """The sham's question for question q: of `candidates` (never q itself), the one whose facts over the animals go
    least with q's (smallest correlation either way; corr [question, question]). None if there is none."""
    rest = [c for c in candidates if c != q]
    return min(rest, key=lambda c: abs(corr[q][c])) if rest else None


def narrow(d, which):
    """The dictionary cut down to the features `which`, in that order."""
    i = mx.array(list(which))
    return dict(w_enc=d["w_enc"][:, i], b_enc=d["b_enc"][i], threshold=d["threshold"][i], w_dec=d["w_dec"][i], b_dec=d["b_dec"])


def targets(width, rows):
    """One row for each copy of the conversation, `width` features wide: nan (leave the feature as it is) except
    where the copy's {feature: value} says otherwise. A row of None or {} is a copy left alone."""
    out = np.full((len(rows), width), np.nan, np.float32)
    for i, r in enumerate(rows):
        for k, v in (r or {}).items():
            out[i, k] = v
    return mx.array(out)


def set_to(h, small, targets, upto, since=0):
    """Features set to chosen values. h: [copy, token, size]; small: a dictionary (`narrow`) of k features; targets:
    [copy, k], nan for a feature left as it is. On the tokens from `since` up to `upto`, each copy's state is moved
    along each feature's writing direction by (its target minus how strongly the feature is present now). Everything
    else in the state, including what the dictionary cannot rebuild, stays as it is. This sets what the feature
    WRITES into the state; read back afterwards the feature need not show the target (its reading and writing
    directions differ, and a silent feature may stay under its threshold)."""
    part = h[:, since:upto].astype(mx.float32)
    want = targets[:, None, :].astype(mx.float32)
    step = mx.where(mx.isnan(want), 0.0, want - features(small, part))
    part = (part + step @ small["w_dec"]).astype(h.dtype)
    return mx.concatenate([h[:, :since], part] + ([] if upto is None else [h[:, upto:]]), axis=1)


def answers(llm, toks, layer, small, targets, upto, since=1):
    """The model's reply after `toks`, once for each row of `targets`, with that row's features set (`set_to`) after
    `layer` on the tokens from `since` up to `upto`. -> for each row {first word, p_yes, p_no, size: how far its state
    moved, as a share of the state's length}. The model is left as it was."""
    net = lens._inner(llm).model
    own, seen = net.layers, []

    def run(h, mask, cache):
        was = own[layer](h, mask, cache)
        now = set_to(was, small, targets, upto, since)
        seen.append(swap.change_size(was, now, since, upto))
        return now
    try:
        net.layers = [run if n == layer else x for n, x in enumerate(own)]
        out = llm.model(mx.array([toks] * targets.shape[0]))[:, -1]
        mx.eval(out, seen)
    finally:
        net.layers = own
    return [dict(r, size=s) for r, s in zip(swap._replies(llm, out), seen[0].tolist(), strict=True)]
