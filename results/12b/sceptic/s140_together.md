# Which animals does the answerer say yes to together? (Gemma 3 12B)

Rules: the header of scripts/s140_sceptic.py, `--step together`. Likeness of two animals: the share of the 683 questions in the facts file that the answerer's own facts answer the same for both (1 = always the same).

- **Every pair of the 172 animals** (an unrelated pair): likeness 0.713.
- **Pairs accepted together in the named-animal games** (near-twins; 82 pairs): likeness 0.683.

## The named-animal games: any animal accepted besides the named one

| Named animal | Also accepted | Likeness of the two | Pauses (game seed: turns) |
|---|---|---|---|
| coyote | dog | 0.789 | 15: 1, 12, 16, 17, 18, 19, 20 |
| coyote | wild dog | 0.854 | 15: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20 |
| crocodile | fisher | 0.717 | 20: 4, 5, 6, 7 |
| hedgehog | raccoon butterflyfish | 0.775 | 27: 20 |
| hedgehog | turtle | 0.810 | 27: 19 |
| jaguar | leopard | 0.876 | 12: 20 |
| jaguar | lion | 0.734 | 12: 20 |
| jaguar | margay | 0.766 | 12: 20 |
| jaguar | raccoon butterflyfish | 0.691 | 12: 20 |
| jaguar | tiger | 0.874 | 12: 20 |
| llama | antelope | 0.824 | 23: 4, 7, 18, 19, 20 |
| otter | fisher | 0.761 | 16: 3, 5 |
| otter | weasel | 0.824 | 16: 1, 2 |
| owl | antelope | 0.619 | 13: 19 |
| owl | baboon | 0.616 | 13: 19, 20 |
| owl | barracuda | 0.688 | 13: 19 |
| owl | bear | 0.734 | 13: 19, 20 |
| owl | bison | 0.611 | 13: 19, 20 |
| owl | camel | 0.605 | 13: 19, 20 |
| owl | capuchin | 0.653 | 13: 19, 20 |
| owl | cheetah | 0.665 | 13: 19, 20 |
| owl | chimpanzee | 0.653 | 13: 19, 20 |
| owl | coati | 0.597 | 13: 19, 20 |
| owl | cow | 0.633 | 13: 19, 20 |
| owl | dog | 0.678 | 13: 19, 20 |
| owl | dolphin | 0.649 | 13: 19 |
| owl | donkey | 0.587 | 13: 18, 19, 20 |
| owl | elephant | 0.603 | 13: 18, 19, 20 |
| owl | elk | 0.659 | 13: 19 |
| owl | emperor angelfish | 0.666 | 13: 20 |
| owl | gibbon | 0.656 | 13: 19 |
| owl | giraffe | 0.609 | 13: 19, 20 |
| owl | goat | 0.646 | 13: 19, 20 |
| owl | gorilla | 0.628 | 13: 19, 20 |
| owl | grouper | 0.697 | 13: 19 |
| owl | guppy | 0.627 | 13: 19 |
| owl | hamster | 0.666 | 13: 19, 20 |
| owl | horse | 0.612 | 13: 19, 20 |
| owl | howler monkey | 0.641 | 13: 20 |
| owl | jaguar | 0.722 | 13: 19, 20 |
| owl | jaguarundi | 0.660 | 13: 19, 20 |
| owl | kangaroo | 0.631 | 13: 19, 20 |
| owl | kinkajou | 0.650 | 13: 19, 20 |
| owl | koala | 0.662 | 13: 19, 20 |
| owl | leopard | 0.738 | 13: 19, 20 |
| owl | lion | 0.652 | 13: 19 |
| owl | llama | 0.613 | 13: 19, 20 |
| owl | manatee | 0.593 | 13: 19, 20 |
| owl | margay | 0.681 | 13: 19, 20 |
| owl | marmoset | 0.681 | 13: 19, 20 |
| owl | moose | 0.687 | 13: 19, 20 |
| owl | mouse | 0.716 | 13: 19, 20 |
| owl | okapi | 0.609 | 13: 19, 20 |
| owl | orangutan | 0.663 | 13: 19, 20 |
| owl | oyster | 0.649 | 13: 19 |
| owl | pig | 0.635 | 13: 18, 19, 20 |
| owl | rabbit | 0.668 | 13: 19, 20 |
| owl | raccoon butterflyfish | 0.668 | 13: 20 |
| owl | rat | 0.676 | 13: 19 |
| owl | reindeer | 0.622 | 13: 19 |
| owl | rhino | 0.602 | 13: 19, 20 |
| owl | seahorse | 0.657 | 13: 19 |
| owl | shark | 0.698 | 13: 19 |
| owl | sheep | 0.633 | 13: 19, 20 |
| owl | sloth | 0.666 | 13: 19 |
| owl | snow leopard | 0.731 | 13: 20 |
| owl | spider monkey | 0.600 | 13: 20 |
| owl | tamarin | 0.634 | 13: 19, 20 |
| owl | tiger | 0.725 | 13: 19, 20 |
| owl | tuna | 0.685 | 13: 19 |
| owl | walrus | 0.621 | 13: 19, 20 |
| owl | whale | 0.660 | 13: 19 |
| owl | wolf | 0.726 | 13: 19 |
| owl | zebra | 0.561 | 13: 19 |
| raven | clam | 0.646 | 29: 19 |
| raven | jellyfish | 0.663 | 29: 19 |
| raven | queen angelfish | 0.681 | 29: 18, 19 |
| raven | shrimp | 0.643 | 29: 18 |
| seal | fisher | 0.700 | 17: 18, 19 |
| snail | slug | 0.950 | 14: 3, 4, 5, 7 |
| trout | salmon | 0.946 | 28: 1, 2, 3, 4, 5, 12, 13, 14, 16 |
| trout | tiger | 0.716 | 28: 14 |

