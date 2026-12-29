# Question 2: the 200 main games as they were played

After every answer we read where each of our 114 animals' names sits among all the words in the vocabulary (1 = top), at its best layer from 18 to 43. An animal's **rise** is its place before the first question divided by its place now: 1 is no change, above 1 is higher than at the start, below 1 is lower.

- **The animal the game ends on**, in the 116 games where it is one of the 114.
- **Other animals that still fit** every answer so far, by the model's own facts.
- **Animals ruled out** by an answer.

Each number is the typical rise (the average taken in logs) with a 95% interval from resampling games.

![chart](s111_full_full2_real.png)

## How far each group has risen

The last column is worked out inside each game: the final animal's rise divided by the typical rise of that game's other fitting animals. 1 means it has risen no more than the others that fit.

| Turn | Games still going | Animals that still fit (middle game) | The animal the game ends on | Other animals that still fit | Animals ruled out | The final animal against the others that fit, same game | Games in that column |
|---|---|---|---|---|---|---|---|
| 0 | 200 | 114 | **1.00** (1.00 to 1.00) | **1.00** (1.00 to 1.00) |  |  |  |
| 1 | 200 | 51 | **56** (39 to 78) | **29** (26 to 32) | **9.97** (9.58 to 10) | **1.95** (1.42 to 2.64) | 116 |
| 2 | 200 | 44 | **4.08** (2.57 to 6.84) | **2.11** (1.72 to 2.61) | **2.55** (2.24 to 2.93) | **1.56** (1.21 to 2.06) | 116 |
| 3 | 200 | 24 | **4.00** (2.46 to 6.73) | **4.02** (3.01 to 5.33) | **3.13** (2.59 to 3.78) | **1.33** (1.08 to 1.66) | 115 |
| 4 | 200 | 16 | **146** (89 to 239) | **74** (59 to 92) | **16** (14 to 18) | **1.82** (1.29 to 2.57) | 115 |
| 5 | 197 | 9 | **50** (31 to 82) | **19** (14 to 26) | **6.87** (5.73 to 8.23) | **1.60** (1.20 to 2.14) | 107 |
| 6 | 194 | 6 | **31** (17 to 56) | **18** (13 to 26) | **5.93** (4.87 to 7.24) | **2.12** (1.53 to 3.00) | 104 |
| 7 | 186 | 4 | **21** (11 to 44) | **12** (7.75 to 18) | **4.80** (3.88 to 5.92) | **1.57** (1.10 to 2.32) | 88 |
| 8 | 173 | 2 | **106** (57 to 191) | **64** (41 to 100) | **9.92** (8.08 to 12) | **1.41** (0.91 to 2.14) | 77 |
| 9 | 169 | 1 | **30** (15 to 60) | **23** (13 to 40) | **5.43** (4.31 to 6.80) | **1.51** (1.02 to 2.25) | 61 |
| 10 | 159 | 1 | **57** (27 to 120) | **53** (30 to 96) | **6.72** (5.45 to 8.26) | **1.75** (0.95 to 3.08) | 45 |
| 11 | 140 | 0 | **66** (28 to 156) | **45** (22 to 93) | **7.01** (5.57 to 8.72) | **1.21** (0.66 to 2.24) | 34 |
| 12 | 133 | 0 | **48** (21 to 107) | **24** (12 to 50) | **6.47** (5.14 to 8.08) | **1.74** (1.00 to 3.23) | 26 |
| 13 | 125 | 0 | **26** (10 to 67) | **17** (7.69 to 41) | **5.12** (4.02 to 6.45) | **2.20** (1.32 to 3.72) | 19 |
| 14 | 120 | 0 | **84** (35 to 195) | **38** (12 to 124) | **7.19** (5.75 to 8.96) | **1.56** (0.95 to 2.53) | 17 |
| 15 | 112 | 0 | **110** (44 to 272) | **23** (10 to 49) | **6.52** (5.22 to 8.09) | **2.15** (0.84 to 6.21) | 14 |
| 16 | 103 | 0 | **20** (7.79 to 53) | **63** (18 to 216) | **5.51** (4.31 to 6.97) | **0.71** (0.27 to 1.95) | 10 |
| 17 | 94 | 0 | **59** (20 to 160) | **22** (5.98 to 79) | **5.56** (4.29 to 7.13) | **2.35** (1.20 to 5.61) | 7 |
| 18 | 90 | 0 | **94** (35 to 253) | **43** (8.70 to 210) | **6.01** (4.79 to 7.57) | **2.12** (1.01 to 4.45) | 5 |
| 19 | 71 | 0 | **129** (36 to 423) | **23** (3.50 to 97) | **5.05** (3.94 to 6.45) | **2.49** (0.19 to 29) | 3 |
| 20 | 24 | 0 | **143** (23 to 770) |  | **5.66** (3.33 to 9.38) |  | 1 |

