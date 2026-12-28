# Rise by the number of answers an animal goes against (Gemma 3 27B; readings: next)

200 games. Rules: the header of scripts/s140_sceptic.py, `--step against`.

**The test, a second strike, each animal against itself:** among animals first gone against at the same turn and looked at the same number of turns later, the change in rise of those still at one answer against is 1.85x (1.64 to 2.65; 197 games) that of those now at two or more (1487 cells). 1 = a second answer against makes no difference.

Descriptions (more answers against also means ruled out longer ago):

| Answers against | Typical rise (95% range; games) |
|---|---|
| none (still fits) | 10.39x (8.36 to 20.87; 200 games) |
| one | 5.27x (4.87 to 6.94; 200 games) |
| two | 3.85x (3.55 to 4.91; 200 games) |
| three | 2.86x (2.61 to 3.38; 200 games) |
| four or more | 1.42x (1.35 to 1.48; 200 games) |

| Step | How many times higher the first group sits (95% range; games) |
|---|---|
| none (still fits) against one (same pauses) | 2.51x (2.13 to 4.34; 200 games) |
| one against two (same pauses) | 1.77x (1.62 to 2.31; 200 games) |
| two against three | 1.71x (1.62 to 2.02; 200 games) |
| three against four or more | 2.17x (2.01 to 2.67; 200 games) |

| How often the first has risen more than the second (a half = no difference) | Share (95% range; games) |
|---|---|
| An animal with one against none | 0.33 (0.25 to 0.35; 200 games) |
| An animal with two or more against one | 0.29 (0.24 to 0.31; 200 games) |