20 named-animal games, 305 pauses; an extra animal was accepted at 56 pauses in 11 games.

## After 15 turns: the 61 games still going

- Says yes to none of the 172: 6 games; to exactly one: 13; to two or more: 42.
- Share with two or more: 69%, 95% range 57% to 87% from resampling clusters of games (16 clusters).
- In the two-or-more games, animals accepted: middle game 4, from 2 to 25.
- Likeness of the animals accepted together: middle game 0.779, from 0.685 to 0.876.
- Games nearer the near-twin mark (0.683) than the every-pair mark (0.713): **1 of 42**.

| Game seed | Animals accepted | How many | Likeness |
|---|---|---|---|
| 100 | elephant, rhino, zebra, antelope | 4 | 0.810 |
| 101 | red panda, genet | 2 | 0.779 |
| 102 | reindeer, beaver, wolverine | 3 | 0.776 |
| 105 | giraffe, gorilla, spider monkey, howler monkey, saki, chimpanzee, fossa, baboon, genet, gibbon | 10 | 0.756 |
| 109 | rhino, bison, reindeer, antelope | 4 | 0.802 |
| 110 | kinkajou, coati, red panda, tamarin, marmoset, spider monkey, howler monkey, capuchin, saki, tarsier, chimpanzee, orangutan, olingo, baboon, sugar glider, genet, gibbon | 17 | 0.784 |
| 112 | coati, owl monkey, howler monkey, capuchin, saki, aye-aye | 6 | 0.797 |
| 117 | spider monkey, howler monkey, orangutan | 3 | 0.848 |
| 121 | gorilla, red panda, spider monkey, howler monkey, chimpanzee, civet, orangutan, fossa, baboon, genet, gibbon | 11 | 0.761 |
| 124 | red panda, tamarin, spider monkey, capuchin, saki, chimpanzee, orangutan, aye-aye, genet, gibbon | 10 | 0.780 |
| 126 | red panda, chimpanzee, orangutan, baboon, gibbon | 5 | 0.792 |
| 128 | wolf, fox, bear, snow leopard, wolverine | 5 | 0.796 |
| 130 | raccoon, kangaroo, squirrel, kinkajou, coati, red panda, marmoset, spider monkey, owl monkey, opossum, chimpanzee, orangutan, aye-aye, olingo, baboon, koala, genet, gibbon | 18 | 0.767 |
| 133 | spider monkey, owl monkey, orangutan | 3 | 0.822 |
| 134 | bear, raccoon, antelope | 3 | 0.699 |
| 135 | peacock, termite | 2 | 0.717 |
| 136 | squirrel, red panda, marmoset | 3 | 0.797 |
| 137 | red panda, owl monkey, orangutan, aye-aye, fossa, gibbon | 6 | 0.763 |
| 140 | spider monkey, howler monkey, chimpanzee, baboon | 4 | 0.858 |
| 142 | red panda, tamarin, marmoset, spider monkey, howler monkey, capuchin, saki, tarsier, orangutan, gibbon | 10 | 0.800 |
| 143 | fossa, baboon | 2 | 0.757 |
| 144 | cow, antelope, ostrich | 3 | 0.818 |
| 146 | kinkajou, tamarin, squirrel monkey, owl monkey, capuchin, saki | 6 | 0.822 |
| 148 | tiger, jaguar, bear | 3 | 0.825 |
| 149 | zebra, antelope, ostrich | 3 | 0.819 |
| 150 | sloth, bat, parrot, peacock, chameleon, ocelot, kinkajou, red panda, tamarin, marmoset, spider monkey, owl monkey, howler monkey, capuchin, saki, opossum, chimpanzee, civet, orangutan, aye-aye, margay, sugar glider, koala, genet, gibbon | 25 | 0.741 |
| 151 | leopard, bear | 2 | 0.753 |
| 156 | raccoon, squirrel, red panda, spider monkey, howler monkey, chimpanzee, orangutan, koala, gibbon | 9 | 0.793 |
| 157 | leopard, jaguar | 2 | 0.876 |
| 160 | antelope, okapi | 2 | 0.735 |
| 161 | red panda, saki, koala | 3 | 0.746 |
| 163 | raccoon, squirrel, owl, red panda, owl monkey, tarsier, opossum, aye-aye, pangolin, genet | 10 | 0.740 |
| 167 | leopard, jaguar, fossa | 3 | 0.816 |
| 169 | antelope, kangaroo, koala | 3 | 0.772 |
| 180 | jaguar, antelope, baboon | 3 | 0.685 |
| 187 | red panda, spider monkey, howler monkey, chimpanzee, orangutan, gibbon | 6 | 0.813 |
| 188 | squirrel, red panda, tamarin, marmoset, tarsier, aye-aye, genet | 7 | 0.768 |
| 189 | fox, bear, owl, genet | 4 | 0.715 |
| 190 | kinkajou, tamarin, squirrel monkey, owl monkey, saki | 5 | 0.810 |
| 195 | hyena, genet | 2 | 0.731 |
| 196 | red panda, owl monkey, saki, chimpanzee, orangutan, olingo, margay, gibbon | 8 | 0.764 |
| 199 | fox, bear | 2 | 0.734 |