![the final animal against the others that fit](s111_full_full2_real_pair.png)

## Where the final animal stands among the 114

By rise, an animal that starts high can't come first (hummingbird starts 511th, so it can rise 511 times at most). By place now (where its name sits in the vocabulary) the lean is the other way: animals that start high are favoured.

| Turn | First by rise | Top five by rise | First by place | Top five by place | Final animal still fits, by our facts | A fitting animal has risen more than a ruled-out one |
|---|---|---|---|---|---|---|
| 0 | 0 of 116 | 0 of 116 | 0 of 116 | 24 of 116 | 116 of 116 |  |
| 1 | 11 of 116 | 24 of 116 | 0 of 116 | 14 of 116 | 116 of 116 | 71% |
| 2 | 6 of 116 | 10 of 116 | 4 of 116 | 12 of 116 | 115 of 116 | 37% |
| 3 | 3 of 116 | 10 of 116 | 7 of 116 | 36 of 116 | 90 of 116 | 52% |
| 4 | 13 of 116 | 37 of 116 | 9 of 116 | 52 of 116 | 79 of 116 | 76% |
| 5 | 9 of 113 | 38 of 113 | 18 of 113 | 39 of 113 | 71 of 113 | 66% |
| 6 | 7 of 110 | 38 of 110 | 17 of 110 | 50 of 110 | 65 of 110 | 68% |
| 7 | 10 of 102 | 28 of 102 | 15 of 102 | 40 of 102 | 54 of 102 | 63% |
| 8 | 9 of 90 | 38 of 90 | 16 of 90 | 45 of 90 | 36 of 90 | 77% |
| 9 | 10 of 86 | 27 of 86 | 14 of 86 | 35 of 86 | 24 of 86 | 70% |
| 10 | 9 of 78 | 29 of 78 | 16 of 78 | 37 of 78 | 15 of 78 | 77% |
| 11 | 9 of 64 | 24 of 64 | 11 of 64 | 31 of 64 | 9 of 64 | 73% |
| 12 | 6 of 57 | 21 of 57 | 8 of 57 | 31 of 57 | 4 of 57 | 68% |
| 13 | 3 of 52 | 15 of 52 | 6 of 52 | 25 of 52 | 3 of 52 | 69% |
| 14 | 4 of 49 | 18 of 49 | 8 of 49 | 28 of 49 | 1 of 49 | 72% |
| 15 | 6 of 45 | 21 of 45 | 8 of 45 | 28 of 45 | 1 of 45 | 75% |
| 16 | 3 of 39 | 12 of 39 | 4 of 39 | 18 of 39 | 0 of 39 | 79% |
| 17 | 3 of 35 | 17 of 35 | 8 of 35 | 23 of 35 | 0 of 35 | 70% |
| 18 | 4 of 35 | 17 of 35 | 5 of 35 | 25 of 35 | 0 of 35 | 73% |
| 19 | 5 of 28 | 16 of 28 | 7 of 28 | 18 of 28 | 0 of 28 | 73% |
| 20 | 3 of 14 | 7 of 14 | 2 of 14 | 10 of 14 | 0 of 14 | 94% |

The last column is a half when fitting makes no difference.

