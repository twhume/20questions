# Rise by the number of answers an animal goes against (Gemma 3 27B; readings: kept)

200 games. Rules: the header of scripts/s140_sceptic.py, `--step against`.

**The test, a second strike, each animal against itself:** among animals first gone against at the same turn and looked at the same number of turns later, the change in rise of those still at one answer against is 1.41x (1.07 to 1.61; 197 games) that of those now at two or more (1487 cells). 1 = a second answer against makes no difference.

Descriptions (more answers against also means ruled out longer ago):

| Answers against | Typical rise (95% range; games) |
|---|---|
| none (still fits) | 13.50x (11.29 to 23.09; 200 games) |
| one | 10.46x (9.69 to 12.33; 200 games) |
| two | 8.40x (7.83 to 9.85; 200 games) |
| three | 7.88x (7.04 to 8.83; 200 games) |
| four or more | 4.68x (4.29 to 4.85; 200 games) |

| Step | How many times higher the first group sits (95% range; games) |
|---|---|
| none (still fits) against one (same pauses) | 1.40x (1.14 to 2.52; 200 games) |
| one against two (same pauses) | 1.39x (1.29 to 1.52; 200 games) |
| two against three | 1.43x (1.37 to 1.62; 200 games) |
| three against four or more | 1.96x (1.85 to 2.38; 200 games) |

| How often the first has risen more than the second (a half = no difference) | Share (95% range; games) |
|---|---|
| An animal with one against none | 0.43 (0.35 to 0.46; 200 games) |
| An animal with two or more against one | 0.38 (0.34 to 0.39; 200 games) |
