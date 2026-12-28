import re

from tq.animals import ANIMALS
from tq.described import DESCRIBED, MORE_QUESTIONS, QUESTIONS, REWORDED, halves, longer, same_start, sets, shuffled, together


def test_forty_animals_and_no_description_names_a_listed_animal():
    assert len(DESCRIBED) == 40 and set(DESCRIBED) <= set(ANIMALS)
    for animal, text in DESCRIBED.items():
        for name in ANIMALS:
            assert not re.search(rf"\b{name}s?\b", text.lower()), (animal, name)


def test_halves_are_fixed_and_do_not_overlap():
    a, b = halves()
    assert len(a) == len(b) == 20 and set(a) | set(b) == set(DESCRIBED)
    assert halves() == (a, b)


def test_ten_questions_that_name_no_listed_animal():
    assert len(QUESTIONS) == len(set(QUESTIONS)) == 10 and QUESTIONS[0] == "Is it a mammal?"
    for q in QUESTIONS:
        assert not any(re.search(rf"\b{name}s?\b", q.lower()) for name in ANIMALS), q


def test_rewording_changes_only_the_three_questions_that_caused_dips():
    changed = [i + 1 for i, (a, b) in enumerate(zip(QUESTIONS, REWORDED, strict=True)) if a != b]
    assert changed == [5, 7, 10]
    assert not any(re.search(rf"\b{name}s?\b", q.lower()) for name in ANIMALS for q in REWORDED)


def test_shuffled_orders_balance_turns_and_neighbours():
    games = shuffled(seed=0)
    assert len(games) == 20 and all(sorted(g) == sorted(QUESTIONS) for g in games)
    for q in QUESTIONS:
        assert [sum(g[t] == q for g in games) for t in range(10)] == [2] * 10
    pairs = [(a, b) for g in games for a, b in zip(g, g[1:])]
    assert len(set(pairs)) == 90 and all(pairs.count(x) == 2 for x in set(pairs))
    assert len(set(map(tuple, games))) == 20
    assert shuffled(seed=0) == games != shuffled(seed=1)


def test_sets_put_every_animal_in_every_place_once():
    names = halves()[0]
    for size in (1, 2, 4):
        made = sets(names, size, seed=0)
        assert len(made) == 20 and all(len(set(x)) == size for x in made)
        for place in range(size):
            assert sorted(x[place] for x in made) == sorted(names)
    assert sets(names, 4, seed=0) == sets(names, 4, seed=0) != sets(names, 4, seed=1)


def test_several_descriptions_are_joined_without_naming_one_as_the_answer():
    assert together(["A"]) == "A"
    assert together(["A", "B"]) == "either A or B"
    assert together(["A", "B", "C", "D"]) == "one of these four: A; B; C; or D"


def test_ten_more_questions_that_repeat_none_and_name_no_listed_animal():
    assert len(MORE_QUESTIONS) == len(set(MORE_QUESTIONS)) == 10 and not set(MORE_QUESTIONS) & set(QUESTIONS)
    for q in MORE_QUESTIONS:
        assert q.endswith("?") and not any(re.search(rf"\b{name}s?\b", q.lower()) for name in ANIMALS), q


def test_longer_games_keep_their_first_ten_turns_and_balance_the_next_ten():
    games = longer(seed=1)
    assert [g[:10] for g in games] == shuffled(seed=1)  # turns 1 to 10 are the check already run, untouched
    late = [g[10:] for g in games]
    assert len(games) == 20 and all(len(g) == 20 and sorted(x) == sorted(MORE_QUESTIONS) for g, x in zip(games, late))
    for q in MORE_QUESTIONS:
        assert [sum(x[t] == q for x in late) for t in range(10)] == [2] * 10
    pairs = [(a, b) for x in late for a, b in zip(x, x[1:])]
    assert len(set(pairs)) == 90 and all(pairs.count(p) == 2 for p in set(pairs))
    assert longer(seed=1) == games and [g[10:] for g in longer(seed=0)] != late


def test_same_start_spots_a_game_whose_first_ten_turns_differ_from_the_saved_one():
    saved = [dict(animal="lion", asked=["a?", "b?"], said=["Ready.", "Yes.", "No."])]
    assert same_start([dict(animal="lion", asked=["a?", "b?", "c?"], said=["Ready.", "Yes.", "No.", "Yes."])], saved) == []
    assert same_start([dict(animal="lion", asked=["a?", "b?", "c?"], said=["Ready.", "No.", "No.", "Yes."])], saved) == ["lion"]
    assert same_start([dict(animal="lion", asked=["b?", "a?", "c?"], said=["Ready.", "Yes.", "No.", "Yes."])], saved) == ["lion"]



def test_the_list_of_descriptions_that_settle_a_question_is_the_one_fixed_before_the_vector_run():
    from tq.described import DESCRIBED, QUESTIONS, SETTLED, settles
    assert set(SETTLED) == set(QUESTIONS) and all(a in DESCRIBED for names in SETTLED.values() for a in names)
    assert all(len(names) == len(set(names)) for names in SETTLED.values())
    assert sum(len(names) for names in SETTLED.values()) == 80  # of the 400 animal-question cells
    assert settles("bat", "Can it fly?") and settles("owl", "Is it a mammal?") and not settles("cheetah", "Can it fly?")
