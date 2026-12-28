# Rise by the number of answers an animal goes against (Gemma 3 12B; readings: obs)

200 games. Rules: the header of scripts/s140_sceptic.py, `--step against`.

**The test, a second strike, each animal against itself:** among animals first gone against at the same turn and looked at the same number of turns later, the change in rise of those still at one answer against is 1.49x (1.41 to 1.75; 200 games) that of those now at two or more (1366 cells). 1 = a second answer against makes no difference.

Descriptions (more answers against also means ruled out longer ago):

| Answers against | Typical rise (95% range; games) |
|---|---|
| none (still fits) | 14.23x (10.82 to 16.23; 200 games) |
| one | 9.59x (7.86 to 10.65; 200 games) |
| two | 8.63x (7.27 to 9.33; 200 games) |
| three | 7.59x (6.29 to 8.12; 200 games) |
| four or more | 6.07x (5.18 to 6.40; 200 games) |

| Step | How many times higher the first group sits (95% range; games) |
|---|---|
| none (still fits) against one (same pauses) | 2.47x (2.28 to 2.94; 200 games) |
| one against two (same pauses) | 1.43x (1.37 to 1.58; 200 games) |
| two against three | 1.34x (1.27 to 1.43; 200 games) |
| three against four or more | 1.43x (1.37 to 1.52; 200 games) |

| How often the first has risen more than the second (a half = no difference) | Share (95% range; games) |
|---|---|
| An animal with one against none | 0.36 (0.35 to 0.38; 200 games) |
| An animal with two or more against one | 0.38 (0.37 to 0.40; 200 games) |
