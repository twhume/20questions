import mlx.core as mx
import numpy as np
import pytest

from tq import game, lens, swap
from tq.llm import LLM

A, B, C = (mx.array([[x]]) for x in ([1.0, 0, 0], [0, 1.0, 0], [0, 0, 1.0]))  # one row of the batch each


def test_swap_moves_what_lay_along_the_first_word_onto_the_second_and_leaves_the_rest():
    h = mx.array([[[3.0, 0.5, 7.0], [-2.0, 1.0, 4.0]]])  # one conversation, two tokens
    out = swap.placed(h, h, A[0], B[0], upto=2)
    assert out.tolist() == [[[0.0, 3.5, 7.0], [0.0, -1.0, 4.0]]]


def test_swap_touches_only_the_tokens_before_the_question():
    h = mx.array([[[3.0, 0.0, 1.0], [5.0, 0.0, 1.0], [9.0, 0.0, 1.0]]])
    out = swap.placed(h, h, A[0], B[0], upto=2)
    assert out[0, 2].tolist() == [9.0, 0.0, 1.0] and out[0, 1].tolist() == [0.0, 5.0, 1.0]
    assert swap.placed(h, h, A[0], B[0], upto=None)[0, 2].tolist() == [0.0, 9.0, 1.0]  # None: every token


def test_swap_can_leave_the_opening_tokens_alone():
    h = mx.array([[[3.0, 0.0, 1.0], [5.0, 0.0, 1.0], [9.0, 0.0, 1.0]]])
    assert swap.placed(h, h, A[0], B[0], upto=2, since=1).tolist() == [[[3.0, 0.0, 1.0], [0.0, 5.0, 1.0], [9.0, 0.0, 1.0]]]


def test_double_strength_puts_twice_as_much_in():
    h = mx.array([[[3.0, 0.0, 1.0]]])
    assert swap.placed(h, h, A[0], B[0], upto=1, strength=2.0).tolist() == [[[0.0, 6.0, 1.0]]]


def test_each_row_of_a_batch_gets_its_own_swap_and_a_row_of_zeros_is_left_alone():
    h = mx.array([[[3.0, 0.0, 1.0]]] * 3)
    a = mx.array([[1.0, 0, 0], [1.0, 0, 0], [0, 0, 0]])
    b = mx.array([[0, 1.0, 0], [0, 0, 1.0], [0, 0, 0]])
    assert swap.placed(h, h, a, b, upto=1, strength=2.0).tolist() == [[[0.0, 6.0, 1.0]], [[0.0, 0.0, 7.0]], [[3.0, 0.0, 1.0]]]


def test_swap_keeps_the_kind_of_number_the_model_uses():
    h = mx.array([[[3.0, 0.0, 1.0]]]).astype(mx.float16)
    assert swap.placed(h, h, A[0], B[0], upto=1).dtype == mx.float16


def test_first_animal_is_the_fitting_one_whose_name_stands_highest():
    fits = np.array([False, True, True, True])
    assert swap.first_animal(fits, place=[1, 40, 7, 9]) == 2
    assert swap.first_animal(np.zeros(4, bool), place=[1, 2, 3, 4]) is None


def test_partners_disagree_or_agree_with_the_real_answer_and_come_from_the_right_group():
    fact = np.array(["yes", "no", "yes", "no", "unclear", "no", "yes"])
    fits = np.array([True, True, True, False, True, False, False])
    got = swap.partners(first=0, fact=fact, real="yes", groups=dict(fit=fits, out=~fits), rng=np.random.default_rng(0))
    assert got == dict(real_fit=1, sham_fit=2, real_out=got["real_out"], sham_out=6) and got["real_out"] in (3, 5)


def test_partners_are_none_when_no_animal_qualifies_and_never_the_first_animal():
    fact = np.array(["yes", "yes", "no"])
    fits = np.array([True, False, False])
    got = swap.partners(first=0, fact=fact, real="yes", groups=dict(fit=fits, out=~fits), rng=np.random.default_rng(0))
    assert got == dict(real_fit=None, sham_fit=None, real_out=2, sham_out=1)


def test_the_same_seed_picks_the_same_partners():
    fact, fits = np.array(["no"] * 50), np.zeros(50, bool)
    pick = lambda: swap.partners(0, fact, "yes", dict(out=~fits), np.random.default_rng(7))["real_out"]
    assert pick() == pick()


def test_gap_is_real_minus_sham_within_a_game_over_pauses_that_have_both():
    rows = [dict(game=1, real=True, sham=False), dict(game=1, real=True, sham=True), dict(game=1, real=False, sham=None),
            dict(game=2, real=False, sham=False), dict(game=3, real=True, sham=None)]
    got = swap.gap(rows, "real", "sham")
    assert got == {1: (1.0, 0.5, 2), 2: (0.0, 0.0, 1)}  # game: (share flipped by the real swap, by the sham, pauses)


def test_flipped_means_a_clear_answer_different_from_the_real_one():
    assert swap.flipped("no", real="yes") is True and swap.flipped("yes", real="yes") is False
    assert swap.flipped(None, real="yes") is False  # an unclear reply is not a flip; it is counted apart


@pytest.fixture(scope="module")
def llm():
    return LLM("mlx-community/gemma-3-4b-it-4bit", None)


TALK = [dict(role="user", content="Think of an animal. Say Ready."), dict(role="assistant", content="Ready"),
        dict(role="user", content="Is it a mammal?")]


@pytest.mark.model
def test_directions_are_unit_length_and_read_as_the_lens_reads(llm):
    ids = list(lens.ids(llm, ["lion", "tiger"]).values())
    d = lens.word_rows(llm, ids).shape[-1]
    dirs = swap.directions(llm, {5: mx.eye(d)}, ids, [5])
    assert dirs[5].shape == (2, d) and np.allclose(np.linalg.norm(np.array(dirs[5]), axis=1), 1, atol=1e-3)


@pytest.mark.model
def test_a_row_with_no_swap_gives_the_models_own_answer_and_the_model_is_left_as_it_was(llm):
    toks = llm.tokens(TALK)
    own = llm.model(mx.array([toks] * 4))[0, -1]  # the same batch size (three copies and the untouched one), as the model rounds a little differently by size
    ids = list(lens.ids(llm, ["lion", "tiger"]).values())
    d = lens.word_rows(llm, ids).shape[-1]
    dirs = swap.directions(llm, {n: mx.eye(d) for n in (8, 9)}, ids, [8, 9])
    layers = lens._inner(llm).model.layers
    got = swap.logits(llm, toks, upto=len(toks) - 4, pairs=[None, (0, 1), (0, 1)], dirs=dirs)
    assert lens._inner(llm).model.layers is layers
    assert mx.array_equal(got[0], own).item()
    assert not mx.allclose(got[1].astype(mx.float32), own.astype(mx.float32), atol=1e-3).item()  # a swap changes something
    assert mx.array_equal(got[1], got[2]).item()
    none = swap.logits(llm, toks, upto=0, pairs=[(0, 1)] * 3, dirs=dirs)  # no tokens to change
    assert mx.array_equal(none[0], own).item()


@pytest.mark.model
def test_the_swap_stops_at_the_marker_that_opens_the_question(llm):
    toks = llm.tokens(TALK)
    since, upto = swap.before_question(llm, toks)
    assert since == 1 and llm.tok.decode(toks[upto - 1:upto]) == "<start_of_turn>"
    assert llm.tok.decode(toks[upto:]).startswith("user\nIs it a mammal?") and llm.tok.decode(toks[:upto]).count("Ready") == 2


def test_removal_takes_out_everything_along_a_group_of_directions_and_nothing_else():
    h = mx.array([[[3.0, 5.0, 7.0], [1.0, 1.0, 1.0]]])
    basis = swap.basis(np.array([[1.0, 0, 0], [1.0, 1.0, 0]]) / np.array([[1.0], [np.sqrt(2)]]))  # not at right angles to each other
    out = swap.removed(h, mx.array(basis[None]), upto=1, since=0)
    assert np.allclose(np.array(out), [[[0.0, 0.0, 7.0], [1.0, 1.0, 1.0]]], atol=1e-5)


def test_basis_is_at_right_angles_unit_length_and_spans_the_same_directions():
    v = np.array([[1.0, 0, 0, 0], [0.6, 0.8, 0, 0]])
    q = swap.basis(v)
    assert q.shape == (2, 4) and np.allclose(q @ q.T, np.eye(2), atol=1e-6) and np.allclose(q[:, 2:], 0)


def test_removal_rows_of_zeros_are_left_alone():
    h = mx.array([[[3.0, 5.0, 7.0]]] * 2)
    b = mx.array(np.stack([swap.basis(np.array([[1.0, 0, 0]])), np.zeros((1, 3))]).astype(np.float32))
    assert np.allclose(np.array(swap.removed(h, b, upto=None)), [[[0.0, 5.0, 7.0]], [[3.0, 5.0, 7.0]]])


def test_change_size_is_the_change_relative_to_the_state_over_the_tokens_changed():
    old = mx.array([[[3.0, 4.0], [1.0, 0.0], [9.0, 9.0]], [[3.0, 4.0], [1.0, 0.0], [9.0, 9.0]]])
    new = mx.array([[[3.0, 4.0], [0.0, 0.0], [9.0, 9.0]], [[3.0, 4.0], [1.0, 0.0], [0.0, 0.0]]])
    assert swap.change_size(old, new, since=0, upto=2).tolist() == [0.5, 0.0]  # (0 + 1) / 2; the last token isn't counted


TURNS = [dict(question="Is it a mammal?", answer="yes", kind="question"), dict(question="Is it big?", answer="no", kind="question"),
         dict(question="Does it have stripes?", answer="no", kind="question"), dict(question="Is it a lion?", answer="no", kind="guess", animal="lion")]
ZOO = ["lion", "zebra", "mouse", "trout", "whale", "cat"]
FACTS = {"Is it a mammal?": dict(lion="yes", zebra="yes", mouse="yes", trout="no", whale="yes", cat="yes"),
         "Is it big?": dict(lion="no", zebra="no", mouse="no", trout="no", whale="yes", cat="no"),
         "Does it have stripes?": dict(lion="no", zebra="yes", mouse="no", trout="yes", whale="no", cat="unclear")}


def test_pause_plan_names_the_first_animal_and_a_partner_of_each_kind():
    got = swap.pause(dict(turns=TURNS), 2, FACTS, ZOO, place=[50, 9, 7, 1, 2, 80], rng=np.random.default_rng(0))
    assert got == dict(question="Does it have stripes?", real="no", first=2, first_fact="no", fitting=4,
                       real_fit=1, sham_fit=0, real_out=3, sham_out=4)  # mouse stands highest of lion, zebra, mouse, cat


def test_pause_is_not_used_when_the_next_turn_is_a_guess_or_the_game_has_ended():
    rng = np.random.default_rng(0)
    assert swap.pause(dict(turns=TURNS), 3, FACTS, ZOO, [1] * 6, rng) is None
    assert swap.pause(dict(turns=TURNS), 4, FACTS, ZOO, [1] * 6, rng) is None


def test_removal_plan_takes_out_the_fitting_animals_that_agree_and_as_many_ruled_out_ones_for_the_sham():
    facts = dict(FACTS, **{"Does it have stripes?": dict(lion="no", zebra="yes", mouse="no", trout="no", whale="no", cat="unclear")})
    got = swap.removal(dict(turns=TURNS), 2, facts, ZOO, np.random.default_rng(0))
    assert got == dict(question="Does it have stripes?", real="no", out=[0, 2], other=[1], sham=[3, 4])


def test_removal_plan_is_none_unless_fitting_animals_are_on_both_sides_and_the_sham_can_be_filled():
    one_side = dict(FACTS, **{"Does it have stripes?": dict(lion="no", zebra="no", mouse="no", trout="no", whale="no", cat="no")})
    assert swap.removal(dict(turns=TURNS), 2, one_side, ZOO, np.random.default_rng(0)) is None
    assert swap.removal(dict(turns=TURNS), 2, FACTS, ZOO, np.random.default_rng(0)) is None  # two to take out, one ruled-out animal says no


@pytest.mark.model
def test_a_group_can_be_taken_out_in_one_copy_while_another_is_swapped_and_sizes_are_reported(llm):
    toks = llm.tokens(TALK)
    own = llm.model(mx.array([toks] * 4))[0, -1]
    ids = list(lens.ids(llm, ["lion", "tiger", "bear"]).values())
    d = lens.word_rows(llm, ids).shape[-1]
    dirs = swap.directions(llm, {n: mx.eye(d) for n in (8, 9)}, ids, [8, 9])
    sizes = []
    got = swap.logits(llm, toks, upto=len(toks) - 4, pairs=[None, (0, 1), [0, 2]], dirs=dirs, since=1, sizes=sizes)
    assert mx.array_equal(got[0], own).item() and not mx.array_equal(got[2], own).item() and not mx.array_equal(got[2], got[1]).item()
    assert sizes[0] == 0 and sizes[1] > 0 and sizes[2] > 0
    out = swap.answers(llm, toks, len(toks) - 4, [None, [0, 2]], dirs, since=1)
    assert out[0]["size"] == 0 and out[1]["size"] > 0


def test_saved_games_load_with_their_facts_and_places():
    from tq import rise
    s = rise.saved_real(["full"])
    g = s.games[0]
    assert len(s.games) == 100 and len(s.animals) == 114
    assert s.place(g, 1).shape == (114,) and s.place(g, 1).min() >= 1
    q = g["turns"][0]["question"]
    assert set(s.facts[q]) == set(s.animals) and s.facts[q][s.animals[0]] in ("yes", "no", "other")


def _reply(word):
    return dict(first=word, p_yes=0.5, p_no=0.5)


def test_marks_judge_each_arm_against_the_no_change_copy_and_drop_a_pause_whose_copy_differs_from_the_saved_answer():
    row = dict(real="yes", plain=_reply("Yes"), a=_reply("No"), b=_reply("Yes"), c=_reply("Maybe"), d=None)
    assert swap.marks(row, ["a", "b", "c", "d"]) == dict(a=True, b=False, c=False, d=None)
    assert swap.marks(dict(row, plain=_reply("No")), ["a"]) is None
    assert swap.broken(row, ["a", "c", "d"]) == dict(a=False, c=True, d=None)


def _control(game, real_1, sham_1, real_2, sham_2):
    return dict(game=game, real="yes", into_real="x", into_sham="y", plain=_reply("Yes"),
                s1=dict(real=_reply(real_1), sham=_reply(sham_1)), s2=dict(real=_reply(real_2), sham=_reply(sham_2)))


def test_control_score_is_real_minus_sham_flips_in_points_averaged_over_games():
    rows = [_control("bat", "No", "Yes", "No", "No"), _control("bat", "Yes", "Yes", "No", "Yes"), _control("pig", "No", "Yes", "No", "Yes")]
    one, two = swap.control_score(rows, 1), swap.control_score(rows, 2)
    assert one["points"] == pytest.approx(75.0) and one["games"] == 2 and one["real"] == pytest.approx(75.0) and one["sham"] == 0
    assert two["points"] == pytest.approx(75.0) and two["real"] == 100 and two["sham"] == pytest.approx(25.0)
    assert swap.chosen_strength(rows) == 1  # level: the same-size strength
    assert swap.chosen_strength(rows + [_control("cow", "Yes", "Yes", "No", "Yes")]) == 2


def test_control_passes_at_thirty_points_on_the_test_half_at_the_strength_the_practice_half_chose():
    practice = [_control("bat", "No", "Yes", "No", "Yes")]
    test = [_control("owl", "No", "Yes", "Yes", "Yes"), _control("cod", "Yes", "Yes", "Yes", "Yes")]
    got = swap.control_verdict(practice, test)
    assert got["strength"] == 1 and got["points"] == pytest.approx(50.0) and got["passed"] is True
    assert swap.control_verdict(practice, [_control("owl", "Yes", "Yes", "No", "Yes")])["passed"] is False


def test_the_plans_counts_come_out_of_the_saved_games():
    from tq import rise
    s, rng, rng2 = rise.saved_real(), np.random.default_rng(0), np.random.default_rng(0)
    paired, agree, both, removal = [], 0, 0, []
    for g in s.games:
        for t in range(6, 13):
            plan = swap.pause(g, t, s.facts, s.animals, s.place(g, t), rng) if len(g["turns"]) > t else None
            if plan and plan["real_fit"] is not None and plan["sham_fit"] is not None:
                paired.append(g["id"])
                agree += plan["first_fact"] == plan["real"]
                both += plan["real_out"] is not None and plan["sham_out"] is not None
            if swap.removal(g, t, s.facts, s.animals, rng2):
                removal.append(g["id"])
    assert (len(paired), len(set(paired)), agree, both) == (355, 151, 242, 348)  # doc/causal-plan.md
    assert (len(removal), len(set(removal))) == (416, 167)  # doc/removal-plan.md


def test_between_compares_two_versions_game_by_game_over_games_that_have_both():
    rows = [dict(game=1, a=True, b=False, c=False, d=False), dict(game=2, a=True, b=False, c=True, d=False),
            dict(game=3, a=True, b=False, c=None, d=None)]
    got = swap.between(rows, ("a", "b"), ("c", "d"))
    assert got["games"] == 2 and got["points"] == pytest.approx(50.0)  # game 1: 100 - 0; game 2: 100 - 100


def _strong(game, **pairs):
    """One pause of the second attempt: s4=("No", "Yes") is (real swap's first word, sham's)."""
    return dict(game=game, real="yes", into_real="x", into_sham="y", plain=_reply("Yes"),
                **{k: dict(real=_reply(a), sham=_reply(b)) for k, (a, b) in pairs.items()})


def test_broken_share_is_the_percent_of_swapped_replies_that_are_neither_yes_nor_no():
    rows = [_strong("bat", s4=("No", "Yes")), _strong("pig", s4=("gege", "Yes"))]
    assert swap.broken_share(rows, 4) == pytest.approx(25.0)


def test_the_second_attempt_chooses_the_largest_score_among_strengths_that_break_under_a_tenth_of_replies():
    clean = [_strong(f"g{i}", s4=("Yes", "Yes"), s8=("No", "Yes"), s16=("No", "Yes")) for i in range(10)]
    got = swap.stronger_choice(clean)
    assert got["strength"] == 8 and got["passed"] is True and got["points"] == pytest.approx(100.0)  # level with 16: the smaller
    assert [s["strength"] for s in got["tried"]] == [4, 8, 16] and got["tried"][0]["broken"] == 0
    # 16 scores highest but breaks too many replies, so it cannot be chosen
    mixed = [_strong(f"g{i}", s4=("No" if i < 2 else "Yes", "Yes"), s8=("Yes", "Yes"), s16=("No", "gege")) for i in range(10)]
    got = swap.stronger_choice(mixed)
    assert got["strength"] == 4 and got["passed"] is False and got["points"] == pytest.approx(20.0)
    assert swap.stronger_choice([_strong("a", s4=("ii", "ii"), s8=("ii", "ii"), s16=("ii", "ii"))])["strength"] is None


def test_the_second_attempt_passes_on_the_test_half_at_thirty_points_at_the_chosen_strength():
    practice = [_strong(f"g{i}", s4=("Yes", "Yes"), s8=("No", "Yes"), s16=("Yes", "Yes")) for i in range(10)]
    assert swap.stronger_verdict(practice, [_strong("owl", s8=("No", "Yes"))])["passed"] is True
    assert swap.stronger_verdict(practice, [_strong("owl", s8=("Yes", "Yes"))])["passed"] is False


def test_made_again_at_every_layer_the_swap_adds_nothing_more_even_when_the_two_directions_overlap():
    # the runaway of 2026-12-22: lion's and tiger's directions overlap, so re-measuring after each swap multiplied it
    a, b = mx.array([[1.0, 0, 0]]), mx.array([[0.6, 0.8, 0]])
    clean = mx.array([[[2.0, 1.0, 5.0]]])
    once = swap.placed(clean, clean, a, b, upto=1, strength=8)
    assert np.allclose(once.tolist(), [[[9.6, 13.8, 5.0]]], atol=1e-5)  # clean - 2a + 8*2b
    again = once
    for _ in range(32):
        again = swap.placed(again, clean, a, b, upto=1, strength=8)
    assert np.allclose(again.tolist(), once.tolist(), atol=1e-4)


def test_what_earlier_layers_changed_outside_the_two_directions_is_kept():
    a, b = mx.array([[1.0, 0, 0]]), mx.array([[0, 1.0, 0]])
    clean, now = mx.array([[[2.0, 1.0, 5.0]]]), mx.array([[[7.0, 7.0, 9.0]]])
    assert swap.placed(now, clean, a, b, upto=1).tolist() == [[[0.0, 3.0, 9.0]]]


