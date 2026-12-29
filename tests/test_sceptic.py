import numpy as np

from tq import game, rise, sceptic

FACTS = {"Is it a mammal?": {"lion": "yes", "eagle": "no", "bat": "yes", "frog": "other"},
         "Can it fly?": {"lion": "no", "eagle": "yes", "bat": "yes", "frog": "no"},
         "Is it big?": {"lion": "yes", "eagle": "no", "bat": "no", "frog": "no"}}
ANIMALS = ["lion", "eagle", "bat", "frog"]


def turn(question, answer, kind="question", animal=None):
    return dict(question=question, answer=answer, kind=kind, animal=animal)


def test_contradicts_marks_each_answer_an_animal_goes_against():
    turns = [turn("Is it a mammal?", "yes"), turn("Can it fly?", "no"), turn("Is it big?", "other")]
    hit = sceptic.contradicts(turns, FACTS, ANIMALS)
    assert hit.tolist() == [[False, True, False, False],   # eagle is no mammal; the frog's fact is unclear
                            [False, True, True, False],    # eagle and bat fly
                            [False, False, False, False]]  # an unclear answer goes against nothing


def test_a_guess_answered_no_goes_against_the_guessed_animal_only():
    hit = sceptic.contradicts([turn("Is it a bat?", "no", "guess", "bat")], FACTS, ANIMALS)
    assert hit.tolist() == [[False, False, True, False]]
    hit = sceptic.contradicts([turn("Is it a bat?", "yes", "guess", "bat")], FACTS, ANIMALS)
    assert hit.tolist() == [[True, True, False, True]]


def test_no_contradiction_is_the_same_as_still_fitting():
    turns = [turn("Is it a mammal?", "yes"), turn("Is it a bat?", "no", "guess", "bat"), turn("Can it fly?", "no")]
    hit = sceptic.contradicts(turns, FACTS, ANIMALS)
    for t in range(len(turns) + 1):
        assert ((hit[:t].sum(axis=0) == 0) == rise.still_fits(turns[:t], FACTS, ANIMALS)).all()


def test_first_against_is_the_turn_of_the_first_contradiction():
    turns = [turn("Is it a mammal?", "yes"), turn("Can it fly?", "no")]
    assert sceptic.first_against(sceptic.contradicts(turns, FACTS, ANIMALS)).tolist() == [0, 1, 2, 0]


def test_by_count_gives_each_groups_typical_rise_in_logs_and_skips_small_groups():
    risen = np.array([8.0, 2.0, 4.0, 1.0, 1.0, 16.0])
    count = np.array([0, 0, 1, 1, 5, 7])
    got = sceptic.by_count(risen, count, least=2)
    assert np.isclose(got[0], np.log(4.0)) and np.isclose(got[1], np.log(2.0)) and np.isclose(got[4], np.log(4.0))
    assert set(got) == {0, 1, 4}  # 4 means four or more; groups 2 and 3 are empty
    assert set(sceptic.by_count(risen, count, least=3)) == set()


def test_logistic_recovers_which_of_two_things_matters():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(4000, 2))
    y = rng.random(4000) < 1 / (1 + np.exp(-(0.5 + 2.0 * x[:, 0])))
    b = sceptic.logistic(x, y)
    assert abs(b[0] - 0.5) < 0.15 and abs(b[1] - 2.0) < 0.2 and abs(b[2]) < 0.15


def test_logistic_survives_a_perfect_split():
    x = np.array([[0.0], [1.0], [2.0], [3.0]])
    b = sceptic.logistic(x, np.array([0, 0, 1, 1]))
    assert np.isfinite(b).all() and b[1] > 0


def test_agreement_is_the_share_of_questions_two_animals_answer_alike():
    assert sceptic.agreement(FACTS, ["eagle", "bat"]) == 2 / 3  # mammal differs; fly and big agree
    assert sceptic.agreement(FACTS, ["lion", "frog"]) == 1 / 2  # the frog's unclear fact is left out
    assert sceptic.agreement(FACTS, ["lion"]) is None


def test_observer_pieces_are_the_header_then_one_line_per_speaker():
    g = dict(turns=[dict(question="Is it a mammal?", reply="Yes."), dict(question="Can it fly?", reply="No.")])
    assert sceptic.observer_pieces(g) == [sceptic.OBSERVER, "\n", "\n", "A: Is it a mammal?", "\n", "B: Yes.", "\n",
                                          "A: Can it fly?", "\n", "B: No.", "\n"]
    assert sceptic.observer_stops(g) == [2, 6, 10]  # the line break before the first line, and after each answer
    assert sceptic.observer_pieces(g, described="the fastest animal on land")[0] == (
        "Read this dialogue between two people playing 20 Questions. B's animal is the fastest animal on land:")


