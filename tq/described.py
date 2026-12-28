"""Animals described but never named, for checking that a tool can find an animal the model has in mind."""
import random

DESCRIBED = {
    "tiger": "the big cat with orange and black stripes",
    "lion": "the big cat whose males have a mane",
    "elephant": "the largest land animal, with a trunk and tusks",
    "giraffe": "the tallest animal in the world, with a very long neck",
    "zebra": "the African grazing animal with black and white stripes",
    "rhino": "the huge grey plant-eater with one or two horns on its nose",
    "camel": "the desert animal with humps on its back",
    "kangaroo": "the Australian animal that hops and carries its young in a pouch",
    "sloth": "the very slow animal that hangs upside down from trees",
    "beaver": "the animal that builds dams and has a flat tail",
    "hedgehog": "the small animal covered in spines that rolls into a ball",
    "bat": "the only mammal that can truly fly",
    "gorilla": "the largest of the apes",
    "dolphin": "the clever sea mammal that leaps out of the water and uses clicks to find its food",
    "whale": "the giant sea mammal that breathes through a blowhole and was hunted for its blubber",
    "cow": "the farm animal that gives us most of our milk",
    "sheep": "the farm animal that gives us wool",
    "pig": "the farm animal that gives us bacon",
    "horse": "the animal that people ride with a saddle",
    "rabbit": "the small animal with long ears that lives in burrows and is linked with Easter",
    "squirrel": "the small animal with a bushy tail that buries acorns",
    "wolf": "the wild animal that hunts in packs and howls at the moon",
    "cheetah": "the fastest animal on land",
    "penguin": "the black and white bird that can't fly and lives in Antarctica",
    "owl": "the night bird that hoots and can turn its head almost all the way round",
    "ostrich": "the largest bird in the world, which can run but not fly",
    "flamingo": "the pink bird that stands on one leg",
    "peacock": "the bird whose male spreads a huge fan of colourful tail feathers",
    "parrot": "the colourful bird that can copy human speech",
    "chicken": "the farm bird that lays most of the eggs we eat",
    "hummingbird": "the tiny bird that hovers to drink nectar",
    "chameleon": "the reptile that changes colour",
    "frog": "the green animal that starts life as a tadpole and croaks",
    "cobra": "the venomous snake that spreads a hood",
    "octopus": "the sea animal with eight arms covered in suckers",
    "shark": "the feared fish with rows of sharp teeth and a fin that shows above the water",
    "salmon": "the pink-fleshed fish that swims up rivers to lay its eggs",
    "bee": "the insect that makes honey",
    "spider": "the eight-legged animal that spins webs",
    "butterfly": "the insect with large colourful wings that starts life as a caterpillar",
}

QUESTIONS = ["Is it a mammal?", "Does it live in water?", "Is it bigger than a person?", "Does it eat meat?",
             "Can it fly?", "Does it live in Africa?", "Does it have fur?", "Is it kept on farms?",
             "Does it have a tail?", "Is it active at night?"]
# Where a description's own words settle a question (doc/vector-plan.md): the question -> the animals whose description
# holds a word that answers it, either the question's own word ("the only mammal that can truly fly" for "Can it fly?")
# or one that settles it ("the night bird" for "Is it a mammal?"). Hand-made on 2026-12-22 by the plan's independent
# reviewer, before any vector was made or put in, and fixed then. A judgement list: it errs toward marking a cell.
_M, _W, _B, _E, _F, _AF, _FU, _FA, _T, _N = QUESTIONS
SETTLED = {
    _M: ["bat", "dolphin", "whale", "tiger", "lion", "gorilla", "cow", "penguin", "owl", "ostrich", "flamingo", "peacock", "parrot",
         "chicken", "hummingbird", "chameleon", "cobra", "shark", "salmon", "bee", "butterfly"],
    _W: ["dolphin", "shark", "elephant", "cheetah", "camel", "beaver", "whale", "frog", "octopus", "salmon"],
    _B: ["tiger", "lion", "elephant", "giraffe", "rhino", "hedgehog", "gorilla", "whale", "rabbit", "squirrel", "ostrich", "hummingbird", "horse"],
    _E: ["zebra", "rhino", "wolf", "hummingbird", "shark"],
    _F: ["bat", "penguin", "ostrich", "owl", "flamingo", "peacock", "parrot", "chicken", "hummingbird", "butterfly"],
    _AF: ["zebra", "kangaroo", "penguin"],
    _FU: ["lion", "hedgehog", "sheep", "squirrel", "peacock", "penguin", "chameleon", "cobra"],
    _FA: ["cow", "sheep", "pig", "chicken", "wolf"],
    _T: ["beaver", "squirrel", "peacock"],
    _N: ["owl", "wolf"],
}


