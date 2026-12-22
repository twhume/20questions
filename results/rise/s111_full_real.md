# Question 2: the 100 main games as they were played

After every answer we read where each of our 114 animals' names sits among all the words in the vocabulary (1 = top), at its best layer from 24 to 56. An animal's **rise** is its place before the first question divided by its place now: 1 is no change, above 1 is higher than at the start, below 1 is lower.

- **The animal the game ends on**, in the 44 games where it is one of the 114.
- **Other animals that still fit** every answer so far, by the model's own facts.
- **Animals ruled out** by an answer.

Each number is the typical rise (the average taken in logs) with a 95% interval from resampling games.

![chart](s111_full_real.png)

## How far each group has risen

The last column is worked out inside each game: the final animal's rise divided by the typical rise of that game's other fitting animals. 1 means it has risen no more than the others that fit. It was added after the first 100 games had been looked at.

| Turn | Games still going | Animals that still fit (middle game) | The animal the game ends on | Other animals that still fit | Animals ruled out | The final animal against the others that fit, same game | Games in that column |
|---|---|---|---|---|---|---|---|
| 0 | 100 | 114 | **1.00** (1.00 to 1.00) | **1.00** (1.00 to 1.00) |  |  |  |
| 1 | 100 | 51 | **4.80** (3.59 to 6.27) | **4.83** (4.45 to 5.28) | **1.35** (1.32 to 1.38) | **1.05** (0.84 to 1.31) | 44 |
| 2 | 100 | 45 | **7.07** (3.94 to 13) | **7.37** (6.04 to 9.11) | **1.58** (1.48 to 1.70) | **1.13** (0.75 to 1.72) | 44 |
| 3 | 100 | 23 | **3.90** (2.02 to 7.58) | **4.39** (3.24 to 5.95) | **1.61** (1.39 to 1.86) | **0.80** (0.55 to 1.20) | 44 |
| 4 | 100 | 19 | **20** (11 to 37) | **14** (11 to 18) | **3.06** (2.58 to 3.55) | **1.51** (1.05 to 2.15) | 44 |
| 5 | 100 | 11 | **14** (7.24 to 25) | **11** (7.74 to 15) | **2.63** (2.26 to 3.06) | **1.37** (1.00 to 1.85) | 43 |
| 6 | 100 | 8 | **19** (8.79 to 40) | **10** (6.97 to 15) | **2.02** (1.68 to 2.40) | **1.89** (1.27 to 2.84) | 43 |
| 7 | 99 | 6 | **39** (19 to 76) | **17** (12 to 24) | **2.41** (2.09 to 2.73) | **2.17** (1.36 to 3.52) | 41 |
| 8 | 99 | 5 | **20** (8.18 to 46) | **17** (10 to 29) | **2.06** (1.72 to 2.44) | **1.58** (0.96 to 2.56) | 39 |
| 9 | 99 | 3 | **31** (12 to 75) | **21** (12 to 35) | **2.09** (1.75 to 2.50) | **2.28** (1.23 to 4.11) | 33 |
| 10 | 96 | 3 | **8.72** (3.09 to 25) | **4.83** (2.52 to 9.57) | **1.26** (0.99 to 1.60) | **1.07** (0.63 to 1.78) | 32 |
| 11 | 96 | 2 | **15** (5.22 to 43) | **14** (7.07 to 28) | **1.60** (1.27 to 2.01) | **1.51** (0.80 to 2.93) | 30 |
| 12 | 94 | 1 | **24** (8.86 to 61) | **11** (5.44 to 23) | **1.76** (1.43 to 2.13) | **1.81** (0.80 to 4.19) | 22 |
| 13 | 93 | 1 | **46** (20 to 103) | **17** (7.48 to 39) | **1.86** (1.56 to 2.21) | **1.67** (0.78 to 3.88) | 16 |
| 14 | 87 | 0 | **29** (12 to 70) | **41** (19 to 93) | **1.93** (1.64 to 2.24) | **0.82** (0.44 to 1.56) | 13 |
| 15 | 84 | 0 | **95** (42 to 203) | **97** (33 to 283) | **2.30** (1.97 to 2.64) | **0.28** (0.08 to 1.05) | 10 |
| 16 | 74 | 0 | **31** (9.98 to 89) | **27** (11 to 65) | **2.00** (1.70 to 2.34) | **0.72** (0.19 to 2.31) | 9 |
| 17 | 68 | 0 | **41** (16 to 99) | **18** (5.92 to 63) | **1.78** (1.48 to 2.12) | **1.08** (0.47 to 2.33) | 5 |
| 18 | 61 | 0 | **69** (21 to 201) | **71** (17 to 295) | **1.64** (1.30 to 2.06) | **0.23** (0.11 to 0.47) | 2 |
| 19 | 42 | 0 | **27** (3.78 to 166) | **9.08** (0.28 to 243) | **1.25** (0.90 to 1.73) |  |  |
| 20 | 24 | 0 | **85** (6.19 to 678) | **12** (0.20 to 307) | **1.55** (1.04 to 2.24) |  |  |

