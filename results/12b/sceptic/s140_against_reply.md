# Rise by the number of answers an animal goes against (Gemma 3 12B; readings: reply)

200 games. Rules: the header of scripts/s140_sceptic.py, `--step against`.

**The test, a second strike, each animal against itself:** among animals first gone against at the same turn and looked at the same number of turns later, the change in rise of those still at one answer against is 1.09x (1.05 to 1.11; 200 games) that of those now at two or more (1309 cells). 1 = a second answer against makes no difference.

Descriptions (more answers against also means ruled out longer ago):

| Answers against | Typical rise (95% range; games) |
|---|---|
| none (still fits) | 4.82x (4.16 to 5.02; 200 games) |
| one | 3.97x (3.64 to 4.08; 200 games) |
| two | 3.58x (3.33 to 3.65; 200 games) |
| three | 3.50x (3.39 to 3.60; 200 games) |
| four or more | 3.57x (3.30 to 3.65; 196 games) |

| Step | How many times higher the first group sits (95% range; games) |
|---|---|
| none (still fits) against one (same pauses) | 1.32x (1.26 to 1.40; 200 games) |
| one against two (same pauses) | 1.13x (1.07 to 1.17; 200 games) |
| two against three | 1.02x (0.95 to 1.04; 200 games) |
| three against four or more | 0.94x (0.92 to 1.00; 196 games) |

| How often the first has risen more than the second (a half = no difference) | Share (95% range; games) |
|---|---|
| An animal with one against none | 0.42 (0.41 to 0.44; 200 games) |
| An animal with two or more against one | 0.47 (0.45 to 0.47; 200 games) |