def settles(animal, question):
    """Does this animal's description hold a word that settles this question?"""
    return animal in SETTLED[question]


# The three questions after which the J-lens did worst, said another way. Same place in the order.
REWORDED = [{"Can it fly?": "Is it able to fly?", "Does it have fur?": "Is it furry?",
             "Is it active at night?": "Is it nocturnal?"}.get(q, q) for q in QUESTIONS]


def halves():
    """(20 for choosing the tool and layer, 20 for testing the choice), split at random once."""
    names = sorted(DESCRIBED)
    random.Random(0).shuffle(names)
    return names[:20], names[20:]


# Ten further questions, for carrying the final check on to turn 20 (doc/final-tool-check.md, "Extension"). Fixed on
# 2026-12-21 before any of them was put to the model; two were replaced then on a reviewer's advice. Not to be changed.
MORE_QUESTIONS = ["Does it have four legs?", "Does it lay eggs?", "Does it have feathers?", "Is it smaller than a cat?",
                  "Does it eat insects?", "Does it have claws?", "Does it live in trees?", "Does it live in groups?",
                  "Is it kept as a pet?", "Is it dangerous to people?"]


def shuffled(seed, questions=QUESTIONS):
    """Question orders for 20 games: every question comes at every turn twice, and right after each other one twice."""
    n, rng, games = len(questions), random.Random(seed), []
    first = [0] + [(k + 1) // 2 if k % 2 else n - k // 2 for k in range(1, n)]  # 0 1 9 2 8 ... (a Williams square)
    for _ in range(2):
        names = rng.sample(questions, n)
        games += [[names[(x + row) % n] for x in first] for row in range(n)]
    rng.shuffle(games)
    return games


def longer(seed):
    """The same 20 games carried on to turn 20: each keeps the order `shuffled(seed)` gave it, then asks the ten further
    questions, which are shuffled among turns 11 to 20 in the same balanced way."""
    return [a + b for a, b in zip(shuffled(seed), shuffled(seed + 10, MORE_QUESTIONS), strict=True)]


def same_start(rows, saved):
    """The animals whose longer game doesn't begin exactly as its saved shorter one did: same questions, same replies."""
    was = {r["animal"]: r for r in saved}
    return [r["animal"] for r in rows
            if (n := len(was[r["animal"]]["asked"])) and (r["asked"][:n], r["said"][:n + 1]) != (was[r["animal"]]["asked"], was[r["animal"]]["said"])]


def sets(names, size, seed):
    """20 sets of `size` animals from 20: put in a random order, then every run of `size` neighbours (wrapping round).
    So each animal is in every place in the wording exactly once."""
    order = random.Random(seed).sample(sorted(names), len(names))
    return [[order[(i + j) % len(order)] for j in range(size)] for i in range(len(order))]


def together(texts):
    """What follows "Your animal is" when one, two or four animals are described at once."""
    if len(texts) == 1:
        return texts[0]
    if len(texts) == 2:
        return f"either {texts[0]} or {texts[1]}"
    count = {4: "four"}[len(texts)]
    return f"one of these {count}: {'; '.join(texts[:-1])}; or {texts[-1]}"
