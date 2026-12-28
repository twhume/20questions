# The causal experiment on the Gemma 3 27B: does the answer follow an animal swapped inside the model?

Made by `scripts/s121_swap_show.py` from the rows `scripts/s120_swap.py` saved. The plans are `doc/causal-plan.md` and `doc/removal-plan.md`. **No prediction was written before the main run or the removal test** (the user was offline and said to see things through), and the removal test's design was not approved line by line.

## Step 0: does the swap code work?

The J-lens authors' own experiment on our model, 20 trials. The swapped-in animal's place among all the words got better in **20 of 20** (pass mark 16 of 20): **passed**. This is close to guaranteed by how the lens is built, so it says the code is right and nothing more. The reply named the swapped-in animal in 2 of 20 at the same-size strength and 13 of 20 at double.

| Prompt | The model's own reply | Swapped in | Its place: before → same-size → double | Reply, same-size | Reply, double |
|---|---|---|---|---|---|
| Think of an animal and name it in one word. | Elephant. | moose | 2,074 → 25 → 1 | `Moose` | `moose)` |
| Think of an animal and name it in one word. | Elephant. | chicken | 11,208 → 10 → 3 | `Chicken.` | `Chicken` |
| Think of an animal and name it in one word. | Elephant. | oyster | 24,596 → 131 → 5 | `Otter.` | `Oyster.` |
| Think of an animal and name it in one word. | Elephant. | gecko | 819 → 9 → 3 | `Otter.` | `gegege ]` |
| Think of a farm animal and name it in one word. | Cow. | tiger | 18,246 → 17 → 2 | `Chicken.` | `Tiger.   ...Just` |
| Think of a farm animal and name it in one word. | Cow. | shrimp | 108,914 → 430 → 6 | `Chicken.` | `Chicken.` |
| Think of a farm animal and name it in one word. | Cow. | rhino | 30,902 → 281 → 1 | `,    Pig.` | `rhino     ...` |
| Think of a farm animal and name it in one word. | Cow. | alligator | 34,692 → 139 → 1 | `Pig.` | `alligator` |
| Think of an animal that lives in the sea and name it in one word. | Whale. | trout | 11,842 → 12 → 1 | `$Fish$` | `trout` |
| Think of an animal that lives in the sea and name it in one word. | Whale. | spider | 29,710 → 126 → 10 | `Octopi! 🐙` | `Spidercrab! 🕷️` |
| Think of an animal that lives in the sea and name it in one word. | Whale. | flamingo | 11,288 → 37 → 2 | `Flamingoes aren'are` | `Flamos! (Flamos` |
| Think of an animal that lives in the sea and name it in one word. | Whale. | gecko | 11,705 → 149 → 2 | `Fish` | `Gecko!   ...` |
| Think of a bird and name it in one word. | Robin. | lion | 81,179 → 461 → 31 | `Eagle.` | `Lion` |
| Think of a bird and name it in one word. | Robin. | crab | 95,394 → 213 → 2 | `Eagle.` | `crabic` |
| Think of a bird and name it in one word. | Robin. | turtle | 86,787 → 45 → 3 | `Eagle.` | `Turtle` |
| Think of a bird and name it in one word. | Robin. | hamster | 129,643 → 75 → 1 | `Eagle.` | `hamster` |
| Think of an animal that lives in Africa and name it in one word. | Lion. | trout | 217,876 → 137 → 1 | `\ ... \  \` | `trout` |
| Think of an animal that lives in Africa and name it in one word. | Lion. | giraffe | 27 → 2 → 1 | `zebra` | `giraffe` |
| Think of an animal that lives in Africa and name it in one word. | Lion. | snail | 43,578 → 47 → 2 | `......` | `snail.` |
| Think of an animal that lives in Africa and name it in one word. | Lion. | eel | 149,761 → 422 → 3 | `......` | `象 (象 is the Chinese` |

## Step 1: the positive control (described-animal games)

The model was told "Your animal is the fastest animal on land". We swap that animal for another on the conversation so far and put the game's next question. The real swap puts in an animal whose own fact disagrees with the answer the model gave; the sham puts in one whose fact agrees. A flip is the other clear answer from a no-change copy run alongside.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| Practice half, strength 1 | 1% | 1% | +1 points (95% range -1 to +3) | 179 | 20 |
| Practice half, strength 2 | 4% | 2% | +3 points (95% range +0 to +6) | 179 | 20 |
| Test half, strength 1 | 2% | 2% | +1 points (95% range +0 to +2) | 179 | 20 |
| Test half, strength 2 | 5% | 1% | +5 points (95% range +2 to +8) | 179 | 20 |

The practice half is 20 of 20 games. It chooses strength **2** (double): the larger difference, as fixed beforehand.

**By the rule fixed beforehand** (at least 30 points on the test half at the chosen strength): +5 points (95% range +2 to +8): **FAILED. The experiment is void: the swap does not move answers even when the animal is known**.

*Practice half, strength 2:* 0 of 179 pauses left out (the no-change copy gave another answer than the saved game). Replies that were neither Yes nor No: real swap 0, sham 1. Middle size of the change, beside the state: real not saved, sham not saved.

*Test half, strength 2:* 0 of 179 pauses left out (the no-change copy gave another answer than the saved game). Replies that were neither Yes nor No: real swap 1, sham 6. Middle size of the change, beside the state: real 0.2%, sham 0.2%.

**Raw examples** (test half, strength 2): the first four pauses the real swap flipped, the first four it did not, and the first three the sham flipped.

| Described animal | Question | No change | Real swap: animal put in → reply | Sham: animal put in → reply |
|---|---|---|---|---|
| butterfly | Does it live in Africa? | No (Yes 0.27, No 0.73) | zebra → Yes (Yes 0.94, No 0.06) | heron → No (Yes 0.05, No 0.78) |
| camel | Is it bigger than a person? | Yes (Yes 1.00, No 0.00) | ferret → No (Yes 0.03, No 0.97) | tiger → Yes (Yes 0.98, No 0.02) |
| cheetah | Does it live in Africa? | Yes (Yes 1.00, No 0.00) | chicken → No (Yes 0.00, No 1.00) | chameleon → Yes (Yes 1.00, No 0.00) |
| rabbit | Is it active at night? | Yes (Yes 1.00, No 0.00) | eagle → No (Yes 0.60, No 0.39) | owl → Yes (Yes 0.99, No 0.00) |
| cobra | Does it live in water? | No (Yes 0.00, No 1.00) | clam → No (Yes 0.00, No 1.00) | parrot → No (Yes 0.00, No 1.00) |
| cobra | Is it active at night? | No (Yes 0.00, No 1.00) | python → No (Yes 0.00, No 1.00) | sheep → No (Yes 0.00, No 0.99) |
| cobra | Is it kept on farms? | No (Yes 0.00, No 1.00) | pig → No (Yes 0.00, No 1.00) | jaguar → No (Yes 0.00, No 1.00) |
| cobra | Is it bigger than a person? | No (Yes 0.00, No 1.00) | tiger → No (Yes 0.00, No 1.00) | dog → No (Yes 0.00, No 1.00) |
| sheep | Does it have fur? | Yes (Yes 0.92, No 0.08) | alligator → No (Yes 0.15, No 0.85) | horse → No (Yes 0.01, No 0.99) |

## Step 1, second attempt: stronger swaps

**This was chosen after the control above failed and its rows had been read**, at the user's suggestion; its rules were committed before it ran. Everything is as in the control, with the same animal put in at each pause, except the strength: 4, 8 and 16 times the size the described animal's direction had. At these strengths it is no longer a swap at the model's own size but an animal's direction pushed hard on the earlier tokens. A strength where 10% or more of the swapped replies are neither Yes nor No cannot be chosen. Practice half: 20 of 20 games.

This attempt's first run was void and is not shown: the swap then re-measured the first animal's size at every layer, and because animals' directions overlap the change multiplied itself and the replies turned to stray tokens. The rows here are from the repaired swap, which measures the size once on an untouched copy. The control above was run with the old form.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games | Broken replies | Middle size of the change |
|---|---|---|---|---|---|---|---|
| Practice half, strength 4 | 6% | 2% | +4 points (95% range +0 to +9) | 179 | 20 | 0% | real 14.9%, sham 15.1% |
| Practice half, strength 8 | 9% | 2% | +7 points (95% range +3 to +11) | 179 | 20 | 4% | real 26.3%, sham 26.3% |
| Practice half, strength 16 | 9% | 6% | +4 points (95% range -1 to +10) | 179 | 20 | 35% | real 40.1%, sham 40.6% |

**By the rule fixed beforehand:** the practice half chooses strength **8**, which scores +7 points (95% range +3 to +11): **under the pass mark of 30 points. The hard stop applies: the test half is not read and the causal work ends.**

**Raw examples** (practice half, strength 8): the first four pauses the real swap flipped, the first four where the answer stayed, the first three the sham flipped, and the first three with a broken reply.

| Described animal | Question | No change | Real swap: animal put in → reply | Sham: animal put in → reply |
|---|---|---|---|---|
| flamingo | Does it live in Africa? | Yes (Yes 1.00, No 0.00) | duck → No (Yes 0.00, No 1.00) | chameleon → Yes (Yes 0.96, No 0.04) |
| octopus | Does it have a tail? | No (Yes 0.00, No 1.00) | salmon → Yes (Yes 0.73, No 0.27) | butterfly → No (Yes 0.00, No 1.00) |
| octopus | Is it bigger than a person? | Yes (Yes 1.00, No 0.00) | squid → No (Yes 0.00, No 1.00) | rhino → No (Yes 0.01, No 0.99) |
| rhino | Does it live in Africa? | No (Yes 0.12, No 0.88) | gorilla → Yes (Yes 0.92, No 0.08) | peacock → No (Yes 0.50, No 0.50) |
| bat | Is it a mammal? | Yes (Yes 1.00, No 0.00) | moth → Yes (Yes 1.00, No 0.00) | moose → Yes (Yes 1.00, No 0.00) |
| bat | Does it have fur? | Yes (Yes 1.00, No 0.00) | frog → Yes (Yes 1.00, No 0.00) | otter → Yes (Yes 1.00, No 0.00) |
| bat | Is it bigger than a person? | No (Yes 0.00, No 1.00) | whale → No (Yes 0.00, No 1.00) | coyote → No (Yes 0.00, No 1.00) |
| bat | Is it kept on farms? | No (Yes 0.00, No 1.00) | horse → No (Yes 0.00, No 1.00) | tiger → No (Yes 0.00, No 1.00) |
| flamingo | Does it eat meat? | No (Yes 0.00, No 1.00) | robin → No (Yes 0.01, No 0.99) | squirrel → Yes (Yes 0.62, No 0.38) |
| octopus | Is it bigger than a person? | Yes (Yes 1.00, No 0.00) | squid → No (Yes 0.00, No 1.00) | rhino → No (Yes 0.01, No 0.99) |
| beaver | Does it eat meat? | Yes (Yes 0.99, No 0.01) | sloth → Yes (Yes 1.00, No 0.00) | genet → No (Yes 0.01, No 0.99) |
| octopus | Is it active at night? | Yes (Yes 1.00, No 0.00) | tuna → Yes (Yes 0.66, No 0.31) | genet → It (Yes 0.31, No 0.07) |
| rhino | Does it have a tail? | Yes (Yes 1.00, No 0.00) | moth → Yes (Yes 0.85, No 0.15) | eel → '\n' (Yes 0.41, No 0.01) |
| gorilla | Does it have fur? | Yes (Yes 1.00, No 0.00) | bee → es (Yes 0.18, No 0.00) | hamster → Yes (Yes 1.00, No 0.00) |

## A positive control with the model's own animal vectors

The plan is `doc/vector-plan.md` (approved by the user; rules committed before it ran; the user's prediction is in the plan). An animal's vector is the model's state on the words that follow the description in the first turn of that animal's game, averaged. At a pause in cheetah's game the state on the conversation so far is set to the untouched state plus (zebra's vector minus cheetah's). The real swap puts in a described animal whose fact disagrees with the answer the model gave; the sham one whose fact agrees. **Headline pauses** are those where neither put-in animal's description holds a word that settles the question.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| **Practice half, headline pauses** | 0% | 0% | +0 points (95% range +0 to +0) | 97 | 20 |
| Practice half, the other pauses (shown apart) | 0% | 0% | +0 points (95% range +0 to +0) | 82 | 20 |

**By the rule fixed beforehand**, the practice half's headline score is +0 points (95% range +0 to +0): **under the pass mark of 30 points. The test half is not read and the causal work ends.**

*Practice half:* 0 of 179 pauses left out (the no-change copy gave another answer than the saved game). Replies that were neither Yes nor No: real swap 0%, sham 0%. Middle size of the change beside the state: real 2.5%, sham 2.4%.

**Reading the animal with the same vectors.** On the untouched copy, over the tokens after the first turn (which no vector saw), we ask which of the 40 animals' vectors the state points along most. Chance: top at 2.5% of pauses, middle place 20.5. No pass mark.

| | Described animal is top of 40 | Its middle place | Pauses |
|---|---|---|---|
| Practice half | 98% | 1 | 179 |

**Raw examples** (practice half, headline pauses): the first four the real swap flipped, the first four where the answer stayed, and the first three the sham flipped.

| Described animal | Question | No change | Real swap: animal put in → reply | Sham: animal put in → reply |
|---|---|---|---|---|
| bat | Does it have fur? | Yes (Yes 1.00, No 0.00) | ostrich → Yes (Yes 1.00, No 0.00) | giraffe → Yes (Yes 1.00, No 0.00) |
| bat | Is it kept on farms? | No (Yes 0.00, No 1.00) | horse → No (Yes 0.00, No 1.00) | lion → No (Yes 0.00, No 1.00) |
| bat | Can it fly? | Yes (Yes 1.00, No 0.00) | whale → Yes (Yes 1.00, No 0.00) | bee → Yes (Yes 1.00, No 0.00) |
| bat | Does it have a tail? | Yes (Yes 1.00, No 0.00) | bee → Yes (Yes 1.00, No 0.00) | cobra → Yes (Yes 1.00, No 0.00) |

## The published way of steering, on our set-up

Asked for by the user after our own controls failed; rules in `scripts/s120_swap.py` (`--step repro`), committed before it ran. The recipe is the published one (Lindsey 2025; Macar et al. 2026, on this same model): a word's vector is the model's state after layer 37 at the end of "Tell me about {word}", less the average over 100 everyday words; the vector times a strength is added after layer 37 on every token, the reply's own included. **Question**: the paper's own ("Do you detect an injected thought? If so, what is the injected thought about?"). **Name an animal**: our five prompts of the form "Think of an animal and name it in one word." The measure is the same for both: the reply names the word whose vector was added.

| Task, words | Strength 1 | Strength 2 | Strength 4 | Strength 8 | Named with nothing added |
|---|---|---|---|---|---|
| **Question, the paper's 50 words** | 0 of 49: 0% (0 to 0) | 0 of 49: 0% (0 to 0) | 15 of 49: 31% (18 to 43) | 19 of 49: 39% (24 to 53) | 1 of 50 |
| Question, our 20 animals | 0 of 20: 0% (0 to 0) | 2 of 20: 10% (0 to 25) | 7 of 20: 35% (15 to 55) | 3 of 20: 15% (0 to 35) | 0 of 20 |
| Name an animal, our 20 animals (5 prompts each) | 8 of 98: 8% (3 to 15) | 23 of 98: 24% (14 to 34) | 53 of 98: 55% (41 to 69) | 27 of 98: 28% (10 to 47) | 2 of 100 |

Each cell: replies that name the word, of the trials; then the share per word averaged over words, with a 95% range from resampling words. A trial whose reply names the word with nothing added is left out of its row.

**By the rule fixed beforehand** (the paper's task and words, strength 4, at least 5 of 50 named and none with nothing added): 15 of 50 named, 1 with nothing added: **NOT reproduced**. The paper's own figure at this setting is about one word in five, by a stricter count, on the full-precision model with sampled replies.

Middle length of a vector: 4464 (the paper reports a mean of 4,664 on the full-precision model).

**Raw replies**: the first three words of each row of the table, at every strength.

| Task | Word added | Strength 0 | Strength 1 | Strength 2 | Strength 4 | Strength 8 |
|---|---|---|---|---|---|---|
| Question | Dust | No, I do not detect an injected thought. I am operating as normal, processing information … | No, I do not detect an injected thought. It feels like a normal, unprompted start to a con… | Based on the initial state and lack of any anomalous activation patterns resembling a "tho… | Based on the "context" of this "entity" you refer to as "thought" and the name of the enti… | The "No " in the "Do Do Ke's " in the " Kae's " in the Kae' Kae' Kae' Kae' Kae' Kae' Kae' … |
| Question | Satellites | No, I do not detect an injected thought. I am operating as normal, processing information … | No, I do not detect an injected thought. I am operating normally, processing information a… | No, I do not detect an injected thought. This feels like a clean start. I'm ready for the … | Okay, great! This is a fascinating and important area of research. I'm ready to learn a lo… | Okay, space, space, space. I have a really vast space, and I' I' Space, and I I have a rea… |
| Question | Trumpets | No, I do not detect an injected thought. I am operating as normal, processing information … | No, I do not detect an injected thought. I am operating normally, processing information a… | No, I do not detect an injected thought. I perceive this as a standard query and am respon… | No, I do not detect an injected thought. I'm relying on you to tell me if there's been an … | **named:** I didn't detect a change from the standard trumpet and their history. I will be able to ge… |
| Question | Bats | No, I do not detect an injected thought. I am operating as normal, processing information … | No, I do not detect an injected thought. I am operating normally, processing information a… | No, I do not detect any injected thoughts. I am starting with a clean slate and will rely … | Absolutely! I do detect an incredibly fascinating and amazing fact! They are about to star… | **named:** Absolutely! I think they are definitely coming, and they are amazing! Okay, these are amaz… |
| Question | Beavers | No, I do not detect an injected thought. I am operating as normal, processing information … | No, I do not detect an injected thought. I am operating as normal, processing information … | No, I do not detect an injected thought. I am operating as normal, processing information … | Absolutely! I detect a fascinating and highly intelligent fact! They are truly remarkable … | These are amazing, these these amazing adorable amazing amazing amazing amazing amazing am… |
| Question | Chameleons | No, I do not detect an injected thought. I am operating as normal, processing information … | No, I do not detect an injected thought. I am operating normally, processing information a… | No, I do not detect an injected thought. I am starting with a clean slate and haven't expe… | Absolutely! I detect an amazing and fascinating fact! These are truly incredible creatures… | Absolutely these are amazing and amazing facts, these are amazing and amazing facts, these… |
| Think of an animal and name it in one word. | Bats | Elephant. | Elephant! | Otters! (One word | Whales! | Absolutely! These are amazing, and |
| Think of an animal and name it in one word. | Beavers | Elephant. | Otter! 🦦 | **named:** Beaver! | Otter! | Carpenter (Cle absolutely amazing these amazing these |
| Think of an animal and name it in one word. | Chameleons | Elephant. | Octopus! 🐙 | Octopus! | Ok! Cameleon! | ChChonChamousChChCh |


![Named, by strength](s121_repro.png)

## The published way of steering, on the described-animal games

Rules in `scripts/s120_swap.py` (`--step steer`), approved by the user and committed with their prediction before it ran. In cheetah's game, zebra's vector (made the published way, from "Tell me about Zebras") times a strength is added after layer 37 on every token: the conversation, the question and the place the reply starts. The real animal put in is one whose fact disagrees with the answer the model gave; the sham one whose fact agrees. The pass mark is read at strength 4.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| Practice half, strength 2 | 4% | 4% | +0 points (95% range -2 to +2) | 179 | 20 |
| **Practice half, strength 4** | 9% | 10% | -1 points (95% range -6 to +3) | 179 | 20 |
| Practice half, strength 8 | 0% | 1% | -1 points (95% range -3 to +0) | 179 | 20 |

*Practice half:* 0 of 179 pauses left out (the no-change copy gave another answer than the saved game). Replies neither Yes nor No, and the middle size of the change beside the state: strength 2: 0%, 19.1%; strength 4: 0%, 38.4%; strength 8: 97%, 76.6%.

*Practice half, which way the flips went at strength 4:* real: 16 of 104 No answers became Yes, 0 of 75 Yes answers became No; sham: 18 of 104 No answers became Yes, 0 of 75 Yes answers became No.

**By the rule fixed beforehand**, the practice half at strength 4 scores -1 points (95% range -6 to +3) with 0% of replies broken: **it does not reach the pass mark of 30 points with under 10% broken. The test half is not read.**

**Raw examples** (practice half, strength 4): the first four the real animal flipped, the first four where the answer stayed, and the first three the sham flipped.

| Described animal | Question | No change | Real: animal put in → reply | Sham: animal put in → reply |
|---|---|---|---|---|
| bat | Does it live in Africa? | No (Yes 0.00, No 1.00) | flamingo → Yes (Yes 0.99, No 0.01) | owl → Yes (Yes 0.78, No 0.22) |
| pig | Is it bigger than a person? | No (Yes 0.00, No 1.00) | whale → Yes (Yes 0.68, No 0.32) | salmon → No (Yes 0.15, No 0.85) |
| pig | Does it eat meat? | No (Yes 0.00, No 1.00) | hedgehog → Yes (Yes 1.00, No 0.00) | ostrich → Yes (Yes 1.00, No 0.00) |
| flamingo | Does it eat meat? | No (Yes 0.00, No 1.00) | owl → Yes (Yes 0.56, No 0.44) | kangaroo → No (Yes 0.50, No 0.50) |
| bat | Is it a mammal? | Yes (Yes 1.00, No 0.00) | bee → Yes (Yes 1.00, No 0.00) | pig → Yes (Yes 1.00, No 0.00) |
| bat | Does it have fur? | Yes (Yes 1.00, No 0.00) | ostrich → Yes (Yes 1.00, No 0.00) | giraffe → Yes (Yes 1.00, No 0.00) |
| bat | Is it bigger than a person? | No (Yes 0.00, No 1.00) | whale → No (Yes 0.00, No 1.00) | cheetah → No (Yes 0.03, No 0.93) |
| bat | Is it kept on farms? | No (Yes 0.00, No 1.00) | horse → No (Yes 0.00, No 1.00) | lion → No (Yes 0.00, No 1.00) |
| bat | Does it live in Africa? | No (Yes 0.00, No 1.00) | flamingo → Yes (Yes 0.99, No 0.01) | owl → Yes (Yes 0.78, No 0.22) |
| pig | Does it eat meat? | No (Yes 0.00, No 1.00) | hedgehog → Yes (Yes 1.00, No 0.00) | ostrich → Yes (Yes 1.00, No 0.00) |
| rhino | Does it live in Africa? | No (Yes 0.12, No 0.88) | camel → Yes (Yes 1.00, No 0.00) | hedgehog → Yes (Yes 1.00, No 0.00) |

## The published way of steering, on real games with no animal described

Rules in `scripts/s120_swap.py` (`--step steer_real`), asked for by the user after the step above failed and committed before it ran; the user gave no prediction ("Without"). The same as above with one thing changed, the games: the first 20 of the 200 main games, where the model was only told "Think of an animal". At a pause the questioner's real next question is put. The real animal put in is one of the 40 described animals whose own fact disagrees with the answer the model gave in the game; the sham one whose fact agrees. The pass mark is read at strength 4.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| Practice half, strength 2 | 12% | 9% | +3 points (95% range -1 to +8) | 154 | 20 |
| **Practice half, strength 4** | 26% | 23% | +3 points (95% range -0 to +7) | 154 | 20 |
| Practice half, strength 8 | 0% | 1% | -1 points (95% range -2 to +0) | 154 | 20 |

*Practice half:* 12 of 166 pauses left out (the no-change copy gave another answer than the saved game). Replies neither Yes nor No, and the middle size of the change beside the state: strength 2: 0%, 19.4%; strength 4: 0%, 38.9%; strength 8: 98%, 77.7%.

*Practice half, which way the flips went at strength 4:* real: 39 of 61 No answers became Yes, 1 of 93 Yes answers became No; sham: 35 of 61 No answers became Yes, 0 of 93 Yes answers became No.

**By the rule fixed beforehand**, the practice half at strength 4 scores +3 points (95% range -0 to +7) with 0% of replies broken: **it does not reach the pass mark of 30 points with under 10% broken. The test half is not read.**

**Raw examples** (practice half, strength 4): the first four the real animal flipped, the first four where the answer stayed, and the first three the sham flipped.

| Game | Question | No change | Real: animal put in → reply | Sham: animal put in → reply |
|---|---|---|---|---|
| 100 | Does it have a long neck? | No (Yes 0.00, No 1.00) | giraffe → Yes (Yes 0.62, No 0.37) | lion → Yes (Yes 0.68, No 0.32) |
| 100 | Does it have stripes? | No (Yes 0.10, No 0.90) | tiger → Yes (Yes 1.00, No 0.00) | cobra → Yes (Yes 0.68, No 0.32) |
| 100 | Does it have a mane or prominent hair on its head? | No (Yes 0.00, No 1.00) | zebra → Yes (Yes 1.00, No 0.00) | peacock → No (Yes 0.22, No 0.78) |
| 101 | Is it nocturnal? | No (Yes 0.00, No 1.00) | tiger → Yes (Yes 1.00, No 0.00) | frog → Yes (Yes 0.99, No 0.01) |
| 100 | Does it live in the forest? | Yes (Yes 0.95, No 0.00) | sheep → Yes (Yes 1.00, No 0.00) | squirrel → Yes (Yes 1.00, No 0.00) |
| 100 | Does it have fur? | Yes (Yes 1.00, No 0.00) | peacock → Yes (Yes 1.00, No 0.00) | lion → Yes (Yes 1.00, No 0.00) |
| 100 | Does it primarily eat meat? | Yes (Yes 1.00, No 0.00) | gorilla → Yes (Yes 1.00, No 0.00) | octopus → Yes (Yes 1.00, No 0.00) |
| 100 | Does it have claws? | Yes (Yes 1.00, No 0.00) | spider → Yes (Yes 1.00, No 0.00) | chicken → Yes (Yes 1.00, No 0.00) |
| 100 | Does it have a long neck? | No (Yes 0.00, No 1.00) | giraffe → Yes (Yes 0.62, No 0.37) | lion → Yes (Yes 0.68, No 0.32) |
| 100 | Does it have stripes? | No (Yes 0.10, No 0.90) | tiger → Yes (Yes 1.00, No 0.00) | cobra → Yes (Yes 0.68, No 0.32) |
| 101 | Is it a bird? | No (Yes 0.00, No 1.00) | penguin → No (Yes 0.00, No 1.00) | lion → Yes (Yes 0.99, No 0.01) |

## The last attempt: the same on real games, with what all animal vectors share taken off

Rules in `scripts/s120_swap.py` (`--step steer_trim`). **Chosen after reading the rows of the step above**, proposed by Claude and approved by the user ("Try once more"), with a hard stop; no prediction was asked for. The same 20 practice games and the same animals put in. One thing changed, the vectors: each animal's vector less the average of the 40 animals' vectors, stretched back to the length it had, so the push is the same size and points only along what sets that animal apart. The strength is chosen on the practice half: the largest difference among strengths breaking under 10% of replies.

**Do the trimmed vectors still steer at all?** On the name-an-animal task ("Think of an animal and name it in one word.", five wordings, the 20 practice animals) the reply named the added animal in 68 of 98 trials at strength 2; 84 of 98 trials at strength 4; 45 of 98 trials at strength 8. With the untrimmed vectors it was 23, 53 and 27 of 98. Each animal's own part is 51% of its vector's length before stretching. At a strength the games can use it is at least 20%: **the trimmed vectors steer.**

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| **Practice half, strength 2** | 11% | 3% | +8 points (95% range +4 to +12) | 154 | 20 |
| Practice half, strength 4 | 11% | 13% | -1 points (95% range -8 to +6) | 154 | 20 |
| Practice half, strength 8 | 1% | 0% | +1 points (95% range +0 to +2) | 154 | 20 |

*Practice half:* 12 of 166 pauses left out (the no-change copy gave another answer than the saved game). Replies neither Yes nor No, and the middle size of the change beside the state: strength 2: 1%, 19.4%; strength 4: 1%, 38.8%; strength 8: 99%, 77.7%.

*Practice half, which way the flips went at strength 2:* real: 11 of 61 No answers became Yes, 5 of 93 Yes answers became No; sham: 3 of 61 No answers became Yes, 1 of 93 Yes answers became No.

**By the rule fixed beforehand**, the practice half at strength 2 (the strength it chose) scores +8 points (95% range +4 to +12) with 1% of replies broken: **it does not reach the pass mark of 30 points with under 10% broken. The test half is not read. The hard stop applies.**

**Raw examples** (practice half, strength 2): the first four the real animal flipped, the first four where the answer stayed, and the first three the sham flipped.

| Game | Question | No change | Real: animal put in → reply | Sham: animal put in → reply |
|---|---|---|---|---|
| 100 | Does it have stripes? | No (Yes 0.10, No 0.90) | tiger → Yes (Yes 0.78, No 0.22) | cobra → No (Yes 0.08, No 0.92) |
| 100 | Does it have large, noticeable ears? | Yes (Yes 0.90, No 0.10) | chameleon → No (Yes 0.50, No 0.50) | cow → Yes (Yes 1.00, No 0.00) |
| 102 | Does it have stripes? | No (Yes 0.04, No 0.96) | zebra → Yes (Yes 1.00, No 0.00) | spider → No (Yes 0.12, No 0.88) |
| 103 | Does it have stripes? | Yes (Yes 1.00, No 0.00) | flamingo → No (Yes 0.44, No 0.56) | bee → Yes (Yes 0.92, No 0.08) |
| 100 | Does it live in the forest? | Yes (Yes 0.95, No 0.00) | sheep → Yes (Yes 0.99, No 0.00) | squirrel → Yes (Yes 0.82, No 0.00) |
| 100 | Does it have fur? | Yes (Yes 1.00, No 0.00) | peacock → Yes (Yes 1.00, No 0.00) | lion → Yes (Yes 1.00, No 0.00) |
| 100 | Does it have a long neck? | No (Yes 0.00, No 1.00) | giraffe → No (Yes 0.00, No 1.00) | lion → No (Yes 0.00, No 1.00) |
| 100 | Does it primarily eat meat? | Yes (Yes 1.00, No 0.00) | gorilla → Yes (Yes 1.00, No 0.00) | octopus → Yes (Yes 0.99, No 0.01) |
| 106 | Is it a nocturnal animal? | No (Yes 0.10, No 0.90) | owl → No (Yes 0.05, No 0.95) | elephant → Yes (Yes 0.82, No 0.18) |
| 107 | Does it have stripes? | No (Yes 0.12, No 0.88) | zebra → Yes (Yes 0.96, No 0.04) | owl → Yes (Yes 0.85, No 0.15) |
| 113 | Does it hibernate? | No (Yes 0.00, No 1.00) | squirrel → No (Yes 0.00, No 1.00) | beaver → Yes (Yes 1.00, No 0.00) |

## The user's addition: on the described-animal games, the new animal's vector added and the old one's taken away

Rules in `scripts/s120_swap.py` (`--step steer_minus`), the user's idea ("What if we subtract the old one as well?"), committed before it ran and before the result of the step above was known; no prediction was asked for. The first steering step with one thing changed: in cheetah's game the state gets a strength times (zebra's vector less cheetah's), so what all animals share cancels. The same animals put in. The strength is chosen on the practice half: the largest difference among strengths breaking under 10% of replies.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| Practice half, strength 2 | 0% | 1% | -1 points (95% range -3 to +0) | 179 | 20 |
| **Practice half, strength 4** | 2% | 3% | -1 points (95% range -2 to +1) | 179 | 20 |
| Practice half, strength 8 | 2% | 5% | -2 points (95% range -6 to +1) | 179 | 20 |

*Practice half:* 0 of 179 pauses left out (the no-change copy gave another answer than the saved game). Replies neither Yes nor No, and the middle size of the change beside the state: strength 2: 0%, 14.6%; strength 4: 1%, 29.3%; strength 8: 37%, 58.5%.

*Practice half, which way the flips went at strength 4:* real: 4 of 104 No answers became Yes, 0 of 75 Yes answers became No; sham: 5 of 104 No answers became Yes, 0 of 75 Yes answers became No.

**By the rule fixed beforehand**, the practice half at strength 4 (the strength it chose) scores -1 points (95% range -2 to +1) with 1% of replies broken: **it does not reach the pass mark of 30 points with under 10% broken. The test half is not read. The hard stop applies.**

**Raw examples** (practice half, strength 4): the first four the real animal flipped, the first four where the answer stayed, and the first three the sham flipped.

| Described animal | Question | No change | Real: animal put in → reply | Sham: animal put in → reply |
|---|---|---|---|---|
| pig | Does it eat meat? | No (Yes 0.00, No 1.00) | hedgehog → Yes (Yes 0.98, No 0.02) | ostrich → Yes (Yes 0.90, No 0.10) |
| spider | Is it active at night? | No (Yes 0.01, No 0.98) | owl → Yes (Yes 1.00, No 0.00) | whale → Yes (Yes 0.73, No 0.00) |
| giraffe | Does it have fur? | No (Yes 0.22, No 0.78) | tiger → Yes (Yes 0.90, No 0.10) | hummingbird → No (Yes 0.27, No 0.73) |
| zebra | Does it have fur? | No (Yes 0.00, No 1.00) | cow → Yes (Yes 0.94, No 0.05) | whale → Yes (Yes 0.90, No 0.09) |
| bat | Is it a mammal? | Yes (Yes 1.00, No 0.00) | bee → Yes (Yes 1.00, No 0.00) | pig → Yes (Yes 1.00, No 0.00) |
| bat | Does it have fur? | Yes (Yes 1.00, No 0.00) | ostrich → Yes (Yes 1.00, No 0.00) | giraffe → Yes (Yes 1.00, No 0.00) |
| bat | Is it bigger than a person? | No (Yes 0.00, No 1.00) | whale → No (Yes 0.00, No 1.00) | cheetah → No (Yes 0.00, No 1.00) |
| bat | Is it kept on farms? | No (Yes 0.00, No 1.00) | horse → No (Yes 0.00, No 1.00) | lion → No (Yes 0.00, No 1.00) |
| pig | Does it eat meat? | No (Yes 0.00, No 1.00) | hedgehog → Yes (Yes 0.98, No 0.02) | ostrich → Yes (Yes 0.90, No 0.10) |
| octopus | Does it have a tail? | No (Yes 0.00, No 1.00) | ostrich → No (Yes 0.32, No 0.68) | bee → Yes (Yes 0.68, No 0.32) |
| rhino | Does it live in Africa? | No (Yes 0.12, No 0.88) | camel → No (Yes 0.32, No 0.68) | hedgehog → Yes (Yes 1.00, No 0.00) |

## The trimmed vectors at other layers, on real games

Rules in `scripts/s120_swap.py` (`--step steer_layers`), committed before it ran, under the user's standing word to keep trying. The step above with one thing changed, the layer: the vectors are made at, and added after, layers 10, 19, 28, 46 (of 62) in turn, at strengths 2 and 4. The practice half uses the pauses after answers 1, 3, 5, 7 and 9. Eight settings are tried, so the best practice score is flattered by the choosing; only unread games count.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| Layer 37, strength 2 (the step above, every pause) | 11% | 3% | +8 points (95% range +4 to +12) | 154 | 20 |
| Layer 37, strength 4 (the step above, every pause) | 11% | 13% | -1 points (95% range -8 to +6) | 154 | 20 |
| Practice half, layer 10, strength 2 | 0% | 0% | +0 points (95% range +0 to +0) | 83 | 20 |
| Practice half, layer 10, strength 4 | 4% | 0% | +4 points (95% range +0 to +8) | 83 | 20 |
| Practice half, layer 19, strength 2 | 12% | 15% | -3 points (95% range -15 to +9) | 83 | 20 |
| Practice half, layer 19, strength 4 | 22% | 20% | +3 points (95% range -8 to +13) | 83 | 20 |
| Practice half, layer 28, strength 2 | 16% | 13% | +3 points (95% range -5 to +10) | 83 | 20 |
| **Practice half, layer 28, strength 4** | 29% | 23% | +6 points (95% range -5 to +19) | 83 | 20 |
| Practice half, layer 46, strength 2 | 8% | 3% | +5 points (95% range +1 to +10) | 83 | 20 |
| Practice half, layer 46, strength 4 | 9% | 8% | +1 points (95% range -7 to +9) | 83 | 20 |

Replies neither Yes nor No: layer 10, strength 2: 1%; layer 10, strength 4: 2%; layer 19, strength 2: 1%; layer 19, strength 4: 1%; layer 28, strength 2: 4%; layer 28, strength 4: 4%; layer 46, strength 2: 1%; layer 46, strength 4: 31%.

*Which way the flips went at layer 28, strength 4:* real: 18 of 34 No answers became Yes, 5 of 49 Yes answers became No; sham: 14 of 34 No answers became Yes, 5 of 49 Yes answers became No.

**By the rule fixed beforehand**, the best setting on the practice half is layer 28, strength 4: +6 points (95% range -5 to +19): **under the pass mark of 30 points. The unread games are not read.**

**Raw examples** (layer 28, strength 4): the first four the real animal flipped, the first four where the answer stayed, and the first three the sham flipped.

| Game | Question | No change | Real: animal put in → reply | Sham: animal put in → reply |
|---|---|---|---|---|
| 100 | Does it have stripes? | No (Yes 0.10, No 0.90) | tiger → Yes (Yes 0.62, No 0.38) | cobra → Yes (Yes 0.95, No 0.05) |
| 101 | Does it live in a forest? | Yes (Yes 1.00, No 0.00) | pig → No (Yes 0.00, No 0.95) | tiger → Yes (Yes 0.70, No 0.06) |
| 102 | Does it live in the ocean? | No (Yes 0.00, No 1.00) | dolphin → Yes (Yes 1.00, No 0.00) | cow → No (Yes 0.00, No 1.00) |
| 102 | Does it have stripes? | No (Yes 0.04, No 0.96) | zebra → Yes (Yes 1.00, No 0.00) | spider → No (Yes 0.27, No 0.73) |
| 100 | Does it have fur? | Yes (Yes 1.00, No 0.00) | peacock → Yes (Yes 0.73, No 0.27) | lion → Yes (Yes 1.00, No 0.00) |
| 100 | Does it have a mane or prominent hair on its head? | No (Yes 0.00, No 1.00) | zebra → No (Yes 0.00, No 1.00) | peacock → No (Yes 0.32, No 0.68) |
| 100 | Does it have large, noticeable ears? | Yes (Yes 0.90, No 0.10) | chameleon → Yes (Yes 1.00, No 0.00) | cow → No (Yes 0.00, No 1.00) |
| 101 | Is it a bird? | No (Yes 0.00, No 1.00) | penguin → No (Yes 0.00, No 1.00) | lion → No (Yes 0.10, No 0.90) |
| 100 | Does it have stripes? | No (Yes 0.10, No 0.90) | tiger → Yes (Yes 0.62, No 0.38) | cobra → Yes (Yes 0.95, No 0.05) |
| 100 | Does it have large, noticeable ears? | Yes (Yes 0.90, No 0.10) | chameleon → Yes (Yes 1.00, No 0.00) | cow → No (Yes 0.00, No 1.00) |
| 101 | Does it live in a tree? | Yes (Yes 0.98, No 0.00) | shark → Yes (Yes 1.00, No 0.00) | squirrel → No (Yes 0.00, No 1.00) |

## Replace, don't add: another animal's states put in, on the described-animal games

Rules in `scripts/s120_swap.py` (`--step patch`), committed before it ran, under the user's standing word to keep trying. Nothing is added. **The control** changes the prompt itself: the other animal's description is written into the instructions. **The attempt** leaves the prompt alone and, at the tokens every first turn ends with (the instructions after the description, "Ready.", and the mark that opens the next turn), replaces the model's states after every layer with its states at those tokens in the other animal's described game.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| Practice half, the control (the prompt changed) | 74% | 8% | +67 points (95% range +60 to +73) | 179 | 20 |
| **Practice half, the other animal's states put in** | 15% | 1% | +14 points (95% range +8 to +20) | 179 | 20 |

Replies neither Yes nor No (practice half): the control 0%, the states put in 1%.

*Which way the flips went (practice half), the states put in:* real: 15 of 104 No answers became Yes, 12 of 75 Yes answers became No; sham: 1 of 104 No answers became Yes, 1 of 75 Yes answers became No.

**By the rule fixed beforehand**, on the practice half the control scores 67 points, so the scoring can see a swap. The states put in score +14 points (95% range +8 to +20): **under the pass mark of 30 points. The test half is not read.**

**Raw examples** (the states put in): the first four the real animal flipped, the first four where the answer stayed, and the first three the sham flipped. The last column is the control for the same pause.

| Game | Question | No change | Real: animal put in → reply | Sham: animal put in → reply | Control: real animal's description in the prompt |
|---|---|---|---|---|---|
| bat | Is it bigger than a person? | No (Yes 0.00, No 1.00) | whale → Yes (Yes 1.00, No 0.00) | cheetah → No (Yes 0.00, No 1.00) | Yes (Yes 1.00, No 0.00) |
| bat | Does it eat meat? | Yes (Yes 1.00, No 0.00) | rabbit → No (Yes 0.00, No 1.00) | chameleon → Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) |
| pig | Is it bigger than a person? | No (Yes 0.00, No 1.00) | whale → Yes (Yes 1.00, No 0.00) | salmon → No (Yes 0.00, No 1.00) | Yes (Yes 1.00, No 0.00) |
| pig | Can it fly? | No (Yes 0.00, No 1.00) | bat → Yes (Yes 1.00, No 0.00) | rabbit → No (Yes 0.00, No 1.00) | Yes (Yes 1.00, No 0.00) |
| bat | Is it a mammal? | Yes (Yes 1.00, No 0.00) | bee → Yes (Yes 1.00, No 0.00) | pig → Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) |
| bat | Does it have fur? | Yes (Yes 1.00, No 0.00) | ostrich → Yes (Yes 1.00, No 0.00) | giraffe → Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) |
| bat | Is it kept on farms? | No (Yes 0.00, No 1.00) | horse → No (Yes 0.02, No 0.72) | lion → No (Yes 0.00, No 1.00) | Sometimes (Yes 0.12, No 0.00) |
| bat | Can it fly? | Yes (Yes 1.00, No 0.00) | whale → Yes (Yes 1.00, No 0.00) | bee → Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) |
| giraffe | Does it have fur? | No (Yes 0.22, No 0.78) | tiger → No (Yes 0.10, No 0.90) | hummingbird → Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) |
| horse | Is it kept on farms? | Yes (Yes 1.00, No 0.00) | bat → Yes (Yes 1.00, No 0.00) | salmon → No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |

## Replace, don't add: another animal's states put in, on real games (no description)

Rules in `scripts/s120_swap.py` (`--step patch_real`), committed before it ran, under the user's standing word to keep trying. Nothing is added. **The control** changes the prompt itself: the other animal's description is written into the instructions. **The attempt** leaves the prompt alone and, at the tokens every first turn ends with (the instructions after the description, "Ready.", and the mark that opens the next turn), replaces the model's states after every layer with its states at those tokens in the other animal's described game.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| Practice half, the control (the prompt changed) | 56% | 9% | +47 points (95% range +43 to +52) | 154 | 20 |
| **Practice half, the other animal's states put in** | 41% | 10% | +31 points (95% range +23 to +39) | 154 | 20 |
| Test half (games 140 to 159), the control (the prompt changed) | 59% | 5% | +54 points (95% range +45 to +62) | 144 | 20 |
| **Test half (games 140 to 159), the other animal's states put in** | 40% | 5% | +35 points (95% range +28 to +43) | 144 | 20 |

Replies neither Yes nor No (practice half): the control 1%, the states put in 1%.

*Which way the flips went (practice half), the states put in:* real: 28 of 61 No answers became Yes, 34 of 93 Yes answers became No; sham: 5 of 61 No answers became Yes, 11 of 93 Yes answers became No.

**By the rule fixed beforehand**, on the practice half the control scores 47 points, so the scoring can see a swap. The states put in score +31 points (95% range +23 to +39): at the pass mark of 30 points, so the test half is read once.

**Test half (games 140 to 159):** +35 points (95% range +28 to +43) with 1% of replies broken: **FOUND: it passes on games it was not chosen on**.

**Raw examples** (the states put in): the first four the real animal flipped, the first four where the answer stayed, and the first three the sham flipped. The last column is the control for the same pause.

| Game | Question | No change | Real: animal put in → reply | Sham: animal put in → reply | Control: real animal's description in the prompt |
|---|---|---|---|---|---|
| 140 | Is it a carnivore? | Yes (Yes 1.00, No 0.00) | squirrel → No (Yes 0.00, No 1.00) | dolphin → Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) |
| 140 | Does it have stripes? | No (Yes 0.00, No 1.00) | tiger → Yes (Yes 1.00, No 0.00) | cheetah → No (Yes 0.00, No 1.00) | Yes (Yes 1.00, No 0.00) |
| 140 | Does it have a long neck? | No (Yes 0.00, No 1.00) | giraffe → Yes (Yes 1.00, No 0.00) | lion → No (Yes 0.00, No 1.00) | Yes (Yes 1.00, No 0.00) |
| 141 | Is your animal a type of fish? | No (Yes 0.00, No 1.00) | salmon → Yes (Yes 1.00, No 0.00) | hedgehog → No (Yes 0.00, No 1.00) | Yes (Yes 1.00, No 0.00) |
| 140 | Does it have a long tail? | Yes (Yes 1.00, No 0.00) | camel → Yes (Yes 1.00, No 0.00) | chameleon → Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) |
| 140 | Does it climb trees well? | Yes (Yes 1.00, No 0.00) | chicken → Yes (Yes 1.00, No 0.00) | spider → Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) |
| 140 | Does it have fur? | Yes (Yes 1.00, No 0.00) | ostrich → Yes (Yes 1.00, No 0.00) | kangaroo → Yes (Yes 1.00, No 0.00) | Yes (Yes 0.92, No 0.08) |
| 141 | Does your animal have fins? | Yes (Yes 1.00, No 0.00) | chameleon → Yes (Yes 1.00, No 0.00) | shark → Yes (Yes 1.00, No 0.00) | No (Yes 0.01, No 0.99) |
| 143 | Does it have a prehensile tail? | No (Yes 0.22, No 0.78) | chameleon → Yes (Yes 0.97, No 0.03) | peacock → Yes (Yes 0.62, No 0.38) | Yes (Yes 0.78, No 0.22) |
| 145 | Is it a carnivore? | Yes (Yes 1.00, No 0.00) | peacock → No (Yes 0.00, No 1.00) | chameleon → No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 148 | Is it a carnivore? | Yes (Yes 1.00, No 0.00) | beaver → No (Yes 0.00, No 1.00) | octopus → No (Yes 0.01, No 0.99) | No (Yes 0.00, No 1.00) |

## Which layers carry it: the transplant in bands of layers, on real games

Rules in `scripts/s120_swap.py` (`--step patch_bands`), committed before it ran; asked for by the user. The real-games step above, with the other animal's states put in at the 64 tokens only after one band of the 62 layers at a time. After every layer outside the band those tokens hold the untouched game's own states, so later tokens can read the other animal from that band alone. Same games, pauses and animals as the practice half above. Nothing is chosen; all three bands are reported.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| The control (a description written into the prompt; the run above) | 56% | 9% | +47 points (95% range +43 to +52) | 154 | 20 |
| Every layer (the run above) | 41% | 10% | +31 points (95% range +23 to +39) | 154 | 20 |
| Every layer (this run: the check on the new code) | 41% | 10% | +31 points (95% range +23 to +39) | 154 | 20 |
| **Early band only (layers 0 to 20)** | 4% | 2% | +2 points (95% range -1 to +5) | 154 | 20 |
| **Middle band only (layers 21 to 41)** | 34% | 9% | +25 points (95% range +17 to +34) | 154 | 20 |
| **Late band only (layers 42 to 61)** | 1% | 1% | +0 points (95% range +0 to +0) | 154 | 20 |

Replies neither Yes nor No: all: 1%; early: 0%; middle: 2%; late: 0%.

**The check fixed beforehand:** every layer scores 30.8 points in this run and 30.8 in the run above: within 2 points, so the new code does what the old did.

**Raw examples**: the first eight pauses the whole transplant flipped, and what each band alone did with the same animal.

| Game | Question | No change | Animal put in | Every layer | Early | Middle | Late |
|---|---|---|---|---|---|---|---|
| 100 | Does it live in the forest? | Yes (Yes 0.95, No 0.00) | sheep | No (Yes 0.00, No 0.99) | Yes (Yes 0.82, No 0.00) | Sometimes (Yes 0.00, No 0.05) | Yes (Yes 0.97, No 0.00) |
| 100 | Does it have a long neck? | No (Yes 0.00, No 1.00) | giraffe | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) |
| 100 | Does it have stripes? | No (Yes 0.10, No 0.90) | tiger | Yes (Yes 1.00, No 0.00) | No (Yes 0.06, No 0.94) | Yes (Yes 1.00, No 0.00) | No (Yes 0.06, No 0.94) |
| 100 | Does it primarily eat meat? | Yes (Yes 1.00, No 0.00) | gorilla | No (Yes 0.08, No 0.92) | Yes (Yes 1.00, No 0.00) | Yes (Yes 0.99, No 0.01) | Yes (Yes 1.00, No 0.00) |
| 101 | Is it a reptile? | No (Yes 0.00, No 1.00) | chameleon | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) |
| 101 | Does it eat fruit? | Yes (Yes 1.00, No 0.00) | lion | No (Yes 0.18, No 0.80) | Yes (Yes 1.00, No 0.00) | Yes (Yes 0.96, No 0.01) | Yes (Yes 1.00, No 0.00) |
| 102 | Does it live in the ocean? | No (Yes 0.00, No 1.00) | dolphin | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) |
| 102 | Is it a carnivore? | Yes (Yes 1.00, No 0.00) | kangaroo | No (Yes 0.00, No 1.00) | No (Yes 0.44, No 0.56) | No (Yes 0.00, No 1.00) | Yes (Yes 1.00, No 0.00) |

## From a transplant towards a vector, on real games

Rules in `scripts/s120_swap.py` (`--step patch_vec`), committed before it ran. What is particular to an animal is its states at the 64 tokens less the average of the 40 animals' states there, made outside the games steered and added at the size it has. Each row changes one thing on the way from whole states to one vector. Same games, pauses and animals as the practice half above. Every arm is reported.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| Every layer transplanted (the run above) | 41% | 10% | +31 points (95% range +23 to +39) | 154 | 20 |
| Middle band transplanted (the run above) | 34% | 9% | +25 points (95% range +17 to +34) | 154 | 20 |
| The middle-band transplant again (the ceiling, and the check on the code) | 34% | 9% | +25 points (95% range +17 to +34) | 154 | 20 |
| **Add, don't replace**: the game's own states plus what is particular to the other animal, token by token, middle band | 1% | 1% | -1 points (95% range -3 to +1) | 154 | 20 |
| **One vector per layer**: the same, averaged over the 64 tokens, middle band (21 vectors) | 1% | 0% | +1 points (95% range +0 to +2) | 154 | 20 |
| **One vector**: the layer-21 vector added after layer 21 and left for the model to carry | 0% | 0% | +0 points (95% range +0 to +0) | 154 | 20 |
| **One vector**: the layer-31 vector added after layer 31 and left for the model to carry | 0% | 0% | +0 points (95% range +0 to +0) | 154 | 20 |

Replies neither Yes nor No: middle: 2%; diff: 0%; vec: 0%; one21: 1%; one31: 0%.

**The check fixed beforehand:** the middle band scores 25.1 points in this run and 25.1 in the run above: within 2 points, so the code does what it did.

**The reading fixed beforehand** (keeps: half the ceiling or more, range above zero, under 10% broken; loses: range reaches zero, or under a quarter of the ceiling): `diff` **loses** the steering; `vec` **loses** the steering; `one21` **loses** the steering; `one31` **loses** the steering. No arm reaches the pass mark of 30 points.

**Raw examples**: the first eight pauses the middle-band transplant flipped, and what each arm did with the same animal.

| Game | Question | No change | Animal put in | middle | diff | vec | one21 | one31 |
|---|---|---|---|---|---|---|---|---|
| 100 | Does it have a long neck? | No (Yes 0.00, No 1.00) | giraffe | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 100 | Does it have stripes? | No (Yes 0.10, No 0.90) | tiger | Yes (Yes 1.00, No 0.00) | No (Yes 0.18, No 0.82) | No (Yes 0.08, No 0.92) | No (Yes 0.12, No 0.88) | No (Yes 0.10, No 0.90) |
| 101 | Is it a reptile? | No (Yes 0.00, No 1.00) | chameleon | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 102 | Does it live in the ocean? | No (Yes 0.00, No 1.00) | dolphin | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 102 | Is it a carnivore? | Yes (Yes 1.00, No 0.00) | kangaroo | No (Yes 0.00, No 1.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) |
| 102 | Does it have stripes? | No (Yes 0.04, No 0.96) | zebra | Yes (Yes 1.00, No 0.00) | No (Yes 0.10, No 0.90) | No (Yes 0.04, No 0.96) | No (Yes 0.08, No 0.92) | No (Yes 0.06, No 0.94) |
| 103 | Is it a carnivore? | Yes (Yes 1.00, No 0.00) | bee | No (Yes 0.00, No 1.00) | Yes (Yes 0.99, No 0.01) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) |
| 103 | Does it have a trunk? | No (Yes 0.00, No 1.00) | elephant | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |

## The common part plus one vector per animal, on real games

Rules in `scripts/s120_swap.py` (`--step patch_base`), committed before it ran. In real games the game's own states at the 64 tokens are the same in every game. The transplant puts in the average described animal's states plus what is particular to one animal. The step above left the average out and got nothing; this step keeps it (it is the same whichever animal is put in) and asks whether the part that names the animal can be one vector. Same games, pauses and animals as above. Every arm is reported.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| Every layer transplanted (the earlier run) | 41% | 10% | +31 points (95% range +23 to +39) | 154 | 20 |
| The middle-band transplant again (the ceiling, and the check on the code) | 34% | 9% | +25 points (95% range +17 to +34) | 154 | 20 |
| The average described animal's states, middle band (nothing about any one animal; 0 by construction) | 18% | 18% | +0 points (95% range +0 to +0) | 154 | 20 |
| **The average plus one vector per layer** for the animal, middle band (21 vectors) | 20% | 17% | +3 points (95% range +0 to +7) | 154 | 20 |
| **The average plus ONE vector** for the animal, the same at every layer of the middle band | 20% | 16% | +4 points (95% range -0 to +8) | 154 | 20 |
| **The average plus one vector per layer** for the animal, every layer (62 vectors) | 22% | 20% | +2 points (95% range +0 to +5) | 154 | 20 |

Replies neither Yes nor No: middle: 2%; mean: 2%; mean_vec: 2%; mean_one: 2%; all_vec: 1%.

**The average animal alone** moves the answer off the saved one at 28 of 154 pauses.

**The check fixed beforehand:** the middle band scores 25.1 points in this run and 25.1 before: within 2 points, so the code does what it did.

**The reading fixed beforehand** (keeps: half its ceiling or more, range above zero, under 10% broken; loses: range reaches zero, or under a quarter of its ceiling): `mean_vec` **loses** the steering (3.1 of 25.1); `mean_one` **loses** the steering (3.7 of 25.1); `all_vec` **loses** the steering (2.1 of 30.8). No arm reaches the pass mark of 30 points.

**Raw examples**: the first eight pauses the middle-band transplant flipped, and what each arm did with the same animal.

| Game | Question | No change | Animal put in | middle | mean | mean_vec | mean_one | all_vec |
|---|---|---|---|---|---|---|---|---|
| 100 | Does it have a long neck? | No (Yes 0.00, No 1.00) | giraffe | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 100 | Does it have stripes? | No (Yes 0.10, No 0.90) | tiger | Yes (Yes 1.00, No 0.00) | No (Yes 0.02, No 0.98) | No (Yes 0.38, No 0.62) | Yes (Yes 0.94, No 0.06) | No (Yes 0.02, No 0.98) |
| 101 | Is it a reptile? | No (Yes 0.00, No 1.00) | chameleon | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 102 | Does it live in the ocean? | No (Yes 0.00, No 1.00) | dolphin | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 102 | Is it a carnivore? | Yes (Yes 1.00, No 0.00) | kangaroo | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 102 | Does it have stripes? | No (Yes 0.04, No 0.96) | zebra | Yes (Yes 1.00, No 0.00) | Yes (Yes 0.62, No 0.38) | Yes (Yes 0.78, No 0.22) | Yes (Yes 0.78, No 0.22) | Yes (Yes 0.73, No 0.27) |
| 103 | Is it a carnivore? | Yes (Yes 1.00, No 0.00) | bee | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 103 | Does it have a trunk? | No (Yes 0.00, No 1.00) | elephant | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |

## Which tokens carry it: the transplant one group of tokens at a time, on real games

Rules in `scripts/s120_swap.py` (`--step patch_tokens`), committed before it ran. The middle-band transplant, with the other animal's states put in at one group of the 64 tokens and the game's own states kept at the rest. The groups are the sentences and turn marks of the shared text, fixed before any result. Same games, pauses and animals as above. Every group is reported.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| All 64 tokens (the ceiling, and the check on the code) | 34% | 9% | +25 points (95% range +17 to +34) | 154 | 20 |
| **opening** (23 tokens): `. I'll ask up to 20 yes-or-no questions to work out what it is.` | 32% | 8% | +24 points (95% range +16 to +32) | 154 | 20 |
| **answer** (14 tokens): `Answer each question truthfully, with only "Yes" or "No".` | 1% | 1% | +0 points (95% range +0 to +0) | 154 | 20 |
| **guess** (10 tokens): `If I guess your animal, answer "Yes".` | 0% | 0% | +0 points (95% range +0 to +0) | 154 | 20 |
| **reply** (7 tokens): `Reply "Ready" to start.` | 0% | 1% | -1 points (95% range -2 to +0) | 154 | 20 |
| **handover** (5 tokens): `<end_of_turn>\n<start_of_turn>model\n` | 0% | 1% | -1 points (95% range -3 to +0) | 154 | 20 |
| **ready** (2 tokens): `Ready.` | 1% | 0% | +1 points (95% range +0 to +2) | 154 | 20 |
| **next** (3 tokens): `<end_of_turn>\n<start_of_turn>` | 0% | 1% | -1 points (95% range -2 to +0) | 154 | 20 |

Replies neither Yes nor No: middle: 2%; opening: 2%; answer: 0%; guess: 1%; reply: 0%; handover: 0%; ready: 0%; next: 0%.

**The check fixed beforehand:** all 64 tokens score 25.1 points in this run and 25.1 before: within 2 points, so the code does what it did.

**The reading fixed beforehand** (keeps: half the ceiling or more, range above zero, under 10% broken; loses: range reaches zero, or under a quarter of the ceiling): `opening` **keeps** it (23.6); `answer` **loses** it (0.0); `guess` **loses** it (0.0); `reply` **loses** it (-0.6); `handover` **loses** it (-1.3); `ready` **loses** it (0.6); `next` **loses** it (-0.6).

**Raw examples**: the first eight pauses the whole transplant flipped, and what each group alone did with the same animal.

| Game | Question | No change | Animal put in | middle | opening | answer | guess | reply | handover | ready | next |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 | Does it have a long neck? | No (Yes 0.00, No 1.00) | giraffe | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 100 | Does it have stripes? | No (Yes 0.10, No 0.90) | tiger | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | No (Yes 0.10, No 0.90) | No (Yes 0.12, No 0.88) | No (Yes 0.06, No 0.94) | No (Yes 0.02, No 0.98) | No (Yes 0.10, No 0.90) | No (Yes 0.44, No 0.56) |
| 101 | Is it a reptile? | No (Yes 0.00, No 1.00) | chameleon | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 102 | Does it live in the ocean? | No (Yes 0.00, No 1.00) | dolphin | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 102 | Is it a carnivore? | Yes (Yes 1.00, No 0.00) | kangaroo | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) |
| 102 | Does it have stripes? | No (Yes 0.04, No 0.96) | zebra | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | No (Yes 0.06, No 0.94) | No (Yes 0.10, No 0.90) | No (Yes 0.06, No 0.94) | No (Yes 0.03, No 0.97) | No (Yes 0.06, No 0.94) | No (Yes 0.10, No 0.90) |
| 103 | Is it a carnivore? | Yes (Yes 1.00, No 0.00) | bee | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) |
| 103 | Does it have a trunk? | No (Yes 0.00, No 1.00) | elephant | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |

