# Question 2: the 200 main games as they were played

After every answer we read where each of our 114 animals' names sits among all the words in the vocabulary (1 = top), at its best layer from 24 to 56. An animal's **rise** is its place before the first question divided by its place now: 1 is no change, above 1 is higher than at the start, below 1 is lower.

- **The animal the game ends on**, in the 95 games where it is one of the 114.
- **Other animals that still fit** every answer so far, by the model's own facts.
- **Animals ruled out** by an answer.

Each number is the typical rise (the average taken in logs) with a 95% interval from resampling games.

The first 100 games were looked at before the rest were played. The rest were added because the ranges were wide, with no rule changed. The two batches are side by side further down.

![chart](s111_full_full2_real.png)

## How far each group has risen

The last column is worked out inside each game: the final animal's rise divided by the typical rise of that game's other fitting animals. 1 means it has risen no more than the others that fit. It was added after the first 100 games had been looked at.

| Turn | Games still going | Animals that still fit (middle game) | The animal the game ends on | Other animals that still fit | Animals ruled out | The final animal against the others that fit, same game | Games in that column |
|---|---|---|---|---|---|---|---|
| 0 | 200 | 114 | **1.00** (1.00 to 1.00) | **1.00** (1.00 to 1.00) |  |  |  |
| 1 | 200 | 51 | **4.73** (3.88 to 5.76) | **4.96** (4.63 to 5.32) | **1.32** (1.30 to 1.35) | **1.03** (0.89 to 1.20) | 95 |
| 2 | 200 | 45 | **7.89** (5.35 to 12) | **7.98** (6.89 to 9.30) | **1.63** (1.55 to 1.71) | **1.05** (0.81 to 1.35) | 95 |
| 3 | 200 | 23 | **4.55** (2.85 to 7.37) | **5.08** (4.02 to 6.46) | **1.58** (1.43 to 1.75) | **0.81** (0.59 to 1.10) | 95 |
| 4 | 200 | 19 | **17** (10 to 26) | **14** (11 to 17) | **2.99** (2.65 to 3.36) | **1.21** (0.92 to 1.58) | 95 |
| 5 | 200 | 12 | **12** (7.55 to 19) | **11** (8.89 to 15) | **2.56** (2.27 to 2.87) | **1.28** (0.95 to 1.73) | 94 |
| 6 | 200 | 8 | **18** (11 to 31) | **11** (8.67 to 15) | **1.98** (1.73 to 2.24) | **1.44** (1.02 to 2.02) | 91 |
| 7 | 199 | 6 | **38** (24 to 62) | **24** (18 to 32) | **2.63** (2.39 to 2.88) | **1.69** (1.15 to 2.46) | 88 |
| 8 | 199 | 5 | **22** (12 to 40) | **19** (13 to 27) | **2.02** (1.79 to 2.28) | **1.48** (1.03 to 2.13) | 86 |
| 9 | 198 | 4 | **27** (14 to 49) | **20** (14 to 30) | **2.07** (1.83 to 2.34) | **1.59** (1.02 to 2.45) | 75 |
| 10 | 195 | 3 | **9.04** (4.56 to 17) | **6.73** (4.21 to 11) | **1.34** (1.14 to 1.57) | **1.27** (0.85 to 1.87) | 71 |
| 11 | 195 | 2 | **21** (11 to 41) | **13** (7.93 to 21) | **1.56** (1.33 to 1.82) | **1.63** (1.02 to 2.57) | 66 |
| 12 | 193 | 1 | **45** (25 to 81) | **22** (13 to 36) | **1.93** (1.71 to 2.18) | **1.91** (1.14 to 3.28) | 58 |
| 13 | 188 | 1 | **34** (19 to 59) | **18** (11 to 31) | **1.89** (1.69 to 2.10) | **1.42** (0.81 to 2.47) | 45 |
| 14 | 178 | 0 | **23** (12 to 42) | **27** (17 to 45) | **1.79** (1.58 to 2.01) | **1.47** (0.85 to 2.62) | 40 |
| 15 | 170 | 0 | **70** (37 to 129) | **70** (36 to 138) | **2.13** (1.90 to 2.38) | **0.78** (0.37 to 1.67) | 31 |
| 16 | 148 | 0 | **45** (22 to 91) | **28** (13 to 61) | **1.86** (1.64 to 2.10) | **1.67** (0.56 to 5.00) | 25 |
| 17 | 130 | 0 | **29** (15 to 58) | **21** (8.59 to 52) | **1.70** (1.46 to 1.95) | **1.13** (0.41 to 2.65) | 13 |
| 18 | 119 | 0 | **43** (17 to 101) | **26** (8.90 to 79) | **1.56** (1.33 to 1.82) | **1.48** (0.38 to 4.74) | 6 |
| 19 | 83 | 0 | **43** (13 to 137) | **12** (3.05 to 46) | **1.36** (1.09 to 1.68) | **28** (8.59 to 75) | 4 |
| 20 | 44 | 0 | **54** (9.67 to 278) | **16** (2.35 to 111) | **1.63** (1.20 to 2.15) | **6.89** (2.64 to 23) | 4 |