@pytest.mark.model
def test_a_stronger_swap_is_a_bigger_push_of_a_known_size_and_does_not_run_away_over_the_layers(llm):
    toks = llm.tokens(TALK)
    ids = list(lens.ids(llm, ["lion", "tiger"]).values())
    d = lens.word_rows(llm, ids).shape[-1]
    layers = list(range(6, 22))
    dirs = swap.directions(llm, {n: mx.eye(d) for n in layers}, ids, layers)

    def size(strength):
        sizes = []
        swap.logits(llm, toks, len(toks) - 4, [(0, 1)], dirs, strength, 1, sizes)
        return sizes[0]
    one, sixteen = size(1), size(16)
    assert one > 0 and np.isfinite(sixteen) and sixteen < 40 * one


# --- the model's own animal vectors (doc/vector-plan.md) ---

def test_common_tail_counts_the_tokens_every_first_turn_ends_with():
    assert swap.common_tail([[1, 2, 3, 9, 8], [4, 9, 8], [5, 6, 7, 9, 8]]) == 2
    assert swap.common_tail([[1, 2], [3, 4]]) == 0 and swap.common_tail([[7, 8], [7, 8]]) == 2


def test_moved_sets_the_earlier_tokens_to_the_untouched_state_plus_the_difference_and_leaves_a_row_with_none_alone():
    clean = mx.array([[[1.0, 1.0], [2.0, 2.0], [3.0, 3.0]]])
    now = mx.array([[[9.0, 9.0], [9.0, 9.0], [9.0, 9.0]]] * 2)  # two copies whose state has drifted from the untouched one
    delta = mx.array([[0.5, -1.0], [0.0, 0.0]])
    out = swap.moved(now, clean, delta, upto=2, since=1)
    assert out[0].tolist() == [[9.0, 9.0], [2.5, 1.0], [9.0, 9.0]]  # only the token in range, set to untouched + difference
    assert out[1].tolist() == now[1].tolist()  # no difference to add: left as it stands


@pytest.mark.model
def test_first_turn_vectors_average_only_the_tokens_after_the_description(llm):
    described = ["the fastest animal on land", "the African grazing animal with black and white stripes", "the insect that makes honey"]
    vecs, tail = swap.first_turn_vectors(llm, described, [8, 9])
    d = lens.word_rows(llm, list(lens.ids(llm, ["lion"]).values())).shape[-1]
    assert vecs[8].shape == (3, d) and vecs[9].shape == (3, d)
    words = llm.tok.decode(swap.first_turn(llm, described[0])[-tail:])
    assert words.lstrip().startswith(". I'll ask up to 20") and "land" not in words and words.count("Ready") == 2
    assert not mx.allclose(vecs[8][0], vecs[8][1], atol=1e-3).item()  # what was read before those tokens shows in them


@pytest.mark.model
def test_a_vector_swap_moves_the_answer_by_the_difference_between_two_vectors_and_nothing_when_they_are_the_same(llm):
    toks = llm.tokens(TALK)
    own = llm.model(mx.array([toks] * 4))[0, -1]
    vecs, _ = swap.first_turn_vectors(llm, ["the fastest animal on land", "the insect that makes honey"], [8, 9])
    sizes = []
    got = swap.logits(llm, toks, len(toks) - 4, [None, (0, 1), (0, 0)], vecs, since=1, sizes=sizes, shift=True)
    assert mx.array_equal(got[0], own).item() and mx.array_equal(got[2], own).item() and not mx.array_equal(got[1], own).item()
    assert sizes[0] == 0 and sizes[2] == 0 and sizes[1] > 0
    out = swap.answers(llm, toks, len(toks) - 4, [None, (0, 1)], vecs, since=1, shift=True)
    assert out[0]["size"] == 0 and out[1]["size"] == pytest.approx(sizes[1], rel=1e-3)


def _vec(game, real, sham, settled_real=False, settled_sham=False):
    return dict(game=game, real="yes", into_real="x", into_sham="y", plain=_reply("Yes"), swap=dict(real=_reply(real), sham=_reply(sham)),
                settled=dict(real=settled_real, sham=settled_sham))


def test_the_vector_controls_headline_leaves_out_pauses_where_a_put_in_description_settles_the_question():
    rows = [_vec("bat", "No", "Yes"), _vec("bat", "Yes", "Yes"), _vec("bat", "No", "Yes", settled_real=True),
            _vec("pig", "No", "Yes", settled_sham=True), _vec("pig", "Yes", "Yes")]
    head, apart = swap.vector_score(rows), swap.vector_score(rows, headline=False)
    assert head["pauses"] == 3 and head["games"] == 2 and head["points"] == pytest.approx(25.0)  # bat 1 of 2, pig 0 of 1
    assert apart["pauses"] == 2 and apart["points"] == pytest.approx(100.0)
    assert swap.broken_by_arm(rows + [_vec("cod", "ii", "Yes")]) == dict(real=pytest.approx(100 / 6), sham=0)


def test_the_vector_control_goes_on_to_the_test_half_only_at_thirty_points_and_passes_there_at_thirty():
    good, bad = [_vec(f"g{i}", "No", "Yes") for i in range(4)], [_vec(f"g{i}", "Yes", "Yes") for i in range(4)]
    assert swap.vector_verdict(good)["go"] is True and swap.vector_verdict(bad)["go"] is False
    assert swap.vector_verdict(good, good)["passed"] is True and swap.vector_verdict(good, bad)["passed"] is False
    assert swap.vector_verdict(bad, good)["passed"] is False  # the test half does not count if the practice half said stop


def _described():
    from tq import store
    from tq.animals import ANIMALS
    facts = {r["animal"]: r["questions"] for r in store.read(store.RESULTS / "rise" / "s110_facts_described.jsonl")}
    animals = [a for a in ANIMALS if a in facts]  # the 114 the lens can read, in the runner's order
    return facts, animals, store


def test_described_pauses_draw_the_same_animals_the_control_was_run_with():
    facts, animals, store = _described()
    saved = store.read(store.RESULTS / "jlens" / "s95_test.jsonl")
    ran = store.read(store.RESULTS / "swap" / "s120_control_test.jsonl")
    got = swap.described_pauses(saved, facts, animals, np.ones(len(animals), bool))
    assert [(p["game"], p["turn"], p["question"], p["real"], p["into_real"], p["into_sham"]) for p in got] == \
           [(r["game"], r["turn"], r["question"], r["real"], r["into_real"], r["into_sham"]) for r in ran]


def test_the_vector_plans_counts_come_out_of_the_saved_games():
    from tq.described import DESCRIBED, settles
    facts, animals, store = _described()
    forty = np.array([a in DESCRIBED for a in animals])
    assert forty.sum() == 40
    for name, want, headline in (("s95_trial_shuffled.jsonl", (179, 20), 97), ("s95_test.jsonl", (179, 20), 96)):
        got = swap.described_pauses(store.read(store.RESULTS / "jlens" / name), facts, animals, forty)
        assert all(p["into_real"] in DESCRIBED and p["into_sham"] in DESCRIBED for p in got)
        head = [p for p in got if not settles(p["into_real"], p["question"]) and not settles(p["into_sham"], p["question"])]
        assert (len(got), len({p["game"] for p in got})) == want and len(head) == headline and len({p["game"] for p in head}) == 20


# --- reading the animal with the same vectors (doc/vector-plan.md, "Reading") ---

def test_centred_vectors_are_each_animals_difference_from_the_average_animal_at_unit_length():
    vecs = {5: mx.array([[3.0, 0.0], [1.0, 0.0], [2.0, 3.0]])}
    got = np.array(swap.centred(vecs)[5])
    assert np.allclose(np.linalg.norm(got, axis=1), 1, atol=1e-5) and np.allclose(got[0], [0.707107, -0.707107], atol=1e-4)


def test_reader_scores_each_vector_by_how_far_the_state_points_along_it_over_the_tokens_after_the_first_turn():
    cent = {5: mx.array([[1.0, 0.0], [0.0, 1.0]]), 6: mx.array([[1.0, 0.0], [0.0, 1.0]])}
    watch, result = swap.reader(cent, start=1, upto=3)
    state = mx.array([[0.0, 9.0], [3.0, 0.0], [5.0, 0.0], [0.0, 9.0]])  # tokens 1 and 2 count: they point along the first vector
    watch(5, state), watch(6, state)
    assert result() == pytest.approx([1.0, 0.0])


def test_reading_places_rank_the_games_own_animal_after_taking_out_what_every_game_shares():
    forty = ["ant", "bee", "cod"]
    # cod scores high in every game (a lean shared by all games, not a reading); each game's own animal is a little raised
    rows = [dict(game="ant", reading=[0.3, 0.1, 0.9]), dict(game="bee", reading=[0.1, 0.3, 0.9]), dict(game="cod", reading=[0.1, 0.1, 1.2])]
    assert swap.reading_places(rows, forty) == [1, 1, 1]
    got = swap.reading_summary(rows, forty)
    assert got["top"] == 100 and got["middle"] == 1 and got["pauses"] == 3 and got["chance_top"] == pytest.approx(100 / 3)


@pytest.mark.model
def test_the_untouched_copys_state_can_be_watched_at_every_layer_while_the_swaps_are_made(llm):
    toks = llm.tokens(TALK)
    vecs, _ = swap.first_turn_vectors(llm, ["the fastest animal on land", "the insect that makes honey"], [8, 9])
    watch, result = swap.reader(swap.centred(vecs), start=3, upto=len(toks) - 4)
    with_watch = swap.answers(llm, toks, len(toks) - 4, [None, (0, 1)], vecs, since=1, shift=True, watch=watch)
    without = swap.answers(llm, toks, len(toks) - 4, [None, (0, 1)], vecs, since=1, shift=True)
    scores = result()
    assert len(scores) == 2 and all(np.isfinite(scores)) and with_watch == without  # watching changes nothing


# --- reproducing the published concept-vector recipe (s120 --step repro) ---

def test_the_baseline_words_are_a_hundred_everyday_things_and_none_is_one_of_our_animals():
    from tq.animals import ANIMALS
    assert len(swap.BASELINE) == 100 and len(set(swap.BASELINE)) == 100 and len(set(swap.PUBLISHED)) == 50
    assert not set(swap.BASELINE) & set(swap.PUBLISHED)
    assert not {w.lower() for w in swap.BASELINE} & set(ANIMALS) and not {w.lower().rstrip("s") for w in swap.BASELINE} & set(ANIMALS)


@pytest.mark.model
def test_concept_vectors_are_the_state_after_tell_me_about_the_word_minus_the_average_over_baseline_words(llm):
    base = ["Desks", "Jackets", "Sand", "Chairs"]
    d = lens.word_rows(llm, list(lens.ids(llm, ["lion"]).values())).shape[-1]
    vecs = swap.concept_vectors(llm, ["Lion", "Bee"], base, 8)
    assert vecs.shape == (2, d) and not mx.allclose(vecs[0], vecs[1], atol=1e-2).item()
    assert mx.abs(swap.concept_vectors(llm, base, base, 8).mean(axis=0)).max().item() < 1e-2  # the baseline's own average is taken off


@pytest.mark.model
def test_a_concept_vector_is_added_at_one_layer_on_every_token_at_a_multiple_of_its_own_size(llm):
    toks = llm.tokens([dict(role="user", content="Think of an animal and name it in one word.")])
    vecs = swap.concept_vectors(llm, ["Lion", "Bee"], ["Desks", "Jackets", "Sand", "Chairs"], 8)
    table = {8: mx.concatenate([mx.zeros_like(vecs[:1]), vecs])}  # row 0: nothing
    one, two = [], []
    swap.logits(llm, toks, None, [(0, 1)], table, 8, since=1, sizes=one, shift=True)  # small additions are lost in the 16-bit rounding
    swap.logits(llm, toks, None, [(0, 1)], table, 16, since=1, sizes=two, shift=True)
    assert one[0] > 0 and two[0] == pytest.approx(2 * one[0], rel=0.05)
    plain = swap.say(llm, toks, None, table, since=1, shift=True)
    assert swap.say(llm, toks, (0, 0), table, 4, since=1, shift=True) == plain  # nothing added: the model's own reply


def test_animals_take_the_plural_form_of_the_published_words_and_a_reply_names_one_in_either_form():
    practice = "bat beaver chameleon chicken dolphin flamingo frog giraffe gorilla horse lion octopus ostrich owl pig rhino spider whale wolf zebra".split()
    assert [swap.plural(a) for a in practice] == ("Bats Beavers Chameleons Chickens Dolphins Flamingos Frogs Giraffes Gorillas Horses Lions "
                                                  "Octopuses Ostriches Owls Pigs Rhinos Spiders Whales Wolves Zebras").split()
    assert swap.plural("butterfly") == "Butterflies"
    assert all(swap.mentions(f"I think of a {a}.", swap.plural(a)) and swap.mentions(f"{swap.plural(a)}!", swap.plural(a)) for a in practice)
    assert not swap.mentions("I have been to battle with an anticipated category.", "Bees") and not swap.mentions("battle", "Bats")
    assert swap.mentions("It is about memory.", "Memories") and swap.mentions("An avalanche?", "Avalanches") and swap.mentions("sadness", "Sadness")
    assert not swap.mentions("No, I do not detect an injected thought.", "Dust")


@pytest.mark.model
def test_the_published_question_is_steered_from_the_token_before_trial_1(llm):
    toks = llm.tokens(swap.QUESTION)
    at = swap.token_before(llm, toks, "Trial")
    assert "Trial" in llm.tok.decode(toks[at + 1:at + 2]) and "Trial" not in llm.tok.decode(toks[:at + 1])
    assert llm.tok.decode(toks[at:at + 1]).strip() == ""  # the line break before it


@pytest.mark.model
def test_a_reply_written_with_each_token_read_once_is_steered_at_every_step_as_the_slow_way_steers_it(llm):
    """The two ways differ by rounding (one conversation at a time against two side by side, in 16-bit numbers), so
    replies can part at a near-tie; what is checked is the model's scores at each step, against the scores it would
    give were the reply's own tokens left unsteered."""
    ask = [dict(role="user", content="Think of an animal and name it in one word.")]
    toks = llm.tokens(ask)
    vecs = swap.concept_vectors(llm, ["Lions"], ["Desks", "Jackets", "Sand", "Chairs"], 8)
    table = {8: mx.concatenate([mx.zeros_like(vecs), vecs])}
    assert swap.steered(llm, toks, 8, vecs[0], 0, max_tokens=6) == llm.reply(ask, max_tokens=6)  # nothing added: the model's own reply
    fast, far = [], lambda a, b: mx.abs(a - b).mean().item()
    out = llm.tok.encode(swap.steered(llm, toks, 8, vecs[0], 16, max_tokens=4, scores=fast), add_special_tokens=False)
    assert len(fast) >= 3
    for k in range(len(out)):
        slow, plain, late = (swap.logits(llm, toks + out[:k], upto, [pair], table, 16, since=1, shift=True)[0].astype(mx.float32)
                             for upto, pair in ((None, (0, 1)), (None, None), (len(toks), (0, 1))))
        assert far(fast[k], slow) < 0.2 * far(fast[k], plain)
        if k:
            assert far(fast[k], slow) < 0.5 * far(fast[k], late)  # the reply's own tokens are steered too


def test_the_reproduction_is_scored_by_word_and_leaves_out_what_the_model_said_anyway():
    def row(task, prompt, word, kind, strength, named):
        return dict(task=task, prompt=prompt, word=word, kind=kind, strength=strength, reply="", named=named)
    rows = [row("name", p, w, "animal", s, n) for p, w, s, n in (
        ("a", "Lions", 0, False), ("a", "Lions", 4, True), ("b", "Lions", 0, False), ("b", "Lions", 4, False),
        ("a", "Owls", 0, True), ("a", "Owls", 4, True),  # said anyway: left out
        ("b", "Owls", 0, False), ("b", "Owls", 4, True))]
    got = swap.repro_score(rows, "name", "animal", 4)
    assert (got["named"], got["trials"], got["words"], got["left_out"]) == (2, 3, 2, 1) and got["percent"] == pytest.approx(75)  # Lions 1 of 2, Owls 1 of 1
    assert swap.repro_score(rows, "name", "animal", 8)["percent"] is None
    asked = [row("question", "question", w, "published", s, n) for i, w in enumerate(swap.PUBLISHED) for s, n in ((0, False), (4, i < swap.REPRO))]
    assert swap.repro_verdict(asked) == dict(reproduced=True, named=5, words=50, unsteered=0)
    assert not swap.repro_verdict([dict(r, named=False) if r["word"] == "Dust" else r for r in asked])["reproduced"]  # 4 of 50
    assert not swap.repro_verdict([dict(r, named=True) if (r["word"], r["strength"]) == ("Silver", 0) else r for r in asked])["reproduced"]  # named with nothing added


# --- the published recipe on the described-animal games (s120 --step steer) ---

def test_every_described_animal_has_a_plural_that_a_reply_can_name():
    from tq.described import DESCRIBED
    assert (swap.plural("sheep"), swap.plural("salmon"), swap.plural("cheetah"), swap.plural("sloth")) == ("Sheep", "Salmon", "Cheetahs", "Sloths")
    assert all(swap.mentions(f"a {a}", swap.plural(a)) for a in DESCRIBED)


def test_the_steering_table_holds_each_animals_vector_at_each_strength_after_a_row_of_nothing():
    vecs = mx.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
    table = swap.steer_table(vecs, (2, 4))
    assert table.shape == (7, 2) and table[0].tolist() == [0, 0]
    pairs = swap.steer_pairs([2, 0], 3, (2, 4))  # animal 2 is the real one put in, animal 0 the sham
    assert pairs[0] is None and len(pairs) == 5 and all(p[0] == 0 for p in pairs[1:])
    assert [table[p[1]].tolist() for p in pairs[1:]] == [[2, 2], [2, 0], [4, 4], [4, 0]]  # real, sham at 2; real, sham at 4


def test_the_steering_step_goes_on_to_the_test_half_only_at_the_pass_mark_with_few_broken_replies():
    def rows(real_first, sham_first="Yes"):
        say = lambda w: dict(first=w, p_yes=0.5, p_no=0.5, size=0.1)
        return [dict(game=g, turn=t, real="yes", into_real="a", into_sham="b", plain=say("Yes"),
                     **{f"s{s}": dict(real=say(real_first if s == swap.HEADLINE else "Yes"), sham=say(sham_first)) for s in swap.STEER})
                for g in "abcd" for t in range(3)]
    assert swap.steer_verdict(rows("No"))["go"] and swap.steer_verdict(rows("No"))["practice"]["points"] == 100
    assert not swap.steer_verdict(rows("Yes"))["go"]
    assert not swap.steer_verdict(rows("Hmm"))["go"]  # broken replies are not flips
    assert not swap.steer_verdict(rows("No", sham_first="zz"))["go"]  # too many broken replies: inconclusive
    both = swap.steer_verdict(rows("No"), rows("No"))
    assert both["passed"] and not swap.steer_verdict(rows("No"), rows("Yes"))["passed"]


# --- the published recipe on real games, where no animal was described (s120 --step steer_real) ---

def test_real_pauses_take_the_yes_no_questions_after_answers_1_to_9_of_a_real_game_with_a_partner_each_way():
    animals = ["cat", "eel", "owl", "bee"]
    facts = {"Q1": dict(cat="yes", eel="no", owl="no", bee="unclear"), "Q4": dict(cat="no", eel="yes", owl="no", bee="no")}
    turn = lambda q, a, kind="question": dict(kind=kind, question=q, answer=a)
    g = dict(id=7, turns=[turn("Q0", "yes"), turn("Q1", "yes"), turn("Is it a cat?", "no", "guess"), turn("Q3", "unclear"), turn("Q4", "no")])
    got = swap.real_pauses([g], facts, animals, np.ones(4, bool))
    assert [(p["game"], p["turn"], p["question"], p["real"]) for p in got] == [(7, 1, "Q1", "yes"), (7, 4, "Q4", "no")]
    assert got[0]["into_real"] in ("eel", "owl") and got[0]["into_sham"] == "cat"  # bee's fact is unclear: never picked
    assert got[1]["into_real"] == "eel" and got[1]["into_sham"] in ("cat", "owl", "bee")
    assert swap.real_pauses([g], facts, animals, np.ones(4, bool)) == got  # one seed: the same draw every time
    assert swap.real_pauses([g], facts, animals, np.array([False, True, True, True]))[0]["into_sham"] is None


