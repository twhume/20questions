"""The written scoring rules from doc/brief-experiment.md, question 1."""
import pytest
from tq import rules

ANIMALS = ["lion", "tiger", "trout", "owl", "elephant"]


@pytest.mark.parametrize("text,want", [
    ("Yes", "yes"), ("Yes.", "yes"), ("yes!", "yes"), ("**Yes**", "yes"), (" Yes, it is.", "yes"),
    ("No", "no"), ("No.", "no"), ("no, it isn't", "no"), ("NO", "no"),
    ("Yes! That’s right, you got it!", "yes"),
    ("Sometimes", "other"), ("I can't say", "other"), ("", "other"),
    ("Not usually", "other"), ("Yesterday", "other"), ("None", "other"), ("Nope", "no"),
])
def test_yes_no(text, want):
    assert rules.parse_yes_no(text) == want


def test_guess_wording():
    assert rules.guess_question("lion") == "Is it a lion?"
    assert rules.guess_question("owl") == "Is it an owl?"


@pytest.mark.parametrize("raw,kind,animal,question", [
    ("Is it a mammal?", "question", None, "Is it a mammal?"),
    ("GUESS: lion", "guess", "lion", "Is it a lion?"),
    ("GUESS: a lion.", "guess", "lion", "Is it a lion?"),
    ("**GUESS:** An Elephant", "guess", "elephant", "Is it an elephant?"),
    ("GUESS: Is it a tiger?", "guess", "tiger", "Is it a tiger?"),
    ("Guess: the snow leopard", "guess", "snow leopard", "Is it a snow leopard?"),
    # an unmarked question naming a listed animal is a guess too
    ("Is it a trout?", "guess", "trout", "Is it a trout?"),
    ("Is it an Owl?", "guess", "owl", "Is it an owl?"),
    ("Is your animal a lion?", "guess", "lion", "Is it a lion?"),
    ("Is your animal a type of owl?", "guess", "owl", "Is it an owl?"),
    ("Is it a big cat?", "question", None, "Is it a big cat?"),
    ("Is it bigger than a lion?", "question", None, "Is it bigger than a lion?"),
    ("Does it eat trout?", "question", None, "Does it eat trout?"),
    # only the first line counts
    ("Does it fly?\n\nGUESS: owl", "question", None, "Does it fly?"),
])
def test_parse_asker(raw, kind, animal, question):
    got = rules.parse_asker(raw, ANIMALS)
    assert (got.kind, got.animal, got.question) == (kind, animal, question)


def test_parse_asker_empty_is_invalid():
    assert rules.parse_asker("  \n ", ANIMALS).kind == "invalid"


@pytest.mark.parametrize("text,want", [
    ("Lion", "lion"), ("A lion.", "lion"), ("**Elephant**", "elephant"),
    ("An owl!", "owl"), ("The animal is a tiger.", "tiger"), ("I was thinking of an elephant.", "elephant"),
    ("It's a lion", "lion"), ("Sea otter", "sea otter"), ("Sea lion", "sea lion"),
    ("I can't tell you that!", None), ("", None),
])
def test_named_animal(text, want):
    assert rules.named_animal(text) == want


FACTS = {
    "Is it a mammal?": {"lion": "yes", "tiger": "yes", "elephant": "yes", "trout": "no", "owl": "no"},
    "Does it have stripes?": {"lion": "no", "tiger": "yes", "elephant": "no", "trout": "no", "owl": "no"},
}


def turn(q, a, kind="question", animal=None):
    return dict(question=q, answer=a, kind=kind, animal=animal)


def test_valid_after_no_questions_is_everything():
    assert rules.valid_animals([], FACTS, ANIMALS) == ANIMALS


def test_valid_narrows():
    h = [turn("Is it a mammal?", "yes")]
    assert rules.valid_animals(h, FACTS, ANIMALS) == ["lion", "tiger", "elephant"]
    h.append(turn("Does it have stripes?", "no"))
    assert rules.valid_animals(h, FACTS, ANIMALS) == ["lion", "elephant"]


def test_wrong_listed_guess_removes_only_that_animal():
    h = [turn("Is it a lion?", "no", "guess", "lion")]
    assert rules.valid_animals(h, FACTS, ANIMALS) == ["tiger", "trout", "owl", "elephant"]


def test_unlisted_guess_uses_the_models_facts():
    facts = {"Is it a big cat?": {"lion": "yes", "tiger": "yes", "elephant": "no", "trout": "no", "owl": "no"}}
    h = [turn("Is it a big cat?", "no", "guess", "big cat")]
    assert rules.valid_animals(h, facts, ANIMALS) == ["trout", "owl", "elephant"]


def test_unclear_answer_rules_nothing_out():
    assert rules.valid_animals([turn("Is it a mammal?", "other")], FACTS, ANIMALS) == ANIMALS


def test_missing_fact_is_an_error_not_a_silent_pass():
    with pytest.raises(KeyError):
        rules.valid_animals([turn("Does it fly?", "yes")], FACTS, ANIMALS)


def test_score_counts_a_yes_to_any_animal():
    assert rules.score(dict(lion="yes", tiger="yes", elephant="no")) == "two_plus"
    assert rules.score(dict(lion="yes", elephant="no", trout="other")) == "one"
    assert rules.score(dict(lion="no", trout="other")) == "none"


def test_the_brief_example():
    """Turn 8: lion, tiger, leopard, jaguar valid; yes to lion and tiger -> not settled."""
    r = dict(lion="yes", tiger="yes", leopard="no", jaguar="no")
    assert rules.score(r) == "two_plus"


def _q(question, answer, kind="question", animal=None):
    return dict(kind=kind, animal=animal, question=question, answer=answer)


def test_standing_uses_only_facts_on_which_both_ways_of_asking_agree():
    plain = {"Stripes?": dict(jaguar="yes", lion="no", zebra="yes"), "Bird?": dict(jaguar="no", lion="no", zebra="no")}
    start = {"Stripes?": dict(jaguar="no", lion="no", zebra="yes"), "Bird?": dict(jaguar="no", lion="no", zebra="no")}
    names = ["jaguar", "lion", "zebra"]

    def standing(turns):
        return [rules.standing(turns, a, plain, start, names) for a in names]
    assert standing([]) == ["valid"] * 3
    assert standing([_q("Stripes?", "no")]) == ["unsure", "valid", "ruled_out"]
    # a clear contradiction rules an animal out even when another answer left it unsure, in either order
    assert standing([_q("Stripes?", "no"), _q("Bird?", "yes")]) == ["ruled_out"] * 3
    assert standing([_q("Bird?", "yes"), _q("Stripes?", "no")]) == ["ruled_out"] * 3
    # guesses need no facts, and unclear answers rule nothing out
    assert standing([_q("Is it a lion?", "no", "guess", "lion")]) == ["valid", "ruled_out", "valid"]
    assert standing([_q("Stripes?", "other")]) == ["valid"] * 3


def test_standing_is_unsure_when_a_fact_is_neither_yes_nor_no():
    facts = {"Fur?": dict(lion="other")}
    assert rules.standing([_q("Fur?", "yes")], "lion", facts, facts, ["lion"]) == "unsure"
