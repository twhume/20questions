# Rise by the number of answers an animal goes against (Gemma 3 27B; readings: saved)

200 games. Rules: the header of scripts/s140_sceptic.py, `--step against`.

**The test, a second strike, each animal against itself:** among animals first gone against at the same turn and looked at the same number of turns later, the change in rise of those still at one answer against is 1.84x (1.64 to 2.66; 197 games) that of those now at two or more (1487 cells). 1 = a second answer against makes no difference.

Descriptions (more answers against also means ruled out longer ago):

| Answers against | Typical rise (95% range; games) |
|---|---|
| none (still fits) | 10.43x (8.37 to 21.09; 200 games) |
| one | 5.34x (4.93 to 7.04; 200 games) |
| two | 3.91x (3.60 to 4.98; 200 games) |
| three | 2.91x (2.64 to 3.44; 200 games) |
| four or more | 1.45x (1.37 to 1.50; 200 games) |

| Step | How many times higher the first group sits (95% range; games) |
|---|---|
| none (still fits) against one (same pauses) | 2.50x (2.12 to 4.33; 200 games) |
| one against two (same pauses) | 1.76x (1.61 to 2.31; 200 games) |
| two against three | 1.72x (1.62 to 2.02; 200 games) |
| three against four or more | 2.16x (2.01 to 2.67; 200 games) |

| How often the first has risen more than the second (a half = no difference) | Share (95% range; games) |
|---|---|
| An animal with one against none | 0.33 (0.25 to 0.35; 200 games) |
| An animal with two or more against one | 0.29 (0.24 to 0.31; 200 games) |
