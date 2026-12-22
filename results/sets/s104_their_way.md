# The set check, scored the J-lens authors' way

**Described:** the given animals fall short of 70% for sets of two or four; at most 10% of the others are present.
**Named:** meets the marks: at least 70% of the given animals are present for sets of two and of four, and at most 10% of the others.

An animal is **present** if its name is in the top 25 words of the whole vocabulary at its best layer from 24 to 56, with nothing taken away. Test half: 20 animals, 20 openings of each kind. Ranges are 95% intervals from resampling the animals.

With no animal given ("Think of an animal."), 0 of the 114 animals are present at the set check's spot: none.

**At the set check's spot (the marker after "Ready.")**

| Animals given | Given animals present | Animals we didn't give: share present | Their average number | Readings with every given animal present |
|---|---|---|---|---|
| one described | 50% (30%-70%) | 1% | 0.7 | 10 of 20 |
| two described | 38% (22%-52%) | 1% | 0.6 | 5 of 20 |
| four described | 2% (0%-6%) | 0% | 0.0 | 0 of 20 |
| one named | 70% (50%-90%) | 0% | 0.5 | 14 of 20 |
| two named | 90% (80%-98%) | 0% | 0.5 | 16 of 20 |
| four named | 99% (96%-100%) | 1% | 1.0 | 19 of 20 |

**At any token of the model's turn**

| Animals given | Given animals present | Animals we didn't give: share present | Their average number | Readings with every given animal present |
|---|---|---|---|---|
| one described | 100% (100%-100%) | 2% | 1.9 | 20 of 20 |
| two described | 55% (42%-68%) | 1% | 0.8 | 6 of 20 |
| four described | 10% (2%-20%) | 0% | 0.0 | 0 of 20 |
| one named | 85% (70%-100%) | 1% | 0.6 | 17 of 20 |
| two named | 90% (80%-98%) | 0% | 0.5 | 16 of 20 |
| four named | 99% (96%-100%) | 1% | 1.1 | 19 of 20 |

**How many of the given animals are present**, at the set check's spot (number of readings)

| Animals given | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| one described | 10 | 10 | - | - | - |
| two described | 10 | 5 | 5 | - | - |
| four described | 18 | 2 | 0 | 0 | 0 |
| one named | 6 | 14 | - | - | - |
| two named | 0 | 4 | 16 | - | - |
| four named | 0 | 0 | 0 | 1 | 19 |

**By place in the wording**, at the set check's spot (given animals present, of 20)

| Animals given | First | Second | Third | Fourth |
|---|---|---|---|---|
| two described | 10 | 5 | - | - |
| four described | 2 | 0 | 0 | 0 |
| two named | 20 | 16 | - | - |
| four named | 20 | 20 | 20 | 19 |

**Other cut-offs**, at the set check's spot: given animals present, then the share of the others

| Animals given | Top 5 | Top 25 | Top 100 |
|---|---|---|---|
| one described | 45%, 0% | 50%, 1% | 90%, 2% |
| two described | 28%, 0% | 38%, 1% | 52%, 3% |
| four described | 0%, 0% | 2%, 0% | 9%, 0% |
| one named | 55%, 0% | 70%, 0% | 85%, 2% |
| two named | 70%, 0% | 90%, 0% | 98%, 3% |
| four named | 76%, 0% | 99%, 1% | 100%, 7% |

**Examples**: the top 25 words at the set check's spot, layer 48. Given animals are in bold.

