# When does the answerer first say yes to a guess: the turn, or how few animals still fit? (Gemma 3 27B)

100 games in 20 clusters, 1716 pauses. Rules: the header of scripts/s140_sceptic.py, `--step onset`.

Share of pauses where it says yes to at least one of the 172 animals (yes pauses / pauses):

| Turns | 0 to 1 still fit | 2 to 5 still fit | 6 to 20 still fit | 21 or more still fit |
|---|---|---|---|---|
| 1 to 4 | none | 33% (1/3) | 6% (1/17) | 0% (0/380) |
| 5 to 8 | 15% (2/13) | 7% (3/45) | 2% (3/128) | 0% (1/212) |
| 9 to 12 | 37% (32/87) | 26% (26/100) | 14% (23/165) | 6% (2/33) |
| 13 to 16 | 86% (159/185) | 70% (68/97) | 49% (27/55) | 100% (1/1) |
| 17 to 20 | 99% (157/158) | 100% (32/32) | 100% (5/5) | none |

Logistic fit of "any yes" on the turn and on log2(animals still fitting + 1), each scaled to one standard deviation (a bigger number, either sign, means it matters more; ranges from resampling clusters of games):

| Pauses used | Turn | Animals still fitting | Correlation of the two | Pauses |
|---|---|---|---|---|
| All (the one the rule uses) | +3.09 (+2.33 to +3.91) | -1.01 (-1.43 to +0.14) | -0.86 | 1716 |
| Up to each game's first yes | +1.71 (+1.38 to +2.34) | -0.70 (-1.12 to +0.08) | -0.81 | 1222 |

First turn with any yes, by how many animals still fitted at pause 6 (a game with no yes counts as 21):

| Still fitting at pause 6 | Games | Median first-yes turn | Earliest | Latest |
|---|---|---|---|---|
| 0 to 5 | 11 | 11.0 | 4.0 | 13.0 |
| 6 to 15 | 14 | 11.0 | 7.0 | 15.0 |
| 16 to 172 | 75 | 13.0 | 6.0 | 17.0 |