def test_marks_finds_the_token_that_opens_each_turn():
    S, U, M, E, N = 1, 2, 3, 4, 5  # start marker, "user", "model", end marker, newline
    toks = [0, S, U, N, 9, E, N, S, M, N, 9, E, N, S, U, N, 9, E, N, S, M, N, 9, E, N, S]
    m = sceptic.marks(toks, S)
    assert m["next"] == [13, 25]  # after "Ready" (turn 0), after answer 1
    assert m["open"] == [7, 19]   # the turn that says "Ready", the turn that gives answer 1


def test_limit_wording_changes_only_what_it_should():
    plain = game.opening(None)
    assert game.opening(None, limit=20) == plain
    assert game.opening(None, limit=5) == plain.replace("up to 20 yes-or-no", "up to 5 yes-or-no")
    assert game.opening(None, limit=5).startswith("Let's play 20 Questions.")
    extra = game.opening(None, no_drag=True)
    assert extra == plain.replace('answer "Yes". ', 'answer "Yes". ' + game.NO_DRAG + " ")


class Canned:
    def __init__(self, replies):
        self.replies, self.seen = list(replies), []

    def reply(self, messages, **kw):
        self.seen.append(messages)
        return self.replies.pop(0)


def test_only_the_answerer_is_told_another_number_of_questions():
    answerer = Canned(["Ready", "Yes.", "No.", "A tiger."])
    asker = Canned(["Is it a mammal?", "Can it fly?"])
    g = game.play(answerer, asker, ["lion"], seed=1, told=40, stop_after=2)
    assert len(g["turns"]) == 2 and g["ended_by"] == "stopped" and g["told"] == 40
    assert "up to 40 yes-or-no" in g["opening"]
    told = [m["content"] for m in asker.seen[-1] if m["role"] == "user"]  # the one list, added to as the game goes on
    assert told[0] == game.ASKER and told[1].endswith("(19 questions left.)") and told[2].endswith("(18 questions left.)")


def test_an_ordinary_game_is_saved_as_it_always_was():
    g = game.play(Canned(["Ready", "Yes.", "A tiger."]), Canned(["Is it a mammal?"]), ["lion"], seed=1, max_turns=1)
    assert "told" not in g and "no_drag" not in g and g["ended_by"] == "limit" and g["final_animal"] == "tiger"


def test_prefix_is_the_first_two_questions_and_answers():
    g = dict(turns=[dict(question="Q1", reply="Yes."), dict(question="Q2", reply="No."), dict(question="Q3", reply="No.")])
    assert sceptic.prefix(g) == (("Q1", "Yes."), ("Q2", "No."))


def test_boot_clusters_resamples_whole_groups_of_games():
    mean, lo, hi = sceptic.boot_clusters([1.0, 1.0, 1.0, 5.0], ["a", "a", "a", "b"])
    assert mean == 2.0 and lo == 1.0 and hi == 5.0   # some resamples hold only "a" games, some only "b"
    mean, lo, hi = sceptic.boot_clusters([3.0, 3.0], ["a", "b"])
    assert (mean, lo, hi) == (3.0, 3.0, 3.0)


def test_group_share_is_high_when_games_in_a_group_are_alike_and_low_when_groups_mean_nothing():
    rng = np.random.default_rng(1)
    groups = ["a"] * 40 + ["b"] * 30 + ["c"] * 20 + [f"s{i}" for i in range(10)]
    level = {g: rng.normal(0, 3) for g in set(groups)}
    alike = [level[g] + rng.normal(0, 0.3) for g in groups]
    share, band, p = sceptic.group_share(alike, groups, reps=500)
    assert share > 0.9 and share > band and p < 0.01
    share, band, p = sceptic.group_share(rng.normal(0, 1, len(groups)), groups, reps=500)
    assert abs(share) < 0.1 and p > 0.05


def test_group_share_by_hand_and_none_when_it_cannot_be_worked_out():
    # two groups of two: means 1 and 5, within-group variance 0, so all the variation goes with the group
    assert sceptic.group_share([1.0, 1.0, 5.0, 5.0], ["a", "a", "b", "b"], reps=50)[0] == 1.0
    # balanced by hand: MSB = 4, MSW = 2, n = 2 -> (4 - 2) / (4 + 2) = 1/3
    assert abs(sceptic.group_share([0.0, 2.0, 2.0, 4.0], ["a", "a", "b", "b"], reps=50)[0] - 1 / 3) < 1e-9
    assert sceptic.group_share([1.0, 2.0, 3.0], ["a", "b", "c"]) is None  # every game its own group
    assert sceptic.group_share([1.0, 2.0, 3.0], ["a", "a", "a"]) is None  # one group
