# Rise by the number of answers an animal goes against (Gemma 3 27B; readings: reply)

200 games. Rules: the header of scripts/s140_sceptic.py, `--step against`.

**The test, a second strike, each animal against itself:** among animals first gone against at the same turn and looked at the same number of turns later, the change in rise of those still at one answer against is 1.66x (1.37 to 1.78; 197 games) that of those now at two or more (1429 cells). 1 = a second answer against makes no difference.

Descriptions (more answers against also means ruled out longer ago):

| Answers against | Typical rise (95% range; games) |
|---|---|
| none (still fits) | 3.69x (2.98 to 7.54; 200 games) |
| one | 2.68x (2.48 to 3.48; 200 games) |
| two | 2.23x (2.10 to 2.76; 200 games) |
| three | 2.00x (1.93 to 2.27; 200 games) |
| four or more | 1.77x (1.65 to 1.80; 200 games) |

| Step | How many times higher the first group sits (95% range; games) |
|---|---|
| none (still fits) against one (same pauses) | 1.65x (1.38 to 2.97; 200 games) |
| one against two (same pauses) | 1.36x (1.28 to 1.68; 200 games) |
| two against three | 1.22x (1.16 to 1.45; 200 games) |
| three against four or more | 1.17x (1.10 to 1.48; 200 games) |

| How often the first has risen more than the second (a half = no difference) | Share (95% range; games) |
|---|---|
| An animal with one against none | 0.42 (0.33 to 0.44; 200 games) |
| An animal with two or more against one | 0.39 (0.34 to 0.41; 200 games) |