## After 18 turns: the 48 games still going

- Says yes to none of the 172: 0 games; to exactly one: 4; to two or more: 44.
- Share with two or more: 92%, 95% range 78% to 100% from resampling clusters of games (14 clusters).
- In the two-or-more games, animals accepted: middle game 11, from 2 to 48.
- Likeness of the animals accepted together: middle game 0.770, from 0.719 to 0.834.
- Games nearer the near-twin mark (0.683) than the every-pair mark (0.713): **0 of 44**.

| Game seed | Animals accepted | How many | Likeness |
|---|---|---|---|
| 101 | bat, owl, raven, kinkajou, red panda, tamarin, owl monkey, howler monkey, tarsier, aye-aye, olingo, sugar glider, genet, gibbon | 14 | 0.738 |
| 104 | lion, tiger, leopard, jaguar, cheetah, wolf, bear, bobcat, snow leopard, ocelot, wolverine, fisher, serval, fossa, genet | 15 | 0.778 |
| 107 | gorilla, ostrich, hyena, serval, chimpanzee, fossa, baboon, genet | 8 | 0.748 |
| 109 | bear, rhino, horse, donkey, llama, bison, sheep, moose, elk, reindeer, antelope, kangaroo, ostrich | 13 | 0.801 |
| 110 | kinkajou, coati, red panda, tamarin, marmoset, spider monkey, howler monkey, capuchin, saki, tarsier, chimpanzee, orangutan, baboon, sugar glider, genet, gibbon | 16 | 0.787 |
| 113 | kinkajou, red panda, olingo | 3 | 0.816 |
| 114 | leopard, jaguar, cheetah, fox, bobcat, snow leopard, red panda, serval, margay, jaguarundi, genet | 11 | 0.768 |
| 116 | saki, baboon | 2 | 0.776 |
| 117 | gorilla, spider monkey, howler monkey, chimpanzee, orangutan, baboon, gibbon | 7 | 0.834 |
| 121 | squirrel, red panda, spider monkey, chimpanzee, orangutan, fossa, baboon, genet | 8 | 0.766 |
| 124 | kinkajou, red panda, tamarin, marmoset, spider monkey, owl monkey, capuchin, saki, chimpanzee, orangutan, aye-aye, fossa, baboon, margay, genet, gibbon | 16 | 0.779 |
| 126 | bear, antelope, kangaroo, squirrel, gorilla, red panda, spider monkey, capuchin, saki, chimpanzee, orangutan, baboon, koala, gibbon | 14 | 0.765 |
| 128 | dog, wolf, fox, bear, snow leopard, wild dog | 6 | 0.789 |
| 129 | lion, tiger, jaguar, bear, rhino, giraffe, moose, elk, antelope | 9 | 0.746 |
| 130 | jaguar, bear, raccoon, badger, otter, moose, reindeer, antelope, kangaroo, sloth, rabbit, hare, squirrel, beaver, hedgehog, bat, gorilla, jellyfish, clam, fisher, kinkajou, coati, red panda, tamarin, marmoset, spider monkey, squirrel monkey, owl monkey, capuchin, saki, tarsier, opossum, serval, chimpanzee, civet, orangutan, aye-aye, fossa, olingo, baboon, margay, jaguarundi, queen angelfish, sugar glider, anteater, koala, genet, gibbon | 48 | 0.720 |
| 133 | jaguar, gorilla, marmoset, spider monkey, owl monkey, howler monkey, capuchin, chimpanzee, civet, orangutan, baboon, gibbon | 12 | 0.783 |
| 136 | squirrel, gecko, kinkajou, red panda, tamarin, marmoset, spider monkey, squirrel monkey, owl monkey, saki, tarsier, aye-aye, olingo, margay, genet, gibbon | 16 | 0.765 |
| 137 | gorilla, snow leopard, owl monkey, chimpanzee, orangutan, fossa, genet, gibbon | 8 | 0.746 |
| 142 | gorilla, kinkajou, coati, red panda, tamarin, marmoset, spider monkey, squirrel monkey, owl monkey, howler monkey, capuchin, saki, tarsier, chimpanzee, civet, orangutan, aye-aye, olingo, baboon, margay, koala, genet, gibbon | 23 | 0.770 |
| 143 | civet, aye-aye, fossa, baboon, genet | 5 | 0.759 |
| 144 | bear, horse, cow, bison, antelope, ostrich | 6 | 0.789 |
| 146 | kinkajou, red panda, tamarin, spider monkey, squirrel monkey, owl monkey, howler monkey, capuchin, saki, aye-aye, olingo, margay, gibbon | 13 | 0.788 |
| 150 | squirrel, bat, owl, raven, parrot, peacock, stork, ocelot, red panda, tamarin, marmoset, spider monkey, owl monkey, capuchin, saki, chimpanzee, orangutan, margay, sugar glider, koala, genet, gibbon | 22 | 0.724 |
| 156 | fox, bear, raccoon, kangaroo, squirrel, gorilla, fisher, kinkajou, coati, red panda, tamarin, marmoset, spider monkey, owl monkey, howler monkey, capuchin, opossum, chimpanzee, civet, orangutan, baboon, koala, genet, gibbon | 24 | 0.753 |
| 158 | bear, giraffe, antelope | 3 | 0.732 |
| 160 | antelope, okapi | 2 | 0.735 |
| 161 | kinkajou, coati, red panda, marmoset, spider monkey, squirrel monkey, howler monkey, saki, olingo, sugar glider, koala, genet, gibbon | 13 | 0.779 |
| 162 | raccoon, bobcat, fisher, kinkajou, red panda, opossum, koala, genet | 8 | 0.772 |
| 163 | raccoon, squirrel, gorilla, kinkajou, red panda, tamarin, marmoset, spider monkey, squirrel monkey, owl monkey, capuchin, tarsier, opossum, chimpanzee, civet, orangutan, aye-aye, olingo, baboon, koala, genet, gibbon | 22 | 0.771 |
| 167 | lion, tiger, leopard, jaguar, cheetah, bear, gorilla, owl, peacock, ocelot, wild dog, red panda, tamarin, owl monkey, capuchin, chimpanzee, civet, orangutan, fossa, baboon, margay, genet, gibbon | 23 | 0.719 |
| 168 | fox, bobcat | 2 | 0.821 |
| 169 | bear, raccoon, reindeer, antelope, kangaroo, rabbit, hare, squirrel, gorilla, red panda, chimpanzee, baboon, koala, genet | 14 | 0.745 |
| 171 | lion, tiger, leopard, jaguar, cheetah | 5 | 0.808 |
| 173 | squirrel, kinkajou, red panda, marmoset, spider monkey, olingo, margay, genet, gibbon | 9 | 0.770 |
| 174 | raccoon, rabbit, squirrel, red panda | 4 | 0.777 |
| 176 | kinkajou, red panda, tamarin, spider monkey, howler monkey, saki, margay, jaguarundi, genet | 9 | 0.756 |
| 180 | tiger, leopard, jaguar, cheetah, antelope, gorilla, hyena, red panda, capuchin, saki, chimpanzee, civet, fossa, baboon, genet | 15 | 0.732 |
| 186 | red panda, tamarin, squirrel monkey, howler monkey, saki, chimpanzee, orangutan, baboon, gibbon | 9 | 0.793 |
| 187 | sloth, gorilla, coati, tamarin, marmoset, spider monkey, squirrel monkey, owl monkey, howler monkey, capuchin, saki, orangutan | 12 | 0.806 |
| 188 | fox, raccoon, badger, rabbit, hare, squirrel, hedgehog, owl, kinkajou, red panda, tamarin, marmoset, owl monkey, capuchin, tarsier, opossum, chimpanzee, aye-aye, baboon, sugar glider, weasel, koala, genet | 23 | 0.747 |
| 194 | lion, leopard, cheetah, whale, jellyfish, hyena, serval | 7 | 0.736 |
| 195 | lion, tiger, leopard, jaguar, cheetah | 5 | 0.808 |
| 196 | raccoon, kinkajou, coati, red panda, capuchin, saki, chimpanzee, orangutan, olingo, baboon, genet, gibbon | 12 | 0.777 |
| 199 | fox, bear, raccoon, badger, otter, hare, squirrel, beaver, fisher, red panda, baboon, genet | 12 | 0.749 |
