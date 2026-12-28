# When does the answerer first say yes to a guess: the turn, or how few animals still fit? (Gemma 3 12B)

100 games in 27 clusters, 1477 pauses. Rules: the header of scripts/s140_sceptic.py, `--step onset`.

Share of pauses where it says yes to at least one of the 172 animals (yes pauses / pauses):

| Turns | 0 to 1 still fit | 2 to 5 still fit | 6 to 20 still fit | 21 or more still fit |
|---|---|---|---|---|
| 1 to 4 | 100% (1/1) | 80% (4/5) | 12% (3/26) | 1% (3/368) |
| 5 to 8 | 76% (38/50) | 63% (29/46) | 58% (105/181) | 16% (15/94) |
| 9 to 12 | 70% (97/138) | 73% (77/106) | 57% (34/60) | 0% (0/4) |
| 13 to 16 | 88% (182/207) | 85% (35/41) | 0% (0/2) | none |
| 17 to 20 | 99% (140/142) | 100% (6/6) | none | none |

Logistic fit of "any yes" on the turn and on log2(animals still fitting + 1), each scaled to one standard deviation (a bigger number, either sign, means it matters more; ranges from resampling clusters of games):

| Pauses used | Turn | Animals still fitting | Correlation of the two | Pauses |
|---|---|---|---|---|
| All (the one the rule uses) | +0.98 (+0.50 to +1.38) | -1.17 (-1.78 to -0.64) | -0.87 | 1477 |
| Up to each game's first yes | -0.08 (-0.33 to +0.18) | -1.21 (-1.63 to -0.77) | -0.84 | 702 |

First turn with any yes, by how many animals still fitted at pause 6 (a game with no yes counts as 21):

| Still fitting at pause 6 | Games | Median first-yes turn | Earliest | Latest |
|---|---|---|---|---|
| 0 to 5 | 17 | 5.0 | 4.0 | 15.0 |
| 6 to 15 | 29 | 7.0 | 4.0 | 12.0 |
| 16 to 172 | 50 | 7.0 | 2.0 | 15.0 |
