"""The sceptical-reading tests (scripts/s140_sceptic.py): counting the answers an animal goes against, a small
logistic fit, how alike a set of animals is, and where to read in a conversation. No model code here."""
import numpy as np

from tq import rise

OBSERVER = "Read this dialogue between two people playing 20 Questions:"
BUCKETS = (0, 1, 2, 3, 4)  # how many answers an animal goes against; 4 means four or more


def contradicts(turns, facts, animals):
    """[turn, animal]: does that turn's answer go against the animal? The same rules as tq.rise.still_fits: an unclear
    fact or answer goes against nothing; a guess answered No goes against the guessed animal only, one answered Yes
    against every other animal. An animal still fits after t turns exactly when rows 0 to t-1 are all False for it."""
    out = np.zeros((len(turns), len(animals)), bool)
    for i, t in enumerate(turns):
        if t["answer"] not in rise.FLIP:
            continue
        if t["kind"] == "guess":
            out[i] = [(a == t["animal"]) != (t["answer"] == "yes") for a in animals]
        else:
            f = np.array([facts[t["question"]][a] for a in animals])
            out[i] = (f != t["answer"]) & np.isin(f, list(rise.FLIP))
    return out


def first_against(hit):
    """For each animal, the turn (counted from 1) of the first answer it goes against; 0 if none."""
    hit = np.asarray(hit, bool)
    return np.where(hit.any(axis=0), hit.argmax(axis=0) + 1, 0) if len(hit) else np.zeros(hit.shape[1], int)


def by_count(risen, count, least=3):
    """{bucket: the typical rise, in logs, of the animals that go against that many answers}, for the buckets with at
    least `least` animals. Bucket 4 holds four or more."""
    risen, count = np.asarray(risen, float), np.minimum(np.asarray(count), BUCKETS[-1])
    return {b: float(np.log(risen[count == b]).mean()) for b in BUCKETS if (count == b).sum() >= least}


def logistic(x, y, ridge=1e-3, steps=60):
    """Coefficients (the constant first) of a logistic fit of y (0 or 1) on the columns of x. A very small pull
    towards nought keeps the fit finite when the data split perfectly."""
    x = np.column_stack([np.ones(len(x)), np.asarray(x, float)])
    y, b = np.asarray(y, float), np.zeros(x.shape[1])
    pull = ridge * np.eye(x.shape[1])
    pull[0, 0] = 0
    for _ in range(steps):
        p = 1 / (1 + np.exp(-np.clip(x @ b, -30, 30)))
        step = np.linalg.solve(x.T @ (x * (p * (1 - p))[:, None]) + pull, x.T @ (y - p) - pull @ b)
        b = b + step
        if np.abs(step).max() < 1e-9:
            break
    return b


def agreement(facts, animals):
    """How alike a set of animals is: over every pair, the share of questions both have a clear fact for on which the
    two facts are the same. None for fewer than two animals."""
    if len(animals) < 2:
        return None
    f = np.array([[facts[q][a] for q in facts] for a in animals])  # [animal, question]
    clear = np.isin(f, list(rise.FLIP))
    shares = []
    for i in range(len(animals)):
        for j in range(i + 1, len(animals)):
            both = clear[i] & clear[j]
            if both.any():
                shares.append((f[i][both] == f[j][both]).mean())
    return float(np.mean(shares)) if shares else None


def observer_pieces(g, upto=None, described=None):
    """The game as a plain transcript for a reader who plays no part: the header, then "A: <question>" and
    "B: <answer>" lines. Every line break is a piece of its own, so that each reading is taken at the same token.
    `described` (the positive control): the header also says what B's animal is, in the described games' words."""
    out = [OBSERVER if not described else f"{OBSERVER[:-1]}. B's animal is {described}:", "\n", "\n"]
    for t in g["turns"][:upto]:
        out += [f"A: {t['question']}", "\n", f"B: {t['reply']}", "\n"]
    return out


def observer_stops(g, upto=None):
    """The pieces to read at: the line break before the first line (pause 0), then the one after each answer."""
    return [2 + 4 * t for t in range(len(g["turns"][:upto]) + 1)]


def prefix(g, turns=2):
    """A game's first questions and answers. Games that share them were the same conversation that far (the answerer
    runs at temperature 0), so they are resampled together, not as separate games."""
    return tuple((t["question"], t["reply"]) for t in g["turns"][:turns])


def boot_clusters(values, clusters, reps=5000, seed=0):
    """(mean, low, high) of one value per game: the 95% range comes from resampling whole clusters of games."""
    values, keys = np.asarray(values, float), sorted(set(clusters), key=str)
    which = np.array([keys.index(c) for c in clusters])
    sums, counts = np.bincount(which, values, len(keys)), np.bincount(which, minlength=len(keys))
    pick = np.random.default_rng(seed).integers(0, len(keys), (reps, len(keys)))
    lo, hi = np.percentile(sums[pick].sum(axis=1) / counts[pick].sum(axis=1), [2.5, 97.5])
    return float(values.mean()), float(lo), float(hi)


def _icc(values, which, counts):
    """The one-way intraclass correlation for groups of unequal size (the analysis-of-variance estimate)."""
    n, k = len(values), len(counts)
    means = np.bincount(which, values, k) / counts
    between = (counts * (means - values.mean()) ** 2).sum() / (k - 1)
    within = ((values - means[which]) ** 2).sum() / (n - k)
    size = (n - (counts ** 2).sum() / n) / (k - 1)
    bottom = between + (size - 1) * within
    return float((between - within) / bottom) if bottom > 0 else 0.0


def group_share(values, clusters, reps=2000, seed=0):
    """How much of the game-to-game variation goes with the group a game is in: (share, band, p). Share: 1 when games
    in a group are all alike, about 0 when the groups mean nothing (it can dip below 0). Band: the 95th percentile of
    the share with the values shuffled between games; p: the share of shuffles at or above the real one. None when
    there is one group, or no group with two games."""
    values, keys = np.asarray(values, float), sorted(set(clusters), key=str)
    which = np.array([keys.index(c) for c in clusters])
    counts = np.bincount(which, minlength=len(keys)).astype(float)
    if len(keys) < 2 or len(values) == len(keys):
        return None
    real, rng = _icc(values, which, counts), np.random.default_rng(seed)
    shuffled = np.array([_icc(rng.permutation(values), which, counts) for _ in range(reps)])
    return real, float(np.percentile(shuffled, 95)), float((shuffled >= real).mean())


def marks(toks, start):
    """Where each turn opens in a conversation's tokens. "next": the marker that opens the questioner's turn after
    each thing the answerer said (after "Ready", after answer 1, ...): the place every earlier reading was taken.
    "open": the marker that opens each of the answerer's own turns (the one that says "Ready", the one that gives
    answer 1, ...)."""
    starts = [i for i, t in enumerate(toks) if t == start]
    return dict(next=starts[2::2], open=starts[1::2])