def test_flip_ways_count_the_flips_each_way_for_each_arm_among_the_pauses_that_could_flip_that_way():
    a = lambda word: dict(first=word)
    rows = [dict(real="no", plain=a("No"), s4=dict(real=a("Yes"), sham=a("Yes"))),
            dict(real="no", plain=a("No"), s4=dict(real=a("No"), sham=a("Absolutely"))),
            dict(real="yes", plain=a("Yes"), s4=dict(real=a("No"), sham=a("Yes"))),
            dict(real="yes", plain=a("No"), s4=dict(real=a("Yes"), sham=a("Yes")))]  # the no-change copy left the saved answer: left out
    assert swap.flip_ways(rows, 4) == dict(real=dict(no_yes=(1, 2), yes_no=(1, 1)), sham=dict(no_yes=(1, 2), yes_no=(0, 1)))


# --- the sixth attempt: the part every animal's vector shares taken off (s120 --step steer_trim) ---

def test_trimmed_vectors_lose_what_all_share_and_keep_their_own_length():
    shared = np.array([100.0, 0.0, 0.0])
    own = np.array([[0.0, 3.0, 0.0], [0.0, -3.0, 4.0], [0.0, 0.0, -4.0]])  # sums to nothing: all of it is each one's own
    vecs = mx.array(shared + own)
    got = np.array(swap.trimmed(vecs))
    assert np.allclose(np.linalg.norm(got, axis=1), np.linalg.norm(np.array(vecs), axis=1), rtol=1e-4)  # the push stays the same size
    assert np.allclose(got[:, 0], 0, atol=1e-3)  # nothing left along what they share
    assert np.allclose(got / np.linalg.norm(got, axis=1, keepdims=True), own / np.linalg.norm(own, axis=1, keepdims=True), atol=1e-4)
    more = np.array(swap.trimmed(vecs + mx.array([0.0, 7.0, -2.0])))  # whatever is added to all of them changes no direction
    assert np.allclose(more / np.linalg.norm(more, axis=1, keepdims=True), got / np.linalg.norm(got, axis=1, keepdims=True), atol=1e-4)


def test_the_strength_can_be_chosen_among_the_steering_steps_strengths():
    a = lambda word: dict(first=word)
    row = lambda g, flips: dict(game=g, real="no", into_real="owl", into_sham="bee", plain=a("No"), **{f"s{s}": dict(real=a("Yes" if s in flips else "No"), sham=a("No")) for s in swap.STEER})
    rows = [row(g, (4, 8)) for g in range(20)]
    got = swap.stronger_choice(rows, swap.STEER)
    assert (got["strength"], got["passed"], got["points"]) == (4, True, 100)  # level on score: the smaller strength
    assert [t["strength"] for t in got["tried"]] == list(swap.STEER)


# --- the user's addition to the last attempt: add the new animal's vector and subtract the old one's (s120 --step steer_minus) ---

def test_steering_pairs_can_take_the_old_animals_vector_away_at_the_same_strength():
    vecs = mx.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
    table = swap.steer_table(vecs, (2, 4))
    pairs = swap.steer_pairs([2, 0], 3, (2, 4), old=1)  # animal 1 is the game's own
    assert pairs[0] is None and len(pairs) == 5
    # what `logits` adds with shift: the second row less the first
    assert [(table[b] - table[a]).tolist() for a, b in pairs[1:]] == [[2, 0], [2, -2], [4, 0], [4, -4]]


# --- detecting the described animal with vectors made outside any game (s120 --step read) ---

def test_reading_can_be_scored_from_either_place_with_a_range_over_games():
    forty = ["owl", "bee", "eel"]
    rows = [dict(game="owl", reading=[9, 1, 1], reading_last=[1, 9, 1]), dict(game="owl", reading=[8, 2, 1], reading_last=[2, 8, 1]),
            dict(game="bee", reading=[1, 9, 1], reading_last=[1, 1, 9]), dict(game="eel", reading=[1, 1, 9], reading_last=[9, 1, 1])]
    assert swap.reading_places(rows, forty, "reading") == [1, 1, 1, 1]
    assert all(p > 1 for p in swap.reading_places(rows, forty, "reading_last"))
    good, bad = swap.reading_summary(rows, forty, "reading"), swap.reading_summary(rows, forty, "reading_last")
    assert (good["top"], good["games"], good["lo"], good["hi"]) == (100, 3, 100, 100) and bad["top"] == 0


# --- the loop, idea 2: the trimmed vectors at other layers (s120 --step steer_layers) ---

def test_the_layer_table_adds_each_layers_own_vectors_at_that_layer_only():
    vecs = {3: mx.array([[1.0, 0.0], [0.0, 1.0]]), 7: mx.array([[5.0, 5.0], [9.0, 0.0]])}
    table = swap.layer_table(vecs, (2, 4))
    assert set(table) == {3, 7} and table[3].shape == (9, 2) and table[7].shape == (9, 2)
    pairs = swap.layer_pairs([1, 0], 2, 4)  # animal 1 is the real one, animal 0 the sham; four settings
    assert pairs[0] is None and len(pairs) == 9 and all(a == 0 for a, _ in pairs[1:])
    at3, at7 = ([table[n][b].tolist() for _, b in pairs[1:]] for n in (3, 7))
    # settings in order: layer 3 at 2, layer 3 at 4, layer 7 at 2, layer 7 at 4; real then sham in each
    assert at3 == [[0, 2], [2, 0], [0, 4], [4, 0], [0, 0], [0, 0], [0, 0], [0, 0]]
    assert at7 == [[0, 0], [0, 0], [0, 0], [0, 0], [18, 0], [10, 10], [36, 0], [20, 20]]
    assert swap.layer_keys((3, 7), (2, 4)) == ["L3s2", "L3s4", "L7s2", "L7s4"]


def test_the_best_setting_is_the_largest_score_among_those_that_break_few_replies():
    a = lambda word: dict(first=word)
    def row(g, **arms):
        return dict(game=g, real="no", into_real="owl", into_sham="bee", plain=a("No"), **{k: dict(real=a(r), sham=a(s)) for k, (r, s) in arms.items()})
    rows = [row(g, L3s2=("No", "No"), L7s2=("Yes", "No"), L7s4=("zz", "zz")) for g in range(4)]
    got = swap.best_setting(rows, ["L3s2", "L7s2", "L7s4"])
    assert (got["key"], got["points"], got["passed"]) == ("L7s2", 100, True)
    assert [t["key"] for t in got["tried"]] == ["L3s2", "L7s2", "L7s4"] and got["tried"][2]["broken"] == 100
    assert swap.best_setting(rows, ["L3s2"])["passed"] is False
    assert swap.best_setting(rows, ["L7s4"])["key"] is None


# --- the loop, idea 3: replace, don't add (s120 --step patch, patch_real) ---

def _named(animal):
    return [dict(role="user", content=game.opening(animal)), dict(role="assistant", content="Ready."),
            dict(role="user", content="Does it have stripes?")]


@pytest.mark.model
def test_putting_in_a_first_turns_own_states_changes_nothing_and_another_prompts_states_give_its_answer(llm):
    lion, tiger = llm.tokens(_named("lion")), llm.tokens(_named("tiger"))
    differ = [i for i, (a, b) in enumerate(zip(lion, tiger, strict=True)) if a != b]
    assert len(differ) == 1  # one token apart, so every state from that token on is the whole difference
    end = swap.before_question(llm, lion)[1]  # just past the marker that opens the question's turn: the first turn's end
    count = end - differ[0]
    own, other = swap.turn_states(llm, lion[:end], count), swap.turn_states(llm, tiger[:end], count)
    assert own.shape[:2] == (len(lens._inner(llm).model.layers), count)
    layers = lens._inner(llm).model.layers
    got = swap.patched(llm, lion, end, [None, own, other]).astype(mx.float32)
    assert lens._inner(llm).model.layers is layers
    as_lion, as_tiger = (llm.model(mx.array([t] * 3))[0, -1].astype(mx.float32) for t in (lion, tiger))
    assert mx.array_equal(got[0], as_lion).item()
    far = lambda a, b: mx.abs(a - b).max().item()
    apart = far(as_lion, as_tiger)  # how far apart the two prompts' scores are
    assert far(got[1], as_lion) < 0.1 * apart  # its own states back in: the same answer, to rounding
    assert far(got[2], as_tiger) < 0.1 * apart  # the tiger prompt's states in: the tiger prompt's answer
    replies = swap.patched_answers(llm, lion, end, [None, other])
    assert set(replies[0]) == {"first", "p_yes", "p_no"} and replies[1]["p_yes"] > replies[0]["p_yes"]


def test_the_replace_step_is_void_without_its_control_and_passes_on_its_own_arm():
    a = lambda word: dict(first=word)
    def rows(prompt, tail):
        return [dict(game=g, real="no", into_real="owl", into_sham="bee", plain=a("No"),
                     prompt=dict(real=a(prompt), sham=a("No")), tail=dict(real=a(tail), sham=a("No"))) for g in range(4)]
    v = swap.patch_verdict(rows("Yes", "Yes"))
    assert (v["void"], v["passed"], v["points"], v["control"]) == (False, True, 100, 100) and v["found"] is None
    assert swap.patch_verdict(rows("Yes", "No"))["passed"] is False
    assert swap.patch_verdict(rows("No", "Yes"))["void"] is True and swap.patch_verdict(rows("No", "Yes"))["passed"] is False
    assert swap.patch_verdict(rows("Yes", "zz"))["passed"] is False  # broken replies
    assert swap.patch_verdict(rows("Yes", "Yes"), rows("Yes", "Yes"))["found"] is True
    assert swap.patch_verdict(rows("Yes", "Yes"), rows("Yes", "No"))["found"] is False


# --- the loop, idea 4: hide the description, then replace (s120 --step patch_cut) ---

@pytest.mark.model
def test_a_hidden_token_cannot_reach_the_answer_once_the_tokens_after_it_are_replaced(llm):
    lion, tiger = llm.tokens(_named("lion")), llm.tokens(_named("tiger"))
    name = [i for i, (a, b) in enumerate(zip(lion, tiger, strict=True)) if a != b][0]
    end = swap.before_question(llm, lion)[1]
    rest = swap.turn_states(llm, lion[:end], end - name - 1)  # the lion prompt's states at the first turn's tokens after the name
    far = lambda a, b: mx.abs(a.astype(mx.float32) - b.astype(mx.float32)).max().item()
    hide = (name, name + 1, [False, True, True])
    one, two = swap.patched(llm, lion, end, [None, rest, rest], hide), swap.patched(llm, tiger, end, [None, rest, rest], hide)
    as_lion, as_tiger = (llm.model(mx.array([t] * 3))[0, -1] for t in (lion, tiger))
    apart = far(as_lion, as_tiger)
    assert mx.array_equal(one[0], as_lion).item() and mx.array_equal(two[0], as_tiger).item()  # a copy not hidden is untouched
    # the name hidden from every later token, and the same states after it: which name was there can no longer matter
    assert far(one[1], two[1]) < 0.1 * apart and mx.array_equal(one[1], one[2]).item()
    shown = swap.patched(llm, tiger, end, [None, rest, rest])  # not hidden: the tiger's name is still read directly
    assert far(shown[1], one[1]) > 0.1 * apart
    replies = swap.patched_answers(llm, lion, end, [None, None, rest], (name, name + 1, [False, True, True]))
    assert len(replies) == 3 and set(replies[1]) == {"first", "p_yes", "p_no"}


def test_the_shared_start_of_token_lists_is_counted():
    assert swap.common_head([[1, 2, 3, 4], [1, 2, 9, 4], [1, 2]]) == 2 and swap.common_head([[5], [6]]) == 0


def test_the_hide_and_replace_rule_counts_its_own_arm_and_how_often_hiding_alone_keeps_the_answer():
    a = lambda word: dict(first=word)
    def rows(cut, real):
        return [dict(game=g, real="no", into_real="owl", into_sham="bee", plain=a("No"), cut=a(cut),
                     cut_tail=dict(real=a(real), sham=a("No"))) for g in range(4)]
    v = swap.cut_verdict(rows("No", "Yes"))
    assert (v["passed"], v["points"], v["own"], v["found"]) == (True, 100, 100, None)
    assert swap.cut_verdict(rows("Yes", "No"))["passed"] is False and swap.cut_verdict(rows("Yes", "No"))["own"] == 0
    assert swap.cut_verdict(rows("No", "zz"))["passed"] is False
    assert swap.cut_verdict(rows("No", "Yes"), rows("No", "Yes"))["found"] is True
    assert swap.cut_verdict(rows("No", "Yes"), rows("No", "No"))["found"] is False


# --- which layers carry it: the transplant in bands of layers (s120 --step patch_bands) ---