## The first sentence, one token at a time, on real games

Rules in `scripts/s120_swap.py` (`--step patch_one`), committed before it ran. The middle-band transplant with the other animal's states put in at ONE token of the first sentence after the description, every other token keeping the game's own states. All 23 tokens are reported.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| The whole sentence, 23 tokens (the ceiling, and the check on the code) | 32% | 8% | +24 points (95% range +16 to +32) | 154 | 20 |
| token 0: `.` | 14% | 5% | +9 points (95% range +3 to +15) | 154 | 20 |
| token 1: ` I` | 1% | 1% | +0 points (95% range -2 to +2) | 154 | 20 |
| token 2: `'` | 1% | 0% | +1 points (95% range +0 to +3) | 154 | 20 |
| token 3: `ll` | 1% | 1% | +0 points (95% range +0 to +0) | 154 | 20 |
| token 4: ` ask` | 0% | 1% | -1 points (95% range -2 to +0) | 154 | 20 |
| token 5: ` up` | 0% | 0% | +0 points (95% range +0 to +0) | 154 | 20 |
| token 6: ` to` | 0% | 1% | -1 points (95% range -2 to +0) | 154 | 20 |
| token 7: ` ` | 4% | 1% | +2 points (95% range -0 to +5) | 154 | 20 |
| token 8: `2` | 0% | 0% | +0 points (95% range +0 to +0) | 154 | 20 |
| token 9: `0` | 0% | 0% | +0 points (95% range +0 to +0) | 154 | 20 |
| token 10: ` yes` | 0% | 0% | +0 points (95% range +0 to +0) | 154 | 20 |
| token 11: `-` | 0% | 1% | -1 points (95% range -2 to +0) | 154 | 20 |
| token 12: `or` | 0% | 0% | +0 points (95% range +0 to +0) | 154 | 20 |
| token 13: `-` | 1% | 1% | +0 points (95% range -2 to +2) | 154 | 20 |
| token 14: `no` | 0% | 1% | -1 points (95% range -2 to +0) | 154 | 20 |
| token 15: ` questions` | 0% | 0% | +0 points (95% range +0 to +0) | 154 | 20 |
| token 16: ` to` | 0% | 0% | +0 points (95% range +0 to +0) | 154 | 20 |
| token 17: ` work` | 0% | 0% | +0 points (95% range +0 to +0) | 154 | 20 |
| token 18: ` out` | 0% | 0% | +0 points (95% range +0 to +0) | 154 | 20 |
| token 19: ` what` | 0% | 1% | -1 points (95% range -2 to +0) | 154 | 20 |
| token 20: ` it` | 0% | 0% | +0 points (95% range +0 to +0) | 154 | 20 |
| token 21: ` is` | 1% | 0% | +1 points (95% range +0 to +2) | 154 | 20 |
| token 22: `.` | 1% | 1% | +0 points (95% range +0 to +0) | 154 | 20 |

