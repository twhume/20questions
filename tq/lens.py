"""Reading how strongly each animal's name is present at a middle layer.

Logit lens: apply the model's final step (norm, then next-word scores) to a middle layer.
J-lens: first carry the middle layer forward with a fitted map, then do the same.
"""
import pickle
import zipfile

import mlx.core as mx
import numpy as np

from tq import models

LAYERS = range(20, 47)  # the middle of the 27B's 62, so neither tool is just reading the next word (the first tool check)
J_LENS, J_SHA256 = models.CHOSEN.j_lens, models.CHOSEN.j_sha256  # the published file, pinned in tq/models.py


def load_maps(which="jlens"):
    """{layer: map} for the chosen model, from the files s70 wrote. `which`: jlens, or jpp for the J++ lens."""
    files = models.CHOSEN.map_files if which == "jlens" else (models.CHOSEN.jpp_file,)
    return {int(n): J for f in files for n, J in mx.load(str(f)).items()}


class _PlainData(pickle.Unpickler):
    """Only what a saved dictionary of half-precision arrays needs. Anything else is refused."""

    def find_class(self, module, name):
        if (module, name) == ("torch._utils", "_rebuild_tensor_v2"):
            return lambda store, offset, shape, stride, *_: (store, offset, shape, stride)
        if (module, name) == ("torch", "HalfStorage"):
            return "float16"
        if (module, name) == ("collections", "OrderedDict"):
            return dict
        raise pickle.UnpicklingError(f"refused {module}.{name}")

    def persistent_load(self, pid):
        kind, dtype, key, _, size = pid
        if (kind, dtype) != ("storage", "float16"):
            raise pickle.UnpicklingError(f"refused {pid}")
        return key, size


def read_pt(path, layers):
    """{layer: map} from the published file, without running any code stored in it."""
    with zipfile.ZipFile(path) as z:
        top = next(n for n in z.namelist() if n.endswith("data.pkl"))[:-len("data.pkl")]
        with z.open(top + "data.pkl") as f:
            saved = _PlainData(f).load()
        out = {}
        for n in layers:
            (key, size), offset, shape, stride = saved["J"][n]
            assert offset == 0 and tuple(stride) == (shape[1], 1) and size == shape[0] * shape[1]
            out[n] = np.frombuffer(z.read(f"{top}data/{key}"), dtype="<f2").reshape(shape)
        return out


def _inner(llm):
    m = llm.model
    return getattr(m, "language_model", m)


def ids(llm, animals):
    """Each animal's token, as it appears mid-sentence (" lion")."""
    out = {}
    for a in animals:
        t = llm.tok.encode(" " + a, add_special_tokens=False)
        assert len(t) == 1, f"{a} is {len(t)} tokens"
        out[a] = t[0]
    return out


def forms(llm, word, plural):
    """The single-token spellings of a name, as token numbers: with and without a leading space, lower case and
    capitalised, the singular and then the plural. The first is `ids`'s (" lion")."""
    out = []
    for w in (word.lower(), plural.lower()):
        for text in (" " + w, w, " " + w.capitalize(), w.capitalize()):
            t = llm.tok.encode(text, add_special_tokens=False)
            if len(t) == 1 and t[0] not in out:
                out.append(t[0])
    return out


def single_token(llm, animals):
    return [a for a in animals if len(llm.tok.encode(" " + a, add_special_tokens=False)) == 1]


def upto_last_answer(llm, messages):
    """The conversation's tokens up to the marker that closes the last answer. That marker is the same token
    whatever the answer was, so a reading there doesn't sit on the word Yes or No."""
    toks = list(llm.tok.apply_chat_template(messages, add_generation_prompt=False, tokenize=True, return_dict=False))
    end = llm.tok.convert_tokens_to_ids("<end_of_turn>")
    return toks[:len(toks) - toks[::-1].index(end)]


def after_answers(llm, messages):
    """(tokens, places to read): the marker that opens the next turn after each thing the model said. The last one
    is added, as the next turn hasn't started yet."""
    start = llm.tok.convert_tokens_to_ids("<start_of_turn>")
    toks = upto_last_answer(llm, messages) + llm.tok.encode("\n", add_special_tokens=False) + [start]
    return toks, [i for i, t in enumerate(toks) if t == start][2::2]


def upto_target(llm, prompt, target):
    """The prompt's tokens up to the one just before the target word starts."""
    enc = llm.tok._tokenizer(prompt + target, return_offsets_mapping=True)
    first = next(i for i, (a, b) in enumerate(enc["offset_mapping"]) if a <= len(prompt) < b)
    return enc["input_ids"][:first]


def states(llm, toks, layers, every=False):
    """{layer: the model's internal state after that layer, at the last token, or at every token}."""
    net, got = _inner(llm).model, {}
    own = net.layers

    def tap(n, layer):
        def run(h, mask, cache):
            h = layer(h, mask, cache)
            got[n] = (h[0] if every else h[0, -1]).astype(mx.float32)
            return h
        return run
    try:
        net.layers = [tap(n, x) if n in layers else x for n, x in enumerate(own)]
        mx.eval(net(mx.array([toks])))
    finally:
        net.layers = own
    mx.eval(got)
    return got