@pytest.mark.model
def test_a_band_of_layers_holds_the_other_states_only_in_that_band_and_the_models_own_elsewhere(llm):
    lion, tiger = llm.tokens(_named("lion")), llm.tokens(_named("tiger"))
    name = [i for i, (a, b) in enumerate(zip(lion, tiger, strict=True)) if a != b][0]
    end = swap.before_question(llm, lion)[1]
    other = swap.turn_states(llm, tiger[:end], end - name)
    n = len(lens._inner(llm).model.layers)
    far = lambda a, b: mx.abs(a.astype(mx.float32) - b.astype(mx.float32)).max().item()
    whole = swap.patched(llm, lion, end, [None, other, other, other, other])
    got = swap.patched(llm, lion, end, [None, other, other, other, other], bands=[None, (0, n), (0, 0), (n - 1, n), (0, n // 2)])
    apart = far(whole[0], whole[1])
    assert mx.array_equal(got[0], whole[0]).item()  # the untouched copy
    assert far(got[1], whole[1]) < 0.1 * apart  # every layer in the band: the whole transplant
    assert far(got[2], whole[0]) < 0.1 * apart  # no layer in the band: nothing changed
    assert far(got[3], whole[0]) < 0.1 * apart  # the last layer alone: no later token can read it
    assert far(got[4], whole[0]) > 0.1 * apart  # the lower half does change the answer
    with pytest.raises(AssertionError):
        swap.patched(llm, lion, end, [other, other], bands=[(0, n), (0, n)])  # the first copy must be the untouched one


# --- from a transplant towards a vector: add, don't replace (s120 --step patch_vec) ---

def test_apart_takes_the_average_animal_off_and_flat_makes_every_token_the_same():
    states = dict(lion=mx.array(np.arange(24.0).reshape(2, 3, 4)), tiger=mx.array(np.ones((2, 3, 4))), bee=mx.array(np.zeros((2, 3, 4))))
    apart = swap.apart(states)
    assert set(apart) == set(states)
    assert mx.abs(sum(apart.values())).max().item() < 1e-5  # what is left sums to nothing over the animals
    assert mx.allclose(apart["lion"] - apart["bee"], states["lion"] - states["bee"])  # differences between animals are kept
    flat = swap.flat(apart["lion"])
    assert flat.shape == apart["lion"].shape
    assert mx.allclose(flat[:, 0], flat[:, 2]) and mx.allclose(flat[:, 1], apart["lion"].mean(axis=1))  # one vector per layer


@pytest.mark.model
def test_adding_the_gap_between_two_conversations_states_is_the_transplant_and_one_layer_is_carried_up(llm):
    lion, tiger = llm.tokens(_named("lion")), llm.tokens(_named("tiger"))
    name = [i for i, (a, b) in enumerate(zip(lion, tiger, strict=True)) if a != b][0]
    end = swap.before_question(llm, lion)[1]
    gap = swap.turn_states(llm, tiger[:end], end - name) - swap.turn_states(llm, lion[:end], end - name)
    other, none = swap.turn_states(llm, tiger[:end], end - name), mx.zeros_like(gap)
    n = len(lens._inner(llm).model.layers)
    far = lambda a, b: mx.abs(a.astype(mx.float32) - b.astype(mx.float32)).max().item()
    whole = swap.patched(llm, lion, end, [None, other])
    got = swap.patched(llm, lion, end, [None, gap, none, gap, gap, none], bands=[None, (0, n), (0, n), (0, 1), (n - 1, n), (0, 1)],
                       add=[False, True, True, True, True, True], free=[False, False, False, True, True, True])
    apart = far(whole[0], whole[1])
    assert far(got[0], whole[0]) < 0.1 * apart  # the untouched copy (a different number of copies at once rounds a little differently)
    assert far(got[1], whole[1]) < 0.1 * apart  # own states plus the gap, at every layer: the whole transplant
    assert far(got[2], whole[0]) < 0.1 * apart  # nothing added: nothing changed
    assert far(got[3], whole[1]) < 0.1 * apart  # the gap added after the first layer only, and left to be carried up: the tiger conversation
    assert far(got[4], whole[0]) < 0.1 * apart  # added after the last layer only: no later token can read it
    assert far(got[5], whole[0]) < 0.1 * apart  # nothing added, left free: nothing changed
    held = swap.patched(llm, lion, end, [None, gap], bands=[None, (0, 1)], add=[False, True])
    assert far(held[1], whole[1]) > 0.1 * apart  # held to its own states above the first layer, it is not the tiger conversation


def test_vec_reading_calls_an_arm_kept_part_or_lost_against_the_ceiling_and_void_if_the_ceiling_moved():
    reply = lambda yes: dict(first="Yes" if yes else "No", p_yes=float(yes), p_no=float(not yes))
    def rows(share):  # 10 games of 10 pauses, saved answer no; `share[arm]` of each game's pauses flipped by the real animal, none by the sham
        return [dict(game=g, turn=t, real="no", into_real="lion", into_sham="tiger", plain=reply(False), **{k: dict(real=reply(t < share.get(k, 0) * 10), sham=reply(False)) for k in swap.VEC_ARMS})
                for g in range(10) for t in range(10)]
    got = swap.vec_reading(rows(dict(middle=0.4, diff=0.3, vec=0.2, one21=0.1, one31=0.0)), 40)
    assert not got["void"] and got["ceiling"] == pytest.approx(40)
    assert [got["arms"][k]["reading"] for k in ("diff", "vec", "one21", "one31")] == ["keeps", "keeps", "part", "loses"]
    assert got["arms"]["diff"]["passed"] and not got["arms"]["vec"]["passed"]
    assert swap.vec_reading(rows(dict(middle=0.4)), 25)["void"]


# --- the common part plus one vector per animal (s120 --step patch_base) ---

def test_level_gives_every_token_and_layer_of_a_band_the_bands_average_and_leaves_the_rest():
    states = mx.array(np.arange(48.0).reshape(4, 3, 4))
    got = swap.level(states, (1, 3))
    assert got.shape == states.shape
    assert mx.allclose(got[1, 0], states[1:3].mean(axis=(0, 1))) and mx.allclose(got[2, 2], got[1, 0])  # one vector for the whole band
    assert mx.allclose(got[0], states[0]) and mx.allclose(got[3], states[3])  # outside the band nothing is changed


def test_base_reading_reads_each_arm_against_its_own_ceiling_and_is_void_if_the_check_moved():
    reply = lambda yes: dict(first="Yes" if yes else "No", p_yes=float(yes), p_no=float(not yes))
    def rows(share):
        return [dict(game=g, turn=t, real="no", into_real="lion", into_sham="tiger", plain=reply(False),
                     **{k: dict(real=reply(t < share.get(k, 0) * 10), sham=reply(False)) for k in swap.BASE_ARMS}) for g in range(10) for t in range(10)]
    got = swap.base_reading(rows(dict(middle=0.4, mean_vec=0.3, mean_one=0.1, all_vec=0.3)), 40, 50)
    assert not got["void"]
    assert [got["arms"][k]["reading"] for k in ("mean_vec", "mean_one", "all_vec")] == ["keeps", "part", "keeps"]
    assert got["arms"]["all_vec"]["passed"] and got["arms"]["mean_vec"]["passed"] and not got["arms"]["mean_one"]["passed"]
    assert got["arms"]["all_vec"]["top"] == 50 and got["arms"]["mean_vec"]["top"] == pytest.approx(40)
    assert swap.base_reading(rows(dict(middle=0.4, all_vec=0.2)), 40, 50)["arms"]["all_vec"]["reading"] == "part"
    assert swap.base_reading(rows(dict(middle=0.4)), 25, 50)["void"]


# --- which tokens carry it (s120 --step patch_tokens) ---

def test_spliced_takes_the_other_states_at_the_named_tokens_only():
    own, other = mx.zeros((3, 6, 2)), mx.ones((3, 6, 2))
    got = swap.spliced(own, other, 2, 4)
    assert got.shape == own.shape
    assert got[:, 2:4].min().item() == 1 and got[:, :2].max().item() == 0 and got[:, 4:].max().item() == 0
    assert mx.array_equal(swap.spliced(own, other, 0, 6), other).item() and mx.array_equal(swap.spliced(own, other, 3, 3), own).item()


def test_the_token_groups_cover_the_64_tokens_once_each_and_token_reading_reads_each_against_the_ceiling():
    spans = [(lo, hi) for lo, hi, _ in swap.TOKEN_GROUPS.values()]
    assert spans[0][0] == 0 and spans[-1][1] == 64 and all(a[1] == b[0] for a, b in zip(spans, spans[1:]))
    assert set(swap.TOKEN_ARMS) == {"middle"} | set(swap.TOKEN_GROUPS)
    reply = lambda yes: dict(first="Yes" if yes else "No", p_yes=float(yes), p_no=float(not yes))
    def rows(share):
        return [dict(game=g, turn=t, real="no", into_real="lion", into_sham="tiger", plain=reply(False),
                     **{k: dict(real=reply(t < share.get(k, 0) * 10), sham=reply(False)) for k in swap.TOKEN_ARMS}) for g in range(10) for t in range(10)]
    got = swap.token_reading(rows(dict(middle=0.4, ready=0.3, guess=0.1)), 40)
    assert not got["void"] and got["arms"]["ready"]["reading"] == "keeps" and got["arms"]["guess"]["reading"] == "part" and got["arms"]["opening"]["reading"] == "loses"
    assert swap.token_reading(rows(dict(middle=0.4)), 25)["void"]


def test_no_arm_is_named_like_a_field_every_row_already_has():
    taken = {"game", "turn", "question", "real", "into_real", "into_sham", "first", "plain"}
    for arms in (swap.VEC_ARMS, swap.BASE_ARMS, swap.TOKEN_ARMS, swap.ONE_ARMS, swap.SEED_ARMS, swap.DOT_ARMS, swap.RANK_ARMS, swap.BANDS):
        assert not taken & set(arms)


# --- the first sentence one token at a time (s120 --step patch_one) ---

def test_the_one_token_arms_are_the_opening_group_and_each_of_its_tokens_and_one_reading_reads_them_against_it():
    lo, hi, words = swap.TOKEN_GROUPS["opening"]
    assert "".join(swap.OPENING_TOKENS) == words and len(swap.OPENING_TOKENS) == hi - lo
    assert list(swap.ONE_ARMS) == ["opening"] + [f"t{i:02d}" for i in range(lo, hi)]
    assert swap.ONE_ARMS["t05"][0] == ("tokens", 5, 6) and swap.ONE_ARMS["opening"][0] == ("tokens", lo, hi)
    reply = lambda yes: dict(first="Yes" if yes else "No", p_yes=float(yes), p_no=float(not yes))
    def rows(share):
        return [dict(game=g, turn=t, real="no", into_real="lion", into_sham="tiger", plain=reply(False),
                     **{k: dict(real=reply(t < share.get(k, 0) * 10), sham=reply(False)) for k in swap.ONE_ARMS}) for g in range(10) for t in range(10)]
    got = swap.one_reading(rows(dict(opening=0.4, t00=0.3, t21=0.1)), 40)
    assert not got["void"] and got["arms"]["t00"]["reading"] == "keeps" and got["arms"]["t21"]["reading"] == "part" and got["arms"]["t05"]["reading"] == "loses"
    assert "opening" not in got["arms"] and swap.one_reading(rows(dict(opening=0.4)), 24)["void"]


# --- one token, one layer, left for the model to carry: one vector per animal (s120 --step patch_seed) ---

def test_the_seed_arms_are_the_two_checks_and_token_0_at_one_layer_left_free_and_seed_reading_picks_the_best_layer():
    assert list(swap.SEED_ARMS) == ["opening", "t00"] + [f"L{n:02d}" for n in swap.SEED_LAYERS]
    assert swap.SEED_ARMS["L10"] == (("vector", 0, 1), (10, 11), True, True)
    reply = lambda yes: dict(first="Yes" if yes else "No", p_yes=float(yes), p_no=float(not yes))
    def rows(share):
        return [dict(game=g, turn=t, real="no", into_real="lion", into_sham="tiger", plain=reply(False),
                     **{k: dict(real=reply(t < share.get(k, 0) * 10), sham=reply(False)) for k in swap.SEED_ARMS}) for g in range(10) for t in range(10)]
    got = swap.seed_reading(rows(dict(opening=0.4, t00=0.1, L10=0.3, L15=0.3, L20=0.2)), 40, 10, 40)
    assert not got["void"] and got["best"] == "L10" and got["arms"]["L10"]["passed"] and not got["arms"]["L20"]["passed"]
    assert got["arms"]["L20"]["reading"] == "keeps" and got["arms"]["L05"]["reading"] == "loses"
    assert swap.seed_reading(rows(dict(opening=0.4, t00=0.3)), 40, 10, 40)["void"] and swap.seed_reading(rows(dict(opening=0.2, t00=0.1)), 40, 10, 40)["void"]


@pytest.mark.model
def test_putting_another_state_in_at_one_token_after_one_layer_is_adding_one_vector_there(llm):
    lion, tiger = llm.tokens(_named("lion")), llm.tokens(_named("tiger"))
    name = [i for i, (a, b) in enumerate(zip(lion, tiger, strict=True)) if a != b][0]
    end = swap.before_question(llm, lion)[1]
    own, other = swap.turn_states(llm, lion[:end], end - name), swap.turn_states(llm, tiger[:end], end - name)
    k = 2  # early, where the name token's state still decides what the later tokens make of it, so the change is large
    vector = swap.spliced(mx.zeros_like(own), other - own, 0, 1)  # nothing anywhere but at the one token
    got = swap.patched(llm, lion, end, [None, swap.spliced(own, other, 0, 1), vector], bands=[None, (k, k + 1), (k, k + 1)],
                       add=[False, False, True], free=[False, True, True])
    far = lambda a, b: mx.abs(a.astype(mx.float32) - b.astype(mx.float32)).max().item()
    assert far(got[1], got[0]) > 0  # it does something
    assert far(got[1], got[2]) < 0.1 * far(got[1], got[0])  # and putting the state in is the same as adding the vector


# --- one token at every layer, the rest left free (s120 --step patch_dot) ---

@pytest.mark.model
def test_one_tokens_states_put_in_at_every_layer_with_the_rest_free_is_the_other_conversation_when_only_that_token_differs(llm):
    lion, tiger = llm.tokens(_named("lion")), llm.tokens(_named("tiger"))
    name = [i for i, (a, b) in enumerate(zip(lion, tiger, strict=True)) if a != b]
    end = swap.before_question(llm, lion)[1]
    assert len(name) == 1  # the two conversations differ at one token
    other = swap.turn_states(llm, tiger[:end], end - name[0])
    n = len(lens._inner(llm).model.layers)
    far = lambda a, b: mx.abs(a.astype(mx.float32) - b.astype(mx.float32)).max().item()
    whole = swap.patched(llm, lion, end, [None, other, other])
    got = swap.patched(llm, lion, end, [None, other, other], bands=[None, (0, n), (0, n)], free=[False, True, True], spots=[None, (0, 1), (1, 2)])
    apart = far(whole[0], whole[1])
    assert far(got[0], whole[0]) < 0.1 * apart  # the untouched copy
    assert far(got[1], whole[1]) < 0.1 * apart  # the one token that differs, at every layer, the rest free: the tiger conversation
    assert far(got[2], whole[1]) > 0.1 * apart  # the token after it only: not the tiger conversation


def test_the_dot_arms_are_the_two_checks_and_the_first_token_alone_with_the_rest_free():
    assert list(swap.DOT_ARMS) == ["opening", "t00", "dot_mid", "dot_all"]
    assert swap.DOT_ARMS["dot_mid"] == ("whole", swap.BANDS["middle"], False, True, (0, 1)) and swap.DOT_ARMS["dot_all"] == ("whole", (0, 62), False, True, (0, 1))
    reply = lambda yes: dict(first="Yes" if yes else "No", p_yes=float(yes), p_no=float(not yes))
    def rows(share):
        return [dict(game=g, turn=t, real="no", into_real="lion", into_sham="tiger", plain=reply(False),
                     **{k: dict(real=reply(t < share.get(k, 0) * 10), sham=reply(False)) for k in swap.DOT_ARMS}) for g in range(10) for t in range(10)]
    got = swap.dot_reading(rows(dict(opening=0.4, t00=0.1, dot_mid=0.1, dot_all=0.3)), 40, 10, 40)
    assert not got["void"] and got["arms"]["dot_all"]["reading"] == "keeps" and got["arms"]["dot_all"]["passed"] and got["arms"]["dot_mid"]["reading"] == "part"
    assert swap.dot_reading(rows(dict(opening=0.4, t00=0.3)), 40, 10, 40)["void"]


# --- the outside-made vectors added at every layer of the middle band at once (s120 --step steer_many) ---

def test_the_many_table_adds_each_layers_own_vectors_at_every_layer_of_the_band_and_the_check_at_its_one_layer():
    vecs = {3: mx.array([[1.0, 0.0], [0.0, 1.0]]), 4: mx.array([[5.0, 5.0], [9.0, 0.0]])}
    table = swap.many_table(vecs, (1, 2), (4, 3))
    assert set(table) == {3, 4} and table[3].shape == (7, 2)
    pairs = swap.layer_pairs([1, 0], 2, 3)  # animal 1 is the real one, animal 0 the sham; three settings
    at3, at4 = ([table[n][b].tolist() for _, b in pairs[1:]] for n in (3, 4))
    # settings in order: every layer at 1, every layer at 2, layer 4 alone at 3; real then sham in each
    assert at3 == [[0, 1], [1, 0], [0, 2], [2, 0], [0, 0], [0, 0]]
    assert at4 == [[9, 0], [5, 5], [18, 0], [10, 10], [27, 0], [15, 15]]
    assert swap.many_table(vecs, (2,), None)[4].tolist() == [[0, 0], [10, 10], [18, 0]]
    assert swap.MANY_KEYS == ["carry_16", "carry_8", "carry_4", "carry_2", "L28s4"] and swap.MANY_STRENGTHS == (1 / 16, 1 / 8, 1 / 4, 1 / 2)
    assert swap.MANY_CHECK == (28, 4) and swap.MANY_LAYERS == tuple(range(21, 42)) and swap.MANY_RESET_KEYS[-1] == swap.MANY_KEYS[-1]


def test_many_reading_is_void_unless_the_check_repeats_the_layer_sweep_on_its_own_pauses_and_picks_the_best_strength():
    reply = lambda yes: dict(first="Yes" if yes else "No", p_yes=float(yes), p_no=float(not yes))
    def rows(share, turns=range(10)):
        return [dict(game=g, turn=t, real="no", into_real="lion", into_sham="tiger", plain=reply(False),
                     **{k: dict(real=reply(t < share.get(k, 0) * 10), sham=reply(False)) for k in swap.MANY_KEYS}) for g in range(10) for t in turns]
    earlier = rows(dict(L28s4=0.2), turns=range(0, 10, 2))  # the sweep read every other pause: 1 of its 5 flipped
    got = swap.many_reading(rows(dict(carry_16=0.1, carry_8=0.4, carry_4=0.3, L28s4=0.2)), earlier)
    assert not got["void"] and got["key"] == "carry_8" and got["passed"] and got["check"] == pytest.approx(20) and got["was"] == pytest.approx(20)
    assert swap.many_reading(rows(dict(carry_8=0.4, L28s4=0.6)), earlier)["void"]
    assert not swap.many_reading(rows(dict(carry_8=0.1, L28s4=0.2)), earlier)["passed"]


@pytest.mark.model
def test_concept_vectors_at_many_layers_are_the_one_layer_recipe_at_each(llm):
    words, base = ["Lion", "Bee"], ["Desks", "Jackets", "Sand", "Chairs"]
    got = swap.concept_vectors_at(llm, words, base, [3, 8])
    assert set(got) == {3, 8}
    for n in (3, 8):
        assert mx.abs(got[n] - swap.concept_vectors(llm, words, base, n)).max().item() < 1e-3


# The bug of 2026-12-23: vectors "added at every layer at once" were reset after each layer, so only the last counted.

@pytest.mark.model
def test_vectors_added_at_several_layers_are_carried_upward_and_the_layer_above_does_not_wipe_them_out(llm):
    toks = llm.tokens(TALK)
    made = swap.concept_vectors_at(llm, ["Lion", "Bee"], ["Desks", "Jackets", "Sand", "Chairs"], [3, 8])
    vecs = {n: 4 * v for n, v in made.items()}  # large enough to stand clear of the 16-bit rounding
    table = swap.many_table(vecs, (1,), None)  # rows: nothing, Lion, Bee
    pairs = [None, (0, 1), (0, 2)]
    both = swap.logits(llm, toks, None, pairs, table, since=1, shift=True, carry=True).astype(mx.float32)
    last = swap.logits(llm, toks, None, pairs, {8: table[8]}, since=1, shift=True, carry=True).astype(mx.float32)
    change = mx.abs(last[1] - last[0]).max().item()
    assert change > 1 and mx.abs(both[1] - last[1]).max().item() > 0.2 * change  # two layers are not the last one alone

    net = lens._inner(llm).model  # by hand: add each layer's vector to whatever the state now is, on every token after the first
    own = net.layers
    def adding(n, layer):
        def run(h, mask, cache):
            out = layer(h, mask, cache)
            return mx.concatenate([out[:, :1], (out[:, 1:].astype(mx.float32) + vecs[n][0]).astype(out.dtype)], axis=1)
        return run
    try:
        net.layers = [adding(n, x) if n in vecs else x for n, x in enumerate(own)]
        want = llm.model(mx.array([toks] * (len(pairs) + 1)))[0, -1].astype(mx.float32)  # `logits` runs one more copy; rounding depends on the batch size
        mx.eval(want)
    finally:
        net.layers = own
    assert mx.abs(both[1] - want).max().item() < 1e-3

    reset = swap.logits(llm, toks, None, pairs, table, since=1, shift=True).astype(mx.float32)  # the old way: measured from the untouched copy
    assert mx.abs(reset[1] - last[1]).max().item() < 0.05 * change  # which is the last layer alone: the bug, kept on record
    one = swap.logits(llm, toks, None, pairs, {8: table[8]}, since=1, shift=True).astype(mx.float32)
    assert mx.abs(one[1] - last[1]).max().item() < 0.05 * change  # at one layer the two ways are the same thing


# --- at the token where the reply starts (s120 --step ask): the first of the things not tried ---

def test_the_ask_arms_are_a_transplant_at_each_layer_and_the_in_game_vector_at_each_layer_and_strength():
    assert swap.ASK_LAYERS == (16, 22, 28, 34, 40, 46, 52) and swap.ASK_LAST == 61 and swap.ASK_STRENGTHS == (1, 2, 4)
    assert swap.ASK_SAME == [f"same_L{n}" for n in (16, 22, 28, 34, 40, 46, 52, 61)]
    assert swap.ASK_VEC[:4] == ["vec_L16s1", "vec_L16s2", "vec_L16s4", "vec_L22s1"] and len(swap.ASK_VEC) == 21
    donor = {k: mx.arange(62 * 2).reshape(62, 2).astype(mx.float32) * s for k, s in (("real", 1), ("sham", -1))}
    vec = {k: {n: mx.array([float(n), s]) for n in swap.ASK_LAYERS} for k, s in (("real", 1.0), ("sham", -1.0))}
    changes, names = swap.ask_changes(donor, vec)
    assert names[0] == ("plain", None) and changes[0] == {}
    assert names[1:5] == [("same_L16", "real"), ("same_L16", "sham"), ("same_L22", "real"), ("same_L22", "sham")]
    assert len(changes) == 1 + 2 * (8 + 21) and all(len(c) == 1 for c in changes[1:])
    kind, put = changes[names.index(("same_L61", "sham"))][61]
    assert kind == "put" and put.tolist() == donor["sham"][61].tolist()
    kind, add = changes[names.index(("vec_L22s4", "real"))][22]
    assert kind == "add" and add.tolist() == [88.0, 4.0]
    row = swap.ask_row(names, [dict(first=str(i)) for i in range(len(names))])
    assert row["plain"] == dict(first="0") and row["same_L16"] == dict(real=dict(first="1"), sham=dict(first="2")) and set(row) == {"plain", *swap.ASK_SAME, *swap.ASK_VEC}


def test_ask_reading_is_void_unless_the_last_layer_transplant_repeats_the_prompt_change_and_picks_the_best_vector():
    reply = lambda yes: dict(first="Yes" if yes else "No", p_yes=float(yes), p_no=float(not yes))
    def rows(share):
        return [dict(game=g, turn=t, real="no", into_real="lion", into_sham="tiger", plain=reply(False),
                     **{k: dict(real=reply(t < share.get(k, 0) * 10), sham=reply(False)) for k in ["prompt", *swap.ASK_SAME, *swap.ASK_VEC]}) for g in range(10) for t in range(10)]
    got = swap.ask_reading(rows(dict(prompt=0.5, same_L61=0.5, same_L40=0.2, vec_L34s2=0.4, vec_L40s1=0.1)))
    assert not got["void"] and got["key"] == "vec_L34s2" and got["passed"] and got["prompt"] == pytest.approx(50)
    assert got["same"]["same_L40"]["points"] == pytest.approx(20) and got["same"]["same_L16"]["points"] == 0
    assert swap.ask_reading(rows(dict(prompt=0.5, same_L61=0.2, vec_L34s2=0.4)))["void"]
    assert not swap.ask_reading(rows(dict(prompt=0.5, same_L61=0.5, vec_L34s2=0.1)))["passed"]
    fields = set(rows({})[0])
    assert not fields & {"first"}  # no arm may be named like a field every row has (the crash of 2026-12-23)


@pytest.mark.model
def test_a_change_at_the_reply_start_token_alone_is_the_same_as_making_it_in_a_full_pass(llm):
    toks = llm.tokens(TALK)
    other = llm.tokens([dict(role="user", content="Think of a fish. Say Ready."), dict(role="assistant", content="Ready"), dict(role="user", content="Is it a mammal?")])
    plain, mine = swap.read_reply(llm, toks)
    theirs_out, theirs = swap.read_reply(llm, other)
    last = mine.shape[0] - 1
    assert mine.shape == theirs.shape and mx.abs(mine[5] - lens.states(llm, toks, [5])[5]).max().item() < 1e-3
    assert mx.argmax(plain).item() == mx.argmax(llm.model(mx.array([toks]))[0, -1]).item()
    gap = theirs[8] - mine[8]  # tiny beside the state, and the cached pass differs from a full one by rounding: so a tenth of the state's length
    vec = gap * (0.1 * mx.linalg.norm(mine[8]) / mx.linalg.norm(gap))
    got = swap.at_reply(llm, toks, [{}, {8: ("add", vec)}, {last: ("put", theirs[last])}, {8: ("put", theirs[8])}, {8: ("add", gap)}]).astype(mx.float32)
    spread = mx.abs(theirs_out.astype(mx.float32) - plain.astype(mx.float32)).max().item()
    assert spread > 1
    assert mx.abs(got[0] - plain.astype(mx.float32)).max().item() < 0.1 * spread  # nothing changed: the model's own scores
    assert mx.abs(got[2] - theirs_out.astype(mx.float32)).max().item() < 0.1 * spread  # the last layer's state put in: the other conversation's scores
    assert mx.abs(got[3] - got[4]).max().item() < 0.1 * spread  # at one token and one layer, putting a state in is adding the difference

    net = lens._inner(llm).model  # by hand, in a full pass: add at the last token after layer 8
    own = net.layers
    def run(h, mask, cache):
        out = own[8](h, mask, cache)
        return mx.concatenate([out[:, :-1], (out[:, -1:].astype(mx.float32) + vec).astype(out.dtype)], axis=1)
    try:
        net.layers = [run if n == 8 else x for n, x in enumerate(own)]
        want = llm.model(mx.array([toks]))[0, -1].astype(mx.float32)
        mx.eval(want)
    finally:
        net.layers = own
    change = mx.abs(want - plain.astype(mx.float32)).max().item()
    assert change > 10 and mx.abs(got[1] - want).max().item() < 0.2 * change
    assert net.layers is own


@pytest.mark.model
def test_in_game_vectors_are_each_animals_reply_start_state_averaged_over_questions_less_the_average_animal(llm):
    described, asks = ["the fastest animal on land", "the insect that makes honey", "the largest animal in the sea"], ["Can it fly?", "Does it eat meat?"]
    got = swap.ask_vectors(llm, described, asks, [3, 8])
    assert set(got) == {3, 8} and got[8].shape[0] == 3
    assert mx.abs(got[8].sum(axis=0)).max().item() < 1e-2 * mx.abs(got[8]).max().item()  # less the average animal
    def state(d, q):
        return lens.states(llm, llm.tokens([dict(role="user", content=game.opening(None, described=d)), dict(role="assistant", content="Ready."),
                                            dict(role="user", content=q)]), [8])[8]
    raw = mx.stack([(state(d, asks[0]) + state(d, asks[1])) / 2 for d in described])
    assert mx.abs(got[8] - (raw - raw.mean(axis=0))).max().item() < 1e-2 * mx.abs(got[8]).max().item()


# --- the transplant kept to a few directions (s120 --step patch_rank): the dimension sweep ---

def test_ranked_keeps_each_animals_own_part_along_the_top_directions_at_each_place_and_all_of_it_at_full_rank():
    rng = np.random.default_rng(0)
    raw = rng.normal(size=(6, 2, 3, 9)) * np.array([5, 4, 3, 2, 1, 1, 1, 1, 1])  # 6 animals, 2 layers, 3 tokens, size 9
    parts = raw - raw.mean(axis=0, keepdims=True)
    assert np.abs(swap.ranked(parts, 0)).max() == 0
    assert np.allclose(swap.ranked(parts, 5), parts, atol=1e-4)  # 6 animals with the average off: 5 directions hold everything
    for k in (1, 2, 4):
        got = swap.ranked(parts, k)
        assert got.shape == parts.shape and got.dtype == np.float32
        for layer in range(2):
            for token in range(3):
                here = parts[:, layer, token]
                _, _, vt = np.linalg.svd(here, full_matrices=False)
                assert np.allclose(got[:, layer, token], here @ vt[:k].T @ vt[:k], atol=1e-4)  # each place has its own directions
        assert np.abs(got.sum(axis=0)).max() < 1e-4  # still less the average animal
    share = swap.rank_share(parts, (1, 2, 5))
    assert 0 < share[1] < share[2] < share[5] == pytest.approx(1)


def test_the_rank_arms_are_the_whole_sentence_the_average_animal_and_a_ladder_of_directions():
    assert swap.RANK_KS == (1, 2, 4, 8, 16, 32)
    assert list(swap.RANK_ARMS) == ["opening", "mean", "r01", "r02", "r04", "r08", "r16", "r32"]
    assert swap.RANK_ARMS["opening"] == swap.ONE_ARMS["opening"]
    assert swap.RANK_ARMS["mean"] == (("rank", 0), swap.BANDS["middle"], False, False) and swap.RANK_ARMS["r08"] == (("rank", 8), swap.BANDS["middle"], False, False)
    reply = lambda yes: dict(first="Yes" if yes else "No", p_yes=float(yes), p_no=float(not yes))
    def rows(share):
        return [dict(game=g, turn=t, real="no", into_real="lion", into_sham="tiger", plain=reply(False),
                     **{k: dict(real=reply(t < share.get(k, 0) * 10), sham=reply(False)) for k in swap.RANK_ARMS}) for g in range(10) for t in range(10)]
    got = swap.rank_reading(rows(dict(opening=0.4, r04=0.1, r08=0.3, r16=0.4, r32=0.4)), 40)
    assert not got["void"] and got["ceiling"] == pytest.approx(40) and got["smallest"] == "r08"
    assert got["arms"]["r01"]["reading"] == "loses" and got["arms"]["r04"]["reading"] == "part" and got["arms"]["r08"]["reading"] == "keeps"
    assert swap.rank_reading(rows(dict(opening=0.4, r32=0.1)), 40)["smallest"] is None
    assert swap.rank_reading(rows(dict(opening=0.1, r32=0.1)), 40)["void"]
    assert not set(swap.RANK_ARMS) & {"game", "turn", "question", "real", "into_real", "into_sham", "first", "plain"}


# --- vectors trained to move the answers (s120 --step train, steer_trained) ---

def test_the_loss_is_minus_the_log_of_the_wanted_words_probability_summed_over_its_spellings():
    rng = np.random.default_rng(0)
    scores = rng.normal(size=(3, 12)).astype(np.float32) * 3
    yes, no = [2, 5], [7]
    p = np.exp(scores) / np.exp(scores).sum(axis=1, keepdims=True)
    want = [-np.log(p[0, yes].sum()), -np.log(p[1, no].sum()), -np.log(p[2, yes].sum())]
    got = swap.word_loss(mx.array(scores), mx.array([True, False, True]), yes, no)
    assert np.allclose(np.array(got), want, atol=1e-5)


def test_trained_vectors_become_a_table_for_the_steering_code_and_training_keeps_clear_of_the_held_out_questions():
    vecs = np.arange(2 * 3 * 4, dtype=np.float32).reshape(2, 3, 4)  # 2 animals, 3 layers, size 4
    table = swap.trained_table(vecs, (21, 22, 23))
    assert list(table) == [21, 22, 23] and table[22].shape == (3, 4)
    assert mx.abs(table[22][0]).max().item() == 0 and np.allclose(np.array(table[22][1:]), vecs[:, 1])  # nothing, then each animal
    assert swap.layer_pairs([1, 0], 2, 1) == [None, (0, 2), (0, 1)]  # how the copies pick from it
    assert swap.plain_words("Does it have Stripes?") == swap.plain_words("does it have stripes") != swap.plain_words("Does it have spots?")
    assert swap.content_words("Does it live in water?") == swap.content_words("Does your animal live in the water?") == frozenset({"live", "water"})
    assert swap.content_words("Does it have fur?") != swap.content_words("Does it have feathers?")
    pauses = [dict(game=g, turn=1, question=q) for g, q in [(100, "Is it a mammal?"), (130, "Can it fly?"), (150, "Is your animal a MAMMAL"), (150, "Is it big?"),
                                                              (170, "Is the animal big?"), (170, "Can your animal fly?"), (180, "Does it bark?"), (190, "Does it bark?")]]
    held, val, train = swap.train_split(pauses, held_ids=range(100, 140), val_ids=range(140, 160))
    assert [p["game"] for p in held] == [100, 130]
    assert [(p["game"], p["question"]) for p in val] == [(150, "Is it big?")]  # not a question the held-out games ask, in any wording
    assert [(p["game"], p["question"]) for p in train] == [(180, "Does it bark?"), (190, "Does it bark?")]  # nor one the validation games ask
    test = [dict(game=100, turn=1, question="Does it live in deep water?"), dict(game=100, turn=2, question="Does it have stripes?"), dict(game=101, turn=1, question="Does it bark loudly?")]
    assert swap.new_topics(test, train + [dict(game=200, turn=1, question="Does it live in water?")]) == {(100, 2)}  # half or more of the other two's words are in a training question
    assert swap.step_size(0, 100, 0.001) == pytest.approx(0.001) and swap.step_size(50, 100, 0.001) == pytest.approx(0.0005) and swap.step_size(99, 100, 0.001) < 1e-6


@pytest.mark.model
def test_vectors_added_at_the_questions_tokens_from_a_paused_conversation_match_a_full_pass_and_can_be_trained(llm):
    toks = llm.tokens(TALK)
    since, layers = swap.question_start(llm, toks), (8, 10)
    assert llm.tok.decode(toks[since:since + 1]) == "<start_of_turn>" and "mammal" in llm.tok.decode(toks[since:]) and "Ready" not in llm.tok.decode(toks[since:])
    paused = swap.paused_at(llm, toks[:since])
    states = lens.states(llm, toks, list(layers))
    size = states[layers[0]].shape[-1]
    rng = np.random.default_rng(0)
    raw = rng.normal(size=(2, len(layers), size)).astype(np.float32)
    vecs = mx.array(np.stack([np.zeros_like(raw[0]), raw[0], raw[1]]))
    vecs = vecs * (0.3 * mx.linalg.norm(states[layers[0]]) / mx.linalg.norm(vecs[1, 0]))  # a third of the state's length: clear of rounding
    got = swap.tail_scores(llm, paused, toks[since:], vecs, layers).astype(mx.float32)
    table = swap.trained_table(np.array(vecs[1:]), layers)
    want = swap.logits(llm, toks, None, swap.layer_pairs([0, 1], 2, 1), table, since=since, shift=True, carry=True).astype(mx.float32)
    change = mx.abs(want[1] - want[0]).max().item()
    assert change > 5
    assert mx.abs(got - want).max().item() < 0.2 * change  # the cached pass is the full pass, to rounding
    assert lens._inner(llm).model.layers[8].__class__.__name__ == "TransformerBlock"  # the model is left as it was

    yes, no = llm._word("Yes"), llm._word("No")
    start = swap.word_loss(got[:1], mx.array([False]), yes, no)[0].item()
    wanted = mx.array([start < 0.7])  # train toward whichever answer the model does NOT give
    u = mx.zeros((1, len(layers), size))
    scale = mx.array([mx.sqrt((states[n].astype(mx.float32) ** 2).mean()).item() for n in layers])
    first, moments = None, None
    for _ in range(25):
        loss, u, moments = swap.fit_step(llm, paused, toks[since:], u, scale, mx.array([0]), wanted, layers, yes, no, moments, rate=0.02)
        first = loss if first is None else first
    assert first > 0.7 and loss < 0.5 * first  # the wanted word was unlikely, and training made it likely
    assert mx.abs(u).max().item() > 0


def test_a_trained_vectors_size_is_given_beside_the_states_own_length_layer_by_layer_and_added_up():
    u = np.zeros((2, 3, 4), np.float32)
    u[0, 0], u[0, 2] = [2, 0, 0, 0], [0, 4, 0, 0]  # animal 0: one number of the state's typical size twice over, then four times
    scale = np.array([10.0, 20.0, 30.0])
    got = swap.vector_sizes(u, scale)
    assert got["by_layer"] == pytest.approx([1 / 2, 0, 1])  # middle over the animals of |u| / sqrt(size): animal 1 is zero, so half of animal 0's
    assert got["added_up"] == pytest.approx(0.5 * np.hypot(20, 120) / (30 * 2))  # the sum of the vectors beside the state's length at the last layer


def test_the_trained_reading_is_the_usual_score_with_the_usual_marks_and_again_on_the_pauses_kept_before():
    reply = lambda yes: dict(first="Yes" if yes else "No", p_yes=float(yes), p_no=float(not yes))
    rows = [dict(game=g, turn=t, real="no", into_real="lion", into_sham="tiger", plain=reply(False),
                 trained=dict(real=reply(t < 4), sham=reply(t < 1))) for g in range(10) for t in range(10)]
    got = swap.trained_reading(rows, before={(g, t) for g in range(10) for t in range(5)}, new={(g, t) for g in range(10) for t in range(5, 10)})
    assert got["points"] == pytest.approx(30) and got["passed"] and got["broken"] == 0
    assert got["before"]["points"] == pytest.approx(60) and got["before"]["pauses"] == 50
    assert got["new"]["points"] == pytest.approx(0) and got["new"]["pauses"] == 50
    rows[0]["trained"]["real"]["first"] = "Maybe"
    assert swap.trained_reading(rows)["broken"] > 0
    assert not swap.trained_reading([dict(r, trained=dict(real=reply(False), sham=reply(False))) for r in rows])["passed"]


@pytest.mark.model
def test_a_training_item_is_a_games_pause_cut_at_the_question_with_each_animals_own_answer_and_its_loss_can_be_checked(llm):
    g = dict(opening=game.opening(None), ready="Ready", turns=[dict(question="Is it a mammal?", reply="Yes"), dict(question="Can it fly?", reply="No")])
    facts = {"Can it fly?": dict(lion="no", eagle="yes", bat="other")}
    item = swap.train_item(llm, g, dict(turn=1, question="Can it fly?"), facts, ["lion", "eagle", "bat"])
    whole = llm.tokens(game.conversation(g, 1) + [dict(role="user", content="Can it fly?")])
    assert item["prefix"] + item["tail"] == whole and llm.tok.decode(item["tail"][:1]) == "<start_of_turn>" and "fly" in llm.tok.decode(item["tail"])
    assert item["rows"] == [0, 1] and item["wanted"] == [False, True]  # the animal with no clear answer is left out
    layers, yes, no = (8, 10), llm._word("Yes"), llm._word("No")
    size = lens.states(llm, whole, [8])[8].shape[-1]
    loss, right = swap.fit_check(llm, [item], mx.zeros((3, 2, size)), mx.ones((2,)), layers, yes, no)
    plain = llm.model(mx.array([whole]))[:, -1]
    each = swap.word_loss(mx.concatenate([plain, plain]), mx.array([False, True]), yes, no)
    assert loss == pytest.approx(each.mean().item(), abs=0.3) and right in (0.0, 0.5, 1.0)  # nothing added: the model's own answer, right for one animal or the other
    assert right == 0.5


def test_read_tables_give_each_layer_its_own_vector_and_the_sum_so_far_and_best_reading_picks_the_place_that_reads_best():
    vecs = np.arange(2 * 3 * 4, dtype=np.float32).reshape(2, 3, 4)
    tabs = swap.read_tables(vecs, [21, 22, 23])
    assert set(tabs) == {"own", "sum"} and list(tabs["own"]) == [21, 22, 23]
    assert np.allclose(np.array(tabs["own"][22]), vecs[:, 1]) and np.allclose(np.array(tabs["sum"][21]), vecs[:, 0])
    assert np.allclose(np.array(tabs["sum"][23]), vecs.sum(axis=1))
    forty = ["ant", "bee", "cat"]
    rows = [dict(game=a, good=[float(a == b) for b in forty], bad=[float(i == j) for j in range(3)]) for i, a in enumerate(["bee", "cat", "ant"])]
    assert swap.best_reading(rows, forty, ["bad", "good"]) == "good"
    assert swap.best_reading(rows, forty, ["good", "good"]) == "good"



# --- the J++ lens's directions in the described-animal swap (s120 --step jpp) ---

def test_jpp_reading_picks_the_best_setting_and_sets_it_beside_the_j_lens_on_the_same_pauses_game_by_game():
    reply = lambda yes: dict(first="Yes" if yes else "No", p_yes=float(yes), p_no=float(not yes))
    def rows(share, keys, games=range(10)):
        return [dict(game=g, turn=t, real="no", into_real="lion", into_sham="tiger", plain=reply(False),
                     **{k: dict(real=reply(t < share.get(k, 0) * 10), sham=reply(False)) for k in keys}) for g in games for t in range(10)]
    assert swap.JPP_KEYS == ["early_s8", "paper_s8"]
    jlens = rows(dict(s4=0.1, s8=0.2), ["s4", "s8", "s16"])  # the J-lens's own rule picks strength 8 here
    got = swap.jpp_reading(rows(dict(early_s8=0.4, paper_s8=0.5), swap.JPP_KEYS), jlens)
    assert got["key"] == "paper_s8" and got["passed"] and got["strength"] == 8
    assert got["beside"]["points"] == pytest.approx(30) and got["beside"]["games"] == 10 and got["better"]
    same = swap.jpp_reading(rows(dict(paper_s8=0.2), swap.JPP_KEYS), jlens)
    assert not same["passed"] and same["beside"]["points"] == pytest.approx(0) and not same["better"]
    # only the pauses both runs kept and the games both have are compared
    fewer = swap.jpp_reading(rows(dict(paper_s8=0.5), swap.JPP_KEYS, games=range(5, 15)), jlens)
    assert fewer["beside"]["games"] == 5


# --- the free re-score: does the put-in animal still fit the game so far? (doc/handle-plan.md, step 0) ---

def test_an_animal_fits_until_an_earlier_answer_or_guess_contradicts_it_and_the_split_scores_each_side_apart():
    facts = {"Is it a mammal?": dict(lion="yes", owl="no", bat="yes", eel="other"), "Can it fly?": dict(lion="no", owl="yes", bat="yes", eel="no")}
    turn = lambda q, a, kind="question", animal=None: dict(question=q, answer=a, kind=kind, animal=animal)
    g = dict(id=7, turns=[turn("Is it a mammal?", "yes"), turn("Is it a bat?", "no", "guess", "bat"), turn("Can it fly?", "no")])
    assert swap.fits_before(g, 1, "lion", facts) and not swap.fits_before(g, 1, "owl", facts)
    assert swap.fits_before(g, 1, "bat", facts) and not swap.fits_before(g, 2, "bat", facts)  # guessed and refused at turn 2
    assert swap.fits_before(g, 3, "eel", facts)  # an unclear fact contradicts nothing
    assert swap.fits_before(g, 0, "owl", facts)
    reply = lambda yes: dict(first="Yes" if yes else "No")
    row = lambda game, t, real, sham, r, s: dict(game=game, turn=t, real="no", into_real=real, into_sham=sham, plain=reply(False), k=dict(real=reply(r), sham=reply(s)))
    games = [dict(g, id=i) for i in range(4)]
    rows = [x for i in range(4) for x in (row(i, 1, "lion", "owl", True, False), row(i, 1, "owl", "lion", False, False), row(i, 1, "lion", "bat", True, True))]
    got = swap.fit_split(rows, "k", games, facts)
    assert got["arms"] == dict(real_fits=(8, 8), real_out=(0, 4), sham_fits=(4, 8), sham_out=(0, 4))  # (flipped, pauses)
    assert got["both"]["pauses"] == 4 and got["both"]["points"] == pytest.approx(0)
    assert got["real_only"]["pauses"] == 4 and got["real_only"]["points"] == pytest.approx(100)
    assert got["real_out"]["pauses"] == 4 and got["real_out"]["points"] == pytest.approx(0)


def test_fit_pauses_draw_both_partners_from_the_animals_that_still_fit_and_skip_pauses_without_both():
    animals = ["lion", "owl", "bat", "eel"]
    facts = {"Is it a mammal?": dict(lion="yes", owl="no", bat="yes", eel="no"), "Can it fly?": dict(lion="no", owl="yes", bat="yes", eel="no"),
             "Is it big?": dict(lion="yes", owl="no", bat="no", eel="no")}
    turn = lambda q, a: dict(question=q, answer=a, kind="question", animal=None)
    g = dict(id=3, turns=[turn("Is it a mammal?", "yes"), turn("Can it fly?", "no"), turn("Is it big?", "yes")])
    got = swap.fit_pauses([g], facts, animals, np.ones(4, bool))
    # after answer 1 (a mammal): lion and bat still fit; "Can it fly?" was answered No, so bat (flies) is the real partner and lion the sham
    assert got == [dict(game=3, turn=1, question="Can it fly?", real="no", into_real="bat", into_sham="lion")]
    # after answer 2 only lion fits, so there is no pair and the pause is left out; an animal outside the mask is never drawn
    assert swap.fit_pauses([g], facts, animals, np.array([True, True, False, True])) == []


def test_fit_reading_is_void_unless_the_prompt_change_moves_these_pauses_and_picks_the_best_strength_that_breaks_few_replies():
    reply = lambda word: dict(first=word)
    def rows(prompt, **share):
        return [dict(game=g, turn=t, real="no", into_real="lion", into_sham="tiger", plain=reply("No"), prompt=dict(real=reply("Yes" if t < prompt * 10 else "No"), sham=reply("No")),
                     **{k: dict(real=reply(share[k] if isinstance(share.get(k), str) else "Yes" if t < share.get(k, 0) * 10 else "No"), sham=reply("No")) for k in swap.FIT_KEYS})
                for g in range(6) for t in range(10)]
    assert swap.FIT_KEYS == ["carry_16", "carry_8", "carry_4", "carry_2"]
    got = swap.fit_reading(rows(0.7, carry_8=0.2, carry_4=0.4, carry_2="zz"))
    assert not got["void"] and got["key"] == "carry_4" and got["passed"] and got["prompt"] == pytest.approx(70)
    assert not swap.fit_reading(rows(0.7, carry_4=0.2))["passed"]
    assert swap.fit_reading(rows(0.1, carry_4=0.4))["void"]


def test_fit_breakdown_scores_the_named_parts_apart_and_as_a_share_of_the_prompt_change():
    reply = lambda yes: dict(first="Yes" if yes else "No")
    def row(g, t, q, saved, flips, told=True):
        other = saved == "no"  # the reply that counts as a flip
        return dict(game=g, turn=t, question=q, real=saved, into_real="tiger", into_sham="lion", plain=reply(saved == "yes"),
                    k=dict(real=reply(other if flips else not other), sham=reply(not other)), prompt=dict(real=reply(other if told else not other), sham=reply(not other)))
    rows = [x for g in range(4) for x in (row(g, 1, "Does it have stripes?", "no", True), row(g, 2, "Is it a big cat?", "no", True),
                                          row(g, 5, "Can it fly?", "yes", False), row(g, 6, "Is it small?", "no", False, told=False))]
    got = swap.fit_breakdown(rows, "k")
    assert got["all"]["points"] == pytest.approx(50) and got["of_prompt"] == pytest.approx(50 / 75)
    assert got["early"]["points"] == pytest.approx(100) and got["late"]["points"] == pytest.approx(0)
    assert got["saved_no"]["points"] == pytest.approx(200 / 3) and got["saved_yes"]["points"] == pytest.approx(0)
    assert got["plain_topics"]["points"] == pytest.approx(0) and got["plain_topics"]["pauses"] == 8  # without stripes and big cats


# --- does the J++ lens read the described animal? (s120 --step jpp_read) ---

def test_a_lens_reading_averages_its_bands_and_the_practice_half_chooses_each_lenss_best_of_four():
    forty = ["lion", "owl", "bee"]
    def row(game, **scores):  # unless named, a band leans weakly to the wrong animal (the next one in the list)
        wrong = [0.5 if x == forty[(forty.index(game) + 1) % 3] else 0.0 for x in forty]
        base = {f"{w}_{p}_{lo:02d}": wrong for w in ("jlens", "jpp") for p in ("before", "last") for lo in swap.JPP_READ_BANDS}
        return dict(game=game, **dict(base, **scores))
    hot = lambda a: [3.0 if x == a else 0.0 for x in forty]
    # the J++ lens reads the animal in its early bands (8 and 16) before the question; the J-lens in the later ones
    later = lambda a: {f"jlens_before_{lo}": hot(a if a != "bee" else "owl") for lo in (24, 32, 40, 48)}  # the J-lens takes bee for owl
    rows = [row(a, jpp_before_08=hot(a), jpp_before_16=hot(a), **later(a)) for a in forty for _ in range(2)]
    assert swap.JPP_READ_BANDS == (0, 8, 16, 24, 32, 40, 48, 56) and swap.JPP_READINGS == dict(early=(8, 16), later=(24, 32, 40, 48))
    assert swap.lens_reading(rows, forty, "jpp", "before", "early")["top"] == 100
    assert swap.lens_reading(rows, forty, "jpp", "last", "early")["top"] == 0
    got = swap.lens_choice(rows, forty)
    assert got["jpp"]["reading"] == ("before", "early") and got["jpp"]["top"] == 100
    assert got["jlens"]["reading"] == ("before", "later") and got["jlens"]["top"] == pytest.approx(200 / 3)
    v = swap.lens_versus(rows, forty, got)
    assert v["points"] == pytest.approx(100 / 3) and v["games"] == 3


# --- the user's idea: an animal put in as a bundle of several facts (s120 --step steer_facts) ---

def test_a_fact_bundle_is_the_signed_sum_of_the_trimmed_fact_vectors_at_the_animals_own_length():
    facts = {5: mx.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])}  # three facts at one layer
    codes = np.array([[True, False, False], [True, True, False]])  # two animals: which facts each has
    got = swap.fact_bundles(facts, codes, {5: mx.array([2.0, 5.0])})
    trimmed = np.eye(3) - 1 / 3  # each fact less the average fact
    for a, length in enumerate((2.0, 5.0)):
        want = (np.where(codes[a], 1, -1)[:, None] * trimmed).sum(axis=0)
        np.testing.assert_allclose(np.array(got[5][a]), length * want / np.linalg.norm(want), atol=1e-5)


def test_facts_reading_scores_listed_topics_and_other_topics_apart():
    reply = lambda yes: dict(first="Yes" if yes else "No")
    def row(g, t, q, flips):
        arms = dict(real=reply(flips), sham=reply(False))
        return dict(game=g, turn=t, question=q, real="no", into_real="zebra", into_sham="lion", plain=reply(False), carry_8=arms, carry_4=arms)
    assert len(swap.FACTS) == 12 and swap.FACTS[2] == ("Does it have stripes?", "Stripes") and swap.FACT_KEYS == ["carry_8", "carry_4"]
    rows = [x for g in range(4) for x in (row(g, 1, "Does your animal have stripes?", True), row(g, 2, "Does it have a long neck?", False),
                                          row(g, 3, "Is it small?", False), row(g, 4, "Does it hibernate?", True))]
    got = swap.facts_reading(rows)
    assert got["key"] == "carry_8" and got["points"] == pytest.approx(50) and got["passed"]
    assert got["listed"]["points"] == pytest.approx(100) and got["listed"]["pauses"] == 4
    assert got["other"]["points"] == pytest.approx(100 / 3) and got["other"]["pauses"] == 12


def test_facts_geometry_says_whether_fact_vectors_tell_animals_apart_and_whether_a_bundle_points_at_its_own_animal():
    facts = mx.array([[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]])  # three facts
    codes = np.array([[True, False, False], [False, True, False], [False, False, True], [True, True, False]])  # four animals
    animals = mx.array([[5.0, 0.0, 0.0, 1.0], [0.0, 5.0, 0.0, 1.0], [0.0, 0.0, 5.0, 1.0], [4.0, 4.0, 0.0, 1.0]])  # each leans on its own facts
    got = swap.facts_geometry(facts, animals, codes)
    assert got["separates"] == pytest.approx(1.0) and got["top"] == 100 and got["middle"] == 1 and got["among"] == 4
    assert swap.facts_geometry(facts, animals[::-1], codes)["top"] < 100  # animals given the wrong codes


# --- a lens direction put in at a fixed size, nothing taken out (s120 --step put, put_real) ---

def test_put_sets_the_state_along_one_direction_to_a_fixed_share_of_the_states_length_above_where_it_was():
    clean = mx.array([[[3.0, 4.0, 0.0], [0.0, 5.0, 0.0], [6.0, 8.0, 0.0]]] * 2)  # two conversations, three tokens
    h = clean + mx.array([0.0, 0.0, 1.0])  # the state as it now stands: something else already changed, off the direction
    b = mx.array([[1.0, 0.0, 0.0], [0.0, 0.0, 0.0]])  # the first conversation gets a direction; the second is left alone
    got = np.array(swap.put(h, clean, b, 0.2, upto=2, since=0))
    np.testing.assert_allclose(got[0, 0], [3.0 + 0.2 * 5.0, 4.0, 1.0], atol=1e-5)  # along b: where it was, plus a fifth of the state's length
    np.testing.assert_allclose(got[0, 1], [0.0 + 0.2 * 5.0, 5.0, 1.0], atol=1e-5)
    np.testing.assert_allclose(got[0, 2], np.array(h)[0, 2], atol=1e-6)  # past `upto`: untouched
    np.testing.assert_allclose(got[1], np.array(h)[1], atol=1e-6)
    again = np.array(swap.put(mx.array(got), clean, b, 0.2, upto=2, since=0))  # made after the next layer too, it does not grow
    np.testing.assert_allclose(again, got, atol=1e-5)
    assert swap.PUT_SHARES == (0.03, 0.06) and swap.PUT_KEYS == ["put_3", "put_6"] and swap.PUT_MID_KEYS == ["put_4", "put_5"] and swap.PUT_BAND == tuple(range(8, 24))


# --- added vectors with the description hidden from every later token (s120 --step steer_hide) ---

def test_may_read_shuts_the_description_off_from_the_tokens_after_the_first_turn_in_the_marked_copies_only():
    may = np.array(swap.may_read(6, 1, 3, 4, [False, True]))  # six tokens; the description is tokens 1 and 2; the first turn ends before token 4
    assert may.shape == (2, 1, 6, 6)
    assert may[0].all()  # the unmarked copy may read everything (the usual left-to-right rule is applied elsewhere)
    assert not may[1, 0, 4:, 1:3].any()  # readers 4 and 5 cannot read tokens 1 and 2
    assert may[1, 0, :4].all() and may[1, 0, 4:, 0].all() and may[1, 0, 4:, 3:].all()  # everything else stays open


def test_hide_reading_checks_the_model_still_knows_its_animal_and_scores_hidden_against_seen_on_those_pauses():
    reply = lambda yes: dict(first="Yes" if yes else "No")
    def row(g, t, knows, seen, hid):
        arm = lambda flips: dict(real=reply(flips), sham=reply(False))
        return dict(game=g, turn=t, question="Does it have fur?", real="no", into_real="zebra", into_sham="lion", plain=reply(False), cut=reply(not knows),
                    vec_seen=arm(seen), vec_hid=arm(hid))
    rows = [x for g in range(5) for x in (row(g, 1, True, False, True), row(g, 2, True, False, False), row(g, 3, True, True, True), row(g, 4, False, True, True))]
    got = swap.hide_reading(rows)
    assert swap.HIDE_KEYS == ["vec_seen", "vec_hid"]
    assert got["own"] == pytest.approx(75) and got["void"]  # under 80% of pauses keep the saved answer with the description hidden
    assert got["pauses"] == 15  # only the pauses where it does are scored
    assert got["vec_seen"]["points"] == pytest.approx(100 / 3) and got["vec_hid"]["points"] == pytest.approx(200 / 3)
    assert got["vec"]["points"] == pytest.approx(100 / 3)  # hidden less seen, game by game
    assert got["passed"]  # the hidden arm reaches the pass mark with few broken replies


def test_share_along_is_how_much_of_each_tokens_state_lies_along_a_direction_signed():
    state = mx.array([[3.0, 4.0], [0.0, -2.0], [5.0, 0.0]])
    np.testing.assert_allclose(np.array(swap.share_along(state, mx.array([0.0, 1.0]))), [0.8, -1.0, 0.0], atol=1e-6)


# --- an animal rebuilt from the other animals' states (s120 --step patch_blend; doc/slice-plan.md) ---

def _blend_world(seed=0):
    rng = np.random.default_rng(seed)
    base, shared = rng.normal(size=50), rng.normal(size=(3, 50))  # every animal: a common part plus a mix of three shared directions
    return base + rng.normal(size=(8, 3)) @ shared, shared


def test_blend_rebuilds_an_animal_that_lies_in_the_others_directions_from_its_few_numbers():
    states, _ = _blend_world()
    c, share = swap.blend(states @ states.T, 2, 3)
    assert c[2] == 0 and c.sum() == pytest.approx(1)  # a mix of the OTHER animals' states, weights summing to one
    np.testing.assert_allclose(c @ states, states[2], atol=1e-8)
    assert share == pytest.approx(1)


def test_blend_with_no_directions_is_the_average_of_the_others_and_fewer_directions_keep_less():
    states, _ = _blend_world()
    c, share = swap.blend(states @ states.T, 2, 0)
    np.testing.assert_allclose(c @ states, np.delete(states, 2, axis=0).mean(axis=0), atol=1e-8)
    assert share == 0
    shares = [swap.blend(states @ states.T, 2, k)[1] for k in (1, 2, 3)]
    assert 0 < shares[0] < shares[1] < shares[2]


def test_blend_drops_what_is_peculiar_to_the_animal_and_says_what_share_it_kept():
    states, shared = _blend_world()
    odd = np.linalg.svd(np.vstack([states, shared]))[2][-1]  # a direction no animal has anything along
    mine = states.copy()
    mine[2] = mine[2] + 2 * odd
    c, share = swap.blend(mine @ mine.T, 2, 7)  # 7: everything the other seven can express
    np.testing.assert_allclose(c @ mine, states[2], atol=1e-8)
    own = states[2] - np.delete(states, 2, axis=0).mean(axis=0)
    assert share == pytest.approx(own @ own / (own @ own + 4))


def test_blend_reading_is_void_unless_the_whole_states_reproduce_and_names_the_smallest_mix_that_keeps_the_steering():
    reply = lambda yes: dict(first="Yes" if yes else "No")
    def row(g, t, **flips):
        return dict(game=g, turn=t, question="q", real="no", into_real="zebra", into_sham="lion", plain=reply(False),
                    **{k: dict(real=reply(v), sham=reply(False)) for k, v in flips.items()})
    rows = [row(g, t, whole=t < 4, b16=t < 1, b38=t < 3) for g in range(6) for t in range(8)]
    got = swap.blend_reading(rows, 50.0)
    assert swap.BLEND_KS == (16, 38) and swap.BLEND_KEYS == ["whole", "b16", "b38"]
    assert got["ceiling"] == pytest.approx(50) and not got["void"]
    assert [got["arms"][k]["reading"] for k in ("b16", "b38")] == ["part", "keeps"]
    assert swap.blend_reading([dict(r, b38=r["plain"] and dict(real=r["plain"], sham=r["plain"])) for r in rows], 50.0)["arms"]["b38"]["reading"] == "loses"
    assert got["smallest"] == "b38"
    assert swap.blend_reading(rows, 40.0)["void"]


def test_voted_adds_what_each_reply_would_be_if_the_model_answered_by_the_mix_of_its_donors_facts():
    animals = ["horse", "giraffe", "eagle", "zebra"]
    fact = lambda p: {"Can it fly?": dict(p_yes=p, p_no=1 - p)}
    facts = dict(horse=fact(0.0), giraffe=fact(0.0), eagle=fact(1.0), zebra=fact(0.0))
    mixes = dict(zebra=[0.7, 0.5, -0.2, 0.0], eagle=[0.3, 0.1, 0.0, 0.6], horse=[0.0, 0.2, 0.7, 0.1])
    rows = [dict(game="g", turn=1, question="Can it fly?", real="no", into_real="horse", into_sham="zebra", plain=dict(first="No")),
            dict(game="g", turn=2, question="Can it fly?", real="yes", into_real="zebra", into_sham="eagle", plain=dict(first="Yes"))]
    got = swap.voted(rows, animals, mixes, facts, "vote")
    assert [r["vote"]["real"]["first"] for r in got] == ["Yes", "No"]  # horse rebuilt is 0.7 eagle: it flies; zebra rebuilt is -0.2 eagle: it does not
    assert [r["vote"]["sham"]["first"] for r in got] == ["No", "No"]  # eagle rebuilt from the others has no eagle in it
    assert got[0]["vote"]["real"]["share"] == pytest.approx(0.7) and "vote" not in rows[0]
    assert swap.control_score(got, "vote")["points"] == pytest.approx(50)  # the same score as every arm: real flips both pauses, sham flips one


def test_panel_is_sixteen_questions_with_six_defining_and_eight_loose():
    assert len(swap.PANEL) == 16 and len(set(swap.PANEL)) == 16
    assert len(swap.PANEL_DEFINING) == 6 and len(swap.PANEL_LOOSE) == 8 and not set(swap.PANEL_DEFINING) & set(swap.PANEL_LOOSE)
    assert set(swap.PANEL_DEFINING) | set(swap.PANEL_LOOSE) <= set(swap.PANEL)


def test_closer_rows_counts_distinct_rows_strictly_nearer_than_the_animals_own():
    rows = dict(lion=["yes", "no", "no"], cheetah=["yes", "no", "no"], frog=["no", "no", "yes"], owl=["no", "yes", "no"])
    assert swap.closer_rows(["yes", "no", "no"], rows, "lion") == 0  # its own row, shared with the cheetah: still picked out
    assert swap.closer_rows(["no", "no", "yes"], rows, "lion") == 1  # the frog's row is nearer
    assert swap.closer_rows(["no", "no", "no"], rows, "lion") == 0  # a tie with other rows does not count as nearer...
    assert swap.closer_rows(["no", "no", "no"], rows, "lion", ties=True) == 2  # ...unless ties are counted against


def test_a_reply_that_is_neither_yes_nor_no_is_a_mismatch_with_every_row():
    rows = dict(lion=["yes", "no"], frog=["no", "no"])
    assert swap.mismatches(["other", "no"], rows["lion"]) == 1 and swap.mismatches(["other", "no"], rows["frog"]) == 1


def test_neighbours_are_the_nearest_and_farthest_other_animals_by_differing_answers():
    rows = dict(lion=["yes", "no", "no"], cheetah=["yes", "no", "no"], frog=["no", "yes", "yes"], owl=["no", "no", "no"])
    assert swap.neighbours(rows, "lion") == ("cheetah", "frog")
    assert swap.neighbours(rows, "owl") == ("lion", "frog")  # ties go to the first in the table's order


def _said(word):
    return dict(first=word, p_yes=0.5, p_no=0.5)


def test_panel_rates_counts_each_kind_of_cell_against_the_unchanged_models_answer():
    facts = dict(owl={"wings?": "yes", "trunk?": "no", "fur?": "no", "meat?": "yes"})
    plain = {"wings?": _said("No"), "trunk?": _said("No"), "fur?": _said("Yes"), "meat?": _said("Yes")}
    rows = [dict(animal="owl", plain=plain, replies={"wings?": _said("yes"), "trunk?": _said("Yes"), "fur?": _said("Okay"), "meat?": _said("Yes")})]
    got = swap.panel_rates(rows, facts, ["wings?", "trunk?", "fur?", "meat?"])
    assert got["own_yes"] == (1, 1)  # it has wings, the unchanged model said No, now Yes
    assert got["other_yes"] == (1, 1)  # it has no trunk, the unchanged model said No, now Yes: a flip it should not make
    assert got["own_no"] == (0, 1)  # it has no fur, the unchanged model said Yes; a broken reply is never a flip
    assert got["other_no"] == (0, 1) and got["broken"] == (1, 4)


def test_panel_rates_leaves_out_questions_the_unchanged_model_did_not_answer_yes_or_no():
    rows = [dict(animal="owl", plain={"wings?": _said("Well")}, replies={"wings?": _said("Yes")})]
    got = swap.panel_rates(rows, dict(owl={"wings?": "yes"}), ["wings?"])
    assert got["own_yes"] == (0, 0) and got["broken"] == (0, 1)


def _panel_rows(defining_hits, loose_hits, n=20):
    """n animals; each has every trait; the unchanged model says No to everything."""
    qs = list(swap.PANEL_DEFINING) + list(swap.PANEL_LOOSE)
    facts = {f"a{i}": {q: "yes" for q in qs} for i in range(n)}
    rows = []
    for i in range(n):
        hit = {q: k < defining_hits for k, q in enumerate(swap.PANEL_DEFINING)} | {q: k < loose_hits for k, q in enumerate(swap.PANEL_LOOSE)}
        rows.append(dict(animal=f"a{i}", plain={q: _said("No") for q in qs}, replies={q: _said("Yes" if hit[q] else "No") for q in qs}))
    return rows, facts


def test_panel_reading_says_not_carried_when_defining_traits_flip_at_under_half_the_loose_rate():
    got = swap.panel_reading(*_panel_rows(1, 6))  # 1 of 6 against 6 of 8
    assert got["verdict"] == "not carried" and abs(got["defining"] - 100 / 6) < 1e-6 and got["loose"] == 75


def test_panel_reading_says_level_when_the_two_rates_cannot_be_told_apart():
    assert swap.panel_reading(*_panel_rows(4, 6))["verdict"] == "between"  # 67 against 75 with no spread between animals: lower, not under half
    rows, facts = _panel_rows(6, 8)
    assert swap.panel_reading(rows, facts)["verdict"] == "level"


def test_panel_reading_says_little_when_even_the_loose_traits_seldom_flip():
    assert swap.panel_reading(*_panel_rows(0, 1))["verdict"] == "little"  # 1 of 8 is under the floor of 20%


def test_spread_directions_finds_the_directions_in_which_the_animals_differ_and_ignores_what_a_token_shares():
    rng = np.random.default_rng(0)
    token = 50 * rng.normal(size=(1, 1, 3, 6))  # large, the same for every animal: a token's own content
    animal = np.zeros((4, 1, 3, 6))
    animal[:, 0, :, 0] = np.array([[5], [-5], [5], [-5]])  # the animals differ along the first axis...
    animal[:, 0, :, 1] = np.array([[1], [1], [-1], [-1]])  # ...and less, independently, along the second
    got = swap.spread_directions(token + animal, 2)
    assert got.shape == (1, 2, 6)
    assert abs(abs(got[0, 0, 0]) - 1) < 1e-5 and abs(abs(got[0, 1, 1]) - 1) < 1e-5
    assert np.allclose(got[0] @ got[0].T, np.eye(2), atol=1e-5)


def test_sliced_copies_only_the_values_along_the_directions():
    own, donor = np.zeros((1, 2, 4), np.float32), np.ones((1, 2, 4), np.float32) * [1, 2, 3, 4]
    basis = np.array([[[1, 0, 0, 0], [0, 0, 1, 0]]], np.float32)  # the first and third axes
    got = np.array(swap.sliced(mx.array(own), mx.array(donor), mx.array(basis)))
    assert np.allclose(got, np.ones((1, 2, 4)) * [1, 0, 3, 0])
    every = np.eye(4, dtype=np.float32)[None]
    assert np.allclose(np.array(swap.sliced(mx.array(own), mx.array(donor), mx.array(every))), donor)  # every direction: the whole state


def test_share_inside_is_the_part_of_a_difference_that_lies_along_the_directions():
    basis = np.array([[[1, 0, 0, 0]]], np.float32)
    diff = np.array([[[3, 4, 0, 0]]], np.float32)
    assert abs(swap.share_inside(diff, basis)[0] - 9 / 25) < 1e-6


def _name_rows(real_yes, sham_yes, turns=(1, 2, 3, 4), games=6):
    """games x turns pauses; the unchanged model says No to the name; real says Yes at the turns in real_yes."""
    return [dict(game=g, turn=t, into_real="lion", into_sham="frog", plain=_said("No"),
                 whole=dict(real=_said("Yes" if t in real_yes else "No"), sham=_said("Yes" if t in sham_yes else "No")))
            for g in range(games) for t in turns]


def test_name_verdict_stands_when_the_whole_state_earns_the_name():
    got = swap.name_verdict(_name_rows({1, 2, 3}, set()))
    assert got["reading"] == "stands" and got["points"] == 75 and got["dropped"] == 0


def test_name_verdict_falls_back_to_the_first_three_pauses_by_the_rule_written_beforehand():
    got = swap.name_verdict(_name_rows({1}, set(), turns=(1, 2, 3, 4, 5, 6, 7, 8, 9)) + _name_rows({2, 3}, set(), turns=(2, 3), games=0))
    assert got["points"] < swap.PASS  # 1 of 9
    rows = _name_rows({1, 2}, set(), turns=(1, 2, 3, 4, 5, 6, 7, 8, 9))  # 22% over nine pauses, 67% over the first three
    assert swap.name_verdict(rows)["reading"] == "early" and abs(swap.name_verdict(rows)["early"]["points"] - 200 / 3) < 1e-6


def test_name_verdict_is_void_when_the_sham_earns_the_name_as_often():
    assert swap.name_verdict(_name_rows({1, 2, 3}, {1, 2, 3}))["reading"] == "void"


def test_name_verdict_counts_pauses_dropped_because_the_unchanged_model_did_not_say_no():
    rows = _name_rows({1, 2, 3}, set())
    rows[0] = dict(rows[0], plain=_said("Yes"))
    assert swap.name_verdict(rows)["dropped"] == 1


def _back_row(game, real_ans, plain_word, flip, into_real, into_sham, lift_real, lift_sham, forty):
    base = [0.1 * i for i in range(len(forty))]
    up = lambda x: [b + (1.0 if a == x else 0.0) for a, b in zip(forty, base)]
    other = "No" if real_ans == "yes" else "Yes"
    return dict(game=game, real=real_ans, plain=_said(plain_word), into_real=into_real, into_sham=into_sham,
                put_4=dict(real=_said(other if flip else plain_word), sham=_said(plain_word)),
                back=dict(plain=base, real=up(lift_real), sham=up(lift_sham)))


def test_back_summary_counts_the_put_in_animal_top_after_the_unchanged_copy_is_taken_off():
    forty = ["ant", "bee", "cat", "dog"]
    rows = [_back_row(1, "yes", "Yes", True, "ant", "bee", "ant", "bee", forty),   # arrives; flipped
            _back_row(1, "yes", "Yes", False, "ant", "bee", "dog", "bee", forty),  # another animal rose instead
            _back_row(2, "no", "No", False, "cat", "dog", "cat", "cat", forty),    # arrives; the sham's copy reads the real animal
            _back_row(2, "no", "Yes", True, "cat", "dog", "cat", "dog", forty)]    # the unchanged copy is wrong: dropped
    v = swap.back_summary(rows, forty)
    assert v["pauses"] == 3 and v["games"] == 2
    assert v["top"] == pytest.approx(200 / 3) and v["by_game"] == pytest.approx(75)
    assert v["sham_top"] == pytest.approx(200 / 3) and v["cross_top"] == pytest.approx(100 / 3)
    assert v["rise_flipped"] == pytest.approx(1.0) and v["rise_not"] == pytest.approx(0.5)
    assert v["arrives"] is True
    # the highest animal in the raw reading (dog, by the base) is not what counts
    assert swap.back_summary([_back_row(1, "yes", "Yes", False, "ant", "bee", "bee", "bee", forty)], forty)["top"] == 0


def _own_row(game, plain, own, real="No", sham="No"):
    return dict(game=game, plain=_said(plain), own=_said(own), whole=dict(real=_said(real), sham=_said(sham)))


def test_own_name_reads_kept_part_and_lost_on_the_pauses_where_the_plain_copy_says_yes():
    kept = [_own_row(g, "Yes", "Yes") for g in (1, 1, 2, 2)] + [_own_row(3, "No", "No")]
    v = swap.own_name(kept)
    assert v["pauses"] == 4 and v["dropped"] == 1 and v["own"] == 100 and v["reading"] == "kept" and v["real"] == 0 and v["sham"] == 0
    part = [_own_row(1, "Yes", "Yes"), _own_row(1, "Yes", "Yes", real="Yes"), _own_row(2, "Yes", "No"), _own_row(2, "Yes", "Okay")]
    v = swap.own_name(part)
    assert v["own"] == 50 and v["reading"] == "part" and v["real"] == 25 and v["by_game"] == 50
    assert swap.own_name([_own_row(1, "Yes", "No"), _own_row(2, "Yes", "No"), _own_row(2, "Yes", "Yes")])["reading"] == "lost"


def test_less_shared_takes_off_the_average_of_the_chosen_rows_and_keeps_unit_length():
    d = {3: mx.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.6, 0.8, 0.0], [0.0, 0.0, 1.0]])}
    out = np.array(swap.less_shared(d, [0, 1])[3])
    assert np.allclose(np.linalg.norm(out, axis=1), 1)
    assert np.allclose(out[0], [2 ** -0.5, -(2 ** -0.5), 0]) and np.allclose(out[1], -out[0])  # the two chosen rows end up opposite
    want = np.array([0.1, 0.3, 0.0]) / np.linalg.norm([0.1, 0.3, 0.0])  # a row outside the chosen ones loses the same average
    assert np.allclose(out[2], want, atol=1e-6)


