# Rise by the number of answers an animal goes against (Gemma 3 12B; readings: open)

200 games. Rules: the header of scripts/s140_sceptic.py, `--step against`.

**The test, a second strike, each animal against itself:** among animals first gone against at the same turn and looked at the same number of turns later, the change in rise of those still at one answer against is 2.91x (1.72 to 3.41; 200 games) that of those now at two or more (1309 cells). 1 = a second answer against makes no difference.

Descriptions (more answers against also means ruled out longer ago):

| Answers against | Typical rise (95% range; games) |
|---|---|
| none (still fits) | 35.30x (30.43 to 37.01; 200 games) |
| one | 19.25x (16.28 to 20.26; 200 games) |
| two | 13.75x (11.74 to 14.58; 200 games) |
| three | 10.83x (9.36 to 11.44; 200 games) |
| four or more | 6.16x (5.16 to 6.49; 196 games) |

| Step | How many times higher the first group sits (95% range; games) |
|---|---|
| none (still fits) against one (same pauses) | 2.71x (2.48 to 3.07; 200 games) |
| one against two (same pauses) | 1.72x (1.67 to 1.86; 200 games) |
| two against three | 1.54x (1.48 to 1.68; 200 games) |
| three against four or more | 1.94x (1.86 to 2.24; 196 games) |

| How often the first has risen more than the second (a half = no difference) | Share (95% range; games) |
|---|---|
| An animal with one against none | 0.35 (0.34 to 0.36; 200 games) |
| An animal with two or more against one | 0.31 (0.30 to 0.32; 200 games) |
