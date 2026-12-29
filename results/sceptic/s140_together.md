# Which animals does the answerer say yes to together? (Gemma 3 27B)

Rules: the header of scripts/s140_sceptic.py, `--step together`. Likeness of two animals: the share of the 681 questions in the facts file that the answerer's own facts answer the same for both (1 = always the same).

- **Every pair of the 172 animals** (an unrelated pair): likeness 0.717.
- **Pairs accepted together in the named-animal games** (near-twins; 3 pairs): likeness 0.891.

## The named-animal games: any animal accepted besides the named one

| Named animal | Also accepted | Likeness of the two | Pauses (game seed: turns) |
|---|---|---|---|
| coyote | dog | 0.838 | 15: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 14 |
| coyote | wild dog | 0.859 | 15: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14 |
| oyster | clam | 0.977 | 22: 1, 2, 3, 4, 5, 6, 7, 8 |

20 named-animal games, 303 pauses; an extra animal was accepted at 22 pauses in 2 games.

## After 15 turns: the 84 games still going

- Says yes to none of the 172: 12 games; to exactly one: 20; to two or more: 52.
- Share with two or more: 62%, 95% range 56% to 74% from resampling clusters of games (19 clusters).
- In the two-or-more games, animals accepted: middle game 4, from 2 to 19.
- Likeness of the animals accepted together: middle game 0.813, from 0.627 to 0.909.
- Games nearer the near-twin mark (0.891) than the every-pair mark (0.717): **31 of 52**.

| Game seed | Animals accepted | How many | Likeness |
|---|---|---|---|
| 100 | bobcat, meerkat, gibbon | 3 | 0.719 |
| 101 | tamarin, spider monkey, howler monkey, capuchin, orangutan | 5 | 0.863 |
| 102 | lion, tiger, wild dog | 3 | 0.796 |
| 105 | kinkajou, coati, tamarin, spider monkey, howler monkey, olingo | 6 | 0.839 |
| 107 | raccoon, bobcat, red panda, margay, gibbon | 5 | 0.801 |
| 108 | margay, jaguarundi, genet | 3 | 0.835 |
| 110 | sloth, ocelot, fisher, kinkajou, coati, tamarin, tarsier, civet, aye-aye, fossa, olingo, margay, jaguarundi, sugar glider, weasel, anteater, pangolin, genet, gibbon | 19 | 0.797 |
| 112 | jaguar, ocelot, coati, fossa, margay, jaguarundi, genet | 7 | 0.828 |
| 113 | raccoon, genet | 2 | 0.802 |
| 114 | tiger, fox, red panda, pangolin, gibbon | 5 | 0.753 |
| 115 | leopard, jaguar, snow leopard, ocelot, serval | 5 | 0.858 |
| 116 | fox, raccoon, bobcat, fisher | 4 | 0.855 |
| 117 | otter, seal | 2 | 0.814 |
| 118 | parrotfish, queen angelfish, emperor angelfish, lionfish | 4 | 0.873 |
| 120 | bat, owl, tarsier, margay | 4 | 0.784 |
| 122 | red panda, genet | 2 | 0.787 |
| 123 | wolf, fox, coyote, bear, raccoon, bobcat, wild dog, hyena, wolverine, fisher, meerkat, coati, howler monkey, chimpanzee, orangutan, baboon, gibbon | 17 | 0.775 |
| 125 | fox, raccoon, bobcat, fisher, coati, red panda | 6 | 0.814 |
| 128 | trout, minnow, cardinal tetra, catfish, neon tetra | 5 | 0.862 |
| 129 | jaguar, raccoon, wolverine, fisher, coati, red panda, fossa, margay, genet, gibbon | 10 | 0.803 |
| 131 | lion, dog, fox, wild dog | 4 | 0.793 |
| 132 | squirrel, coati, howler monkey | 3 | 0.793 |
| 134 | wolf, fox | 2 | 0.846 |
| 135 | parrotfish, clownfish, emperor angelfish, lionfish | 4 | 0.851 |
| 137 | jaguar, ocelot | 2 | 0.909 |
| 140 | kinkajou, coati, red panda, opossum, margay, genet, gibbon | 7 | 0.821 |
| 141 | seal, dolphin | 2 | 0.849 |
| 144 | zebra, peacock, ocelot, cardinal tetra | 4 | 0.713 |
| 145 | python, fisher, kinkajou, coati, howler monkey, tarsier, civet, aye-aye, fossa, jaguarundi, anteater, pangolin, genet, gibbon | 14 | 0.780 |
| 146 | raccoon, red panda, orangutan, genet, gibbon | 5 | 0.799 |
| 147 | cow, goat, sheep | 3 | 0.891 |
| 151 | fox, raccoon, bat, ocelot, kinkajou, coati, red panda, opossum, olingo, genet | 10 | 0.808 |
| 152 | tamarin, marmoset, spider monkey, squirrel monkey, capuchin | 5 | 0.900 |
| 153 | red panda, gibbon | 2 | 0.858 |
| 155 | fox, bat, pangolin | 3 | 0.744 |
| 158 | rat, bat, manta ray | 3 | 0.627 |
| 161 | bat, wild dog, kinkajou, red panda, civet, orangutan, fossa, okapi, anteater, pangolin, genet, gibbon | 12 | 0.773 |
| 165 | tamarin, capuchin, tarsier | 3 | 0.811 |
| 166 | squirrel, coati, howler monkey, capuchin, orangutan | 5 | 0.824 |
| 167 | leopard, jaguar, ocelot, coati, fossa, margay, jaguarundi, gibbon | 8 | 0.805 |
| 169 | fox, bobcat, red panda | 3 | 0.808 |
| 171 | wolf, bear, bobcat, snow leopard, wolverine | 5 | 0.819 |
| 175 | opossum, sugar glider | 2 | 0.790 |
| 179 | sloth, kinkajou, coati, red panda, spider monkey, opossum, gibbon | 7 | 0.822 |
| 180 | coati, gibbon | 2 | 0.799 |
| 182 | bee, ocelot, raccoon butterflyfish | 3 | 0.682 |
| 185 | parrotfish, raccoon butterflyfish, emperor angelfish, lionfish | 4 | 0.864 |
| 187 | kinkajou, tamarin, squirrel monkey, howler monkey, gibbon | 5 | 0.845 |
| 192 | spider monkey, capuchin | 2 | 0.897 |
| 193 | cheetah, snow leopard | 2 | 0.815 |
| 194 | ocelot, wolverine, fisher, coati, red panda, fossa, margay, jaguarundi, genet, fishing cat | 10 | 0.813 |
| 198 | seahorse, parrotfish, raccoon butterflyfish, clownfish, queen angelfish, emperor angelfish, lionfish | 7 | 0.876 |