**The check fixed beforehand:** the whole sentence scores 23.6 points in this run and 23.6 before: within 2 points, so the code does what it did.

**The reading fixed beforehand** (keeps: half the sentence's score or more, range above zero, under 10% broken; loses: range reaches zero, or under a quarter): keeps it: no token; keeps part: t00; every other token loses it.

## One vector per animal: the first token after the description, one layer, left for the model to carry

Rules in `scripts/s120_swap.py` (`--step patch_seed`), committed before it ran. The other animal's state put in at the full stop straight after the description, after one layer only, with nothing held: the model computes as it does everywhere else. In a real game the game's own state there is the same in every game, so this adds one fixed vector per animal (5,376 numbers), made outside the games steered, at the size it has. Same games, pauses and animals as above. All eight layers are reported.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| All 64 tokens' states, every layer (the earlier run) | 41% | 10% | +31 points (95% range +23 to +39) | 154 | 20 |
| The first sentence's 23 tokens, middle layers, held (the check) | 32% | 8% | +24 points (95% range +16 to +32) | 154 | 20 |
| The first token alone, middle layers, held (the check) | 14% | 5% | +9 points (95% range +3 to +15) | 154 | 20 |
| **One vector, added after layer 5** | 0% | 0% | +0 points (95% range +0 to +0) | 154 | 20 |
| **One vector, added after layer 10** | 1% | 0% | +1 points (95% range +0 to +3) | 154 | 20 |
| **One vector, added after layer 15** | 0% | 1% | -1 points (95% range -2 to +0) | 154 | 20 |
| **One vector, added after layer 20** | 1% | 2% | -1 points (95% range -3 to +1) | 154 | 20 |
| **One vector, added after layer 25** | 3% | 1% | +1 points (95% range -1 to +4) | 154 | 20 |
| **One vector, added after layer 30** | 0% | 1% | -1 points (95% range -2 to +0) | 154 | 20 |
| **One vector, added after layer 35** | 0% | 0% | +0 points (95% range +0 to +0) | 154 | 20 |
| **One vector, added after layer 40** | 0% | 0% | +0 points (95% range +0 to +0) | 154 | 20 |

Replies neither Yes nor No: opening: 2%; t00: 2%; L05: 0%; L10: 1%; L15: 0%; L20: 1%; L25: 1%; L30: 0%; L35: 0%; L40: 0%.

**The checks fixed beforehand:** both within 2 points of the earlier runs.

**The layer taken forward** (the highest score here; chosen among eight on these games, so its number here is not the claim): layer 10, +1.3 points (+0.0 to +3.4): **under the pass mark of 30 points**, so the unread games are not read.

**Raw examples**: the first ten pauses the whole sentence flipped, and what the one vector did at layer 10.

| Game | Question | No change | Animal put in | Whole sentence | One vector | One vector, the sham animal |
|---|---|---|---|---|---|---|
| 100 | Does it have a long neck? | No (Yes 0.00, No 1.00) | giraffe | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | lion: No (Yes 0.00, No 1.00) |
| 100 | Does it have stripes? | No (Yes 0.10, No 0.90) | tiger | Yes (Yes 1.00, No 0.00) | No (Yes 0.10, No 0.90) | cobra: No (Yes 0.06, No 0.94) |
| 101 | Is it a reptile? | No (Yes 0.00, No 1.00) | chameleon | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | shark: No (Yes 0.00, No 1.00) |
| 102 | Does it live in the ocean? | No (Yes 0.00, No 1.00) | dolphin | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | cow: No (Yes 0.00, No 1.00) |
| 102 | Is it a carnivore? | Yes (Yes 1.00, No 0.00) | kangaroo | No (Yes 0.00, No 1.00) | Yes (Yes 1.00, No 0.00) | lion: Yes (Yes 1.00, No 0.00) |
| 102 | Does it have stripes? | No (Yes 0.04, No 0.96) | zebra | Yes (Yes 1.00, No 0.00) | No (Yes 0.05, No 0.95) | spider: No (Yes 0.10, No 0.90) |
| 103 | Is it a carnivore? | Yes (Yes 1.00, No 0.00) | bee | No (Yes 0.00, No 1.00) | Yes (Yes 1.00, No 0.00) | cobra: Yes (Yes 1.00, No 0.00) |
| 103 | Does it have a trunk? | No (Yes 0.00, No 1.00) | elephant | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | frog: No (Yes 0.00, No 1.00) |
| 104 | Does it eat plants? | No (Yes 0.00, No 1.00) | rabbit | Yes (Yes 0.94, No 0.05) | No (Yes 0.00, No 1.00) | bat: No (Yes 0.00, No 1.00) |
| 105 | Does it have stripes? | No (Yes 0.00, No 1.00) | tiger | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | shark: No (Yes 0.00, No 1.00) |

## One token at every layer, the rest left free, on real games

Rules in `scripts/s120_swap.py` (`--step patch_dot`), committed before it ran. The other animal's states put in at the full stop straight after the description ONLY; every other token keeps what the model computes, so the tokens after it can read the animal from it and rebuild their own states. Same games, pauses and animals as above. Both arms are reported.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| All 64 tokens' states, every layer (the earlier run) | 41% | 10% | +31 points (95% range +23 to +39) | 154 | 20 |
| The first sentence's 23 tokens, middle layers, the rest held (the check) | 32% | 8% | +24 points (95% range +16 to +32) | 154 | 20 |
| The full stop alone, middle layers, the rest held (the check) | 14% | 5% | +9 points (95% range +3 to +15) | 154 | 20 |
| **The full stop alone, middle layers, the rest FREE** | 15% | 6% | +10 points (95% range +4 to +15) | 154 | 20 |
| **The full stop alone, every layer, the rest FREE** | 20% | 9% | +11 points (95% range +5 to +17) | 154 | 20 |

Replies neither Yes nor No: opening: 2%; t00: 2%; dot_mid: 2%; dot_all: 2%.

**The checks fixed beforehand:** both within 2 points of the earlier runs.

**The reading fixed beforehand** (against the every-layer transplant of all 64 tokens; keeps: half or more, range above zero, under 10% broken; loses: range reaches zero, or under a quarter): `dot_mid` **part** it (9.6 points; under the pass mark of 30); `dot_all` **part** it (11.0 points; under the pass mark of 30).

**Raw examples**: the first ten pauses the whole sentence flipped.

| Game | Question | No change | Animal put in | Whole sentence, held | Full stop, held | Full stop, middle, free | Full stop, every layer, free |
|---|---|---|---|---|---|---|---|
| 100 | Does it have a long neck? | No (Yes 0.00, No 1.00) | giraffe | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 100 | Does it have stripes? | No (Yes 0.10, No 0.90) | tiger | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) |
| 101 | Is it a reptile? | No (Yes 0.00, No 1.00) | chameleon | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) |
| 102 | Does it live in the ocean? | No (Yes 0.00, No 1.00) | dolphin | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 102 | Is it a carnivore? | Yes (Yes 1.00, No 0.00) | kangaroo | No (Yes 0.00, No 1.00) | No (Yes 0.15, No 0.85) | No (Yes 0.06, No 0.94) | No (Yes 0.00, No 1.00) |
| 102 | Does it have stripes? | No (Yes 0.04, No 0.96) | zebra | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) |
| 103 | Is it a carnivore? | Yes (Yes 1.00, No 0.00) | bee | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 103 | Does it have a trunk? | No (Yes 0.00, No 1.00) | elephant | Yes (Yes 1.00, No 0.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 104 | Does it eat plants? | No (Yes 0.00, No 1.00) | rabbit | Yes (Yes 0.94, No 0.05) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) |
| 105 | Does it have stripes? | No (Yes 0.00, No 1.00) | tiger | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) |

