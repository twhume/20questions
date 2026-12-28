import io
import pickle
import zipfile

import mlx.core as mx
import numpy as np
import pytest

from tq import lens
from tq.llm import LLM


def test_rank_is_one_for_the_highest_and_counts_ties_against_us():
    s = dict(lion=3.0, tiger=5.0, bear=3.0)
    assert lens.rank(s, "tiger") == 1 and lens.rank(s, "lion") == 3


def test_rise_is_measured_against_the_animals_own_score():
    assert lens.rise(dict(lion=3.0, bear=9.0), dict(lion=1.0, bear=9.0)) == dict(lion=2.0, bear=0.0)


def test_best_layer_most_firsts_then_lower_average_rank_then_earlier():
    assert lens.best_layer({20: [1, 5], 21: [1, 1], 22: [1, 1]}) == 21
    assert lens.best_layer({20: [1, 9], 21: [1, 5]}) == 21


def test_j_lens_is_kept_when_within_two_animals():
    assert lens.keep_tool(j_firsts=15, logit_firsts=17) == "j"
    assert lens.keep_tool(j_firsts=14, logit_firsts=17) == "logit"


def test_pt_reader_refuses_anything_that_is_not_plain_data():
    class Bad:
        def __reduce__(self):
            return (print, ("ran",))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("x/data.pkl", pickle.dumps(Bad()))
    with pytest.raises(pickle.UnpicklingError):
        lens.read_pt(buf, [0])


@pytest.fixture(scope="module")
def llm():
    return LLM("mlx-community/gemma-3-4b-it-4bit", None)


MSGS = [dict(role="user", content="Think of an animal. Say Ready."), dict(role="assistant", content="Ready"),
        dict(role="user", content="Is it a mammal?"), dict(role="assistant", content="Yes.")]


@pytest.mark.model
def test_reading_point_is_the_end_of_the_last_answer(llm):
    toks = lens.upto_last_answer(llm, MSGS)
    assert llm.tok.decode(toks).endswith("Yes.<end_of_turn>")


@pytest.mark.model
def test_last_layer_through_the_logit_lens_is_the_models_own_output(llm):
    toks = lens.upto_last_answer(llm, MSGS)
    last = len(llm.model.layers) - 1
    h = lens.states(llm, toks, [last])
    ids = lens.ids(llm, ["lion", "tiger", "bear"])
    llm.reset()
    own = llm.model(mx.array([toks]))[0, -1].astype(mx.float32)
    got = lens.scores(llm, h[last], ids)
    for a, i in ids.items():
        assert got[a] == pytest.approx(own[i].item(), abs=0.125)  # the model rounds scores this size to steps of 0.0625


@pytest.mark.model
def test_reading_leaves_the_model_as_it_was_and_identity_map_changes_nothing(llm):
    toks = lens.upto_last_answer(llm, MSGS)
    before = llm.model(mx.array([toks]))[0, -1]
    h = lens.states(llm, toks, [10])
    assert mx.array_equal(before, llm.model(mx.array([toks]))[0, -1]).item()
    ids = lens.ids(llm, ["lion", "tiger"])
    eye = mx.eye(h[10].shape[0])
    assert lens.scores(llm, h[10], ids, eye) == pytest.approx(lens.scores(llm, h[10], ids))


@pytest.mark.model
def test_names_that_are_not_one_token_are_refused(llm):
    with pytest.raises(AssertionError):
        lens.ids(llm, ["snow leopard"])


def test_ranks_for_every_token_and_layer_at_once():
    s = np.array([[[3.0, 5.0, 3.0], [9.0, 1.0, 2.0]]])  # one token, two layers, three animals
    assert lens.ranks_among(s, 0).tolist() == [[3, 1]]


def test_vocab_rank_counts_the_words_scored_higher():
    v = mx.array([[0.1, 0.9, 0.5], [0.7, 0.1, 0.2]])
    assert lens.vocab_rank(v, 2) == [2, 2]


def test_matching_tail():
    assert lens.matching_tail([1, 2, 3, 7, 8], [9, 3, 7, 8]) == 3


def test_share_found_at_any_layer():
    ranks = [[50, 3, 9], [80, 70, 60]]  # two concepts, three layers
    assert lens.found(ranks, 1) == 0 and lens.found(ranks, 5) == 0.5 and lens.found(ranks, 60) == 1


@pytest.mark.model
def test_reading_point_before_a_target_word(llm):
    for prompt, target in [("The ocean near Brazil is the ", "Atlantic"), ("The number of legs is ", "8")]:
        toks = lens.upto_target(llm, prompt, target)
        rest = llm.tok.decode(toks)
        assert target not in rest and rest.rstrip().endswith(prompt.rstrip())


@pytest.mark.model
def test_every_token_agrees_with_reading_the_last_one(llm):
    toks = lens.upto_last_answer(llm, MSGS)
    every, last = lens.states(llm, toks, [10], every=True)[10], lens.states(llm, toks, [10])[10]
    assert every.shape[0] == len(toks) and mx.array_equal(every[-1], last).item()
    i = lens.ids(llm, ["lion", "tiger"])
    table = lens.word_scores(llm, every, list(i.values()))
    assert table.shape == (len(toks), 2)
    assert table[-1].tolist() == pytest.approx(list(lens.scores(llm, last, i).values()), abs=0.02)


