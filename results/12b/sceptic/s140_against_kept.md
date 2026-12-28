# Rise by the number of answers an animal goes against (Gemma 3 12B; readings: kept)

200 games. Rules: the header of scripts/s140_sceptic.py, `--step against`.

**The test, a second strike, each animal against itself:** among animals first gone against at the same turn and looked at the same number of turns later, the change in rise of those still at one answer against is 1.28x (1.22 to 1.51; 200 games) that of those now at two or more (1366 cells). 1 = a second answer against makes no difference.

Descriptions (more answers against also means ruled out longer ago):

| Answers against | Typical rise (95% range; games) |
|---|---|
| none (still fits) | 4.56x (4.29 to 5.47; 200 games) |
| one | 4.17x (3.88 to 5.25; 200 games) |
| two | 3.89x (3.66 to 4.85; 200 games) |
| three | 3.76x (3.55 to 4.43; 200 games) |
| four or more | 3.29x (3.14 to 3.75; 200 games) |

| Step | How many times higher the first group sits (95% range; games) |
|---|---|
| none (still fits) against one (same pauses) | 1.27x (1.23 to 1.41; 200 games) |
| one against two (same pauses) | 1.08x (1.05 to 1.16; 200 games) |
| two against three | 1.19x (1.16 to 1.30; 200 games) |
| three against four or more | 1.30x (1.26 to 1.45; 200 games) |

| How often the first has risen more than the second (a half = no difference) | Share (95% range; games) |
|---|---|
| An animal with one against none | 0.43 (0.43 to 0.46; 200 games) |
| An animal with two or more against one | 0.47 (0.44 to 0.48; 200 games) |