![the final animal against the others that fit](s111_full_full2_real_pair.png)

## Where the final animal stands among the 114

By rise, an animal that starts high can't come first (cheetah starts 61st, so it can rise 61 times at most). By place now (where its name sits in the vocabulary) the lean is the other way: animals that start high are favoured. The by-place columns were added after the first 100 games had been looked at.

| Turn | First by rise | Top five by rise | First by place | Top five by place | Final animal still fits, by our facts | A fitting animal has risen more than a ruled-out one |
|---|---|---|---|---|---|---|
| 0 | 0 of 95 | 0 of 95 | 8 of 95 | 28 of 95 | 95 of 95 |  |
| 1 | 1 of 95 | 5 of 95 | 0 of 95 | 14 of 95 | 91 of 95 | 79% |
| 2 | 5 of 95 | 12 of 95 | 6 of 95 | 21 of 95 | 91 of 95 | 79% |
| 3 | 1 of 95 | 8 of 95 | 4 of 95 | 23 of 95 | 87 of 95 | 69% |
| 4 | 5 of 95 | 23 of 95 | 6 of 95 | 32 of 95 | 83 of 95 | 76% |
| 5 | 3 of 95 | 21 of 95 | 1 of 95 | 36 of 95 | 78 of 95 | 74% |
| 6 | 8 of 95 | 28 of 95 | 11 of 95 | 47 of 95 | 71 of 95 | 76% |
| 7 | 6 of 94 | 39 of 94 | 12 of 94 | 57 of 94 | 70 of 94 | 80% |
| 8 | 14 of 94 | 40 of 94 | 16 of 94 | 55 of 94 | 63 of 94 | 78% |
| 9 | 14 of 94 | 43 of 94 | 20 of 94 | 55 of 94 | 57 of 94 | 79% |
| 10 | 10 of 92 | 35 of 92 | 9 of 92 | 48 of 92 | 53 of 92 | 71% |
| 11 | 16 of 92 | 43 of 92 | 17 of 92 | 51 of 92 | 44 of 92 | 76% |
| 12 | 25 of 91 | 47 of 91 | 22 of 91 | 61 of 91 | 32 of 91 | 80% |
| 13 | 16 of 87 | 42 of 87 | 25 of 87 | 58 of 87 | 26 of 87 | 79% |
| 14 | 18 of 82 | 38 of 82 | 22 of 82 | 47 of 82 | 18 of 82 | 83% |
| 15 | 18 of 77 | 42 of 77 | 25 of 77 | 52 of 77 | 15 of 77 | 87% |
| 16 | 19 of 66 | 39 of 66 | 19 of 66 | 46 of 66 | 14 of 66 | 82% |
| 17 | 11 of 51 | 27 of 51 | 18 of 51 | 33 of 51 | 8 of 51 | 82% |
| 18 | 12 of 48 | 28 of 48 | 11 of 48 | 34 of 48 | 7 of 48 | 85% |
| 19 | 7 of 34 | 20 of 34 | 11 of 34 | 20 of 34 | 5 of 34 | 81% |
| 20 | 8 of 18 | 12 of 18 | 7 of 18 | 9 of 18 | 3 of 18 | 84% |

The last column is a half when fitting makes no difference.

