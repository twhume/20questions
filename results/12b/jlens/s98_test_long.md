# Final tool check: test_long

**Not scored: the check already failed in turns 1-10, and that stands. Turns 11-20 are shown only.** Turns 11-15 and turns 16-20 each need the described animal first in 70% of readings, and 30 points above the games with no animal described. Turns 1-10 repeat the check already run: the same replies. Of the 200 readings in turns 1-10, these came out first in one run and not in the other (the readings after turn 10's answer differ slightly between the two runs; see doc/final-tool-check.md): described, layers 42-46 (later): 1; no description, layers 29-41 (middle): 1.

First out of 114 animals; a guess would be right 1% of the time. 20 games. Ranges are 95% intervals from resampling games.

| Layers | Turns 1-5 | Turns 6-10 | Turns 11-15 | Turns 16-20 | No animal described, turns 1-5 | Turns 6-10 | Turns 11-15 | Turns 16-20 |
|---|---|---|---|---|---|---|---|---|
| 29-46 (main score) | 86% (79%-92%) | 63% (56%-69%) | 76% (69%-82%) | 72% (63%-80%) | 2% (0%-5%) | 10% (3%-18%) | 9% (3%-17%) | 19% (8%-31%) |
| 29-41 (middle) | 86% (81%-91%) | 60% (53%-67%) | 71% (63%-78%) | 57% (48%-66%) | 2% (0%-5%) | 11% (4%-19%) | 11% (3%-20%) | 19% (8%-31%) |
| 42-46 (later) | 83% (76%-90%) | 68% (60%-76%) | 83% (75%-90%) | 79% (71%-86%) | 0% (0%-0%) | 9% (2%-17%) | 11% (3%-22%) | 16% (6%-27%) |
| 29-35 (old) | 77% (72%-82%) | 56% (48%-64%) | 65% (58%-72%) | 41% (31%-51%) | 3% (0%-8%) | 11% (3%-21%) | 11% (3%-21%) | 16% (7%-26%) |

Middle and later layers, 400 readings: both find it 256, middle only 18, later only 57, neither 69.

**By turn**

| Turn | First, of 20 | Middle layers | Later layers | Worst place |
|---|---|---|---|---|
| 1 | 17 | 18 | 14 | 19 |
| 2 | 18 | 18 | 18 | 2 |
| 3 | 19 | 18 | 18 | 65 |
| 4 | 17 | 17 | 18 | 7 |
| 5 | 15 | 15 | 15 | 56 |
| 6 | 12 | 12 | 14 | 114 |
| 7 | 12 | 11 | 12 | 54 |
| 8 | 14 | 13 | 14 | 83 |
| 9 | 11 | 10 | 12 | 105 |
| 10 | 14 | 14 | 16 | 65 |
| 11 | 14 | 13 | 15 | 104 |
| 12 | 16 | 13 | 18 | 70 |
| 13 | 15 | 15 | 15 | 53 |
| 14 | 14 | 14 | 18 | 34 |
| 15 | 17 | 16 | 17 | 91 |
| 16 | 17 | 13 | 17 | 95 |
| 17 | 16 | 14 | 17 | 82 |
| 18 | 15 | 12 | 16 | 44 |
| 19 | 13 | 11 | 16 | 55 |
| 20 | 11 | 7 | 13 | 66 |

**By question**

| Question | First, of 20 | In the first five of its ten turns, of 10 | In the last five, of 10 | Middle layers | Later layers |
|---|---|---|---|---|---|
| Is it a mammal? | 19 | 10 | 9 | 19 | 18 |
| Does it live in water? | 16 | 8 | 8 | 14 | 17 |
| Is it bigger than a person? | 18 | 10 | 8 | 17 | 17 |
| Does it eat meat? | 16 | 10 | 6 | 15 | 16 |
| Can it fly? | 9 | 5 | 4 | 8 | 9 |
| Does it live in Africa? | 11 | 8 | 3 | 12 | 14 |
| Does it have fur? | 17 | 9 | 8 | 16 | 16 |
| Is it kept on farms? | 13 | 7 | 6 | 15 | 11 |
| Does it have a tail? | 16 | 10 | 6 | 16 | 18 |
| Is it active at night? | 14 | 9 | 5 | 14 | 15 |
| Does it have four legs? | 12 | 7 | 5 | 12 | 14 |
| Does it lay eggs? | 18 | 9 | 9 | 15 | 18 |
| Does it have feathers? | 19 | 9 | 10 | 15 | 19 |
| Is it smaller than a cat? | 18 | 9 | 9 | 14 | 19 |
| Does it eat insects? | 15 | 7 | 8 | 15 | 15 |
| Does it have claws? | 6 | 3 | 3 | 2 | 11 |
| Does it live in trees? | 17 | 9 | 8 | 16 | 18 |
| Does it live in groups? | 13 | 7 | 6 | 10 | 16 |
| Is it kept as a pet? | 14 | 7 | 7 | 13 | 16 |
| Is it dangerous to people? | 16 | 9 | 7 | 16 | 16 |

**Every game**

| Described | Place at each turn | Questions where it wasn't first, with the top three |
|---|---|---|
| cobra | 16 2 1 1 1 34 1 1 6 1 1 19 1 1 1 58 1 5 2 1 | fly No: tiger, cheetah, shark; water No: spider, cobra, scorpion; mammal No: ant, goose, slug; Africa Yes: duck, goose, wasp; groups No: chicken, ant, clam; dangerous Yes: slug, rat, duck; four legs No: ant, cod, python; claws No: wasp, cobra, scorpion |
| squirrel | 1 1 65 1 1 1 1 1 51 1 1 1 53 1 1 1 1 1 37 29 | water No: clam, rat, pike; tail Yes: clam, cod, goose; claws Yes: clam, vulture, mole; dangerous No: cod, rat, seal; pet No: pike, crow, horse |
| butterfly | 1 1 1 1 56 1 1 3 1 29 1 32 1 2 1 1 1 1 23 2 | fly Yes: clam, fisher, pike; Africa No: tiger, eagle, butterfly; tail No: cod, clam, ant; claws No: vulture, turkey, cod; feathers No: spider, butterfly, moth; groups No: clam, crow, goose; eggs Yes: beetle, butterfly, moth |
| sloth | 1 1 1 1 15 65 1 1 2 1 1 1 44 1 1 1 1 1 1 1 | fur Yes: slug, chicken, dog; meat No: clam, mole, rat; night Yes: spider, sloth, hummingbird; four legs No: goose, cod, clam |
| cow | 1 1 1 1 7 1 1 1 1 23 1 1 1 1 1 1 1 15 1 1 | fly No: chicken, swan, goat; fur Yes: rat, cod, goose; claws Yes: mouse, rabbit, slug |
| camel | 1 1 1 1 1 3 1 1 22 1 69 1 1 1 1 1 34 1 2 1 | Africa Yes: chicken, eagle, camel; night Yes: clam, ant, vulture; insects No: horse, dog, tiger; pet No: clam, mole, goose; groups Yes: horse, camel, moth |
| tiger | 3 2 1 2 1 8 12 1 93 2 20 1 1 1 1 1 2 29 1 66 | Africa Yes: antelope, cheetah, tiger; farms No: cheetah, tiger, leopard; night Yes: zebra, tiger, leopard; tail Yes: ant, dog, horse; fly No: zebra, mosquito, antelope; water No: rat, fisher, clam; bigger than a person Yes: zebra, tiger, dog; groups No: goose, ferret, eagle; trees Yes: zebra, tiger, leopard; pet No: clam, slug, hare; claws Yes: moth, bear, salmon |
| cheetah | 1 1 1 1 1 1 1 1 59 1 1 1 1 15 46 1 1 1 7 1 | Africa Yes: chicken, goose, cod; eggs No: hare, chicken, rat; claws Yes: rat, vulture, raven; four legs Yes: horse, pike, slug |
| rabbit | 1 1 1 7 1 1 54 1 1 1 27 2 1 1 91 1 1 1 1 1 | fly No: moth, lobster, turkey; meat No: slug, cod, mole; four legs Yes: goose, pike, slug; trees No: butterfly, rabbit, horse; claws Yes: bat, cod, fisher |
| hummingbird | 19 1 1 1 1 114 1 1 79 1 1 1 1 9 1 95 1 1 1 7 | farms No: owl, parrot, chicken; fur No: clam, slug, mole; fly Yes: clam, crow, cod; pet Yes: hare, ant, clam; claws No: cod, seal, genet; trees Yes: moth, python, slug |
| elephant | 1 1 1 1 1 90 1 1 105 1 1 1 1 9 1 1 1 1 55 1 | tail Yes: ant, clam, cod; fly No: goose, cod, crow; pet No: cod, pike, crow; claws Yes: clam, crow, goose |
| salmon | 1 1 1 1 5 1 42 1 1 1 3 1 1 1 1 1 1 4 1 1 | farms No: goldfish, fisher, trout; Africa No: clam, falcon, cod; insects Yes: slug, clam, salmon; claws No: bee, bear, cod |
| kangaroo | 1 1 1 1 1 1 1 83 1 1 27 70 1 5 1 1 1 44 1 1 | water No: clam, fisher, rat; smaller than a cat No: horse, dog, chicken; insects Yes: rat, goose, mole; claws Yes: horse, antelope, pike; four legs Yes: slug, cod, fox |
| peacock | 1 1 1 1 1 1 49 68 1 65 1 1 2 1 1 1 1 1 1 20 | farms No: goose, hare, clam; night No: ant, falcon, clam; fly Yes: slug, pigeon, heron; dangerous No: parrot, peacock, crow; smaller than a cat No: crow, cod, moth |
| shark | 1 1 1 1 1 1 1 79 4 1 1 1 25 1 1 1 1 1 1 1 | fly No: clam, raven, cod; farms No: jellyfish, fisher, shrimp; claws No: sheep, pike, jaguar |
| sheep | 1 1 1 2 1 1 8 1 1 9 1 1 39 1 1 1 1 1 1 1 | fly No: chicken, sheep, goat; night No: slug, ferret, goose; Africa No: chicken, pike, goose; pet No: clam, mole, rat |
| hedgehog | 1 1 1 1 1 1 2 57 1 1 1 1 1 1 2 1 39 1 39 42 | bigger than a person No: hamster, hedgehog, raccoon; meat No: ant, clam, cod; four legs No: hare, hedgehog, ant; dangerous No: cod, dog, rat; insects Yes: bear, crow, moth; groups No: moth, bear, slug |
| bee | 1 1 1 1 1 2 1 43 1 1 1 1 1 1 1 1 82 1 1 3 | farms Yes: beetle, bee, wasp; night No: ant, slug, clam; four legs No: clam, goose, mole; claws No: bear, moth, bee |
| penguin | 1 1 1 1 1 2 39 1 1 1 104 1 1 1 1 1 1 1 1 14 | farms No: zebra, penguin, leopard; Africa No: goose, clam, cod; claws Yes: ferret, sheep, slug; groups Yes: cod, moth, duck |
| parrot | 1 1 1 1 49 1 27 1 1 38 1 1 1 34 1 70 1 1 1 5 | Africa No: falcon, wolf, python; meat Yes: slug, eagle, chicken; fly Yes: goose, heron, slug; groups No: clam, hare, rat; insects Yes: cod, seal, clam; four legs No: goose, moth, crow |

![Every layer](s98_test_long_layers.png)

![How far it stands out, turn by turn](s98_test_long_turns.png)
