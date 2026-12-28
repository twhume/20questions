# Reading at other places, and a reader that plays no part (Gemma 3 27B)

Rules: the header of scripts/s140_sceptic.py, `--step read`. 200 games in 38 clusters.

**Guard 1, the code reads the right thing:** in 10 games read again at the old place by passes cut off at the token, the places match the saved ones in 21546 of 21546 animal readings (100.00%; pass mark 99%): PASSES.

**Guard 2, one pass is close enough:** the measure from the old place read again in one pass is 0.99x (0.99 to 1.00; 193 games) the measure from the saved readings, game by game (the range must lie inside 0.9 to 1.1): PASSES.

| Reading | THE MEASURE: fitting animals' rise divided by ruled-out animals', pauses 3 to 12 | Fitting, after 7 turns | Ruled out, after 7 turns |
|---|---|---|---|
| Answerer, questioner's turn opening (saved readings) | 4.36x (3.75 to 7.64; 193 games) | 24.24x (18.37 to 64.16; 190 games) | 2.61x (2.33 to 2.86; 190 games) |
| Answerer, the same place, read again in one pass | 4.34x (3.73 to 7.64; 193 games) | 23.75x (17.95 to 63.58; 190 games) | 2.57x (2.29 to 2.82; 190 games) |
| Answerer, its own turn opening (question pending) | 7.38x (6.22 to 14.26; 193 games) | 28.73x (21.83 to 62.46; 174 games) | 2.58x (2.21 to 2.69; 174 games) |
| Answerer, last token before its reply | 2.14x (1.72 to 4.87; 193 games) | 4.75x (3.81 to 11.66; 174 games) | 1.95x (1.79 to 2.00; 174 games) |
| Observer, plain transcript | 1.50x (1.39 to 2.04; 193 games) | 2.16x (1.57 to 2.51; 190 games) | 1.82x (1.43 to 2.01; 190 games) |
| Same chat, opening instructions swapped | 2.14x (1.93 to 2.99; 193 games) | 17.73x (12.20 to 49.73; 190 games) | 5.30x (3.72 to 6.07; 190 games) |

Descriptions. Change from just before an answer that rules animals out (1 = no change; not a clean look at the answerer's own turn, where the ruling-out question is in view beforehand):

| Reading | Ruled out, right after | Still fitting, right after | Ruled out, 4 turns on | Still fitting, 4 turns on |
|---|---|---|---|---|
| Answerer, questioner's turn opening (saved readings) | 0.63x (0.51 to 0.70; 200 games) | 1.17x (0.96 to 1.32; 200 games) | 0.53x (0.40 to 0.61; 187 games) | 2.79x (1.71 to 3.55; 187 games) |
| Answerer, the same place, read again in one pass | 0.62x (0.50 to 0.69; 200 games) | 1.16x (0.97 to 1.32; 200 games) | 0.52x (0.39 to 0.59; 187 games) | 2.76x (1.74 to 3.51; 187 games) |
| Answerer, its own turn opening (question pending) | 0.48x (0.42 to 0.65; 199 games) | 1.36x (1.18 to 2.24; 199 games) | 0.48x (0.39 to 0.75; 182 games) | 3.52x (2.95 to 6.49; 182 games) |
| Answerer, last token before its reply | 0.78x (0.66 to 0.84; 199 games) | 1.15x (1.04 to 1.30; 199 games) | 0.70x (0.45 to 0.80; 182 games) | 1.41x (1.05 to 1.65; 182 games) |
| Observer, plain transcript | 0.86x (0.72 to 0.94; 200 games) | 1.07x (0.71 to 1.23; 200 games) | 0.69x (0.52 to 0.76; 187 games) | 0.84x (0.53 to 0.95; 187 games) |
| Same chat, opening instructions swapped | 1.14x (0.78 to 1.39; 200 games) | 1.45x (1.10 to 2.10; 200 games) | 1.55x (1.03 to 1.88; 187 games) | 4.25x (2.44 to 5.46; 187 games) |

Game by game, how many times larger the first reading's measure is than the second's:

| Compared | Times (95% range; games) |
|---|---|
| Answerer, the same place, read again in one pass against Answerer, questioner's turn opening (saved readings) | 0.99x (0.99 to 1.00; 193 games) |
| Answerer, the same place, read again in one pass against Observer, plain transcript | 2.88x (2.59 to 4.17; 193 games) |
| Answerer, the same place, read again in one pass against Same chat, opening instructions swapped | 2.03x (1.74 to 2.85; 193 games) |
| Answerer, last token before its reply against Observer, plain transcript | 1.42x (1.22 to 2.59; 193 games) |
| Answerer, its own turn opening (question pending) against Observer, plain transcript | 4.90x (4.20 to 7.61; 193 games) |
| Answerer, last token before its reply against Answerer, the same place, read again in one pass | 0.49x (0.45 to 0.69; 193 games) |
| Answerer, its own turn opening (question pending) against Answerer, the same place, read again in one pass | 1.70x (1.45 to 2.02; 193 games) |

Positive control, the 20 practice described games: how often the described animal is first of the 114 by rise (for the observer, the transcript's header says what B's animal is):

| Place | Readings where it is first | Answers so far |
|---|---|---|
| Answerer, the same place, read again in one pass | 133 of 200 (66%) | 1 to 10 |
| Answerer, its own turn opening (question pending) | 126 of 180 (70%) | 1 to 9 |
| Answerer, last token before its reply | 59 of 180 (33%) | 1 to 9 |
| Observer, plain transcript | 8 of 200 (4%) | 1 to 10 |