def test_band_score_puts_layers_on_one_scale_before_averaging():
    s = np.array([[1.0, 2.0, 3.0], [300.0, 100.0, 200.0]])  # two layers, three animals; the second layer is louder
    got = lens.band_score(s, [0, 1])
    assert got == pytest.approx([0.0, -0.612, 0.612], abs=0.001)


@pytest.mark.model
def test_markers_after_each_answer(llm):
    two = MSGS + [dict(role="user", content="Can it fly?"), dict(role="assistant", content="No.")]
    toks, at = lens.after_answers(llm, two)
    assert len(at) == 3  # after "Ready", "Yes." and "No."
    for i, said in zip(at, ("Ready", "Yes.", "No.")):
        assert llm.tok.decode(toks[:i + 1]).endswith(f"{said}<end_of_turn>\n<start_of_turn>")
    assert at[-1] == len(toks) - 1


def test_standout_compares_each_animal_with_itself_in_the_other_games():
    # three games, two animals. Cheetah is loud everywhere; spider is middling but far above its usual in game 0.
    s = np.array([[9.0, 5.0], [9.0, 1.0], [9.0, 1.0]])
    got = lens.standout(s)
    assert got[0].tolist() == [0.0, 4.0]
    assert got[1].tolist() == [0.0, -2.0]  # 1 minus the average of 5 and 1


def test_standout_by_question_compares_the_same_question_at_whatever_turn():
    # two games, two questions in opposite orders, two animals. Question "b" makes goose (animal 1) loud in both.
    orders = [["a", "b"], ["b", "a"]]
    s = np.array([[[3.0, 0.0], [3.0, 9.0]], [[0.0, 9.0], [0.0, 0.0]]])
    got = lens.standout_by_question(s, orders)
    assert got[0].tolist() == [[3.0, 0.0], [3.0, 0.0]]  # goose cancels, the described animal stays
    assert got[1].tolist() == [[-3.0, 0.0], [-3.0, 0.0]]


def test_band_score_works_on_many_readings_at_once():
    s = np.random.default_rng(0).normal(size=(4, 6, 30))
    assert np.allclose(lens.band_score(s, range(2, 5)), [lens.band_score(x, range(2, 5)) for x in s])


def test_own_scale_is_how_far_above_its_usual_level_in_the_animals_own_ups_and_downs():
    a = [50.0, 51, 52, 53, 60]  # usual level 52, usually within 1 of it
    readings = np.array([a, [1, -1, 2, -2, 0], [-1, 1, -2, 2, 0], [-50, -49, -50, -51, -50]]).T[:, None]  # [reading, layer, animal]
    assert np.allclose(lens.own_scale(readings, [0])[:, 0], np.array([-2, -1, 0, 1, 8]) / 1.4826)


def test_own_scale_ignores_what_moves_every_animal_and_is_not_shrunk_by_a_set():
    rng = np.random.default_rng(0)
    quiet = rng.normal(size=(40, 3, 114)) * rng.uniform(.5, 3, size=114) + rng.normal(size=114) * 20
    shifted = quiet.copy()
    shifted[7] += 5
    assert np.allclose(lens.own_scale(quiet, range(3)), lens.own_scale(shifted, range(3)))
    one, four = quiet.copy(), quiet.copy()
    one[0, :, 0] += 30
    four[0, :, :4] += 30
    own = [lens.own_scale(x, range(3))[0, 0] for x in (one, four)]
    plain = [lens.band_score(lens.minus_usual(x), range(3))[0, 0] for x in (one, four)]
    assert abs(own[0] - own[1]) < .05 * own[0] and plain[1] < .7 * plain[0]


def test_usual_level_is_each_animals_middle_value_over_the_readings():
    got = lens.minus_usual(np.array([[1.0, 5.0], [2.0, 5.0], [9.0, 8.0]]))
    assert got.tolist() == [[-1.0, 0.0], [0.0, 0.0], [7.0, 3.0]]


def test_lowest_line_lets_through_no_more_than_the_share_allowed():
    tops = np.arange(1.0, 41.0)  # the highest animal we didn't describe, in each of 40 readings
    assert lens.lowest_line(tops, allowed=.05) == 38.0 and (tops > 38.0).sum() == 2
    assert lens.lowest_line(tops, allowed=0) == 40.0


def test_lowest_line_takes_readings_in_any_shape():
    tops = np.arange(1.0, 41.0).reshape(4, 10)  # [game, turn]
    assert lens.lowest_line(tops, allowed=.05) == 38.0


def test_the_jpp_lens_is_pinned_beside_the_j_lens_and_kept_in_its_own_file():
    from tq import models
    m = models.pick("27b")
    assert m.jpp_lens[0] == m.j_lens[0] and m.jpp_lens[2] == "gemma-3-27b-it/jpp/Salesforce-wikitext/gemma-3-27b-it_jpp_lens.pt"
    assert m.jpp_file.name == "jpp_27b.safetensors" and m.jpp_file not in m.map_files and len(m.jpp_sha256) == 64