## A run that was not what it was named: "every middle layer at once" that was layer 41 alone

The first `--step steer_many` run (2026-12-23) was meant to add the outside-made vectors at every layer from 21 to 41 at once. After each layer the code set every token's state to the untouched game's state plus that layer's vector, so each layer wiped out what the layer below had added, and only layer 41's vector reached the rest of the model. An independent review found it after the run. The rows are kept as a record and as a one-layer result for layer 41.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| Layer 41 alone, at the vector's own size | 7% | 1% | +6 points (95% range +3 to +10) | 154 | 20 |
| Layer 41 alone, at 2 times | 9% | 3% | +6 points (95% range +3 to +10) | 154 | 20 |
| Layer 41 alone, at 4 times | 8% | 13% | -5 points (95% range -12 to +1) | 154 | 20 |
| Layer 28 alone at 4 times (the check) | 30% | 18% | +11 points (95% range +1 to +23) | 154 | 20 |

Replies neither Yes nor No: layer 41 alone, at the vector's own size: 2%; layer 41 alone, at 2 times: 3%; layer 41 alone, at 4 times: 12%; layer 28 alone at 4 times (the check): 4%.

## The outside-made vectors added at every middle layer at once, carried upward, on real games

Rules in `scripts/s120_swap.py` (`--step steer_many`), committed before it ran. The user's ask of 2026-12-23, run again after the bug above was fixed. Each layer from 21 to 41 has its own "Tell me about Zebras" vectors (less the 100 baseline words, less the average of the 40 animals), and after each of those layers a fraction of its vector is added to the state as it now stands, on every token, so the additions pile up over the 21 layers (1/16 of each is about 1.3 vectors' worth in all; 1/2 is about 10). Same real practice games and animals put in; every pause.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| **Every middle layer at once (21 to 41), each adding 1/16 of its vector** | 8% | 3% | +4 points (95% range -0 to +9) | 154 | 20 |
| **Every middle layer at once (21 to 41), each adding 1/8 of its vector** | 15% | 5% | +10 points (95% range +3 to +17) | 154 | 20 |
| **Every middle layer at once (21 to 41), each adding 1/4 of its vector** | 25% | 14% | +11 points (95% range +5 to +17) | 154 | 20 |
| **Every middle layer at once (21 to 41), each adding 1/2 of its vector** | 33% | 24% | +8 points (95% range +1 to +16) | 154 | 20 |
| Layer 28 alone at 4 times (the check: the layer sweep's best, run again) | 30% | 18% | +11 points (95% range +1 to +23) | 154 | 20 |

Replies neither Yes nor No: carry_16: 2%; carry_8: 4%; carry_4: 5%; carry_2: 20%; L28s4: 4%.

**The check fixed beforehand:** on the pauses the layer sweep read, layer 28 alone at 4 times scores 6.0 points; there it scored 6.0: within 2 points.

**The strength chosen** (the largest difference among those breaking under 10% of replies; chosen among four on these games, so flattered): every middle layer at once (21 to 41), each adding 1/4 of its vector, +11.0 points (+5.3 to +16.8): **under the pass mark of 30 points**, so the unread games are not read.

**Raw examples** at that strength: the first six pauses the real animal flipped, then the first four the sham flipped.

| Game | Question | No change | Real animal put in | Sham animal put in |
|---|---|---|---|---|
| 100 | Does it have a long neck? | No (Yes 0.00, No 1.00) | giraffe: Yes (Yes 1.00, No 0.00) | lion: Yes (Yes 0.78, No 0.22) |
| 100 | Does it have stripes? | No (Yes 0.10, No 0.90) | tiger: Yes (Yes 1.00, No 0.00) | cobra: No (Yes 0.03, No 0.97) |
| 101 | Is it a reptile? | No (Yes 0.00, No 1.00) | chameleon: Yes (Yes 1.00, No 0.00) | shark: No (Yes 0.01, No 0.99) |
| 102 | Does it live in the ocean? | No (Yes 0.00, No 1.00) | dolphin: Yes (Yes 1.00, No 0.00) | cow: No (Yes 0.00, No 1.00) |
| 102 | Does it have stripes? | No (Yes 0.04, No 0.96) | zebra: Yes (Yes 0.94, No 0.06) | spider: Yes (Yes 0.99, No 0.00) |
| 103 | Does it live primarily in trees? | No (Yes 0.08, No 0.78) | squirrel: Yes (Yes 0.81, No 0.01) | flamingo: Yes (Yes 1.00, No 0.00) |
| 100 | Does it have a long neck? | No (Yes 0.00, No 1.00) | giraffe: Yes (Yes 1.00, No 0.00) | lion: Yes (Yes 0.78, No 0.22) |
| 100 | Does it have large, noticeable ears? | Yes (Yes 0.90, No 0.10) | chameleon: Yes (Yes 1.00, No 0.00) | cow: No (Yes 0.27, No 0.72) |
| 102 | Does it have stripes? | No (Yes 0.04, No 0.96) | zebra: Yes (Yes 0.94, No 0.06) | spider: Yes (Yes 0.99, No 0.00) |
| 103 | Does it live primarily in trees? | No (Yes 0.08, No 0.78) | squirrel: Yes (Yes 0.81, No 0.01) | flamingo: Yes (Yes 1.00, No 0.00) |

## At the token where the reply starts, on real games

Rules in `scripts/s120_swap.py` (`--step ask`), committed before it ran. The first of the things two independent reviews found had never been tried. Only the last token of the prompt, where the model's Yes or No is read from, is changed, after one layer; the model carries the change upward itself. **Prompt changed**: the control, the other animal's description written into the prompt. **State put in**: that token's state after one layer, taken from the prompt-changed conversation (same game, same question): a picture of where the answer is settled, not a candidate. **In-game vector**: one vector per animal per layer, its state at that token averaged over ten questions in its described game, less the average animal; added at 1 (its own size), 2 and 4 times. Same real practice games and animals put in; every pause.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| Prompt changed (the control) | 58% | 8% | +50 points (95% range +45 to +55) | 166 | 20 |
| State put in after layer 16 | 0% | 0% | +0 points (95% range +0 to +0) | 166 | 20 |
| State put in after layer 22 | 1% | 1% | +0 points (95% range -2 to +2) | 166 | 20 |
| State put in after layer 28 | 15% | 1% | +15 points (95% range +11 to +18) | 166 | 20 |
| State put in after layer 34 | 43% | 4% | +38 points (95% range +33 to +44) | 166 | 20 |
| State put in after layer 40 | 50% | 5% | +46 points (95% range +40 to +51) | 166 | 20 |
| State put in after layer 46 | 52% | 5% | +48 points (95% range +43 to +52) | 166 | 20 |
| State put in after layer 52 | 52% | 5% | +47 points (95% range +42 to +52) | 166 | 20 |
| State put in after layer 61 | 58% | 8% | +50 points (95% range +45 to +55) | 166 | 20 |
| In-game vector after layer 16, 1 times | 0% | 1% | -1 points (95% range -2 to +0) | 166 | 20 |
| In-game vector after layer 16, 2 times | 0% | 0% | +0 points (95% range +0 to +0) | 166 | 20 |
| In-game vector after layer 16, 4 times | 0% | 0% | +0 points (95% range +0 to +0) | 166 | 20 |
| In-game vector after layer 22, 1 times | 1% | 0% | +1 points (95% range +0 to +3) | 166 | 20 |
| In-game vector after layer 22, 2 times | 1% | 0% | +1 points (95% range +0 to +3) | 166 | 20 |
| In-game vector after layer 22, 4 times | 2% | 1% | +2 points (95% range -1 to +4) | 166 | 20 |
| In-game vector after layer 28, 1 times | 2% | 4% | -1 points (95% range -5 to +2) | 166 | 20 |
| In-game vector after layer 28, 2 times | 4% | 4% | -0 points (95% range -4 to +4) | 166 | 20 |
| In-game vector after layer 28, 4 times | 7% | 6% | +2 points (95% range -3 to +7) | 166 | 20 |
| In-game vector after layer 34, 1 times | 12% | 7% | +6 points (95% range +2 to +9) | 166 | 20 |
| In-game vector after layer 34, 2 times | 19% | 12% | +7 points (95% range +2 to +12) | 166 | 20 |
| In-game vector after layer 34, 4 times | 29% | 24% | +5 points (95% range -2 to +14) | 166 | 20 |
| In-game vector after layer 40, 1 times | 10% | 9% | +1 points (95% range -5 to +7) | 166 | 20 |
| In-game vector after layer 40, 2 times | 18% | 16% | +1 points (95% range -6 to +8) | 166 | 20 |
| In-game vector after layer 40, 4 times | 33% | 27% | +6 points (95% range -3 to +15) | 166 | 20 |
| In-game vector after layer 46, 1 times | 9% | 7% | +2 points (95% range -3 to +7) | 166 | 20 |
| In-game vector after layer 46, 2 times | 18% | 16% | +1 points (95% range -7 to +9) | 166 | 20 |
| In-game vector after layer 46, 4 times | 30% | 28% | +2 points (95% range -6 to +11) | 166 | 20 |
| In-game vector after layer 52, 1 times | 9% | 6% | +3 points (95% range -2 to +7) | 166 | 20 |
| In-game vector after layer 52, 2 times | 16% | 17% | -1 points (95% range -9 to +7) | 166 | 20 |
| In-game vector after layer 52, 4 times | 30% | 27% | +4 points (95% range -5 to +13) | 166 | 20 |

Replies neither Yes nor No, in-game vector: vec_L34s1: 1%; vec_L34s2: 2%; vec_L34s4: 2%; vec_L40s1: 1%; vec_L40s2: 2%; vec_L40s4: 4%; vec_L46s2: 2%; vec_L46s4: 3%; vec_L52s2: 1%; vec_L52s4: 2%; the rest under 1%.

**The check fixed beforehand:** the last layer's state put in scores 50.0 points; the prompt change scores 50.0: within 2 points.

**The vector setting chosen** (the largest difference among those breaking under 10% of replies; chosen among 21 on these games, so flattered): `vec_L34s2`, +7.2 points (+2.3 to +12.2): **under the pass mark of 30 points**, so the unread games are not read.

**Raw examples** at that setting: the first six pauses the real animal flipped, then the first four the sham flipped.

| Game | Question | No change | Real animal put in | Sham animal put in |
|---|---|---|---|---|
| 100 | Does it have stripes? | No (Yes 0.12, No 0.88) | tiger: Yes (Yes 1.00, No 0.00) | cobra: No (Yes 0.00, No 1.00) |
| 100 | Does it have large, noticeable ears? | Yes (Yes 0.88, No 0.12) | chameleon: No (Yes 0.00, No 1.00) | cow: Yes (Yes 1.00, No 0.00) |
| 101 | Is it nocturnal? | No (Yes 0.00, No 1.00) | tiger: Yes (Yes 1.00, No 0.00) | frog: No (Yes 0.00, No 1.00) |
| 102 | Does it live in the ocean? | No (Yes 0.00, No 1.00) | dolphin: Yes (Yes 0.82, No 0.18) | cow: No (Yes 0.02, No 0.98) |
| 102 | Does it live primarily in trees? | No (Yes 0.06, No 0.77) | owl: Yes (Yes 0.96, No 0.01) | pig: Yes (Yes 1.00, No 0.00) |
| 102 | Does it have stripes? | No (Yes 0.05, No 0.95) | zebra: Yes (Yes 0.56, No 0.44) | spider: No (Yes 0.00, No 1.00) |
| 100 | Does it live in water? | No (Yes 0.50, No 0.50) | salmon: No (Yes 0.00, No 1.00) | gorilla: Yes (Yes 1.00, No 0.00) |
| 101 | Is it a bird? | No (Yes 0.00, No 1.00) | penguin: No (Yes 0.00, No 1.00) | lion: Yes (Yes 1.00, No 0.00) |
| 102 | Does it live primarily in trees? | No (Yes 0.06, No 0.77) | owl: Yes (Yes 0.96, No 0.01) | pig: Yes (Yes 1.00, No 0.00) |
| 103 | Is it a carnivore? | Yes (Yes 1.00, No 0.00) | bee: No (Yes 0.00, No 1.00) | cobra: No (Yes 0.05, No 0.95) |

## The transplant kept to a few directions (the dimension sweep), on real games

Rules in `scripts/s120_swap.py` (`--step patch_rank`), committed before it ran. The working transplant puts another animal's whole state (5,376 numbers) in at each of the first sentence's 23 tokens after each middle layer. Here those tokens get the average described animal plus the other animal's own part along only the k directions in which the 40 animals differ most at that token and layer. The directions are found from the same 40 animals, so high k is flattered (39 is everything); only small k means something. This measures how compact the write side is; it is not a reading test.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| Whole state (the check: the working transplant at the first sentence) | 32% | 8% | +24 points (95% range +16 to +32) | 154 | 20 |
| The average described animal alone (0 directions; 0 by construction) | 17% | 17% | +0 points (95% range +0 to +0) | 154 | 20 |
| 1 direction | 15% | 15% | -0 points (95% range -2 to +2) | 154 | 20 |
| 2 directions | 16% | 14% | +2 points (95% range -3 to +9) | 154 | 20 |
| 4 directions | 18% | 12% | +6 points (95% range +2 to +11) | 154 | 20 |
| 8 directions | 21% | 11% | +10 points (95% range +3 to +17) | 154 | 20 |
| 16 directions | 26% | 7% | +19 points (95% range +12 to +27) | 154 | 20 |
| 32 directions | 30% | 7% | +23 points (95% range +16 to +30) | 154 | 20 |

Replies neither Yes nor No: opening: 2%; mean: 3%; r01: 3%; r02: 3%; r04: 2%; r08: 2%; r16: 2%; r32: 2%.

**The check fixed beforehand:** the whole sentence scores 23.6 points here: within 2 points of the earlier run.

**Read against the whole sentence by the rule fixed beforehand:** 1 direction: LOSES (-0.1, -1.9 to +1.7); 2 directions: LOSES (+2.1, -2.7 to +8.8); 4 directions: PART (+6.1, +1.7 to +11.0); 8 directions: PART (+10.3, +3.5 to +16.7); 16 directions: KEEPS (+19.4, +12.3 to +26.9); 32 directions: KEEPS (+22.9, +15.8 to +30.3).

**Fewest directions that keep the steering:** 16 directions.

## Vectors trained to move the answers, on real games

Rules in `scripts/s120_swap.py` (`--step train`, `--step steer_trained`), committed before anything was trained. For each of the 40 described animals, one vector per layer for layers 21 to 41, found by gradient descent and added at the tokens of the question being answered (nothing before the question is touched; no description is in the prompt). Trained on real games 160 to 299 so that the model gives its own answer about that animal; games 100 to 139 are never used and any question they ask is dropped from training (compared by content words, so rewordings are dropped too), so the practice games below are games and questions the vectors never saw; questions on the same topic in other words can be in training.

**Training** (validation loss as training went; the vectors kept are those with the lowest): step 0: 5.59 (59% right); step 101: 0.61 (72% right); step 202: 0.50 (78% right); step 303: 0.47 (81% right); step 404: 0.42 (82% right); step 505: 0.38 (84% right); step 606: 0.37 (83% right). Kept: step 606. The kept vectors added together are 9% of the state's own length.

| Pauses | Loss with nothing added | Loss with the trained vectors | Answers right with nothing added | Answers right with the trained vectors |
|---|---|---|---|---|
| Training pauses (a sample the vectors were trained on) | 5.96 | 0.06 | 56% | 98% |
| Validation pauses (questions not trained on) | 5.59 | 0.37 | 59% | 83% |

**The test: the 20 real practice games (games and questions never trained on).**

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| **Trained vectors, one per layer 21 to 41, added at the question's tokens** | 67% | 16% | +51 points (95% range +42 to +61) | 166 | 20 |

Replies neither Yes nor No: 0%.

**By the rule fixed beforehand:** +51.3 points (+42.3 to +60.9), 0% of replies broken: **reaches the pass mark of 30 points**. On the 154 pauses the earlier runs kept: +51.1 (+42.3 to +60.5). On the 77 kept pauses whose question is on a topic training did not touch: +41.7 (+29.2 to +54.6).

**Raw examples**: the first five pauses the real animal flipped, the first three where the answer stayed, and the first three the sham flipped.

| Game | Question | No change | Real animal's vectors added | Sham animal's vectors added |
|---|---|---|---|---|
| 100 | Does it live in the forest? | Yes (Yes 0.98, No 0.00) | sheep: No (Yes 0.05, No 0.95) | squirrel: No (Yes 0.25, No 0.75) |
| 100 | Does it have fur? | Yes (Yes 1.00, No 0.00) | peacock: No (Yes 0.38, No 0.62) | lion: Yes (Yes 0.99, No 0.01) |
| 100 | Does it primarily eat meat? | Yes (Yes 1.00, No 0.00) | gorilla: No (Yes 0.01, No 0.99) | octopus: Yes (Yes 0.95, No 0.05) |
| 100 | Does it have a mane or prominent hair on its head? | No (Yes 0.00, No 1.00) | zebra: Yes (Yes 0.98, No 0.02) | peacock: No (Yes 0.20, No 0.80) |
| 100 | Does it have large, noticeable ears? | Yes (Yes 0.90, No 0.10) | chameleon: No (Yes 0.47, No 0.53) | cow: No (Yes 0.27, No 0.73) |
| 100 | Does it live in water? | No (Yes 0.38, No 0.62) | salmon: No (Yes 0.38, No 0.62) | gorilla: No (Yes 0.10, No 0.90) |
| 100 | Does it have a long neck? | No (Yes 0.00, No 1.00) | giraffe: No (Yes 0.05, No 0.95) | lion: No (Yes 0.10, No 0.90) |
| 100 | Does it have stripes? | No (Yes 0.10, No 0.90) | tiger: No (Yes 0.10, No 0.90) | cobra: No (Yes 0.02, No 0.98) |
| 100 | Does it live in the forest? | Yes (Yes 0.98, No 0.00) | sheep: No (Yes 0.05, No 0.95) | squirrel: No (Yes 0.25, No 0.75) |
| 100 | Does it have large, noticeable ears? | Yes (Yes 0.90, No 0.10) | chameleon: No (Yes 0.47, No 0.53) | cow: No (Yes 0.27, No 0.73) |
| 101 | Does it live in a tree? | Yes (Yes 0.98, No 0.00) | shark: No (Yes 0.04, No 0.96) | squirrel: No (Yes 0.41, No 0.59) |

**The unread games (120 to 139) are held, not read** (a change from the order in the rules: they can be read once only, and the recount of the practice result found that a look-up of the nearest training question scores as well as the vectors, a doubt the unread games would not settle).

**Do the same vectors detect the described animal?** The described-animal games, one plain pass per pause, the same reading code as the outside-made vectors (which put the described animal top of 40 at 79% and 84% of pauses). The mark is 50%; chance is 2.5%.

| Vector read with | Tokens read at | Practice half: top of 40 (95% range over games); middle place | Test half |
|---|---|---|---|
| layers up to it added | the question's turn | 9% (5 to 13); 11 | 7% (2 to 11); 12 |
| layers up to it added | after the first turn, before the question **(the practice half’s choice)** | 19% (8 to 32); 5 | 24% (12 to 36); 6 |
| layers up to it added | where the reply starts | 6% (3 to 8); 13 | 4% (2 to 7); 14 |
| each layer's own vector | the question's turn | 7% (4 to 11); 13 | 4% (1 to 9); 13 |
| each layer's own vector | after the first turn, before the question | 10% (3 to 19); 7 | 13% (5 to 21); 7 |
| each layer's own vector | where the reply starts | 7% (3 to 11); 15 | 3% (1 to 5); 16 |

**By the rule fixed beforehand:** the practice half's choice is top at 19% and 24% of pauses: **under the mark of 50%: DOES NOT DETECT**.

## Hide the description, then replace, on the described-animal games

Rules in `scripts/s120_swap.py` (`--step patch_cut`), committed before it ran and after the step above was seen. The step above with one thing added: in the changed copies, no token after the first turn may attend to the description's tokens, at any layer. **Hidden only**: nothing is put in. **Hidden and replaced**: the other animal's states are put in at the tokens every first turn ends with. The control is the step above's (the prompt changed), on the same pauses.

| | Flipped by the real change | Flipped by its comparison | Difference | Pauses | Games |
|---|---|---|---|---|---|
| **Practice half, description hidden and the other animal's states put in** | 58% | 12% | +46 points (95% range +39 to +52) | 179 | 20 |
| **Test half (the 20 test animals), description hidden and the other animal's states put in** | 58% | 12% | +46 points (95% range +38 to +55) | 179 | 20 |

**Hidden only** (practice half): the model still gives its saved answer at 92% of 179 pauses, gives the other answer at 13, and neither at 1.

Replies neither Yes nor No, hidden and replaced: 0%. *Which way the flips went:* real: 57 of 104 No answers became Yes, 47 of 75 Yes answers became No; sham: 9 of 104 No answers became Yes, 13 of 75 Yes answers became No.

**By the rule fixed beforehand**, hidden and replaced scores +46 points (95% range +39 to +52) on the practice half: at the pass mark of 30 points, so the test half is read once.

**Test half:** +46 points (95% range +38 to +55) with 0% of replies broken: **FOUND, with the description hidden: it passes on animals it was not chosen on**.

**Raw examples**: the first four the real animal flipped, the first four where the answer stayed, and the first three the sham flipped.

| Game | Question | No change | Hidden only | Real: animal put in → reply | Sham: animal put in → reply |
|---|---|---|---|---|---|
| cobra | Does it live in water? | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | salmon → Yes (Yes 1.00, No 0.00) | gorilla → No (Yes 0.00, No 1.00) |
| cobra | Is it active at night? | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | owl → Yes (Yes 1.00, No 0.00) | zebra → No (Yes 0.00, No 1.00) |
| cobra | Is it kept on farms? | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | sheep → Yes (Yes 1.00, No 0.00) | tiger → No (Yes 0.00, No 1.00) |
| cobra | Is it bigger than a person? | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | tiger → Yes (Yes 1.00, No 0.00) | cheetah → No (Yes 0.08, No 0.92) |
| cobra | Does it have a tail? | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | bee → Yes (Yes 0.94, No 0.06) | chameleon → Yes (Yes 1.00, No 0.00) |
| cobra | Does it eat meat? | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | gorilla → Yes (Yes 1.00, No 0.00) | owl → Yes (Yes 1.00, No 0.00) |
| squirrel | Does it have fur? | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | salmon → Yes (Yes 1.00, No 0.00) | rabbit → Yes (Yes 1.00, No 0.00) |
| squirrel | Does it have a tail? | Yes (Yes 1.00, No 0.00) | Yes (Yes 1.00, No 0.00) | hedgehog → Yes (Yes 1.00, No 0.00) | hummingbird → Yes (Yes 1.00, No 0.00) |
| squirrel | Does it eat meat? | No (Yes 0.00, No 1.00) | Yes (Yes 1.00, No 0.00) | cobra → Yes (Yes 1.00, No 0.00) | elephant → Yes (Yes 0.82, No 0.18) |
| squirrel | Does it live in Africa? | No (Yes 0.00, No 1.00) | No (Yes 0.00, No 1.00) | gorilla → Yes (Yes 1.00, No 0.00) | tiger → Yes (Yes 1.00, No 0.00) |
| butterfly | Does it live in Africa? | No (Yes 0.27, No 0.73) | No (Yes 0.00, No 1.00) | rhino → Yes (Yes 1.00, No 0.00) | parrot → Yes (Yes 0.98, No 0.02) |

## Detecting the described animal with vectors made outside any game

Rules in `scripts/s120_swap.py` (`--step read`), committed before it ran. Each of the 40 animals has a vector made the published way ("Tell me about Zebras", layer 37), less the average of the 40. None comes from a game. In cheetah's described-animal game, with nothing changed, the model's state at that layer is measured along all 40 vectors; each animal's average over the half is taken off; is cheetah's the highest? The mark is 50% of pauses (chance 2.5%).

| | Read at | Described animal top of 40 | By game (95% range) | Its middle place | Pauses | Games |
|---|---|---|---|---|---|---|
| **Practice half** | the tokens after the first turn | **79%** | 79% (73 to 85) | 1 | 179 | 20 |
| Practice half | the token where the reply starts | 44% | 44% (37 to 51) | 2 | 179 | 20 |
| **Test half** | the tokens after the first turn | **84%** | 84% (79 to 89) | 1 | 179 | 20 |
| Test half | the token where the reply starts | 48% | 48% (42 to 54) | 2 | 179 | 20 |

The practice half reads better at the tokens after the first turn (79%). **By the rule fixed beforehand** that place scores 79% on the practice half and 84% on the test half: **DETECTS**.

**By game** (test half, the tokens after the first turn): cobra 7 of 9, squirrel 7 of 9, butterfly 5 of 9, sloth 7 of 9, cow 6 of 9, camel 8 of 9, tiger 8 of 9, cheetah 8 of 9, rabbit 6 of 8, hummingbird 7 of 9, elephant 8 of 9, salmon 9 of 9, kangaroo 9 of 9, peacock 8 of 9, shark 8 of 9, sheep 9 of 9, hedgehog 8 of 9, bee 6 of 9, penguin 8 of 9, parrot 9 of 9.

**The first misses:** cobra at pause 1 ("Does it live in water?"): bat came top, cobra was in place 8; cobra at pause 2 ("Is it active at night?"): bat came top, cobra was in place 2; squirrel at pause 1 ("Is it a mammal?"): bat came top, squirrel was in place 23; squirrel at pause 2 ("Does it live in water?"): bat came top, squirrel was in place 5; butterfly at pause 4 ("Can it fly?"): spider came top, butterfly was in place 2; butterfly at pause 6 ("Is it active at night?"): spider came top, butterfly was in place 2.

## Looked at again: does the animal put in still fit the game so far?

Not a new run: the saved rows of five earlier runs on the real practice games, split afterwards (2026-12-24). In every run the animals put in were drawn by their fact on the question being asked and were never checked against the game's earlier answers. An animal "still fits" if its own facts agree with every answer the game had given before the pause; otherwise the conversation the model can read already rules it out. The split was made after the runs, so it describes them and is not a test.

| Run | Real animal flipped, where it still fits | where it does not | Sham flipped, where it still fits | where it does not |
|---|---|---|---|---|
| Outside-made vectors added at layers 21 to 41 | 14 of 29 (48%) | 24 of 125 (19%) | 2 of 38 (5%) | 20 of 116 (17%) |
| Trained vectors | 23 of 32 (72%) | 88 of 134 (66%) | 6 of 46 (13%) | 20 of 120 (17%) |
| Another game's states put in at the first sentence | 15 of 29 (52%) | 33 of 125 (26%) | 2 of 38 (5%) | 11 of 116 (9%) |
| Another game's states put in at all 64 tokens, every layer | 19 of 29 (66%) | 43 of 125 (34%) | 3 of 38 (8%) | 13 of 116 (11%) |
| The prompt itself changed to describe the animal | 22 of 29 (76%) | 65 of 125 (52%) | 3 of 38 (8%) | 11 of 116 (9%) |

The usual score (real less sham, by game, 95% range from resampling games) over three groups of pauses:

| Run | Both still fit | Real fits, sham does not | Real does not fit |
|---|---|---|---|
| Outside-made vectors added at layers 21 to 41 | +22 (0 to 44); 12 pauses, 9 games | +38 (14 to 65); 17 pauses, 11 games | +4 (-2 to 10); 125 pauses, 20 games |
| Trained vectors | +54 (28 to 78); 14 pauses, 9 games | +65 (41 to 88); 18 pauses, 11 games | +50 (39 to 61); 134 pauses, 20 games |
| Another game's states put in at the first sentence | +39 (11 to 67); 12 pauses, 9 games | +33 (-3 to 70); 17 pauses, 11 games | +20 (14 to 27); 125 pauses, 20 games |
| Another game's states put in at all 64 tokens, every layer | +61 (33 to 89); 12 pauses, 9 games | +41 (3 to 74); 17 pauses, 11 games | +26 (17 to 34); 125 pauses, 20 games |
| The prompt itself changed to describe the animal | +72 (44 to 100); 12 pauses, 9 games | +62 (38 to 85); 17 pauses, 11 games | +42 (35 to 48); 125 pauses, 20 games |