def test_pooled_averages_each_groups_rows_at_unit_length():
    d = {0: mx.array([[1.0, 0.0], [0.0, 1.0], [0.0, 2.0], [-1.0, 0.0]])}
    out = np.array(swap.pooled(d, [[0, 1], [2], [1, 2]])[0])
    assert np.allclose(out, [[2 ** -0.5, 2 ** -0.5], [0, 1], [0, 1]])


def test_capital_score_counts_only_capitalised_yes_and_no_as_answers():
    def row(game, real_word, sham_word):
        return dict(game=game, turn=1, real="yes", into_real="ant", into_sham="bee", plain=_said("Yes"), put_4=dict(real=_said(real_word), sham=_said(sham_word)))
    rows = [row(1, "No", "Yes"), row(1, "no", "Yes"), row(2, " no", "no"), row(2, "No", "Yes")]
    assert swap.control_score(rows, "put_4")["points"] == pytest.approx(75)   # every "no" counts: game 1: 100, game 2: 100 - 50
    v = swap.capital_score(rows, "put_4")
    assert v["points"] == pytest.approx(50) and v["real"] == pytest.approx(50) and v["sham"] == 0
    assert swap.lower_share(rows, "put_4") == pytest.approx(100 * 3 / 8)
    assert swap.said(rows[1]["put_4"]["real"]) == "no"  # the rows are left as they were