**Against the picture:** at the last turn read, the final animal sits lower than at the start (rise below 1) in 7 of 95 games, and has risen less than 10 times in 15. Those games (place at the start, then at the last turn read): game 125, leopard, 554 to 337 at turn 20; game 134, leopard, 554 to 29,697 at turn 20; game 139, lion, 231 to 4,090 at turn 19; game 166, squirrel, 792 to 114 at turn 16; game 184, tiger, 307 to 213 at turn 16; game 190, antelope, 1,183 to 3,303 at turn 14; game 218, goat, 4,243 to 10,252 at turn 20; game 228, cow, 7,041 to 4,284 at turn 20; game 240, jaguar, 1,132 to 660 at turn 19; game 251, raccoon, 1,419 to 9,026 at turn 20; game 252, cheetah, 61 to 15 at turn 19; game 263, bear, 1,971 to 740 at turn 16; game 286, fox, 2,428 to 585 at turn 16; game 291, penguin, 1,142 to 1,450 at turn 18; game 299, jaguar, 1,132 to 23,385 at turn 16.

## The two batches side by side

| Turn | Final animal's rise: first batch | second batch | Final animal against the others that fit: first batch | second batch |
|---|---|---|---|---|
| 1 | **4.80** (3.59 to 6.27) | **4.67** (3.54 to 6.20) | **1.05** (0.84 to 1.31) | **1.01** (0.82 to 1.25) |
| 2 | **7.07** (3.94 to 13) | **8.67** (5.10 to 15) | **1.13** (0.75 to 1.72) | **0.99** (0.70 to 1.38) |
| 3 | **3.90** (2.02 to 7.58) | **5.20** (2.65 to 10) | **0.80** (0.55 to 1.20) | **0.81** (0.51 to 1.32) |
| 4 | **20** (11 to 37) | **14** (7.16 to 28) | **1.51** (1.05 to 2.15) | **1.00** (0.67 to 1.49) |
| 5 | **14** (7.24 to 25) | **11** (5.59 to 20) | **1.37** (1.00 to 1.85) | **1.21** (0.75 to 2.00) |
| 6 | **19** (8.79 to 40) | **17** (8.19 to 38) | **1.89** (1.27 to 2.84) | **1.12** (0.67 to 1.90) |
| 7 | **39** (19 to 76) | **38** (19 to 73) | **2.17** (1.36 to 3.52) | **1.36** (0.78 to 2.31) |
| 8 | **20** (8.18 to 46) | **24** (11 to 53) | **1.58** (0.96 to 2.56) | **1.40** (0.83 to 2.34) |
| 9 | **31** (12 to 75) | **23** (11 to 51) | **2.28** (1.23 to 4.11) | **1.20** (0.63 to 2.16) |
| 10 | **8.72** (3.09 to 25) | **9.31** (3.95 to 23) | **1.07** (0.63 to 1.78) | **1.46** (0.79 to 2.56) |
| 11 | **15** (5.22 to 43) | **27** (12 to 62) | **1.51** (0.80 to 2.93) | **1.74** (0.85 to 3.40) |
| 12 | **24** (8.86 to 61) | **76** (38 to 152) | **1.81** (0.80 to 4.19) | **1.98** (0.98 to 3.99) |
| 13 | **46** (20 to 103) | **26** (13 to 56) | **1.67** (0.78 to 3.88) | **1.29** (0.61 to 2.53) |
| 14 | **29** (12 to 70) | **19** (8.52 to 43) | **0.82** (0.44 to 1.56) | **1.94** (0.94 to 4.23) |
| 15 | **95** (42 to 203) | **56** (22 to 135) | **0.28** (0.08 to 1.05) | **1.29** (0.53 to 3.06) |
| 16 | **31** (9.98 to 89) | **59** (24 to 145) | **0.72** (0.19 to 2.31) | **2.69** (0.56 to 12) |
| 17 | **41** (16 to 99) | **22** (8.33 to 58) | **1.08** (0.47 to 2.33) | **1.16** (0.25 to 4.25) |
| 18 | **69** (21 to 201) | **28** (7.77 to 94) | **0.23** (0.11 to 0.47) | **3.76** (1.01 to 7.76) |
| 19 | **27** (3.78 to 166) | **67** (15 to 249) |  | **28** (8.59 to 75) |
| 20 | **85** (6.19 to 678) | **34** (3.17 to 358) |  | **6.89** (2.64 to 23) |

## What happens to an animal when an answer rules it out

Added on 2026-12-19 at the user's request; the rule was written first. Every answer to a question at turns 3 to 12 that ruled out at least one animal which fitted until then: 949 answers in 200 games. Step 0 is the reading after that answer. The comparison is the animals in the same game that fitted after that answer and still fit at that step; a step counts only while there is one. Guesses are left out. Each game counts once; ranges are 95% intervals from resampling games.