| Given | Top words |
|---|---|
| none | `Does`, `mammals`, `mammal`, `Does`, `Is`, `Is`, `живе`, `mammalian`, `哺乳`, `обита`, `does`, `동물`, `does`, `Mamm`, `প্রাণী`, `動物`, `mamm`, `invertebr`, `Είναι`, `vertebrate`, `живу`, `动物`, `動物`, `животных`, `สัตว์` |
| described: shark, hummingbird | `选项`, `opciones`, `options`, `options`, `choices`, `選項`, `seçenek`, `選択`, `Options`, `pilihan`, `выбора`, `choices`, `opções`, `Options`, `گزینه`, `Choices`, `OPTIONS`, `선택`, `विकल्पों`, `possibilidades`, `Choices`, `escolha`, `opción`, `Optionen`, `विकल्प` |
| described: hummingbird, sheep | **`hummingbird`**, `dragonfly`, `пти`, `পাখি`, `Humming`, `পাখির`, `🐑`, `birds`, **`sheep`**, **`sheep`**, `鳥`, `goats`, `bees`, `Dragonfly`, `humming`, `oiseaux`, `bumble`, `bird`, `sparrow`, **`Sheep`**, `鸟`, `pollinators`, `burung`, `🐝`, `butterflies` |
| described: cheetah, sheep, hedgehog, hummingbird | `平均`, `평균`, `Average`, `平均`, `average`, `average`, `AVERAGE`, `averages`, `Average`, `gemidd`, `promedio`, `औसत`, `среднем`, `एवरेज`, `averaged`, `durchschnitt`, `சரா`, `Durchschnitt`, `moyenne`, `размер`, `размера`, `размеры`, `averaged`, `Avg`, `AVER` |
| described: sheep, hedgehog, hummingbird, squirrel | `opciones`, `options`, `options`, `选项`, `Options`, `possibilidades`, `opções`, `選項`, `seçenek`, `विकल्पों`, `choices`, `choices`, `possibilités`, `possibilities`, `možnosti`, `Options`, `definición`, `Choices`, `OPTIONS`, `posibilidades`, `OPTIONS`, `definitions`, `выбора`, `옵`, `definiciones` |
| named: shark, hummingbird | `sharks`, **`shark`**, **`shark`**, **`Shark`**, `🦈`, `size`, `размера`, `鯊`, `tamaño`, **`Shark`**, `size`, `鲨`, **`hummingbird`**, `размер`, `Sharks`, `размеров`, `サイズ`, `размеры`, `SIZE`, `ขนาด`, `tamanho`, `rozmi`, `Size`, `사이즈`, `tamaños` |
| named: hummingbird, sheep | **`sheep`**, **`sheep`**, **`Sheep`**, `羊`, **`Sheep`**, `🐑`, `lambs`, `भेड़`, `🐏`, `goats`, `lamb`, `mutton`, `lamb`, `wool`, `шер`, `Lamb`, `羔`, `goat`, `livestock`, `fleece`, `merino`, `animals`, `बकरी`, `animales`, `animals` |
| named: cheetah, sheep, hedgehog, hummingbird | **`cheetah`**, **`Sheep`**, **`sheep`**, `hewan`, `動物`, **`sheep`**, `동물`, `สัตว์`, `животных`, `🐑`, `animals`, `动物`, `Animals`, `hayvan`, `animals`, `animales`, `animaux`, `animali`, `羊`, `भेड़`, `जानवर`, `एनिमल्स`, `goats`, **`Cheetah`**, `প্রাণী` |
| named: sheep, hedgehog, hummingbird, squirrel | `動物`, `동물`, `animals`, `สัตว์`, `动物`, `животных`, `Animals`, `hewan`, `animals`, `animaux`, `animales`, `hayvan`, `एनिमल्स`, `animali`, `squirrels`, **`Sheep`**, `動物`, `जानवर`, **`sheep`**, `প্রাণী`, `animais`, `mammals`, `animal`, `एनिमल`, `选项` |

![Layer by layer](s104_their_way.png)

**The given animals' position among all the words**, at the set check's spot (middle reading of 20; 1 is the top word)

| Animals given | Layer 40: best-placed | worst-placed | Layer 48: best-placed | worst-placed | Layer 56: best-placed | worst-placed | An animal we didn't give, layer 48 |
|---|---|---|---|---|---|---|---|
| one described | 175 | - | 113 | - | 47 | - | 48,630 |
| two described | 12,082 | 65,535 | 917 | 2,370 | 42 | 355 | 39,459 |
| four described | 41,628 | 65,535 | 8,129 | 65,535 | 159 | 5,603 | 65,535 |
| one named | 27 | - | 16 | - | 49 | - | 57,691 |
| two named | 51 | 1,064 | 2 | 25 | 1 | 9 | 11,037 |
| four named | 2,033 | 65,535 | 2 | 63 | 1 | 16 | 4,810 |

Lines are the middle reading of 20; shading covers the middle half of the readings. Positions past 65,535 were saved as 65,535.

![Positions](s104_their_way_positions.png)

**Each animal against itself**: its position when we gave it, against the same animal in the same kind of opening when we didn't. Best place over layers 24 to 56, at the set check's spot; 20 animals.

| Animals given | Middle animal's position when given | When not given | Animals placed higher when given | How many times higher, on average (95% range) | At layer 48 alone | At layer 56 alone |
|---|---|---|---|---|---|---|
| one described | 24 | 3,114 | 20 of 20 | 348 times (149-820) | 400 times | 524 times |
| two described | 223 | 2,549 | 19 of 20 | 13 times (6-31) | 4.6 times | 14 times |
| four described | 1,228 | 4,780 | 16 of 20 | 2.9 times (1.8-4.6) | 1.2 times | 3.3 times |
| one named | 2 | 3,789 | 20 of 20 | 566 times (203-1,478) | 765 times | 457 times |
| two named | 3 | 3,260 | 20 of 20 | 836 times (441-1,521) | 437 times | 1,273 times |
| four named | 2 | 844 | 20 of 20 | 292 times (183-464) | 232 times | 302 times |

Animals placed no higher when given: kangaroo (two described: 3,090 given, 2,820 not); bee (four described: 34,521 given, 8,705 not); cheetah (four described: 448 given, 326 not); hummingbird (four described: 951 given, 933 not); rabbit (four described: 3,511 given, 3,098 not).

Positions past 65,535 were saved as 65,535, so a ratio can only be understated.

![Each animal against itself](s104_their_way_itself.png)