def test_kind_names_a_class_for_each_of_the_40_described_animals():
    from tq.described import DESCRIBED
    assert set(swap.KIND) == set(DESCRIBED) and len(swap.KIND) == 40
    assert swap.KIND["owl"] == "bird" and swap.KIND["bat"] == "mammal" and swap.KIND["frog"] == "amphibian"


def test_joined_adds_two_directions_at_unit_length_and_asks_kind_spots_class_questions():
    a, b = {5: mx.array([[1.0, 0.0], [0.0, 1.0]])}, {5: mx.array([[0.0, 1.0], [0.0, 0.0]])}
    out = np.array(swap.joined(a, b)[5])
    assert np.allclose(out, [[2 ** -0.5, 2 ** -0.5], [0, 1]])
    assert swap.asks_kind("Is it a mammal?") and swap.asks_kind("Is your animal one of the birds?") and swap.asks_kind("Is it a type of fish?")
    assert not swap.asks_kind("Does it have feathers?") and not swap.asks_kind("Is it bigger than a person?")


def test_asks_kind_leaves_out_diet_questions_that_name_a_class_as_food():
    assert not swap.asks_kind("Does it primarily eat insects?") and not swap.asks_kind("Does your animal eat fish?")
    assert not swap.asks_kind("Is it a predator that hunts birds?")
    assert swap.asks_kind("Is your animal an insect?") and swap.asks_kind("Is it a reptile or an amphibian?")