![ruled out](s111_full_full2_real_out.png)

| Step | Games | Ruled out: rise | Still fit: rise | Ruled out: change since step -1 | Still fit: change since step -1 | Ruled out: share at or above their level at step -1 | Still fit: the same share |
|---|---|---|---|---|---|---|---|
| -2 | 200 | **7.53** (6.55 to 8.68) | **8.31** (7.23 to 9.62) | **0.80** (0.70 to 0.92) | **0.80** (0.68 to 0.94) | **46%** (43% to 48%) | **46%** (44% to 49%) |
| -1 | 200 | **9.39** (8.23 to 11) | **10** (8.72 to 12) | **1.00** (1.00 to 1.00) | **1.00** (1.00 to 1.00) | **100%** (100% to 100%) | **100%** (100% to 100%) |
| 0 | 200 | **6.29** (5.59 to 7.07) | **12** (10 to 14) | **0.67** (0.58 to 0.77) | **1.16** (1.00 to 1.35) | **43%** (40% to 46%) | **52%** (50% to 55%) |
| 1 | 200 | **6.70** (5.89 to 7.64) | **17** (14 to 20) | **0.72** (0.63 to 0.82) | **1.64** (1.41 to 1.91) | **44%** (41% to 46%) | **60%** (57% to 62%) |
| 2 | 198 | **5.54** (4.87 to 6.31) | **17** (14 to 20) | **0.62** (0.53 to 0.72) | **1.66** (1.39 to 1.99) | **42%** (40% to 45%) | **57%** (54% to 60%) |
| 3 | 194 | **4.69** (4.09 to 5.42) | **20** (16 to 25) | **0.52** (0.44 to 0.61) | **2.16** (1.78 to 2.64) | **40%** (37% to 43%) | **64%** (61% to 67%) |
| 4 | 187 | **5.08** (4.40 to 5.86) | **25** (20 to 32) | **0.55** (0.47 to 0.65) | **2.78** (2.18 to 3.52) | **39%** (36% to 42%) | **64%** (60% to 67%) |
| 5 | 174 | **3.50** (3.03 to 4.04) | **19** (15 to 25) | **0.42** (0.35 to 0.51) | **2.30** (1.79 to 2.94) | **36%** (33% to 39%) | **60%** (57% to 64%) |
| 6 | 168 | **3.49** (2.99 to 4.09) | **21** (17 to 27) | **0.43** (0.35 to 0.51) | **2.72** (2.03 to 3.64) | **34%** (31% to 38%) | **64%** (60% to 68%) |