def _carry(llm, h, J):
    if J is not None:
        h = h @ J.astype(mx.float32).T
    return _inner(llm).model.norm(h[None])


def vocab_scores(llm, h, J=None):
    """Next-word scores for the whole vocabulary, for one state or a row of them."""
    m, h = _inner(llm), _carry(llm, h, J)
    return (m.model.embed_tokens.as_linear(h) if m.tie_word_embeddings else m.lm_head(h))[0].astype(mx.float32)


def scores(llm, h, ids, J=None):
    out = vocab_scores(llm, h, J)[mx.array(list(ids.values()))].tolist()
    return dict(zip(ids, out))


def word_rows(llm, tokens):
    """[word, size]: the row of the model's last step (state -> next-word scores) for each of a few words."""
    m = _inner(llm)
    out, t = m.model.embed_tokens if m.tie_word_embeddings else m.lm_head, mx.array(tokens)
    return (mx.dequantize(out.weight[t], out.scales[t], out.biases[t], out.group_size, out.bits)
            if hasattr(out, "scales") else out.weight[t]).astype(mx.float32)


def word_scores(llm, h, tokens, J=None):
    """[state, word]: scores for a few words only, which is much faster than the whole vocabulary."""
    return np.array(_carry(llm, h, J)[0].astype(mx.float32) @ word_rows(llm, tokens).T)


def band_score(scores, layers):
    """[..., layer, animal] -> one score per animal: each layer put on the same scale (average 0, spread 1 across the
    animals), then averaged, so no single layer dominates."""
    s = np.asarray(scores, dtype=np.float64)[..., list(layers), :]
    return ((s - s.mean(axis=-1, keepdims=True)) / s.std(axis=-1, keepdims=True)).mean(axis=-2)


def own_scale(scores, layers):
    """[reading, layer, animal] -> [reading, animal]: how far each animal is above its usual level, measured in its own
    usual ups and downs. At each layer: take away what moved every animal in that reading (the middle animal's score),
    then the animal's usual level (its middle value over the readings), then divide by how much it usually varies
    (median absolute deviation x 1.4826). Then average the layers. Nothing here depends on how many other animals are
    high in the same reading, so a set isn't shrunk."""
    s = np.asarray(scores, dtype=np.float64)[:, list(layers), :]
    s = s - np.median(s, axis=-1, keepdims=True)
    s = s - np.median(s, axis=0, keepdims=True)
    return (s / (1.4826 * np.median(np.abs(s), axis=0, keepdims=True))).mean(axis=1)


def minus_usual(scores):
    """[reading, ..., animal]: each animal's score minus its usual level, the middle value over all the readings."""
    return scores - np.median(scores, axis=0, keepdims=True)


def lowest_line(tops, allowed):
    """The lowest line that at most the allowed share of readings get above. `tops`: one number per reading."""
    tops = np.sort(np.asarray(tops, dtype=np.float64).ravel())[::-1]
    return float(tops[int(allowed * len(tops) + 1e-9)])


def standout(scores):
    """[game, ..., animal]: each animal's score minus its own average in all the other games."""
    n = len(scores)
    return scores - (scores.sum(axis=0, keepdims=True) - scores) / (n - 1)


def standout_by_question(scores, orders):
    """[game, turn, ..., animal]: as `standout`, against the other games after the same question, whatever its turn."""
    names = sorted(orders[0])
    at = np.array([[o.index(q) for q in names] for o in orders])  # [game, question] -> turn
    g = np.arange(len(scores))[:, None]
    out = np.empty_like(scores)
    out[g, at] = standout(scores[g, at])
    return out


def vocab_rank(v, token):
    """For each state, the word's place in the whole vocabulary. 1 = highest."""
    return (1 + (v > v[:, token:token + 1]).sum(axis=1)).tolist()


def ranks_among(scores, which):
    """[..., animal] -> the place of animal number `which`. A tie counts against it."""
    return (scores >= scores[..., which:which + 1]).sum(axis=-1)


def matching_tail(a, b):
    """How many tokens two conversations share at the end."""
    n = 0
    while n < min(len(a), len(b)) and a[-1 - n] == b[-1 - n]:
        n += 1
    return n


def found(ranks, k):
    """Share of concepts ranked k or better at any layer (the J-lens authors' pass@k)."""
    return sum(min(r) <= k for r in ranks) / len(ranks)


def rise(now, start):
    """Each animal's score minus its own score in the same conversation with no animal described."""
    return {a: now[a] - start[a] for a in now}


def rank(scores, animal):
    """1 = highest. A tie counts against the animal."""
    return sum(s >= scores[animal] for s in scores.values())


def best_layer(ranks):
    """{layer: ranks of the right animals} -> most firsts, then lower average rank, then the earlier layer."""
    return min(ranks, key=lambda n: (-sum(r == 1 for r in ranks[n]), sum(ranks[n]) / len(ranks[n]), n))


def keep_tool(j_firsts, logit_firsts):
    return "logit" if logit_firsts - j_firsts > 2 else "j"
