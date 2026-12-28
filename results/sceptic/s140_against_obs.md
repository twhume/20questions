# Rise by the number of answers an animal goes against (Gemma 3 27B; readings: obs)

200 games. Rules: the header of scripts/s140_sceptic.py, `--step against`.

**The test, a second strike, each animal against itself:** among animals first gone against at the same turn and looked at the same number of turns later, the change in rise of those still at one answer against is 1.05x (0.96 to 1.23; 197 games) that of those now at two or more (1487 cells). 1 = a second answer against makes no difference.

Descriptions (more answers against also means ruled out longer ago):

| Answers against | Typical rise (95% range; games) |
|---|---|
| none (still fits) | 1.83x (1.74 to 2.15; 200 games) |
| one | 1.65x (1.55 to 1.80; 200 games) |
| two | 1.56x (1.48 to 1.64; 200 games) |
| three | 1.48x (1.39 to 1.51; 200 games) |
| four or more | 1.44x (1.30 to 1.49; 200 games) |

| Step | How many times higher the first group sits (95% range; games) |
|---|---|
| none (still fits) against one (same pauses) | 1.17x (1.09 to 1.50; 200 games) |
| one against two (same pauses) | 1.21x (1.17 to 1.35; 200 games) |
| two against three | 1.07x (1.05 to 1.14; 200 games) |
| three against four or more | 1.03x (1.00 to 1.11; 200 games) |

| How often the first has risen more than the second (a half = no difference) | Share (95% range; games) |
|---|---|
| An animal with one against none | 0.48 (0.44 to 0.49; 200 games) |
| An animal with two or more against one | 0.46 (0.43 to 0.47; 200 games) |