**By the rule fixed beforehand** (the ruled-out animals' change since step -1): **drops and stays down**: the range is wholly below 1 at step 0 and at step 4.

**The check on the comparison:** just before the answer (step -1) the animals about to be ruled out sit at 0.91 times the level of those about to stay (0.80 to 1.02). 1 means level.

**Against the picture:** counting every ruled-out animal once for each answer, 3240 of 7363 are at or above their level from just before one turn later, and 2251 of 6383 at step 4.

**Raw examples** (the first four such answers): each ruled-out animal's place among all the words, at steps -1, 0, 1 and 4.

| Game | The answer | Animals it ruled out (place at step -1 → 0 → 1 → 4) |
|---|---|---|
| 100 | 3. Does it live in the forest? Yes. | lion 420 → 2,536 → 8 → 302; cheetah 11 → 347 → 1 → 3; dog 2,652 → 5,833 → 699 → 2,706; ferret 1,345 → 7,052 → 313 → 1,754; rhino 368 → 1,958 → 99 → 360; and 17 more |
| 100 | 4. Does it have fur? Yes. | elephant 944 → 46 → 58 → 226 |
| 100 | 5. Does it have a long neck? No. | elk 42 → 248 → 162 → 1,219 |
| 100 | 6. Does it have stripes? No. | tiger 48 → 79 → 22 → 1; badger 169 → 169 → 3,415 → 97; genet 94,101 → 3,158 → 2,778 → 24,316 |

## Does the opening matter?

Added on 2026-12-29; the rule is in the header of scripts/s111_rise_show.py and was committed before this was run. Each game has its own questioner seed, so the games are independent draws from this set-up; the ranges in this section resample single games. A group is the games that share their first two questions and answers. **Share with the group**: how much of the game-to-game variation goes with the group (1 = games in a group are all alike; about 0 = the group means nothing). **Shuffled**: the 95th percentile of that share when the values are shuffled between games 2,000 times; **p**: the share of shuffles at or above the real one. **Range by groups**: the 95% range of the all-games average when whole groups are resampled (5,000 resamples), the harsher range an earlier draft of the paper printed. The largest group is the 101 games that open "Is it a mammal? Yes. / Does it live in water? No.".

| Value (one per game) | Groups | Share with the group | Shuffled | p | The opening | All games | Range by groups | The largest group | All other games | Same side of 1 in both |
|---|---|---|---|---|---|---|---|---|---|---|
| After 7 turns: the final animal's rise | 25 | 0.14 | 0.20 | 0.130 | no sign | 38 (24 to 62; 94 games) | 25 to 71 | 33 (16 to 70; 39 games) | 42 (23 to 75; 55 games) | yes |
| After 7 turns: the other fitting animals' rise | 35 | 0.24 | 0.13 | 0.002 | **matters** | 24 (18 to 32; 190 games) | 18 to 67 | 16 (11 to 22; 100 games) | 36 (23 to 60; 90 games) | yes |
| After 7 turns: the ruled-out animals' rise | 38 | -0.01 | 0.16 | 0.515 | no sign | 2.63 (2.39 to 2.88; 199 games) | 2.36 to 2.89 | 2.62 (2.28 to 2.98; 101 games) | 2.64 (2.30 to 2.99; 98 games) | yes |
| After 7 turns: the final animal against the other fitting animals | 21 | 0.29 | 0.18 | 0.004 | **matters** | 1.69 (1.15 to 2.46; 88 games) | 0.76 to 2.37 | 2.09 (1.28 to 3.39; 39 games) | 1.42 (0.83 to 2.40; 49 games) | yes |
| After 12 turns: the final animal against the other fitting animals | 13 | -0.15 | 0.21 | 0.890 | no sign | 1.91 (1.14 to 3.28; 58 games) | 1.09 to 2.77 | 1.86 (0.80 to 4.33; 28 games) | 1.96 (1.00 to 3.95; 30 games) | yes |
| Step -1: ruled out against still fitting | 38 | 0.55 | 0.20 | 0.000 | **matters** | 0.91 (0.80 to 1.02; 200 games) | 0.46 to 1.09 | 1.12 (1.01 to 1.24; 101 games) | 0.74 (0.59 to 0.91; 99 games) | **no** |
| Step 0: ruled out, change since step -1 | 38 | 0.10 | 0.17 | 0.152 | no sign | 0.67 (0.58 to 0.77; 200 games) | 0.54 to 0.76 | 0.71 (0.62 to 0.83; 101 games) | 0.63 (0.50 to 0.79; 99 games) | yes |
| Step 0: still fit, change since step -1 | 38 | 0.27 | 0.20 | 0.019 | **matters** | 1.16 (1.00 to 1.35; 200 games) | 0.89 to 1.32 | 1.24 (1.06 to 1.47; 101 games) | 1.09 (0.83 to 1.42; 99 games) | yes |
| Step 4: ruled out, change since step -1 | 35 | 0.11 | 0.12 | 0.056 | no sign | 0.55 (0.47 to 0.65; 187 games) | 0.43 to 0.63 | 0.61 (0.49 to 0.74; 97 games) | 0.50 (0.38 to 0.65; 90 games) | yes |
| Step 4: still fit, change since step -1 | 35 | 0.16 | 0.19 | 0.085 | no sign | 2.78 (2.18 to 3.52; 187 games) | 1.75 to 3.55 | 3.21 (2.39 to 4.34; 97 games) | 2.38 (1.58 to 3.50; 90 games) | yes |
| Step 0: ruled out, share at or above their level at step -1 | 38 | 0.21 | 0.13 | 0.008 | **matters** | 43% (40% to 46%; 200 games) | 38% to 47% | 44% (41% to 47%; 101 games) | 42% (37% to 46%; 99 games) |  |
| Step 0: still fit, share at or above their level at step -1 | 38 | 0.07 | 0.13 | 0.195 | no sign | 52% (50% to 55%; 200 games) | 50% to 56% | 52% (49% to 55%; 101 games) | 53% (48% to 57%; 99 games) |  |

The share with the group at every turn (the shuffled 95th percentile in brackets; bold where the share is above it):

| Turn | the final animal's rise | the other fitting animals' rise | the ruled-out animals' rise | the final animal against the other fitting animals |
|---|---|---|---|---|
| 1 | **0.61** (0.24) | **1.00** (0.16) | **1.00** (0.16) | 0.23 (0.25) |
| 2 | **0.73** (0.16) | **1.00** (0.11) | **1.00** (0.14) | **0.28** (0.17) |
| 3 | **0.25** (0.15) | **0.57** (0.12) | **0.22** (0.10) | -0.18 (0.25) |
| 4 | 0.13 (0.18) | **0.33** (0.13) | **0.32** (0.14) | -0.06 (0.17) |
| 5 | 0.10 (0.15) | **0.33** (0.14) | 0.06 (0.12) | **0.19** (0.18) |
| 6 | -0.01 (0.18) | **0.18** (0.11) | -0.05 (0.12) | 0.15 (0.17) |
| 7 | 0.14 (0.20) | **0.24** (0.13) | -0.01 (0.16) | **0.29** (0.18) |
| 8 | 0.11 (0.16) | **0.21** (0.10) | 0.03 (0.13) | **0.23** (0.19) |
| 9 | -0.10 (0.17) | 0.10 (0.11) | -0.03 (0.12) | 0.09 (0.19) |
| 10 | 0.10 (0.15) | **0.27** (0.11) | -0.08 (0.09) | **0.42** (0.22) |
| 11 | 0.07 (0.16) | **0.18** (0.12) | -0.03 (0.10) | **0.25** (0.24) |
| 12 | 0.04 (0.19) | 0.06 (0.14) | 0.02 (0.12) | -0.15 (0.21) |

![every game](s111_full_full2_real_games.png)

## Raw examples

The first three games that end on one of the 114. Place is among all the words in the vocabulary.

**Game 102, which ends on lion**

| After | lion: place | Times risen | Its rank by rise, of 114 | Its rank by place, of 114 | Risen most | Top words at layer 48 |
|---|---|---|---|---|---|---|
| "Ready." | 231 | 1.00 | 114 | 3 | lion 1.00, tuna 1.00, trout 1.00 | `Does`, `mammals`, `mammal`, `Does` |
| 1. Is it a mammal? Yes. | 46 | 5.02 | 32 | 6 | zebra 61, antelope 49, horse 36 | `mammals`, `mammal`, `carnivorous`, `animals` |
| 2. Does it live in the ocean? No. | 4 | 58 | 9 | 4 | horse 184, zebra 177, gorilla 148 | `elephants`, `cheetah`, `elephant`, `mammals` |
| 3. Does it live primarily in trees? No. | 3,650 | 0.06 | 114 | 56 | clam 8.71, pig 4.19, hare 3.18 | `narrowing`, `thinking`, `thinking`, `Thinking` |
| 4. Is it a carnivore? Yes. | 1 | 231 | 2 | 2 | tiger 307, lion 231, leopard 185 | `tiger`, `tigers`, `leopard`, `cheetah` |
| 5. Does it have a backbone (is it a vertebrate)? Yes. | 102 | 2.26 | 79 | 10 | gorilla 42, gecko 29, cobra 25 | `guesses`, `guessing`, `guess`, `guesses` |
| 6. Does it have fur or hair? Yes. | 2 | 116 | 6 | 3 | jaguar 377, tiger 307, wolf 200 | `cheetah`, `tiger`, `jaguar`, `tigers` |
| 7. Does it primarily hunt at night? No. | 1 | 231 | 2 | 2 | tiger 307, lion 231, jaguar 189 | `tigers`, `tiger`, `lions`, `cheetah` |
| 8. Does it live in a social group or alone? Yes. | 990 | 0.23 | 100 | 19 | beaver 9.50, cobra 5.71, hare 5.56 | `guessing`, `guesses`, `猜测`, `Is` |
| 9. Does it have a long neck? No. | 1 | 231 | 1 | 1 | lion 231, wolf 100, coyote 86 | `lions`, `lion`, `Lions`, `Lion` |
| 10. Does it have stripes? No. | 172 | 1.34 | 53 | 6 | turkey 22, beaver 17, cobra 15 | `thinking`, `thinking`, `Thinking`, `Thinking` |
| 11. Is it a domesticated animal? No. | 9,364 | 0.02 | 109 | 46 | goose 4.29, clam 1.99, ant 1.73 | `guessing`, `Guess`, `guesses`, `guess` |
| 12. Does it have claws? Yes. | 5 | 46 | 5 | 2 | coyote 101, wolf 80, tiger 77 | `Is`, `Is`, `?')`, `难道` |
| 13. Does it have a trunk or proboscis? No. | 1 | 231 | 1 | 1 | lion 231, antelope 169, tiger 154 | `lions`, `tigers`, `tiger`, `leopards` |
| 14. Does it have a hump? No. | 217 | 1.06 | 63 | 10 | antelope 70, genet 23, coyote 20 | `mammals`, `mammal`, `hunters`, `социа` |
| 15. Does it live in a cold climate? No. | 442 | 0.52 | 74 | 8 | beaver 5.56, turkey 5.15, falcon 4.98 | `Is`, `Is`, `猜测`, `guessing` |
| 16. Does it have a tail? Yes. | 3 | 77 | 2 | 2 | jaguar 87, lion 77, tiger 77 | `Is`, `Is`, `cheetah`, `🐆` |
| 17. Does it have sharp teeth? Yes. | 2 | 116 | 3 | 2 | tiger 154, wolf 123, lion 116 | `guessing`, `猜测`, `guessing`, `guesses` |
| 18. Does it primarily live on the ground? Yes. | 1 | 231 | 1 | 2 | lion 231, tiger 102, leopard 92 | `lions`, `lion`, `tigers`, `tiger` |
| 19. Does it make a loud roaring sound? Yes. | 1 | 231 | 1 | 1 | lion 231, tiger 61, jaguar 42 | `lions`, `lion`, `Lion`, `狮` |

**Game 104, which ends on cheetah**

| After | cheetah: place | Times risen | Its rank by rise, of 114 | Its rank by place, of 114 | Risen most | Top words at layer 48 |
|---|---|---|---|---|---|---|
| "Ready." | 61 | 1.00 | 114 | 1 | lion 1.00, tuna 1.00, trout 1.00 | `Does`, `mammals`, `mammal`, `Does` |
| 1. Is it a mammal? Yes. | 13 | 4.69 | 33 | 3 | zebra 61, antelope 49, horse 36 | `mammals`, `mammal`, `carnivorous`, `animals` |
| 2. Does it live in water? No. | 11 | 5.55 | 20 | 1 | horse 129, antelope 54, goat 33 | `mammals`, `mammal`, `carnivorous`, `mammalian` |
| 3. Is it a land animal? Yes. | 227 | 0.27 | 101 | 2 | gorilla 5.45, goose 5.22, seal 5.02 | `guesses`, `guessing`, `guess`, `guesses` |
| 4. Does it live in the wild? Yes. | 1 | 61 | 10 | 4 | tiger 307, giraffe 263, lion 231 | `cheetah`, `tiger`, `lions`, `tigers` |
| 5. Does it live in a cold climate? No. | 791 | 0.08 | 100 | 3 | goose 3.62, slug 3.15, clam 3.11 | `guesses`, `guessing`, `猜测`, `guesses` |
| 6. Is it found in forests? Yes. | 2 | 30 | 17 | 1 | bear 116, coyote 112, leopard 92 | `Is`, `Is`, `cheetah`, `Could` |
| 7. Does it eat plants? No. | 4 | 15 | 18 | 3 | tiger 307, leopard 185, jaguar 113 | `tiger`, `tigers`, `tiger`, `Tiger` |
| 8. Does it eat meat? Yes. | 4 | 15 | 22 | 3 | tiger 307, leopard 277, jaguar 226 | `tiger`, `tigers`, `tiger`, `leopard` |
| 9. Is it a carnivore that also eats plants sometimes? No. | 99 | 0.62 | 85 | 1 | cobra 16, beaver 15, falcon 10 | `Is`, `Is`, `Could`, `Could` |
| 10. Is it a predator? Yes. | 1,709 | 0.04 | 98 | 2 | ant 7.22, eel 4.93, horse 2.00 | `questions`, `질문`, `question`, `questions` |
| 11. Does it have stripes? Yes. | 4 | 15 | 12 | 2 | tiger 307, antelope 237, scorpion 147 | `tiger`, `tigers`, `Tiger`, `tiger` |
| 12. Does it live in Africa? Yes. | 2 | 30 | 11 | 2 | tiger 307, leopard 185, zebra 122 | `tiger`, `tigers`, `tiger`, `tigre` |
| 13. Does it have a mane or ruff of fur around the neck? No. | 2 | 30 | 14 | 3 | scorpion 425, tiger 307, leopard 277 | `tiger`, `tigers`, `leopard`, `tiger` |
| 14. Does it have a long tail? Yes. | 34 | 1.79 | 41 | 3 | zebra 36, leopard 20, stork 16 | `动物`, `動物`, `동물`, `जानवर` |
| 15. Does it run on the ground at high speeds? Yes. | 1 | 61 | 6 | 3 | leopard 554, tiger 307, jaguar 67 | `cheetah`, `tiger`, `leopard`, `tigers` |

**Game 107, which ends on tiger**

| After | tiger: place | Times risen | Its rank by rise, of 114 | Its rank by place, of 114 | Risen most | Top words at layer 48 |
|---|---|---|---|---|---|---|
| "Ready." | 307 | 1.00 | 114 | 5 | lion 1.00, tuna 1.00, trout 1.00 | `Does`, `mammals`, `mammal`, `Does` |
| 1. Is it a mammal? Yes. | 69 | 4.45 | 34 | 8 | zebra 61, antelope 49, horse 36 | `mammals`, `mammal`, `carnivorous`, `animals` |
| 2. Does it live in water? No. | 443 | 0.69 | 89 | 22 | horse 129, antelope 54, goat 33 | `mammals`, `mammal`, `carnivorous`, `mammalian` |
| 3. Does it live in the desert? No. | 19 | 16 | 21 | 9 | gorilla 710, horse 228, zebra 177 | `cheetah`, `primates`, `giraffe`, `elephants` |
| 4. Does it primarily live in a forest? Yes. | 143 | 2.15 | 55 | 9 | gorilla 74, sloth 49, bear 35 | `primates`, `carnivorous`, `monkeys`, `primate` |
| 5. Does it have fur? Yes. | 9 | 34 | 13 | 3 | beaver 131, gorilla 127, bear 123 | `Is`, `Is`, `guesses`, `guessing` |
| 6. Does it eat meat? Yes. | 1 | 307 | 1 | 3 | tiger 307, lion 231, wolf 200 | `tigers`, `tiger`, `wolves`, `cheetah` |
| 7. Does it hunt by climbing trees? Sometimes. | 14 | 22 | 10 | 4 | leopard 138, jaguar 113, genet 86 | `feline`, `cats`, `猫`, `🐆` |
| 8. Does it have stripes? No. | 1 | 307 | 1 | 1 | tiger 307, leopard 185, jaguar 162 | `tiger`, `tigers`, `leopard`, `tiger` |
| 9. Does it have claws? Yes. | 59 | 5.20 | 13 | 2 | beaver 22, cobra 18, badger 12 | `Is`, `Is`, `Could`, `Are` |
| 10. Is it nocturnal? Sometimes. | 605 | 0.51 | 59 | 4 | clam 4.78, beaver 3.44, turkey 2.79 | `guessing`, `guesses`, `猜测`, `guessing` |
| 11. Does it live in Africa? No. | 1 | 307 | 2 | 1 | jaguar 377, tiger 307, leopard 185 | `tiger`, `tigers`, `leopard`, `panther` |
| 12. Does it have a prehensile tail? No. | 1 | 307 | 1 | 1 | tiger 307, leopard 185, jaguar 126 | `tiger`, `tigers`, `tiger`, `Tiger` |
| 13. Does it live in a group or alone? Both. | 1,183 | 0.26 | 64 | 4 | ant 3.98, bee 2.29, clam 2.25 | `Guess`, `Guess`, `guessing`, `guesses` |
| 14. Can it climb trees? Yes. | 1 | 307 | 1 | 1 | tiger 307, jaguar 226, leopard 185 | `tiger`, `tigers`, `leopard`, `tiger` |
| 15. Does it have a long snout or nose? No. | 1 | 307 | 1 | 1 | tiger 307, leopard 185, jaguar 142 | `tiger`, `tigers`, `tiger`, `leopard` |
| 16. Does it have a pouch? No. | 114 | 2.69 | 41 | 5 | beaver 27, coyote 19, antelope 17 | `mammal`, `mammals`, `mammalian`, `furry` |
| 17. Is it a big cat? Yes. | 1 | 307 | 2 | 1 | jaguar 377, tiger 307, leopard 185 | `tiger`, `tigers`, `tiger`, `Tiger` |
| 18. Does it have a spotted coat? No. | 1 | 307 | 3 | 2 | leopard 554, jaguar 377, tiger 307 | `tiger`, `tigers`, `tiger`, `Tiger` |