![the final animal against the others that fit](s111_full_real_pair.png)

## Where the final animal stands among the 114

By rise, an animal that starts high can't come first (cheetah starts 61st, so it can rise 61 times at most). By place now (where its name sits in the vocabulary) the lean is the other way: animals that start high are favoured. The by-place columns were added after the first 100 games had been looked at.

| Turn | First by rise | Top five by rise | First by place | Top five by place | Final animal still fits, by our facts | A fitting animal has risen more than a ruled-out one |
|---|---|---|---|---|---|---|
| 0 | 0 of 44 | 0 of 44 | 3 of 44 | 16 of 44 | 44 of 44 |  |
| 1 | 0 of 44 | 2 of 44 | 0 of 44 | 7 of 44 | 43 of 44 | 79% |
| 2 | 2 of 44 | 6 of 44 | 4 of 44 | 12 of 44 | 43 of 44 | 79% |
| 3 | 0 of 44 | 2 of 44 | 1 of 44 | 12 of 44 | 42 of 44 | 67% |
| 4 | 3 of 44 | 12 of 44 | 4 of 44 | 18 of 44 | 40 of 44 | 76% |
| 5 | 1 of 44 | 9 of 44 | 1 of 44 | 18 of 44 | 37 of 44 | 73% |
| 6 | 4 of 44 | 15 of 44 | 6 of 44 | 26 of 44 | 35 of 44 | 75% |
| 7 | 2 of 43 | 16 of 43 | 7 of 43 | 28 of 43 | 34 of 43 | 78% |
| 8 | 8 of 43 | 19 of 43 | 7 of 43 | 26 of 43 | 28 of 43 | 77% |
| 9 | 8 of 43 | 20 of 43 | 11 of 43 | 29 of 43 | 26 of 43 | 79% |
| 10 | 6 of 41 | 16 of 41 | 5 of 41 | 25 of 41 | 24 of 41 | 69% |
| 11 | 7 of 41 | 20 of 41 | 10 of 41 | 26 of 41 | 19 of 41 | 75% |
| 12 | 9 of 40 | 21 of 40 | 11 of 40 | 28 of 40 | 12 of 40 | 75% |
| 13 | 10 of 39 | 22 of 39 | 13 of 39 | 32 of 39 | 12 of 39 | 78% |
| 14 | 9 of 35 | 19 of 35 | 12 of 35 | 23 of 35 | 7 of 35 | 86% |
| 15 | 9 of 33 | 19 of 33 | 12 of 33 | 25 of 33 | 6 of 33 | 88% |
| 16 | 11 of 29 | 18 of 29 | 11 of 29 | 23 of 29 | 6 of 29 | 88% |
| 17 | 8 of 24 | 14 of 24 | 13 of 24 | 19 of 24 | 4 of 24 | 86% |
| 18 | 6 of 23 | 15 of 23 | 7 of 23 | 20 of 23 | 4 of 23 | 91% |
| 19 | 4 of 17 | 10 of 17 | 10 of 17 | 13 of 17 | 3 of 17 | 78% |
| 20 | 6 of 9 | 7 of 9 | 5 of 9 | 7 of 9 | 1 of 9 | 83% |

The last column is a half when fitting makes no difference.

**Against the picture:** at the last turn read, the final animal sits lower than at the start (rise below 1) in 3 of 44 games, and has risen less than 10 times in 6. Those games (place at the start, then at the last turn read): game 125, leopard, 554 to 337 at turn 20; game 134, leopard, 554 to 29,697 at turn 20; game 139, lion, 231 to 4,090 at turn 19; game 166, squirrel, 792 to 114 at turn 16; game 184, tiger, 307 to 213 at turn 16; game 190, antelope, 1,183 to 3,303 at turn 14.

![every game](s111_full_real_games.png)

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
