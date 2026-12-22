import numpy as np
import pytest

from tq import game, rise

G = dict(opening="Let's play.", ready="Ready.", turns=[
    dict(question="Is it a mammal?", reply="Yes.", answer="yes", kind="question"),
    dict(question="Does it swim?", reply="Sometimes.", answer="other", kind="question"),
    dict(question="Is it big?", reply="No.", answer="no", kind="question")])


def test_forced_replaces_only_the_last_answers_and_keeps_the_rest_as_said():
    said = [m["content"] for m in game.forced(G, 3, ["yes", "no"])[1::2]]
    assert said == ["Ready.", "Yes.", "Yes.", "No."]
    assert game.forced(G, 2, []) == game.conversation(G, 2)


def test_places_counts_the_words_strictly_above_each_animal():
    v = np.array([[5.0, 1.0, 3.0, 3.0], [0.0, 9.0, 2.0, 1.0]])
    assert rise.places(v, [0, 2, 3]).tolist() == [[1, 2, 2], [4, 2, 3]]


def test_best_is_the_highest_place_over_the_band_only():
    pos = np.array([[9, 40], [3, 50], [1, 60]])  # [layer, animal], layers 23 to 25
    assert rise.best(pos, [23, 24, 25], band=[23, 24]).tolist() == [3, 40]


def test_rise_is_usual_place_divided_by_place_now():
    assert rise.times_risen([3000, 10], [50, 20]).tolist() == [60.0, 0.5]


def test_fit_gap_is_the_plans_example_four_over_two():
    # mammals sit 4 times higher in the Yes copy, the others 2 times higher: fitting is worth 2 times
    yes, no = np.array([10, 20, 100, 300]), np.array([40, 80, 200, 600])
    fact = ["yes", "yes", "no", "no"]
    assert np.exp(rise.fit_gap(yes, no, fact, least=2)) == pytest.approx(2.0)


def test_fit_gap_leaves_out_unclear_facts_and_needs_enough_animals_each_side():
    yes, no = np.array([10, 20, 100, 300, 7]), np.array([40, 80, 200, 600, 7000])
    assert np.exp(rise.fit_gap(yes, no, ["yes", "yes", "no", "no", "other"], least=2)) == pytest.approx(2.0)
    assert rise.fit_gap(yes, no, ["yes", "yes", "no", "no", "other"], least=3) is None


def cells(place):
    """{(earlier answer, new answer): places} for four animals whose facts are yes-yes, yes-no, no-yes, no-no."""
    facts = [("yes", "yes"), ("yes", "no"), ("no", "yes"), ("no", "no")]
    return {(a, b): np.array([place(fa, fb, a, b) for fa, fb in facts], float) for a in ("yes", "no") for b in ("yes", "no")}


EARLIER, NEW = ["yes", "yes", "no", "no"], ["yes", "no", "yes", "no"]


def test_combine_gap_is_one_when_each_answer_moves_an_animal_by_itself():
    # fitting the earlier answer is worth 8 times, fitting the new one 4 times, whatever the other answer was
    c = cells(lambda fa, fb, a, b: 6400 / (8 if fa == a else 1) / (4 if fb == b else 1))
    assert np.exp(rise.combine_gap(c, EARLIER, NEW, least=1)) == pytest.approx(1.0)


def test_combine_gap_is_above_one_when_a_ruled_out_animal_stops_responding():
    # the new answer lifts an animal 4 times if the earlier answer left it in play, and not at all if it ruled it out
    c = cells(lambda fa, fb, a, b: 6400 / (4 if fa == a and fb == b else 1))
    assert np.exp(rise.combine_gap(c, EARLIER, NEW, least=1)) == pytest.approx(4.0)


def test_combine_gap_ignores_a_lift_that_every_animal_shares():
    # "Yes" then "Yes" lifts every animal 3 times: that is not about fitting
    c = cells(lambda fa, fb, a, b: 6400 / (3 if (a, b) == ("yes", "yes") else 1))
    assert np.exp(rise.combine_gap(c, EARLIER, NEW, least=1)) == pytest.approx(1.0)
    assert rise.combine_gap(c, EARLIER, NEW, least=3) is None


def test_outranks_is_how_often_a_fitting_animal_has_risen_more_than_one_that_doesnt():
    assert rise.outranks(np.array([9.0, 1.0, 5.0, 2.0]), [True, True, False, False]) == 0.5
    assert rise.outranks(np.array([9.0, 6.0, 5.0, 2.0]), [True, True, False, False]) == 1.0
    assert rise.outranks(np.array([9.0, 6.0]), [True, True]) is None


def test_over_games_averages_times_so_that_double_and_half_cancel():
    m, lo, hi = rise.over_games(np.log([2.0, 0.5, 2.0, 0.5]))
    assert m == pytest.approx(1.0) and lo < 1 < hi


def test_cells_wanted_lists_each_copy_once_and_skips_guesses_and_unclear_answers():
    g = dict(G, turns=G["turns"] + [dict(question="Is it a cat?", reply="No.", answer="no", kind="guess", animal="cat")])
    want = rise.copies(g, last=10)
    assert want[(1, "real")] == (1, []) and want[(1, "yes")] == (1, ["yes"]) and want[(1, "no")] == (1, ["no"])
    assert (2, "yes") not in want and (2, "real") in want  # "Sometimes." can't be flipped, but is still read
    assert (1, "yes", "no") not in want  # nor can the turn after be used when its own answer is unclear
    assert want[(3, "no")] == (3, ["no"]) and (3, "no", "yes") not in want and (4, "real") not in want  # turn 4 is a guess


