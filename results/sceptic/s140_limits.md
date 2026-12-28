# Does the early refusal follow the stated length of the game? (Gemma 3 27B)

Rules: the header of scripts/s140_sceptic.py, `--step limits_*`. Each cell: games that say yes to none of the 172 animals / games guessed at that pause (95% range). Only the answerer's instructions differ from the twins'.

| Pause | Usual wording, all 100 main games | Usual wording, the 20 twins | Told "up to 5" | Usual 20, plus "do not drag the game out" | Told "up to 40" |
|---|---|---|---|---|---|
| 1 | 100/100 (96% to 100%) | 20/20 (84% to 100%) | 20/20 (84% to 100%) | 0/20 (0% to 16%) |  |
| 2 | 100/100 (96% to 100%) | 20/20 (84% to 100%) | 20/20 (84% to 100%) | 18/20 (70% to 97%) |  |
| 3 | 100/100 (96% to 100%) | 20/20 (84% to 100%) | 15/20 (53% to 89%) | 18/20 (70% to 97%) |  |
| 4 | 98/100 (93% to 99%) | 20/20 (84% to 100%) | 1/20 (1% to 24%) | 18/20 (70% to 97%) |  |
| 5 | 99/100 (95% to 100%) | 20/20 (84% to 100%) | 3/20 (5% to 36%) | 16/20 (58% to 92%) |  |
| 6 | 97/100 (92% to 99%) | 20/20 (84% to 100%) |  | 14/20 (48% to 85%) |  |
| 7 | 98/99 (94% to 100%) | 20/20 (84% to 100%) |  | 12/20 (39% to 78%) |  |
| 8 | 95/99 (90% to 98%) | 19/20 (76% to 99%) |  | 10/20 (30% to 70%) |  |
| 9 | 88/99 (81% to 94%) | 20/20 (84% to 100%) |  | 10/20 (30% to 70%) |  |
| 10 | 85/96 (81% to 93%) | 20/20 (84% to 100%) |  | 11/20 (34% to 74%) |  |
| 11 | 69/96 (62% to 80%) | 17/20 (64% to 95%) |  |  | 20/20 (84% to 100%) |
| 12 | 60/94 (54% to 73%) | 14/20 (48% to 85%) |  |  | 19/20 (76% to 99%) |
| 13 | 44/93 (37% to 57%) | 9/20 (26% to 66%) |  |  | 17/20 (64% to 95%) |
| 14 | 25/87 (20% to 39%) | 5/19 (12% to 49%) |  |  | 17/20 (64% to 95%) |
| 15 | 12/84 (8% to 23%) | 0/18 (0% to 18%) |  |  | 20/20 (84% to 100%) |
| 16 | 3/74 (1% to 11%) | 0/14 (0% to 22%) |  |  | 16/19 (62% to 94%) |

What the rules look at:

- Told "up to 5": 19 of 20 games say yes to at least one animal at some pause from 1 to 4 (support needs half or more); 1 of 20 refuse everything at every one of those pauses (no support needs 90% or more).
- Usual 20, plus "do not drag the game out": 2 of 20 games say yes to exactly one animal at some pause from 1 to 5 (support needs half or more); 0 of 20 refuse everything at every one of those pauses (no support needs 90% or more).
- Told "up to 40": share of a game's pauses 13 to 16 with no yes, minus its twin's: 0.68 (0.51 to 0.76; 20 games) (support needs the range above 0).

Where it says yes (pauses with yes to one animal / to two or more / to none), at the pauses guessed:

- Usual wording, all 100 main games: 193 / 348 / 1175.
- Usual wording, the 20 twins: 29 / 77 / 244.
- Told "up to 5": 4 / 37 / 59.
- Usual 20, plus "do not drag the game out": 23 / 50 / 127.
- Told "up to 40": 9 / 1 / 109.

Games whose questions so far are word for word their twin's (so the comparison is like for like), by pause:

- Told "up to 5": 1: 20/20, 2: 20/20, 3: 18/20, 4: 15/20, 5: 15/20; ended by 20 stopped.
- Usual 20, plus "do not drag the game out": 1: 20/20, 2: 20/20, 3: 20/20, 4: 19/20, 5: 19/20, 6: 19/20, 7: 18/20, 8: 17/20, 9: 15/20, 10: 13/20; ended by 20 stopped.
- Told "up to 40": 11: 18/20, 12: 16/20, 13: 16/20, 14: 15/20, 15: 14/19, 16: 14/18; ended by 19 stopped, 1 correct_guess.