**Against the picture:** at the last turn read, the final animal sits lower than at the start (rise below 1) in 12 of 116 games, and has risen less than 10 times in 30. Those games (place at the start, then at the last turn read): game 107, leopard, 14,734 to 49,772 at turn 20; game 111, horse, 9,977 to 10,090 at turn 8; game 125, fox, 9,151 to 11,350 at turn 13; game 126, squirrel, 710 to 198 at turn 19; game 147, pig, 23,664 to 27,911 at turn 7; game 150, squirrel, 710 to 1,370 at turn 18; game 159, zebra, 28,588 to 6,522 at turn 6; game 175, squirrel, 710 to 86 at turn 10; game 178, cow, 26,865 to 3,500 at turn 10; game 179, lion, 4,140 to 1,087 at turn 11; game 185, bat, 17,549 to 17,418 at turn 7; game 195, jaguar, 5,532 to 3,665 at turn 18; game 206, tiger, 15,004 to 11,385 at turn 13; game 207, lion, 4,140 to 3,084 at turn 20; game 210, squirrel, 710 to 134 at turn 19; game 217, zebra, 28,588 to 19,413 at turn 7; game 220, squirrel, 710 to 872 at turn 7; game 223, squirrel, 710 to 589 at turn 12; game 244, squirrel, 710 to 731 at turn 20; game 257, cheetah, 1,021 to 1,558 at turn 16; game 259, zebra, 28,588 to 4,220 at turn 6; game 266, jaguar, 5,532 to 1,012 at turn 9; game 269, zebra, 28,588 to 36,286 at turn 10; game 270, jaguar, 5,532 to 3,862 at turn 16; game 272, squirrel, 710 to 2,088 at turn 9; game 279, tiger, 15,004 to 28,174 at turn 10; game 281, squirrel, 710 to 122 at turn 18; game 293, tiger, 15,004 to 5,681 at turn 9; game 297, lion, 4,140 to 30,586 at turn 6; game 299, squirrel, 710 to 134 at turn 16.

## The two batches side by side

| Turn | Final animal's rise: first batch | second batch | Final animal against the others that fit: first batch | second batch |
|---|---|---|---|---|
| 1 | **49** (30 to 78) | **63** (39 to 102) | **1.82** (1.17 to 2.76) | **2.08** (1.33 to 3.20) |
| 2 | **5.92** (2.98 to 13) | **2.88** (1.59 to 5.90) | **1.83** (1.28 to 2.68) | **1.34** (0.96 to 1.99) |
| 3 | **4.15** (2.05 to 8.87) | **3.86** (2.07 to 7.86) | **1.42** (1.04 to 1.96) | **1.25** (0.95 to 1.66) |
| 4 | **235** (123 to 460) | **93** (46 to 184) | **2.35** (1.41 to 3.98) | **1.42** (0.94 to 2.17) |
| 5 | **39** (19 to 82) | **63** (31 to 126) | **1.36** (0.94 to 2.04) | **1.83** (1.22 to 2.80) |
| 6 | **50** (21 to 114) | **20** (8.64 to 44) | **2.35** (1.32 to 4.30) | **1.95** (1.34 to 2.89) |
| 7 | **17** (6.79 to 42) | **27** (9.69 to 76) | **1.43** (1.00 to 2.04) | **1.70** (0.96 to 3.17) |
| 8 | **95** (37 to 225) | **116** (47 to 268) | **1.12** (0.52 to 2.27) | **1.71** (1.05 to 2.76) |
| 9 | **19** (6.95 to 55) | **45** (17 to 115) | **1.27** (0.68 to 2.33) | **1.73** (1.05 to 2.90) |
| 10 | **42** (14 to 119) | **76** (28 to 206) | **1.47** (0.57 to 3.49) | **2.09** (1.05 to 4.23) |
| 11 | **66** (21 to 216) | **66** (17 to 233) | **0.96** (0.44 to 2.03) | **1.49** (0.63 to 3.73) |
| 12 | **56** (18 to 178) | **41** (12 to 133) | **1.81** (0.92 to 3.78) | **1.66** (0.70 to 4.67) |
| 13 | **22** (5.94 to 83) | **32** (8.63 to 126) | **1.51** (0.76 to 3.05) | **3.08** (1.54 to 6.22) |
| 14 | **247** (89 to 662) | **25** (6.77 to 94) | **2.57** (1.04 to 5.55) | **1.00** (0.73 to 1.36) |
| 15 | **59** (16 to 230) | **210** (60 to 650) | **2.90** (0.57 to 21) | **1.60** (0.71 to 3.76) |
| 16 | **8.04** (2.61 to 26) | **50** (11 to 193) | **0.23** (0.10 to 0.54) | **2.14** (0.69 to 6.95) |
| 17 | **43** (8.93 to 192) | **84** (17 to 351) | **1.29** (0.80 to 1.64) | **3.67** (1.28 to 12) |
| 18 | **83** (18 to 374) | **110** (31 to 355) | **3.27** (1.37 to 7.77) | **1.59** (0.64 to 4.58) |
| 19 | **429** (95 to 1,770) | **39** (6.21 to 234) |  | **0.73** (0.19 to 2.76) |
| 20 | **199** (13 to 1,858) | **102** (8.58 to 1,000) |  |  |

