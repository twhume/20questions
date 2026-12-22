"""The animal lists.

COMMON is the starting list: every name is a single token for Gemma 3 27B, so question 2 can use it too.
No name covers another. Left out for that reason: snake (cobra, python), lizard (gecko, chameleon),
deer (moose, elk, reindeer), panda (bear), panther (leopard, jaguar), boar (pig), buffalo (bison),
tortoise (turtle), toad (frog).
"""
COMMON = """
lion tiger leopard jaguar cheetah cat dog wolf fox coyote bear raccoon badger otter ferret mink seal
dolphin whale elephant rhino giraffe zebra horse donkey camel llama cow bison goat sheep pig moose elk
reindeer antelope kangaroo sloth rabbit hare squirrel beaver hedgehog mouse rat hamster mole bat gorilla
eagle hawk falcon owl vulture raven crow parrot peacock turkey chicken duck goose swan flamingo penguin
ostrich pigeon sparrow robin hummingbird stork heron
gecko chameleon crocodile alligator turtle cobra python frog
shark salmon trout tuna cod goldfish eel
octopus squid jellyfish starfish crab lobster shrimp clam oyster snail slug
bee wasp ant butterfly moth dragonfly beetle cricket mosquito termite spider scorpion
""".split()

# ANIMALS is the frozen list used for every guess: COMMON, plus every animal that games ended on or the
# model named directly, less overlaps removed by hand. Where one name covers another, only one stays.
FROM_PILOT = """
bobcat,snow leopard,ocelot,wild dog,hyena,wolverine,fisher,meerkat,kinkajou,coati,red panda,
tamarin,marmoset,spider monkey,squirrel monkey,owl monkey,howler monkey,capuchin,saki,tarsier,
seahorse,barracuda,salamander
""".replace("\n", "").split(",")
# Added 2026-12-16, between the two parts of the full run, before any of its guesses were made.
FROM_FULL = """
parrotfish,walrus,opossum,serval,chimpanzee,civet,orangutan,minnow,aye-aye,fossa,manta ray,
raccoon butterflyfish,olingo,baboon,cardinal tetra,clownfish,okapi,margay,jaguarundi,pike,
queen angelfish,catfish,cleanerfish,guppy,sugar glider,emperor angelfish,weasel,manatee,piranha,
neon tetra,anteater,marlin,koala,grouper,lionfish,betta fish,pangolin,genet,gibbon,fishing cat
""".replace("\n", "").split(",")
REMOVED = [
    "cat",  # accepted as "some kind of cat" while it names bobcat or leopard
    # broader than a listed animal
    "monkey", "deer", "mongoose", "lemur", "ray", "marten", "panda",
    # a kind of a listed animal
    "polar bear", "sea turtle", "lynx", "axolotl", "red fox", "gray wolf", "lioness", "harbor seal", "fur seal",
    "sea lion", "sea otter", "orca", "pygmy marmoset", "oryx", "kudu", "gemsbok", "impala", "dingo", "dhole",
    "binturong", "great white shark", "land snail",
    "forciptera butterflyfish",  # not a real name
]
SAME = {"african wild dog": "wild dog", "possum": "opossum", "capuchin monkey": "capuchin",
        "rhinoceros": "rhino"}  # two names, one animal
ANIMALS = [a for a in COMMON if a not in REMOVED] + FROM_PILOT + FROM_FULL


def one_name(name):
    return SAME.get(name, name)
