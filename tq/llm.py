"""A local model with a reusable conversation cache, and cheap copies of a paused conversation."""
import mlx.core as mx
from mlx_lm import load
from mlx_lm.models.cache import KVCache

from tq.models import ASKER, CHOSEN

ANSWERER = CHOSEN.answerer  # the two players are pinned in tq/models.py
GEMMA_MAX_LEN = 1000  # Gemma 3's short-range layers see 1,024 tokens; stay inside so copies are exact


class SharedCache(KVCache):
    """Many copies of one paused conversation that share it instead of each holding their own.
    Good for a single step: the model reads the shared part and nothing is written back."""

    def __init__(self, paused):
        super().__init__()
        self.keys, self.values = paused.keys_and_values()
        self.offset = paused.offset

    def update_and_fetch(self, keys, values):
        def join(old, new):
            return mx.concatenate([mx.broadcast_to(old, (new.shape[0], *old.shape[1:])), new], axis=2)
        return join(self.keys, keys), join(self.values, values)


class LLM:
    def __init__(self, name, revision):
        self.name, self.revision = name, revision
        self.model, self.tok = load(name, revision=revision) if revision else load(name)
        self.stops = set(self.tok.eos_token_ids)
        self.max_len = GEMMA_MAX_LEN if "gemma" in name else 8000
        self.reset()

    def reset(self):
        self.cache = [KVCache() for _ in self.model.layers]
        self.seen = []
        mx.clear_cache()  # hand spare memory back, so long runs don't push the machine into swap

    def tokens(self, messages):
        return list(self.tok.apply_chat_template(messages, add_generation_prompt=True, tokenize=True,
                                                 enable_thinking=False, return_dict=False))

    def _rewind(self, n):
        for c in self.cache:
            c.trim(len(self.seen) - n)
        self.seen = self.seen[:n]

    def _feed(self, toks):
        """Bring the cache to exactly `toks`; return the scores for the next token."""
        assert len(toks) < self.max_len, f"conversation too long: {len(toks)} tokens"
        n = 0
        while n < min(len(self.seen), len(toks) - 1) and self.seen[n] == toks[n]:
            n += 1
        self._rewind(n)
        logits = self.model(mx.array([toks[n:]]), cache=self.cache)[0, -1]
        mx.eval(logits, [c.state[:2] for c in self.cache])
        self.seen = list(toks)
        return logits

    def reply(self, messages, max_tokens=30, temp=0.0, seed=None):
        toks = self.tokens(messages)
        logits, out, key = self._feed(toks), [], mx.random.key(seed or 0)
        while len(out) < max_tokens:
            if temp == 0:
                t = mx.argmax(logits).item()
            else:
                key, k = mx.random.split(key)
                t = mx.random.categorical(logits.astype(mx.float32) / temp, key=k).item()
            if t in self.stops:
                break
            out.append(t)
            logits = self._feed(toks + out)
        return self.tok.decode(out)

    def branch(self, messages, asks, batch=32):
        """Ask each question in its own copy of the paused conversation. The first word of each
        greedy reply, with the model's probability of Yes and No, in the order asked."""
        seqs = [self.tokens(messages + [dict(role="user", content=a)]) for a in asks]
        shared = 0
        while all(len(s) > shared + 1 and s[shared] == seqs[0][shared] for s in seqs):
            shared += 1
        self._feed(seqs[0][:shared])
        groups = {}
        for i, s in enumerate(seqs):
            groups.setdefault(len(s), []).append(i)
        out = [None] * len(asks)
        for idx in groups.values():
            for j in range(0, len(idx), batch):
                part = idx[j:j + batch]
                copies = [SharedCache(c) for c in self.cache]
                logits = self.model(mx.array([seqs[i][shared:] for i in part]), cache=copies)[:, -1]
                probs = mx.softmax(logits.astype(mx.float32), axis=-1)
                top = mx.argmax(logits, axis=-1)
                yes, no = (probs[:, mx.array(self._word(w))].sum(-1) for w in ("Yes", "No"))
                mx.eval(top, yes, no)
                for r, i in enumerate(part):
                    out[i] = dict(first=self.tok.decode([top[r].item()]), p_yes=yes[r].item(), p_no=no[r].item())
        return out

    def _word(self, w):
        ids = set()
        for form in (w, w.lower(), w.upper(), " " + w, " " + w.lower()):
            t = self.tok.encode(form, add_special_tokens=False)
            if len(t) == 1:
                ids.add(t[0])
        return sorted(ids)