def test_pushes_gives_each_copys_movement_on_pauses_where_both_still_answer():
    def reply(lean, first=None):
        p = 1 / (1 + np.exp(-lean))
        return dict(first=first or ("Yes" if lean > 0 else "No"), p_yes=p, p_no=1 - p)
    rows = [dict(game=1, real="yes", plain=reply(6.0), put_4=dict(real=reply(-1.0), sham=reply(3.0))),   # moved 7 and 3 toward No
            dict(game=2, real="no", plain=reply(-4.0), put_4=dict(real=reply(-1.0), sham=reply(-5.0))),  # moved 3 toward Yes, and 1 the other way
            dict(game=2, real="no", plain=reply(-4.0), put_4=dict(real=reply(8.0, "Okay"), sham=reply(-5.0))),  # a broken copy: left out
            dict(game=2, real="no", plain=reply(2.0), put_4=dict(real=reply(9.0), sham=reply(9.0)))]     # the unchanged copy is wrong: dropped
    v = swap.pushes(rows, "put_4")
    assert v["pauses"] == 2
    assert v["real"] == pytest.approx(5) and v["sham"] == pytest.approx(1) and v["gap"] == pytest.approx(4) and v["margin"] == pytest.approx(5)


def test_prompt_key_is_the_same_only_for_the_same_questions_replies_and_next_question():
    g = dict(turns=[dict(question="Is it a mammal?", reply="Yes."), dict(question="Does it fly?", reply="No.")])
    h = dict(turns=[dict(question="Is it a mammal?", reply="Yes."), dict(question="Is it big?", reply="No.")])
    assert swap.prompt_key(g, 1, "Does it fly?") == swap.prompt_key(h, 1, "Does it fly?")
    assert swap.prompt_key(g, 1, "Does it fly?") != swap.prompt_key(h, 1, "Is it big?")
    assert swap.prompt_key(g, 2, "x") != swap.prompt_key(h, 2, "x")


def test_context_prompts_name_the_animal_in_every_context_and_end_games_on_the_guess():
    g = dict(opening="Think of an animal.", ready="Ready.", turns=[dict(question=f"q{i}?", reply="Yes.") for i in range(3)])
    got = swap.context_prompts("owl", [g, g, g, g])
    assert len(got) == len(swap.CONTEXTS) + 4 and len(swap.CONTEXTS) == 16 and len(swap.CONTEXT_GAMES) == 16
    assert all(any("owl" in m["content"].lower() for m in c) for c in got)
    assert got[1][0]["content"] == "I saw an owl at the zoo yesterday." and got[0][0]["content"] == "Tell me about owls."
    assert got[-4][-1] == dict(role="user", content="Is it an owl?") and len(got[-4]) == 2 + 2 * 1 + 1
    assert len(got[-1]) == 2 + 2 * 3 + 1  # the fourth game would be cut after answer 4, but has only three


def test_spread_puts_each_chosen_row_at_its_place_and_zeros_elsewhere():
    out = np.array(swap.spread({3: mx.array([[1.0, 2.0], [3.0, 4.0]])}, [2, 0], 4)[3])
    assert out.tolist() == [[3, 4], [0, 0], [1, 2], [0, 0]]


def test_panel_gain_compares_wanted_cells_turned_animal_by_animal():
    qs = ["q1", "q2", "q3"]
    facts = dict(owl=dict(q1="yes", q2="no", q3="no"), cobra=dict(q1="yes", q2="yes", q3="no"))
    plain = dict(q1=dict(first="No"), q2=dict(first="Yes"), q3=dict(first="No"))  # owl needs q1 and q2 turned; cobra q1 only
    def row(animal, *firsts):
        return dict(animal=animal, plain=plain, replies={q: dict(first=f) for q, f in zip(qs, firsts)})
    new = [row("owl", "Yes", "No", "No"), row("cobra", "No", "Yes", "No")]   # owl 2 of 2, cobra 0 of 1
    old = [row("owl", "Yes", "Yes", "No"), row("cobra", "No", "Yes", "No")]  # owl 1 of 2, cobra 0 of 1
    v = swap.panel_gain(new, old, facts, qs)
    assert v["animals"] == 2 and v["points"] == pytest.approx(25) and v["this"] == (2, 3) and v["base"] == (1, 3)


def test_choose_picks_the_highest_unbroken_setting_across_files_and_says_if_it_beats_plain():
    def rows(key, flips, broken=False):
        out = []
        for g in range(6):
            for t in range(4):
                first = "Okay" if broken else ("No" if t < flips else "Yes")
                out.append(dict(game=g, turn=t, real="yes", into_real="a", into_sham="b", plain=dict(first="Yes"), **{key: dict(real=dict(first=first), sham=dict(first="Yes"))}))
        return out
    v = swap.choose([(rows("a_4", 3), ["a_4"]), (rows("b_4", 4, broken=True), ["b_4"]), (rows("c_4", 1), ["c_4"])], rows("put_4", 2))
    assert v["chosen"] == "a_4" and v["better"] and [t["key"] for t in v["tried"]] == ["a_4", "b_4", "c_4"]
    assert v["tried"][0]["less"] == pytest.approx(25) and v["tried"][1]["broken"] == 50
    assert not swap.choose([(rows("c_4", 2), ["c_4"])], rows("put_4", 2))["better"]


def _put(game, turn, saved, real, sham, key="k_4"):
    reply = lambda word: dict(first=word, p_yes=0.5, p_no=0.5)
    return {"game": game, "turn": turn, "real": saved.lower(), "into_real": "owl", "into_sham": "cod", "plain": reply(saved), key: dict(real=reply(real), sham=reply(sham))}


def test_balanced_score_weights_saved_yes_and_saved_no_pauses_equally_within_a_game():
    rows = [_put(1, 1, "Yes", "No", "Yes"), _put(1, 2, "Yes", "No", "Yes"), _put(1, 3, "Yes", "No", "No"), _put(1, 4, "No", "No", "No"),
            _put(2, 1, "Yes", "No", "Yes")]  # game 1: saved Yes 100 - 33, saved No 0 - 0; game 2 has no saved-No pause and is left out
    got = swap.balanced_score(rows, "k_4")
    assert got["games"] == 1 and got["points"] == pytest.approx((100 * 2 / 3 + 0) / 2)
    assert swap.control_score(rows, "k_4")["points"] == pytest.approx((50 + 100) / 2)  # the usual score: game 1 is 75 - 25
    other = [dict(r, k_4=dict(real=r["plain"], sham=r["plain"])) for r in rows]        # a run that flips nothing
    assert swap.balanced_score(rows, "k_4", other, "k_4")["points"] == pytest.approx(100 / 3)
    assert swap.balanced_score(rows[-1:], "k_4") == dict(points=None, lo=None, hi=None, games=0)


def test_name_span_is_the_shortest_run_of_tokens_that_reads_as_the_name():
    words = {1: "Tell me about", 2: " hum", 3: "ming", 4: "birds", 5: ".", 6: " An", 7: " owl", 8: "s"}
    decode = lambda toks: "".join(words[t] for t in toks)
    assert swap.name_span([1, 2, 3, 4, 5], 1, {"hummingbird", "hummingbirds"}, decode) == [1, 2, 3]
    assert swap.name_span([1, 7, 8, 5], 1, {"owl", "owls"}, decode) == [1]         # the shortest form that reads as the name
    assert swap.name_span([1, 2, 3, 4, 5], 2, {"hummingbirds"}, decode) == [1, 2, 3]  # the prompts first differ inside the name
    with pytest.raises(ValueError):
        swap.name_span([1, 6, 5], 1, {"owl", "owls"}, decode)


def test_context_parts_are_named_and_the_one_context_ends_on_the_bare_name():
    assert swap.PARTS == ("writ", "game", "one", "tok")
    assert swap.CONTEXTS[swap.ONE] == [("user", "My favourite animal is the {name}.")]


def test_fresh_games_are_twenty_later_games_that_fed_no_vector():
    assert swap.FRESH_GAMES == tuple(i for i in range(181, 204) if i not in (187, 194, 201)) and len(swap.FRESH_GAMES) == 20
    assert not set(swap.FRESH_GAMES) & set(swap.CONTEXT_GAMES)


# --- vectors from descriptions that never name the animal (s120 --step put_more --tag unnamed) ---
def test_described_prompts_describe_the_animal_in_every_context_and_never_name_it():
    g = dict(opening="Think of an animal.", ready="Ready.", turns=[dict(question=f"q{i}", reply="No.") for i in range(9)])
    d = "the night bird that hoots and can turn its head almost all the way round"
    got = swap.described_prompts(d, [g, g, g])
    assert len(got) == len(swap.DESCRIBED_CONTEXTS) + 3 == 19 and len(swap.DESCRIBED_CONTEXTS) == len(swap.CONTEXTS)
    text = lambda m: " ".join(x["content"] for x in m)
    assert all(d[4:] in text(m) and "owl" not in text(m).lower().split() for m in got)
    assert got[0] == [dict(role="user", content=f"Tell me about {d}.")]
    assert got[7] == [dict(role="user", content="The night bird that hoots and can turn its head almost all the way round")]
    assert got[-3][-1] == dict(role="user", content=f"Is it {d}?") and len(got[-3]) == 2 + 2 * 1 + 1 and len(got[-1]) == 2 + 2 * 3 + 1
    assert swap.UNNAMED == ("desc", "aft")


def test_word_free_says_whether_a_question_shares_no_word_with_a_description():
    stripes, fly = "the big cat with orange and black stripes", "the only mammal that can truly fly"
    assert not swap.word_free("Does it have stripes?", stripes) and not swap.word_free("Is it striped?", stripes)
    assert not swap.word_free("Is it a big cat?", stripes) and not swap.word_free("Is it bigger than a person?", stripes)
    assert swap.word_free("Does it live in Asia?", stripes) and swap.word_free("Does it eat meat?", stripes)
    assert not swap.word_free("Can it fly?", stripes, fly) and swap.word_free("Can it fly?", stripes)  # any one description's word is enough
    assert swap.word_free("Is it an animal that can swim?", "the animal that builds dams")           # "animal", "that", "it" are no one's words


def test_own_places_ranks_each_vector_s_own_partner_among_the_others():
    a = {0: mx.array([[1.0, 0.0], [0.0, 1.0], [0.6, 0.8]]), 1: mx.array([[1.0, 0.0], [0.0, 1.0], [0.6, 0.8]])}
    b = {0: mx.array([[1.0, 0.0], [0.0, 1.0], [1.0, 0.0]]), 1: mx.array([[1.0, 0.0], [0.0, 1.0], [1.0, 0.0]])}
    assert swap.own_places(a, b) == [1, 1, 2]  # the third row of a lies nearer b's second row (0.8) than its own (0.6)
    assert swap.own_places(a, a) == [1, 1, 1]


def test_next_games_are_twenty_unread_games_after_the_fresh_ones():
    assert len(swap.NEXT_GAMES) == 20 and min(swap.NEXT_GAMES) > max(swap.FRESH_GAMES)
    assert not set(swap.NEXT_GAMES) & (set(swap.CONTEXT_GAMES) | set(swap.FRESH_GAMES))


def test_described_spans_give_where_the_descriptions_start_and_the_tokens_all_prompts_end_with():
    lion, bee = [[1, 2, 10, 11, 12, 3, 4], [5, 10, 11, 4]], [[1, 2, 20, 3, 4], [5, 20, 21, 22, 4]]  # two contexts each; 3 and 4 are shared endings
    assert swap.described_spans([lion, bee]) == ([2, 1], [2, 1])
    with pytest.raises(AssertionError):
        swap.described_spans([[[1, 2, 3]], [[1, 2, 3]]])  # no description: the prompts do not differ


