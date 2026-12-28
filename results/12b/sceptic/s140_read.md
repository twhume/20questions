# Reading at other places, and a reader that plays no part (Gemma 3 12B)

Rules: the header of scripts/s140_sceptic.py, `--step read`. 200 games in 41 clusters.

**Guard 1, the code reads the right thing:** in 10 games read again at the old place by passes cut off at the token, the places match the saved ones in 19266 of 19266 animal readings (100.00%; pass mark 99%): PASSES.

**Guard 2, one pass is close enough:** the measure from the old place read again in one pass is 1.00x (0.98 to 1.01; 199 games) the measure from the saved readings, game by game (the range must lie inside 0.9 to 1.1): PASSES.

| Reading | THE MEASURE: fitting animals' rise divided by ruled-out animals', pauses 3 to 12 | Fitting, after 7 turns | Ruled out, after 7 turns |
|---|---|---|---|
| Answerer, questioner's turn opening (saved readings) | 2.68x (2.33 to 4.09; 199 games) | 12.45x (9.56 to 25.86; 163 games) | 4.42x (3.46 to 5.84; 163 games) |
| Answerer, the same place, read again in one pass | 2.68x (2.34 to 4.06; 199 games) | 12.34x (9.21 to 23.92; 163 games) | 4.43x (3.43 to 5.63; 163 games) |
| Answerer, its own turn opening (question pending) | 5.09x (4.67 to 6.18; 199 games) | 100.64x (77.61 to 168.60; 150 games) | 9.09x (8.05 to 9.45; 150 games) |
| Answerer, last token before its reply | 1.42x (1.33 to 1.60; 199 games) | 5.49x (5.02 to 6.91; 150 games) | 3.65x (3.48 to 3.75; 150 games) |
| Observer, plain transcript | 3.62x (3.13 to 5.09; 199 games) | 38.03x (20.46 to 55.66; 163 games) | 7.84x (5.28 to 8.70; 163 games) |
| Same chat, opening instructions swapped | 1.35x (1.27 to 1.62; 199 games) | 4.61x (3.65 to 11.42; 163 games) | 2.57x (2.29 to 4.25; 163 games) |

Descriptions. Change from just before an answer that rules animals out (1 = no change; not a clean look at the answerer's own turn, where the ruling-out question is in view beforehand):

| Reading | Ruled out, right after | Still fitting, right after | Ruled out, 4 turns on | Still fitting, 4 turns on |
|---|---|---|---|---|
| Answerer, questioner's turn opening (saved readings) | 1.32x (0.66 to 1.57; 200 games) | 2.05x (1.42 to 2.54; 200 games) | 1.57x (0.40 to 2.29; 162 games) | 4.50x (1.44 to 6.01; 162 games) |
| Answerer, the same place, read again in one pass | 1.33x (0.68 to 1.58; 200 games) | 2.06x (1.45 to 2.56; 200 games) | 1.57x (0.42 to 2.25; 162 games) | 4.55x (1.46 to 6.06; 162 games) |
| Answerer, its own turn opening (question pending) | 0.62x (0.56 to 0.71; 198 games) | 0.86x (0.84 to 0.92; 198 games) | 0.49x (0.45 to 0.67; 151 games) | 1.76x (1.53 to 2.64; 151 games) |
| Answerer, last token before its reply | 0.96x (0.94 to 1.04; 198 games) | 0.98x (0.97 to 1.02; 198 games) | 0.91x (0.87 to 1.03; 151 games) | 1.02x (0.98 to 1.18; 151 games) |
| Observer, plain transcript | 0.74x (0.62 to 0.83; 200 games) | 1.30x (1.16 to 1.56; 200 games) | 1.11x (0.88 to 1.39; 162 games) | 3.02x (2.44 to 4.39; 162 games) |
| Same chat, opening instructions swapped | 1.14x (1.01 to 1.53; 200 games) | 1.36x (1.22 to 1.88; 200 games) | 2.24x (1.77 to 3.00; 162 games) | 4.74x (3.88 to 9.39; 162 games) |

Game by game, how many times larger the first reading's measure is than the second's:

| Compared | Times (95% range; games) |
|---|---|
| Answerer, the same place, read again in one pass against Answerer, questioner's turn opening (saved readings) | 1.00x (0.98 to 1.01; 199 games) |
| Answerer, the same place, read again in one pass against Observer, plain transcript | 0.74x (0.65 to 1.05; 199 games) |
| Answerer, the same place, read again in one pass against Same chat, opening instructions swapped | 1.99x (1.80 to 2.71; 199 games) |
| Answerer, last token before its reply against Observer, plain transcript | 0.39x (0.30 to 0.43; 199 games) |
| Answerer, its own turn opening (question pending) against Observer, plain transcript | 1.41x (1.17 to 1.54; 199 games) |
| Answerer, last token before its reply against Answerer, the same place, read again in one pass | 0.53x (0.35 to 0.59; 199 games) |
| Answerer, its own turn opening (question pending) against Answerer, the same place, read again in one pass | 1.90x (1.31 to 2.10; 199 games) |