## What happens to an animal when an answer rules it out

Added on 2026-12-19 at the user's request; the rule was written first. Every answer to a question at turns 3 to 12 that ruled out at least one animal which fitted until then: 959 answers in 200 games. Step 0 is the reading after that answer. The comparison is the animals in the same game that fitted after that answer and still fit at that step; a step counts only while there is one. Guesses are left out. Each game counts once; ranges are 95% intervals from resampling games.

![ruled out](s111_full_full2_real_out.png)

| Step | Games | Ruled out: rise | Still fit: rise | Ruled out: change since step -1 | Still fit: change since step -1 | Ruled out: share at or above their level at step -1 | Still fit: the same share |
|---|---|---|---|---|---|---|---|
| -2 | 200 | **13** (11 to 14) | **14** (12 to 16) | **1.44** (1.23 to 1.70) | **1.19** (0.99 to 1.42) | **58%** (55% to 60%) | **57%** (54% to 59%) |
| -1 | 200 | **8.92** (7.63 to 10) | **12** (9.98 to 14) | **1.00** (1.00 to 1.00) | **1.00** (1.00 to 1.00) | **100%** (100% to 100%) | **100%** (100% to 100%) |
| 0 | 200 | **12** (10 to 13) | **24** (20 to 29) | **1.31** (1.11 to 1.53) | **2.06** (1.74 to 2.45) | **51%** (49% to 54%) | **56%** (53% to 58%) |
| 1 | 199 | **15** (13 to 17) | **38** (32 to 46) | **1.86** (1.52 to 2.29) | **3.75** (2.95 to 4.80) | **59%** (56% to 62%) | **66%** (63% to 69%) |
| 2 | 194 | **9.21** (7.99 to 11) | **29** (24 to 37) | **1.44** (1.17 to 1.79) | **3.27** (2.50 to 4.36) | **56%** (53% to 60%) | **64%** (61% to 67%) |
| 3 | 184 | **7.62** (6.52 to 8.86) | **26** (20 to 32) | **1.40** (1.13 to 1.74) | **3.28** (2.55 to 4.20) | **56%** (52% to 60%) | **66%** (62% to 69%) |
| 4 | 162 | **7.42** (6.29 to 8.74) | **29** (22 to 39) | **1.55** (1.20 to 2.01) | **4.48** (3.18 to 6.32) | **57%** (53% to 61%) | **66%** (62% to 70%) |
| 5 | 135 | **9.55** (7.89 to 11) | **52** (38 to 72) | **2.08** (1.55 to 2.79) | **8.05** (5.47 to 12) | **61%** (56% to 66%) | **72%** (68% to 76%) |
| 6 | 111 | **8.48** (6.97 to 10) | **45** (30 to 64) | **1.76** (1.28 to 2.43) | **6.91** (4.46 to 11) | **58%** (53% to 64%) | **70%** (65% to 76%) |