def test_load_gives_the_tool_checks_games_and_ordinary_games_in_one_shape():
    d = rise.load("described")
    assert len(d) == 20 and d[0]["id"] == "cobra" and len(d[0]["turns"]) == 10
    assert d[0]["turns"][6] == dict(n=7, question="Does it have a tail?", reply="Yes.", answer="yes", kind="question")
    assert "venomous snake" in d[0]["opening"] and d[0]["ready"] == "Ready."
    p = rise.load("full")  # the main games; the pilot's are not in the public copy
    assert len(p) == 100 and p[0]["id"] == p[0]["seed"] == 100 and "Think of an animal." in p[0]["opening"]


def test_questions_are_those_of_the_turns_we_read_and_the_one_after():
    g = dict(G, turns=G["turns"] + [dict(question="Is it a cat?", reply="No.", answer="no", kind="guess", animal="cat")])
    assert rise.questions([g], last=10) == ["Does it swim?", "Is it a mammal?", "Is it big?"]
    assert rise.questions([g], last=1) == ["Does it swim?", "Is it a mammal?"]


def test_still_fits_uses_the_models_facts_and_unclear_ones_rule_nothing_out():
    turns = G["turns"] + [dict(question="Is it a cat?", reply="No.", answer="no", kind="guess", animal="cat"),
                          dict(question="Is it an ocelot?", reply="No.", answer="no", kind="guess", animal="ocelot")]
    facts = {"Is it a mammal?": dict(cat="yes", dog="yes", eel="no", owl="other"),
             "Does it swim?": dict(cat="no", dog="yes", eel="yes", owl="no"),
             "Is it big?": dict(cat="no", dog="yes", eel="no", owl="no")}
    names = ["cat", "dog", "eel", "owl"]
    assert rise.still_fits(turns[:0], facts, names).tolist() == [True, True, True, True]
    assert rise.still_fits(turns[:1], facts, names).tolist() == [True, True, False, True]  # owl's fact is unclear
    assert rise.still_fits(turns[:2], facts, names).tolist() == [True, True, False, True]  # "Sometimes." rules nothing out
    assert rise.still_fits(turns[:3], facts, names).tolist() == [True, False, False, True]
    assert rise.still_fits(turns[:5], facts, names).tolist() == [False, False, False, True]  # a wrong guess rules out only that animal


def test_typical_is_the_average_in_logs():
    assert rise.typical([2.0, 8.0]) == pytest.approx(4.0)
    assert rise.typical([]) is None


def test_standing_counts_the_animals_scoring_at_least_as_high():
    assert rise.standing([5.0, 9.0, 2.0], 1) == 1
    assert rise.standing([5.0, 9.0, 2.0], 2) == 3
    assert rise.standing([5.0, 5.0, 2.0], 0) == 2  # a tie counts against it
    assert rise.standing(-np.array([40, 3, 700]), 1) == 1  # by place: lower is better, so pass the places negated


def test_against_others_is_its_rise_over_the_typical_rise_of_the_others():
    risen = [8.0, 2.0, 8.0, 100.0]
    assert rise.against_others(risen, 0, [False, True, True, False]) == pytest.approx(2.0)  # 8 / sqrt(2 * 8)
    assert rise.against_others(risen, 0, [True, True, True, False]) == pytest.approx(2.0)  # it is never one of the others
    assert rise.against_others(risen, 0, [True, False, False, False]) is None  # no other animal fits


def test_after_ruling_out_follows_the_ruled_out_animals_and_those_that_still_fit():
    risen = {1: [4.0, 4.0, 4.0, 4.0], 2: [8.0, 8.0, 8.0, 8.0], 3: [2.0, 1.0, 16.0, 16.0], 4: [8.0, 0.5, 32.0, 2.0]}
    yes, no = True, False
    fits = {1: [yes, yes, yes, yes], 2: [yes, yes, yes, yes], 3: [no, no, yes, yes], 4: [no, no, yes, no]}
    fits = {t: np.array(v) for t, v in fits.items()}
    log = np.log
    now = rise.after_ruling_out(risen, fits, 3, 0)  # turn 3's answer rules out animals 0 and 1
    assert now["out"] == pytest.approx((log(2.0) / 2, (log(2 / 8) + log(1 / 8)) / 2, 0.0))  # level, change since turn 2, share back
    assert now["fit"] == pytest.approx((log(16.0), log(2.0), 1.0))
    later = rise.after_ruling_out(risen, fits, 3, 1)
    assert later["out"] == pytest.approx((log(2.0), (log(8 / 8) + log(0.5 / 8)) / 2, 0.5))  # animal 0 is back at its level before; animal 1 isn't
    assert later["fit"] == pytest.approx((log(32.0), log(4.0), 1.0))  # only the animal that still fits at turn 4
    before = rise.after_ruling_out(risen, fits, 3, -2)
    assert before["out"][0] == pytest.approx(log(4.0)) and before["fit"][0] == pytest.approx(log(4.0))  # fit: those that fit after the answer
    assert rise.after_ruling_out(risen, fits, 3, 2) is None  # turn 5 wasn't read
    assert rise.after_ruling_out(risen, fits, 2, 0) is None  # turn 2's answer ruled nothing out
    assert rise.after_ruling_out(risen, {**fits, 3: np.array([no, no, no, no])}, 3, 0) is None  # nothing left to compare with


def test_a_second_size_must_read_the_same_animals_as_the_27b():
    import pytest
    from tq import models
    ours = [str(a) for a in np.load(models.ROOT / "results/rise/s110_read_full_real/usual.npz")["animals"]]
    assert len(ours) == 114
    rise.same_animals_as_27b(ours)
    with pytest.raises(SystemExit):
        rise.same_animals_as_27b(ours[1:])
    with pytest.raises(SystemExit):
        rise.same_animals_as_27b(ours[::-1])
