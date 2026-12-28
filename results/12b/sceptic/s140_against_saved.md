# Rise by the number of answers an animal goes against (Gemma 3 12B; readings: saved)

200 games. Rules: the header of scripts/s140_sceptic.py, `--step against`.

**The test, a second strike, each animal against itself:** among animals first gone against at the same turn and looked at the same number of turns later, the change in rise of those still at one answer against is 1.39x (1.30 to 1.55; 200 games) that of those now at two or more (1366 cells). 1 = a second answer against makes no difference.

Descriptions (more answers against also means ruled out longer ago):

| Answers against | Typical rise (95% range; games) |
|---|---|
| none (still fits) | 14.76x (13.13 to 21.30; 200 games) |
| one | 10.77x (10.14 to 13.07; 200 games) |
| two | 9.04x (8.63 to 10.51; 200 games) |
| three | 8.31x (7.35 to 8.79; 200 games) |
| four or more | 5.73x (4.89 to 6.06; 200 games) |

| Step | How many times higher the first group sits (95% range; games) |
|---|---|
| none (still fits) against one (same pauses) | 1.69x (1.52 to 2.45; 200 games) |
| one against two (same pauses) | 1.28x (1.24 to 1.43; 200 games) |
| two against three | 1.34x (1.30 to 1.45; 200 games) |
| three against four or more | 1.53x (1.46 to 1.68; 200 games) |

| How often the first has risen more than the second (a half = no difference) | Share (95% range; games) |
|---|---|
| An animal with one against none | 0.41 (0.38 to 0.42; 200 games) |
| An animal with two or more against one | 0.40 (0.38 to 0.41; 200 games) |