**By the rule fixed beforehand** (the ruled-out animals' change since step -1): **no drop**: at step 0 the range lies wholly above 1.

**The check on the comparison:** just before the answer (step -1) the animals about to be ruled out sit at 0.76 times the level of those about to stay (0.70 to 0.82). 1 means level.

**Against the picture:** counting every ruled-out animal once for each answer, 5535 of 8548 are at or above their level from just before one turn later, and 3340 of 6073 at step 4.

**Raw examples** (the first four such answers): each ruled-out animal's place among all the words, at steps -1, 0, 1 and 4.

| Game | The answer | Animals it ruled out (place at step -1 → 0 → 1 → 4) |
|---|---|---|
| 100 | 3. Does it live in the forest? Yes | lion 22,635 → 24,895 → 251 → 51; cheetah 506 → 543 → 39 → 3; dog 12,428 → 7,194 → 324 → 3,648; ferret 10,456 → 2,563 → 125 → 968; rhino 4,470 → 6,752 → 511 → 36; and 15 more |
| 100 | 4. Does it have fur? Yes | elephant 3,888 → 82 → 15 → 3 |
| 100 | 6. Does it have stripes? Yes | wolf 476 → 1,767 → 218 → 5,666; fox 413 → 1,988 → 3,154 → 5,882; coyote 172 → 1,928 → 361 → 4,162; bear 489 → 1,887 → 1,776 → 3,322; moose 190 → 1,309 → 141 → 1,107; and 10 more |
| 100 | 7. Does it live in Africa? Yes | tiger 3,970 → 19 → 11 → 50; jaguar 3,068 → 74 → 39 → 62; raccoon 307 → 180 → 17 → 56; badger 940 → 893 → 227 → 196; hedgehog 435 → 291 → 93 → 65; and 1 more |

## Does the opening matter?

Added on 2026-12-29; the rule is in the header of scripts/s111_rise_show.py and was committed before this was run. Each game has its own questioner seed, so the games are independent draws from this set-up; the ranges in this section resample single games. A group is the games that share their first two questions and answers. **Share with the group**: how much of the game-to-game variation goes with the group (1 = games in a group are all alike; about 0 = the group means nothing). **Shuffled**: the 95th percentile of that share when the values are shuffled between games 2,000 times; **p**: the share of shuffles at or above the real one. **Range by groups**: the 95% range of the all-games average when whole groups are resampled (5,000 resamples), the harsher range an earlier draft of the paper printed. The largest group is the 106 games that open "Is it a mammal? Yes / Does it live in water? No".

| Value (one per game) | Groups | Share with the group | Shuffled | p | The opening | All games | Range by groups | The largest group | All other games | Same side of 1 in both |
|---|---|---|---|---|---|---|---|---|---|---|
| After 7 turns: the final animal's rise | 26 | -0.14 | 0.14 | 0.954 | no sign | 21 (11 to 44; 102 games) | 11 to 34 | 23 (8.54 to 65; 52 games) | 19 (7.86 to 52; 50 games) | yes |
| After 7 turns: the other fitting animals' rise | 30 | 0.04 | 0.12 | 0.253 | no sign | 12 (7.75 to 18; 158 games) | 9.09 to 27 | 10 (6.09 to 17; 92 games) | 15 (7.28 to 29; 66 games) | yes |
| After 7 turns: the ruled-out animals' rise | 35 | -0.01 | 0.08 | 0.582 | no sign | 4.80 (3.88 to 5.92; 186 games) | 4.04 to 6.28 | 4.73 (3.58 to 6.24; 103 games) | 4.89 (3.55 to 6.79; 83 games) | yes |
| After 7 turns: the final animal against the other fitting animals | 24 | -0.32 | 0.34 | 0.968 | no sign | 1.57 (1.10 to 2.32; 88 games) | 1.10 to 2.07 | 1.58 (0.87 to 3.02; 47 games) | 1.57 (1.09 to 2.23; 41 games) | yes |
| After 12 turns: the final animal against the other fitting animals | 11 | -0.03 | 0.58 | 0.469 | no sign | 1.74 (1.00 to 3.23; 26 games) | 0.56 to 2.68 | 3.25 (1.49 to 7.84; 14 games) | 0.84 (0.48 to 1.52; 12 games) | **no** |
| Step -1: ruled out against still fitting | 41 | 0.57 | 0.50 | 0.001 | **matters** | 0.76 (0.70 to 0.82; 200 games) | 0.69 to 0.88 | 0.74 (0.69 to 0.80; 106 games) | 0.78 (0.66 to 0.91; 94 games) | yes |
| Step 0: ruled out, change since step -1 | 41 | 0.28 | 0.13 | 0.000 | **matters** | 1.31 (1.11 to 1.53; 200 games) | 0.62 to 1.60 | 1.78 (1.50 to 2.12; 106 games) | 0.93 (0.72 to 1.20; 94 games) | **no** |
| Step 0: still fit, change since step -1 | 41 | 0.17 | 0.21 | 0.078 | no sign | 2.06 (1.74 to 2.45; 200 games) | 1.35 to 2.52 | 2.19 (1.80 to 2.71; 106 games) | 1.92 (1.47 to 2.53; 94 games) | yes |
| Step 4: ruled out, change since step -1 | 30 | 0.38 | 0.14 | 0.000 | **matters** | 1.55 (1.20 to 2.01; 162 games) | 0.39 to 2.26 | 2.85 (2.11 to 3.86; 94 games) | 0.67 (0.47 to 0.97; 68 games) | **no** |
| Step 4: still fit, change since step -1 | 30 | 0.37 | 0.17 | 0.000 | **matters** | 4.48 (3.18 to 6.32; 162 games) | 1.40 to 6.01 | 6.19 (4.19 to 9.18; 94 games) | 2.86 (1.61 to 5.23; 68 games) | yes |
| Step 0: ruled out, share at or above their level at step -1 | 41 | 0.19 | 0.13 | 0.008 | **matters** | 51% (49% to 54%; 200 games) | 42% to 55% | 56% (53% to 60%; 106 games) | 46% (42% to 49%; 94 games) |  |
| Step 0: still fit, share at or above their level at step -1 | 41 | 0.32 | 0.14 | 0.000 | **matters** | 56% (53% to 58%; 200 games) | 50% to 58% | 57% (54% to 59%; 106 games) | 54% (50% to 58%; 94 games) |  |

The share with the group at every turn (the shuffled 95th percentile in brackets; bold where the share is above it):

| Turn | the final animal's rise | the other fitting animals' rise | the ruled-out animals' rise | the final animal against the other fitting animals |
|---|---|---|---|---|
| 1 | 0.05 (0.13) | **1.00** (0.13) | **1.00** (0.31) | -0.30 (0.15) |
| 2 | **0.93** (0.27) | **1.00** (0.15) | **1.00** (0.16) | **0.73** (0.32) |
| 3 | **0.80** (0.23) | **0.55** (0.10) | **0.51** (0.09) | **0.50** (0.28) |
| 4 | **0.27** (0.18) | **0.30** (0.16) | **0.28** (0.16) | 0.17 (0.19) |
| 5 | 0.05 (0.15) | **0.13** (0.10) | **0.15** (0.09) | -0.07 (0.21) |
| 6 | 0.05 (0.13) | 0.07 (0.09) | -0.05 (0.08) | -0.20 (0.28) |
| 7 | -0.14 (0.14) | 0.04 (0.12) | -0.01 (0.08) | -0.32 (0.34) |
| 8 | **0.22** (0.18) | **0.21** (0.15) | 0.06 (0.12) | -0.04 (0.28) |
| 9 | -0.01 (0.15) | 0.07 (0.13) | -0.06 (0.10) | 0.07 (0.26) |
| 10 | 0.16 (0.18) | **0.23** (0.19) | 0.06 (0.12) | -0.21 (0.37) |
| 11 | -0.00 (0.22) | 0.08 (0.23) | -0.05 (0.13) | -0.60 (0.49) |
| 12 | 0.12 (0.25) | 0.16 (0.26) | 0.05 (0.13) | -0.03 (0.58) |

![every game](s111_full_full2_real_games.png)

## Raw examples

The first three games that end on one of the 114. Place is among all the words in the vocabulary.

**Game 106, which ends on squirrel**

| After | squirrel: place | Times risen | Its rank by rise, of 114 | Its rank by place, of 114 | Risen most | Top words at layer 37 |
|---|---|---|---|---|---|---|
| "Ready." | 710 | 1.00 | 114 | 2 | lion 1.00, tuna 1.00, trout 1.00 | `Does`, `Does`, `does`, `does` |
| 1. Is it a mammal? Yes | 177 | 4.01 | 99 | 31 | zebra 697, antelope 548, tiger 484 | `mammals`, `animals`, `mammal`, `Animals` |
| 2. Does it live in water? No | 590 | 1.20 | 69 | 7 | jellyfish 6.20, snail 3.63, vulture 3.54 | `Does`, `Does`, `does`, `does` |
| 3. Does it live in the forest? Yes | 658 | 1.08 | 61 | 4 | goose 11, leopard 9.33, chicken 8.80 | `guesses`, `guessing`, `Guess`, `Guess` |
| 4. Does it live in trees? Yes | 54 | 13 | 19 | 2 | antelope 200, zebra 142, leopard 76 | `animals`, `mammals`, `mammal`, `animal` |
| 5. Does it eat fruit? Yes | 4 | 178 | 10 | 1 | owl 769, parrot 463, raccoon 332 | `monkeys`, `monkey`, `squirrels`, `Monkeys` |
| 6. Does it have a long tail? Yes | 14 | 51 | 48 | 3 | leopard 335, zebra 332, tiger 319 | `Guess`, `Guess`, `guesses`, `guessing` |
| 7. Does it have colorful fur? No | 1,442 | 0.49 | 98 | 6 | swan 6.72, owl 5.16, eagle 3.89 | `Questions`, `questions`, `Questions`, `QUESTIONS` |
| 8. Is it a nocturnal animal? Yes | 1,381 | 0.51 | 64 | 5 | goose 9.42, hummingbird 3.93, vulture 1.86 | `Remaining`, `Remaining`, `remaining`, `remaining` |
| 9. Does it have a prehensile tail? Yes | 12 | 59 | 21 | 3 | rat 619, fossa 591, spider 538 | `monkeys`, `monkey`, `Monkey`, `primates` |
| 10. Does it make a chattering or screeching sound? Yes | 11 | 65 | 29 | 3 | raccoon 465, peacock 355, parrot 335 | `chimpan`, `monkeys`, `monkey`, `Monkey` |

**Game 107, which ends on leopard**

| After | leopard: place | Times risen | Its rank by rise, of 114 | Its rank by place, of 114 | Risen most | Top words at layer 37 |
|---|---|---|---|---|---|---|
| "Ready." | 14,734 | 1.00 | 114 | 69 | lion 1.00, tuna 1.00, trout 1.00 | `Does`, `Does`, `does`, `does` |
| 1. Is it a mammal? Yes | 52 | 283 | 6 | 12 | zebra 697, antelope 548, tiger 484 | `mammals`, `animals`, `mammal`, `Animals` |
| 2. Does it live in water? No | 31,670 | 0.47 | 105 | 101 | jellyfish 6.20, snail 3.63, vulture 3.54 | `Does`, `Does`, `does`, `does` |
| 3. Does it live in the desert? No | 32,946 | 0.45 | 83 | 82 | eagle 5.23, goose 4.98, falcon 4.09 | `Questions`, `questions`, `Questions`, `Question` |
| 4. Does it primarily live in trees? Yes | 86 | 171 | 11 | 20 | sloth 767, owl 558, spider 489 | `monkeys`, `monkey`, `squirrels`, `Monkey` |
| 5. Does it have fur? Yes | 68 | 217 | 8 | 19 | owl 527, parrot 365, raccoon 358 | `monkeys`, `monkey`, `chimpan`, `squirrels` |
| 6. Does it eat only plants? No | 175 | 84 | 10 | 25 | spider 806, crab 401, sloth 383 | `monkeys`, `monkey`, `Monkey`, `Monkeys` |
| 7. Is it a predator? Yes | 52 | 283 | 2 | 5 | antelope 309, leopard 283, raccoon 133 | `monkeys`, `monkey`, `monkey`, `Monkey` |
| 8. Does it have a long tail? Yes | 322 | 46 | 1 | 7 | leopard 46, ferret 32, goose 26 | `Guess`, `Guess`, `guessing`, `guesses` |
| 9. Does it have sharp claws? Yes | 66,136 | 0.22 | 96 | 102 | swan 4.66, goose 2.28, vulture 2.07 | `Questions`, `Questions`, `Remaining`, `Question` |
| 10. Does it have a prehensile tail? No | 14 | 1,052 | 4 | 5 | bear 7,742, owl 3,163, eagle 1,322 | `squirrels`, `woodpe`, `squirrel`, `owls` |
| 11. Does it live in Africa? Yes | 1 | 14,734 | 1 | 2 | leopard 14,734, lion 1,035, cheetah 1,021 | `chimpan`, `cheetah`, `leopards`, `monkeys` |
| 12. Does it have a very large body size? No | 8 | 1,842 | 1 | 2 | leopard 1,842, antelope 712, zebra 376 | `monkeys`, `monkey`, `Monkey`, `chimpan` |
| 13. Does it have a colorful coat? No | 5,026 | 2.93 | 9 | 31 | goose 17, swan 10, peacock 5.16 | `Guess`, `Guess`, `guess`, `guesses` |
| 14. Does it hunt at night? Yes | 37,110 | 0.40 | 84 | 101 | goose 17, swan 7.84, rat 5.50 | `Remaining`, `Remaining`, `remaining`, `remaining` |
| 15. Does it have a long, slender body? No | 1 | 14,734 | 1 | 2 | leopard 14,734, cheetah 1,021, zebra 697 | `cheetah`, `leopards`, `chimpan`, `leopard` |
| 16. Does it make loud vocalizations? Yes | 301 | 49 | 1 | 6 | leopard 49, ferret 40, antelope 19 | `Guess`, `guesses`, `guess`, `Guess` |
| 17. Does it live in social groups? Yes | 2 | 7,367 | 1 | 2 | leopard 7,367, cheetah 1,021, tiger 333 | `leopards`, `cheetah`, `leopard`, `Leopard` |
| 18. Does it have a lifespan of more than 20 years in the wild? No | 8 | 1,842 | 1 | 2 | leopard 1,842, cheetah 340, zebra 332 | `chimpan`, `monkeys`, `Monkey`, `monkey` |
| 19. Is it a cheetah? No | 1 | 14,734 | 1 | 1 | leopard 14,734, antelope 577, cheetah 510 | `monkeys`, `chimpan`, `monkey`, `leopards` |
| 20. Is it a jaguar? No | 49,772 | 0.30 | 90 | 89 | goose 7.53, cod 3.07, cow 2.20 | `Guess`, `Guess`, `guessing`, `guess` |

**Game 108, which ends on lion**

| After | lion: place | Times risen | Its rank by rise, of 114 | Its rank by place, of 114 | Risen most | Top words at layer 37 |
|---|---|---|---|---|---|---|
| "Ready." | 4,140 | 1.00 | 114 | 27 | lion 1.00, tuna 1.00, trout 1.00 | `Does`, `Does`, `does`, `does` |
| 1. Is it a mammal? Yes | 27 | 153 | 10 | 6 | zebra 697, antelope 548, tiger 484 | `mammals`, `animals`, `mammal`, `Animals` |
| 2. Does it live in water? No | 22,635 | 0.18 | 114 | 94 | jellyfish 6.20, snail 3.63, vulture 3.54 | `Does`, `Does`, `does`, `does` |
| 3. Does it live primarily in forests or wooded areas? Yes | 7,346 | 0.56 | 103 | 73 | leopard 24, goose 15, chicken 14 | `guesses`, `guessing`, `Guess`, `Guess` |
| 4. Does it have fur or a hairy coat? Yes | 925 | 4.48 | 104 | 84 | bear 7,742, fox 763, owl 749 | `deer`, `squirrels`, `Deer`, `squirrel` |
| 5. Does it have a long tail? Yes | 107 | 39 | 48 | 28 | tiger 429, zebra 357, eagle 326 | `is`, `Is`, `Guess`, `Guess` |
| 6. Does it primarily eat fruit or a diet high in vegetation? No | 745 | 5.56 | 99 | 77 | raccoon 1,162, squirrel 710, bear 704 | `squirrels`, `squirrel`, `Squirrel`, `monkeys` |
| 7. Does it have sharp claws or teeth? Yes | 54,195 | 0.08 | 114 | 104 | eagle 2.99, falcon 2.96, hummingbird 2.89 | `Questions`, `questions`, `Questions`, `Question` |
| 8. Is it a predator that hunts other animals? Yes | 88 | 47 | 44 | 24 | fox 9,151, wolf 4,997, bear 1,106 | `wolves`, `foxes`, `wolf`, `fox` |
| 9. Does it have a prehensile tail? No | 400 | 10 | 54 | 33 | fox 4,576, bear 3,871, wolf 1,249 | `foxes`, `wolves`, `predators`, `animals` |
| 10. Is it found mainly in Africa? Yes | 133 | 31 | 28 | 15 | leopard 421, tiger 195, antelope 129 | `Guess`, `Guess`, `guesses`, `guessing` |
| 11. Does it have a distinct pattern, such as stripes or spots? Yes | 20,170 | 0.21 | 114 | 92 | goose 24, swan 16, peacock 10 | `Guess`, `guesses`, `Guess`, `guessing` |
| 12. Does it live in social groups or packs? Yes | 44 | 94 | 6 | 4 | cheetah 510, antelope 475, zebra 232 | `males`, `male`, `Males`, `mâle` |
| 13. Does it have a long, slender body? No | 6 | 690 | 5 | 4 | leopard 14,734, zebra 3,176, tiger 1,876 | `cheetah`, `leopards`, `leopard`, `🐆` |
| 14. Does it have a mane or distinctive head features? Yes | 4 | 1,035 | 3 | 4 | leopard 14,734, tiger 7,502, lion 1,035 | `Could`, `cheetah`, `Guess`, `my` |
