# Rise by the number of answers an animal goes against (Gemma 3 27B; readings: open)

200 games. Rules: the header of scripts/s140_sceptic.py, `--step against`.

**The test, a second strike, each animal against itself:** among animals first gone against at the same turn and looked at the same number of turns later, the change in rise of those still at one answer against is 3.54x (1.71 to 4.42; 197 games) that of those now at two or more (1429 cells). 1 = a second answer against makes no difference.

Descriptions (more answers against also means ruled out longer ago):

| Answers against | Typical rise (95% range; games) |
|---|---|
| none (still fits) | 16.29x (13.97 to 24.20; 200 games) |
| one | 7.53x (6.77 to 9.25; 200 games) |
| two | 4.67x (4.27 to 5.96; 200 games) |
| three | 3.51x (3.26 to 4.11; 200 games) |
| four or more | 1.95x (1.77 to 2.02; 200 games) |

| Step | How many times higher the first group sits (95% range; games) |
|---|---|
| none (still fits) against one (same pauses) | 3.37x (3.06 to 4.08; 200 games) |
| one against two (same pauses) | 2.07x (1.91 to 2.79; 200 games) |
| two against three | 1.76x (1.64 to 2.22; 200 games) |
| three against four or more | 2.02x (1.85 to 2.77; 200 games) |

| How often the first has risen more than the second (a half = no difference) | Share (95% range; games) |
|---|---|
| An animal with one against none | 0.32 (0.28 to 0.34; 200 games) |
| An animal with two or more against one | 0.28 (0.22 to 0.29; 200 games) |