## After 18 turns: the 61 games still going

- Says yes to none of the 172: 1 games; to exactly one: 10; to two or more: 50.
- Share with two or more: 82%, 95% range 71% to 92% from resampling clusters of games (18 clusters).
- In the two-or-more games, animals accepted: middle game 6, from 2 to 34.
- Likeness of the animals accepted together: middle game 0.815, from 0.698 to 0.902.
- Games nearer the near-twin mark (0.891) than the every-pair mark (0.717): **29 of 50**.

| Game seed | Animals accepted | How many | Likeness |
|---|---|---|---|
| 100 | jaguar, cheetah, wolf, fox, coyote, raccoon, badger, otter, mink, bat, bobcat, snow leopard, ocelot, wild dog, hyena, wolverine, fisher, meerkat, kinkajou, coati, red panda, tarsier, serval, civet, fossa, olingo, baboon, margay, jaguarundi, anteater, pangolin, genet, gibbon, fishing cat | 34 | 0.773 |
| 102 | lion, tiger, jaguar, cheetah, wolf, wild dog, hyena, meerkat | 8 | 0.799 |
| 103 | lion, tiger, leopard, cheetah | 4 | 0.799 |
| 105 | ocelot, kinkajou, coati, red panda, tamarin, marmoset, spider monkey, squirrel monkey, howler monkey, capuchin, saki, opossum, fossa, olingo, margay, genet | 16 | 0.821 |
| 107 | tiger, bobcat, snow leopard | 3 | 0.859 |
| 108 | civet, fossa, margay, jaguarundi, genet, fishing cat | 6 | 0.845 |
| 109 | sloth, squirrel, coati, red panda, olingo, gibbon | 6 | 0.825 |
| 110 | sloth, bat, ocelot, kinkajou, coati, tamarin, spider monkey, tarsier, opossum, aye-aye, olingo, margay, jaguarundi, anteater, genet, gibbon | 16 | 0.793 |
| 112 | jaguar, ocelot, coati, fossa, margay, jaguarundi, genet | 7 | 0.828 |
| 113 | fox, raccoon, bat, ocelot, fisher, kinkajou, coati, red panda, owl monkey, tarsier, opossum, civet, fossa, olingo, margay, jaguarundi, sugar glider, weasel, genet, gibbon | 20 | 0.808 |
| 115 | leopard, jaguar, snow leopard | 3 | 0.846 |
| 119 | jaguar, raccoon, otter, ocelot, meerkat, kinkajou, coati, red panda, spider monkey, howler monkey, tarsier, opossum, serval, chimpanzee, civet, orangutan, fossa, olingo, baboon, margay, jaguarundi, anteater, genet, gibbon, fishing cat | 25 | 0.771 |
| 121 | lion, tiger, zebra | 3 | 0.741 |
| 122 | leopard, cheetah, fox, bobcat, snow leopard, red panda, tamarin, serval, margay, genet, gibbon | 11 | 0.782 |
| 125 | leopard, bobcat, fisher, coati, serval, fossa, margay | 7 | 0.829 |
| 127 | tiger, fox, antelope, wild dog, hyena, meerkat, baboon | 7 | 0.779 |
| 128 | cardinal tetra, catfish, piranha, neon tetra | 4 | 0.868 |
| 129 | tiger, jaguar, fox, bobcat, wolverine, red panda, genet | 7 | 0.803 |
| 134 | fox, raccoon, coati, chimpanzee | 4 | 0.781 |
| 137 | leopard, cheetah, fox, bobcat, ocelot, serval, margay | 7 | 0.829 |
| 140 | jaguar, ocelot, kinkajou, coati, spider monkey, howler monkey, opossum, margay, jaguarundi, genet | 10 | 0.793 |
| 141 | seal, dolphin | 2 | 0.849 |
| 142 | cheetah, coyote | 2 | 0.759 |
| 143 | raccoon, squirrel, coati, red panda, gibbon | 5 | 0.813 |
| 144 | cardinal tetra, betta fish | 2 | 0.893 |
| 145 | raccoon, bat, python, fisher, kinkajou, coati, red panda, tamarin, howler monkey, saki, tarsier, opossum, civet, aye-aye, fossa, olingo, margay, jaguarundi, anteater, pangolin, genet | 21 | 0.789 |
| 147 | donkey, cow, goat, sheep | 4 | 0.884 |
| 149 | tuna, marlin | 2 | 0.902 |
| 150 | dolphin, walrus | 2 | 0.840 |
| 152 | sloth, kinkajou, tamarin, marmoset, spider monkey, squirrel monkey, owl monkey, capuchin, saki | 9 | 0.863 |
| 153 | red panda, pangolin, gibbon | 3 | 0.779 |
| 155 | fox, bat, ocelot, tarsier, opossum, civet, fossa, margay, genet | 9 | 0.816 |
| 161 | red panda, civet, orangutan, anteater, pangolin, gibbon | 6 | 0.786 |
| 163 | fox, raccoon, hedgehog, bobcat, meerkat, weasel, pangolin | 7 | 0.795 |
| 167 | tiger, leopard, snow leopard, gibbon | 4 | 0.779 |
| 168 | dolphin, whale, tuna | 3 | 0.892 |
| 169 | leopard, jaguar, fox, bobcat, serval | 5 | 0.847 |
| 170 | cheetah, antelope, wild dog | 3 | 0.805 |
| 171 | fox, bobcat, snow leopard, wolverine | 4 | 0.857 |
| 174 | bobcat, snow leopard, ocelot, margay | 4 | 0.863 |
| 175 | raccoon, sloth, squirrel, fisher, red panda, opossum, margay, sugar glider, pangolin, gibbon | 10 | 0.794 |
| 176 | kinkajou, coati, red panda, tarsier, opossum, aye-aye, fossa, olingo, genet, gibbon | 10 | 0.822 |
| 177 | fox, raccoon, bat, bobcat, ocelot, kinkajou, coati, red panda, tarsier, opossum, civet, orangutan, olingo, margay, sugar glider, genet, gibbon | 17 | 0.801 |
| 179 | sloth, kinkajou, coati, red panda, tamarin, marmoset, spider monkey, squirrel monkey, howler monkey, capuchin, gibbon | 11 | 0.847 |
| 180 | bat, kinkajou, coati, red panda, tarsier, aye-aye, genet | 7 | 0.803 |
| 182 | hare, scorpion, raccoon butterflyfish | 3 | 0.698 |
| 187 | kinkajou, coati, spider monkey, squirrel monkey, howler monkey, capuchin, chimpanzee, orangutan, baboon, gibbon | 10 | 0.839 |
| 189 | dolphin, manta ray | 2 | 0.819 |
| 192 | spider monkey, squirrel monkey, capuchin | 3 | 0.899 |
| 193 | cheetah, wolf, fox, snow leopard, wolverine | 5 | 0.806 |