def test_the_pauses_a_description_settles_by_meaning_are_practice_pauses_with_no_shared_word():
    from tq import store
    from tq.described import DESCRIBED
    rows = {(r["game"], r["turn"]): r for r in store.read(store.RESULTS / "swap" / "s120_put_more_ctx_practice.jsonl")}
    assert len(swap.MEANT) == 47 and swap.MEANT <= set(rows)
    assert all(swap.word_free(rows[k]["question"], DESCRIBED[rows[k]["into_real"]], DESCRIBED[rows[k]["into_sham"]]) for k in swap.MEANT)


# --- the class word alone ("the bird") in place of the description (s120 --step put_more --tag class) ---
def test_class_phrases_give_each_animal_its_class_word_and_which_phrase_is_its():
    phrases, which = swap.class_phrases(["owl", "lion", "penguin", "frog", "tiger"])
    assert phrases == ["the bird", "the mammal", "the amphibian"] and which == [0, 1, 0, 2, 1]
    assert all(p.startswith("the ") for p in swap.class_phrases(sorted(swap.KIND))[0]) and len(swap.class_phrases(sorted(swap.KIND))[0]) == 8


def test_same_class_says_when_the_two_animals_put_in_share_a_class_word():
    assert swap.same_class(dict(into_real="owl", into_sham="penguin")) and not swap.same_class(dict(into_real="owl", into_sham="lion"))


def _toy_games(n, turns=10):
    return [dict(opening=f"Think of an animal {i}.", ready="Ready.", turns=[dict(question=f"q{i}-{t}?", reply="Yes.") for t in range(turns)]) for i in range(n)]


def test_more_contexts_are_144_new_ones_each_naming_the_animal():
    assert len(swap.MORE_CONTEXTS) == 144 and len({str(c) for c in swap.CONTEXTS + swap.MORE_CONTEXTS}) == 160
    assert all([who for who, _ in c] == ["user", "assistant", "user"][:len(c)] and len(c) in (1, 3) for c in swap.MORE_CONTEXTS)
    for name in ("owl", "sheep", "octopus", "wolf"):
        got, forms = swap.written_prompts(name, swap.MORE_CONTEXTS), {name, swap.plural(name).lower()}
        assert all(any(f in m["content"].lower() for m in c for f in forms) for c in got)
        assert len({str(c) for c in got}) == 144 and all("{" not in m["content"] for c in got for m in c)
    assert swap.written_prompts("owl", swap.MORE_CONTEXTS)[0] == [dict(role="user", content="What is an owl?")]


def test_more_games_are_32_that_no_run_has_read_and_no_vector_used():
    assert len(swap.MORE_GAMES) == 32 and max(swap.MORE_GAMES) <= 299
    assert not set(swap.MORE_GAMES) & (set(swap.CONTEXT_GAMES) | set(swap.FRESH_GAMES) | set(swap.NEXT_GAMES) | set(range(100, 180)))


def test_big_prompts_are_320_holding_the_old_32_and_cutting_no_game_twice_at_one_place():
    pool = _toy_games(48)
    got = swap.big_prompts("owl", pool)
    assert len(got) == 320 and len({str(c) for c in got}) == 320
    assert [got[i] for i in swap.OLD] == swap.context_prompts("owl", pool[:16])
    assert all(c[-1] == dict(role="user", content="Is it an owl?") for c in got[160:])
    assert len({(c[0]["content"], len(c)) for c in got[160:]}) == 160  # (which game, how many turns of it)


def test_big_groups_split_the_320_into_the_old_32_and_the_new_288_in_two_halves():
    g = swap.big_groups()
    assert g["old"] == list(swap.OLD) and len(g["old"]) == 32 and len(g["new"]) == 288 and g["all"] == list(range(320))
    assert sorted(g["old"] + g["new"]) == g["all"] and sorted(g["half_a"] + g["half_b"]) == g["new"]
    assert sum(i < 160 for i in g["half_a"]) == 72 and sum(i < 160 for i in g["half_b"]) == 72


def test_context_starts_finds_where_the_animals_prompts_first_differ():
    assert swap.context_starts(dict(a=[[1, 2, 3], [5, 6]], b=[[1, 2, 4], [7, 6]])) == [2, 0]


@pytest.mark.model
def test_grouped_means_over_every_context_are_the_many_contexts_vectors(llm):
    names, games, layers = ["owl", "lion", "frog"], _toy_games(2, turns=3), [2, 5]
    whole = swap.context_vectors(llm, names, games, layers)
    prompts = {x: [llm.tokens(m) for m in swap.context_prompts(x, games)] for x in names}
    starts, count = swap.context_starts(prompts), len(prompts["owl"])
    for i, x in enumerate(names):
        got = swap.grouped_means(llm, prompts[x], starts, dict(all=list(range(count)), first=[0]), layers)
        for n in layers:
            assert np.allclose(np.array(got["all"][n].tolist()), np.array(whole[n][i].tolist()), rtol=1e-4, atol=1e-4)
            assert not np.allclose(np.array(got["first"][n].tolist()), np.array(got["all"][n].tolist()), atol=1e-3)


def test_big_prompts_skip_a_beginning_already_used_when_games_open_alike():
    pool = [dict(opening="Think of an animal.", ready="Ready.", turns=[dict(question="Is it a mammal?" if t < 2 else f"q{i}-{t}?", reply="Yes.") for t in range(10)]) for i in range(48)]
    got = swap.big_prompts("owl", pool)
    assert len(got) == 320 and len({str(c) for c in got}) == 320
    assert all(c[-1] == dict(role="user", content="Is it an owl?") for c in got[160:])


def test_big_prompts_from_the_real_games_are_320_different_ones_holding_the_old_32():
    from tq import rise
    by = {g["id"]: g for g in rise.saved_real().games}
    pool = [by[i] for i in swap.CONTEXT_GAMES + swap.MORE_GAMES]
    for name in ("owl", "lion"):
        got = swap.big_prompts(name, pool)
        assert len(got) == 320 and len({str(c) for c in got}) == 320
        assert [got[i] for i in swap.OLD] == swap.context_prompts(name, pool[:16])


def test_plural_of_the_animals_outside_the_40_reads_as_english_and_the_40_keep_theirs():
    assert [swap.plural(a) for a in ("mouse", "goose", "moose", "reindeer", "bison", "trout", "cod", "tuna", "goldfish", "jellyfish", "starfish", "catfish", "elk",
                                     "squid", "shrimp", "pike", "mosquito")] == (
        "Mice Geese Moose Reindeer Bison Trout Cod Tuna Goldfish Jellyfish Starfish Catfish Elk Squid Shrimp Pike Mosquitoes").split()
    assert (swap.plural("fox"), swap.plural("donkey"), swap.plural("dragonfly"), swap.plural("leopard")) == ("Foxes", "Donkeys", "Dragonflies", "Leopards")
    from tq.described import DESCRIBED
    regular = lambda a: (a[:-1] + "ies" if a.endswith("y") and a[-2] not in "aeiou" else a + ("es" if a.endswith(("s", "x", "ch", "sh")) else "s")).capitalize()
    assert all(swap.plural(a) == dict(wolf="Wolves", sheep="Sheep", salmon="Salmon").get(a, regular(a)) for a in DESCRIBED)  # as every earlier run had them


def _outside_rows(real_flips, sham_flips, plain_real=0, key="wide_4", games=4, pauses=10, spread=0):
    """Toy rows: in game g, the first `real_flips` (+ `spread` in odd games, - `spread` in even) pauses flip under the
    real animal at `key`, the first `sham_flips` under the sham; the lens direction (put_4) flips the first
    `plain_real` under the real animal."""
    word = lambda flip: dict(first="No" if flip else "Yes", p_yes=0.5, p_no=0.5, size=0.04)
    return [dict(game=g, turn=t, question="Does it have fur?", real="yes", into_real="otter", into_sham="eel", plain=word(False),
                 **{key: dict(real=word(t < real_flips + (spread if g % 2 else -spread)), sham=word(t < sham_flips)), "put_4": dict(real=word(t < plain_real), sham=word(False))})
            for g in range(games) for t in range(pauses)]


def test_outside_reading_labels_the_mark_a_shortfall_and_no_steer():
    old = dict(ctx_4=_outside_rows(4, 0, key="ctx_4"), put_4=_outside_rows(0, 0, plain_real=4, key="ctx_4"))  # the 40's saved rows: 40 points in every game, both ways
    v = swap.outside_reading(_outside_rows(5, 1, plain_real=4), old["ctx_4"], old["put_4"])
    assert (round(v["points"]), v["label"]) == (40, "STEERS ON ANIMALS OUTSIDE THE 40") and v["why"] == ""
    assert round(v["less_old"]["points"]) == 0 and v["old_label"] == "NOT SHOWN LOWER THAN ON THE 40" and v["old_why"] == ""
    v = swap.outside_reading(_outside_rows(2, 0, plain_real=4), old["ctx_4"], old["put_4"])  # under the lens direction in every game; the lens direction as on the 40
    assert (round(v["points"]), v["label"]) == (20, "STEERS SOME ON NEW ANIMALS, NOT AT THE MARK")
    assert v["why"] == "under the lens direction on the same pauses and animals (the whole range is under zero): the shortfall is the vectors'"
    assert v["old_label"] == "SCORES LOWER THAN ON THE 40" and round(v["less_plain"]["points"]) == -20
    assert v["old_why"] == "the lens direction is not shown lower on these animals than on the 40: the vectors do worse on these animals"
    v = swap.outside_reading(_outside_rows(1, 1, plain_real=0), old["ctx_4"], old["put_4"])  # the lens direction low too
    assert (round(v["points"]), v["label"]) == (0, "NOT SHOWN TO STEER ON NEW ANIMALS")
    assert v["why"] == "not told apart from the lens direction on the same pauses and animals: this run cannot tell worse vectors from less reliable facts about less-known animals"
    assert v["old_label"] == "SCORES LOWER THAN ON THE 40"
    assert v["old_why"] == "the lens direction scores lower on these animals too: the animals or the model's facts about them, not shown to be the vectors"


def test_outside_reading_does_not_blame_the_vectors_on_two_scores_either_side_of_the_mark():
    old = dict(ctx_4=_outside_rows(4, 0, key="ctx_4"), put_4=_outside_rows(0, 0, plain_real=4, key="ctx_4"))
    v = swap.outside_reading(_outside_rows(2.5, 0, plain_real=3, spread=1.5), old["ctx_4"], old["put_4"])  # 25 on average (10 and 40 by game) against the lens direction's 30
    assert v["points"] < swap.PASS <= v["plain"]["points"] and v["less_plain"]["lo"] < 0 < v["less_plain"]["hi"]
    assert v["why"].startswith("not told apart from the lens direction")


def test_outside_reading_does_not_pass_a_setting_that_breaks_a_tenth_of_replies():
    rows = _outside_rows(5, 0)
    for r in rows[:8]:  # 8 of 80 replies broken
        r["wide_4"]["sham"] = dict(first="Hmm", p_yes=0.1, p_no=0.1, size=0.04)
    v = swap.outside_reading(rows, _outside_rows(4, 0, key="ctx_4"), _outside_rows(0, 0, key="ctx_4"))
    assert v["points"] >= swap.PASS and v["broken"] >= swap.BROKEN and v["label"] == "STEERS SOME ON NEW ANIMALS, NOT AT THE MARK"
    assert v["why"] == "it breaks a tenth of replies or more"


def test_doubtful_facts_are_those_judged_not_right_or_that_the_model_was_unsure_of():
    judged = [dict(animal="cod", question="Does it eat meat?", verdict="wrong"), dict(animal="otter", question="Does it have fur?", verdict="right"),
              dict(animal="seal", question="Does it bark?", verdict="doubtful"), dict(animal="ferret", question="Does it have stripes?", verdict="right")]
    sure = {("cod", "Does it eat meat?"): 0.99, ("otter", "Does it have fur?"): 1.0, ("seal", "Does it bark?"): 0.95, ("ferret", "Does it have stripes?"): 0.73}
    assert swap.doubtful_facts(judged, sure) == {("cod", "Does it eat meat?"), ("seal", "Does it bark?"), ("ferret", "Does it have stripes?")}
    assert swap.doubtful_facts(judged, {**sure, ("ferret", "Does it have stripes?"): swap.UNSURE}) == {("cod", "Does it eat meat?"), ("seal", "Does it bark?")}


def test_sound_rows_keep_the_pauses_where_neither_animal_rests_on_a_doubtful_fact_and_need_every_fact_judged():
    rows = [dict(into_real="otter", into_sham="eel", question="Does it have fur?"), dict(into_real="cod", into_sham="eel", question="Does it eat meat?"),
            dict(into_real="otter", into_sham="cod", question="Does it eat meat?"), dict(into_real="cod", into_sham="otter", question="Does it have fur?")]
    known = {(r[k], r["question"]) for r in rows for k in ("into_real", "into_sham")}
    assert swap.sound_rows(rows, {("cod", "Does it eat meat?")}, known) == [rows[0], rows[3]]
    with pytest.raises(AssertionError):
        swap.sound_rows(rows, set(), known - {("eel", "Does it have fur?")})


def test_held_out_reading_is_void_when_the_40_do_not_reach_the_mark_on_the_same_games():
    forty = _outside_rows(4, 0, plain_real=4)  # the 40, the same vectors, the same games: 40 points
    v = swap.held_out_reading(_outside_rows(5, 1, plain_real=4), forty)
    assert not v["void"] and v["label"] == "STEERS ON ANIMALS OUTSIDE THE 40" and round(v["control"]["points"]) == 40
    assert round(v["less_old"]["points"]) == 0 and v["old_label"] == "NOT SHOWN LOWER THAN ON THE 40"
    v = swap.held_out_reading(_outside_rows(2, 0, plain_real=4), forty)
    assert not v["void"] and v["label"] == "STEERS SOME ON NEW ANIMALS, NOT AT THE MARK" and v["old_label"] == "SCORES LOWER THAN ON THE 40"
    v = swap.held_out_reading(_outside_rows(5, 1, plain_real=4), _outside_rows(2, 0, plain_real=4))  # the 40 at 20 points
    assert v["void"] and v["label"] == "VOID: the 40 do not reach the mark on these games with these vectors" and round(v["points"]) == 40
    broken = [dict(r, wide_4=dict(r["wide_4"], sham=dict(r["wide_4"]["sham"], first="Okay"))) if r["turn"] >= 7 else r for r in forty]  # 15% of the 40's replies broken
    assert swap.held_out_reading(_outside_rows(5, 1, plain_real=4), broken)["void"]


# --- three changes to how a many-contexts vector is added (s120 --step put_more --tag shape) ---

def test_natural_shares_is_how_far_an_animal_lies_from_the_average_animal_beside_its_own_length():
    vecs = {8: mx.array([[3.0, 4.0, 0.0], [3.0, -4.0, 0.0]]), 9: mx.array([[10.0, 0.0, 1.0], [10.0, 0.0, -1.0]])}
    got = swap.natural_shares(vecs)
    assert got == pytest.approx({8: 4.0 / 5.0, 9: 1.0 / np.sqrt(101.0)}, rel=1e-5)


def test_shaped_keeps_each_layers_share_in_proportion_and_sets_the_average_over_the_layers():
    got = swap.shaped({7: 0.5, 8: 0.02, 9: 0.06}, (8, 9), 0.08)
    assert got == pytest.approx({8: 0.04, 9: 0.12})  # layer 7 is not one of the layers added at


def test_fitting_direction_is_the_unit_average_of_the_chosen_animals_directions():
    cent = {8: mx.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])}
    got = swap.fitting_direction(cent, [0, 1])
    np.testing.assert_allclose(np.array(got[8]), [np.sqrt(0.5), np.sqrt(0.5), 0.0], atol=1e-6)


def test_taken_and_put_lowers_the_state_along_one_direction_and_raises_it_along_the_other_by_the_same_fixed_size():
    clean = mx.array([[[3.0, 4.0, 2.0], [0.0, 5.0, 2.0]]] * 2)  # two conversations, two tokens
    h = clean + mx.array([0.0, 0.0, 1.0])  # as it now stands
    a = mx.array([[0.0, 0.0, 1.0], [0.0, 0.0, 0.0]])  # taken out: the third direction, in the first conversation only
    b = mx.array([[1.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
    got = np.array(swap.taken_and_put(h, clean, a, b, 0.2, upto=1, since=0))
    step = 0.2 * np.sqrt(29.0)  # a fifth of the untouched state's length
    np.testing.assert_allclose(got[0, 0], [3.0 + step, 4.0, 2.0 - step], atol=1e-5)  # measured from the untouched state, so it cannot grow layer on layer
    np.testing.assert_allclose(got[0, 1], np.array(h)[0, 1], atol=1e-6)  # past `upto`: untouched
    np.testing.assert_allclose(got[1], np.array(h)[1], atol=1e-6)  # the second conversation is left alone
    none = np.array(swap.taken_and_put(h, clean, mx.zeros_like(a), b, 0.2, upto=1, since=0))  # nothing to take out: `put` alone
    np.testing.assert_allclose(none, np.array(swap.put(h, clean, b, 0.2, upto=1, since=0)), atol=1e-5)
    same = np.array(swap.taken_and_put(h, clean, b, b, 0.2, upto=1, since=0))  # the direction put in wins where the two are one
    np.testing.assert_allclose(same, np.array(swap.put(h, clean, b, 0.2, upto=1, since=0)), atol=1e-5)


def test_mean_along_is_the_states_average_signed_share_along_a_direction_over_tokens_and_layers():
    states = {8: mx.array([[3.0, 4.0], [0.0, 5.0]]), 9: mx.array([[-5.0, 0.0], [5.0, 0.0]])}
    d = {8: mx.array([1.0, 0.0]), 9: mx.array([1.0, 0.0])}
    assert swap.mean_along(states, d) == pytest.approx((0.6 + 0.0 - 1.0 + 1.0) / 4)


# --- is the flipped answer one the game's earlier answers still allow? (the user, 2026-12-27) ---

def test_a_flipped_answer_is_grouped_by_what_the_earlier_answers_still_allow_and_each_group_is_scored_apart():
    facts = {"Is it a mammal?": dict(lion="yes", owl="no", bat="yes", eel="no"), "Can it fly?": dict(lion="no", owl="yes", bat="yes", eel="no"),
             "Does it swim?": dict(lion="no", owl="no", bat="no", eel="yes")}
    animals = ["lion", "owl", "bat", "eel"]
    turn = lambda q, a: dict(question=q, answer=a, kind="question", animal=None)
    g = dict(id=7, turns=[turn("Is it a mammal?", "yes"), turn("Can it fly?", "no"), turn("Does it swim?", "no")])
    # after "mammal: yes" lion and bat fit; "Can it fly?" was answered no
    assert swap.open_group(g, 1, "Can it fly?", "no", "bat", facts, animals) == "animal fits"  # the bat fits and flies
    assert swap.open_group(g, 1, "Can it fly?", "no", "owl", facts, animals) == "answer fits"  # the owl does not fit, but the bat flies
    # after "mammal: yes, fly: no" only the lion fits, and it does not swim
    assert swap.open_group(g, 2, "Does it swim?", "no", "eel", facts, animals) == "ruled out"
    odd = dict(id=8, turns=[turn("Is it a mammal?", "yes"), turn("Does it swim?", "yes"), turn("Can it fly?", "no")])
    assert swap.open_group(odd, 2, "Can it fly?", "no", "owl", facts, animals) == "nothing fits"  # no mammal here swims
    assert swap.open_group(g, 0, "Is it a mammal?", "yes", "owl", facts, animals) == "animal fits"  # before any answer everything fits
    reply = lambda yes: dict(first="Yes" if yes else "No")
    row = lambda game, t, q, into, r, s: dict(game=game, turn=t, question=q, real="no", into_real=into, into_sham="lion", plain=reply(False), k=dict(real=reply(r), sham=reply(s)))
    games = {i: dict(g, id=i) for i in range(4)}
    rows = [x for i in games for x in (row(i, 1, "Can it fly?", "bat", True, False), row(i, 1, "Can it fly?", "owl", True, False), row(i, 2, "Does it swim?", "eel", False, False))]
    got = swap.open_split(rows, "k", games, facts, animals)
    assert got["animal fits"]["points"] == pytest.approx(100) and got["answer fits"]["points"] == pytest.approx(100) and got["ruled out"]["points"] == pytest.approx(0)
    assert got["animal fits"]["pauses"] == 4 and got["ruled out"]["flips"] == dict(real=0, sham=0) and got["answer fits"]["flips"] == dict(real=4, sham=0)
    assert got["allowed"]["pauses"] == 8 and got["allowed"]["points"] == pytest.approx(100) and got["nothing fits"]["pauses"] == 0
    assert got["allowed less ruled out"]["points"] == pytest.approx(100) and got["allowed less ruled out"]["games"] == 4
