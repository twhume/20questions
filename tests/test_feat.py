import mlx.core as mx
import numpy as np

from tq import feat

# A dictionary of three features over a state of size 3: feature k reads and writes axis k.
D = dict(w_enc=mx.eye(3), b_enc=mx.array([0.0, 0.0, -1.0]), threshold=mx.array([0.5, 2.0, 0.5]),
         w_dec=mx.eye(3), b_dec=mx.array([0.0, 0.0, 0.0]))


def test_a_feature_is_silent_at_or_under_its_threshold_and_otherwise_keeps_its_value():
    acts = feat.features(D, mx.array([[1.0, 1.5, 3.0], [0.4, 2.5, 1.2]]))
    assert np.allclose(acts.tolist(), [[1.0, 0.0, 2.0], [0.0, 2.5, 0.0]])  # the third feature reads its axis less 1


def test_rebuilt_adds_up_the_directions_of_the_features_present_and_the_offset():
    d = dict(D, b_dec=mx.array([10.0, 0.0, 0.0]))
    assert np.allclose(feat.rebuilt(d, mx.array([[1.0, 0.0, 2.0]])).tolist(), [[11.0, 0.0, 2.0]])


def test_explained_is_one_for_a_perfect_rebuild_and_nought_for_the_average_state():
    h = mx.array([[1.0, 0.0], [3.0, 0.0], [5.0, 4.0]])
    assert feat.explained(h, h) == 1.0
    assert abs(feat.explained(h, mx.broadcast_to(h.mean(axis=0), h.shape))) < 1e-6


def test_own_features_picks_for_each_animal_the_feature_that_most_exceeds_the_other_animals_average():
    acts = np.array([[5.0, 1.0, 9.0, 0.0],   # animal 0: feature 0 is its own; feature 2 fires for every animal
                     [0.0, 4.0, 9.0, 0.0],
                     [1.0, 1.0, 9.0, 2.0]])
    got = feat.own_features(acts)
    assert [g["feature"] for g in got] == [0, 1, 3]
    assert got[0]["own"] == 5.0 and got[0]["others"] == 0.5 and got[0]["next"] == 1.0 and got[0]["next_animal"] == 2
    assert got[0]["selective"] and got[1]["selective"]  # at least twice any other animal's
    assert not feat.own_features(np.array([[5.0, 0.0], [4.0, 0.0], [0.0, 3.0]]))[0]["selective"]  # 5 against 4


def test_narrow_keeps_only_the_chosen_features():
    small = feat.narrow(D, [2, 0])
    assert small["w_enc"].shape == (3, 2) and small["w_dec"].shape == (2, 3)
    assert np.allclose(feat.features(small, mx.array([[1.0, 9.0, 3.0]])).tolist(), [[2.0, 1.0]])


def test_set_to_moves_the_chosen_features_to_their_targets_on_the_tokens_before_the_question_only():
    small = feat.narrow(D, [0, 1])
    h = mx.array([[[1.0, 3.0, 7.0], [2.0, 0.0, 7.0], [9.0, 9.0, 7.0]]] * 3)  # three copies, three tokens
    nan = float("nan")
    targets = mx.array([[nan, nan], [0.0, 4.0], [nan, 6.0]])  # copy 0 untouched; copy 1: off and on; copy 2: one on
    out = feat.set_to(h, small, targets, upto=2)
    assert out[0].tolist() == h[0].tolist()
    assert out[1].tolist() == [[0.0, 4.0, 7.0], [0.0, 4.0, 7.0], [9.0, 9.0, 7.0]]  # the last token is the question's
    assert out[2].tolist() == [[1.0, 6.0, 7.0], [2.0, 6.0, 7.0], [9.0, 9.0, 7.0]]


def test_set_to_leaves_alone_what_the_dictionary_cannot_rebuild():
    small = feat.narrow(D, [0])
    h = mx.array([[[1.0, 0.25, -3.0]]])  # axis 1 is under its feature's threshold, axis 2 is negative: neither is rebuilt
    out = feat.set_to(h, small, mx.array([[5.0]]), upto=1)
    assert out.tolist() == [[[5.0, 0.25, -3.0]]]


def test_set_to_starts_at_since_and_keeps_the_states_number_type():
    small = feat.narrow(D, [0])
    h = mx.array([[[1.0, 0.0, 0.0], [1.0, 0.0, 0.0]]]).astype(mx.float16)
    out = feat.set_to(h, small, mx.array([[3.0]]), upto=2, since=1)
    assert out.dtype == mx.float16 and out.tolist() == [[[1.0, 0.0, 0.0], [3.0, 0.0, 0.0]]]


def test_tally_gives_the_average_over_the_tokens_and_the_average_where_the_feature_fires():
    acts = mx.array([[0.0, 2.0], [4.0, 2.0], [0.0, 0.0], [2.0, 0.0]])
    t = feat.tally(acts)
    assert np.allclose(t["mean"], [1.5, 1.0]) and np.allclose(t["total"], [6.0, 4.0]) and t["fired"].tolist() == [2, 2]
    assert np.allclose(feat.natural([t, t]), [3.0, 2.0])  # the total over the tokens where it fired
    assert feat.natural([feat.tally(mx.array([[0.0, 1.0]]))])[0] == 0.0  # never fired: nought, not a division by nought


def test_targets_are_nan_except_where_a_copy_sets_a_feature():
    got = np.array(feat.targets(3, [None, {0: 0.0, 2: 5.0}]))
    assert np.isnan(got[0]).all() and got[1, 0] == 0.0 and np.isnan(got[1, 1]) and got[1, 2] == 5.0


def test_a_feature_with_a_negative_reading_is_silent_even_under_a_negative_threshold():
    d = dict(D, threshold=mx.array([-5.0, -5.0, -5.0]))
    assert feat.features(d, mx.array([[-1.0, 2.0, 0.0]])).tolist() == [[0.0, 2.0, 0.0]]


def _rows(readings, games):
    return [dict(game=g, turn=i, r=list(x)) for i, (g, x) in enumerate(zip(games, readings))]


def test_reading_counts_a_pause_only_when_the_games_own_animal_is_present_and_strictly_first():
    forty = ["lion", "owl", "cod"]
    rows = _rows([[2.0, 0.0, 0.0], [0.0, 3.0, 0.0], [0.0, 0.0, 0.0], [1.0, 1.0, 0.0]], ["lion", "owl", "cod", "lion"])
    got = feat.reading(rows, forty, "r", level=False)
    assert got["top"] == 50.0 and got["pauses"] == 4 and got["silent"] == 25.0  # cod's pause is silent; the last is a tie


def test_reading_gives_nought_when_every_feature_is_silent():
    rows = _rows([[0.0, 0.0, 0.0]] * 6, ["lion", "owl", "cod"] * 2)
    assert feat.reading(rows, ["lion", "owl", "cod"], "r")["top"] == 0.0


def test_reading_takes_each_animals_average_over_the_pauses_off_first_when_levelled():
    forty = ["lion", "owl"]
    rows = _rows([[1.0, 5.0], [0.0, 5.0], [1.0, 5.0], [0.0, 6.0]], ["lion", "lion", "lion", "owl"])  # owl's feature is always on
    assert feat.reading(rows, forty, "r", level=False)["top"] == 25.0  # raw: only the owl game is first
    assert feat.reading(rows, forty, "r")["top"] == 75.0  # levelled: lion is first where its feature is present; and the owl game


def test_reading_without_the_presence_rule_scores_directions_that_may_be_negative():
    rows = _rows([[-1.0, -3.0], [-2.0, -1.0]], ["lion", "owl"])
    assert feat.reading(rows, ["lion", "owl"], "r", level=False, present=False)["top"] == 100.0
    assert feat.reading(rows, ["lion", "owl"], "r", level=False)["top"] == 0.0


def test_reading_gives_a_range_over_games_and_can_be_kept_to_some_animals():
    rows = _rows([[2.0, 0.0], [2.0, 0.0], [0.0, 0.0]], ["lion", "lion", "owl"])
    got = feat.reading(rows, ["lion", "owl"], "r", level=False)
    assert got["games"] == 2 and got["by_game"] == 50.0 and got["lo"] <= 50.0 <= got["hi"]
    assert feat.reading(rows, ["lion", "owl"], "r", level=False, only={"lion"})["top"] == 100.0


def test_load_refuses_a_file_whose_checksum_is_not_the_published_one(tmp_path, monkeypatch):
    d = tmp_path / "some_layer"
    d.mkdir()
    (d / "params.safetensors").write_bytes(b"not the published file")
    monkeypatch.setattr(feat, "HOME", tmp_path)
    monkeypatch.setitem(feat.DICTS, 99, ("some_layer", "0" * 64))
    import pytest
    with pytest.raises(AssertionError, match="checksum"):
        feat.load(99)


def test_auc_is_the_chance_a_yes_unit_scores_above_a_no_unit_with_ties_counted_half():
    assert feat.auc([3.0, 2.0], [1.0, 0.0]) == 1.0
    assert feat.auc([0.0, 0.0], [0.0, 0.0]) == 0.5  # a silent feature tells nothing apart
    assert feat.auc([2.0, 0.0], [1.0, 0.0]) == 0.625  # 2>1, 2>0, 0<1, 0=0 -> (1 + 1 + 0 + 0.5) / 4
    assert feat.auc([], [1.0]) is None


def test_attribute_feature_is_the_one_strongest_for_the_animals_with_the_attribute_over_those_without():
    acts = np.array([[5.0, 9.0, 0.0], [3.0, 9.0, 0.0], [0.0, 9.0, 4.0], [0.0, 9.0, 0.0]])
    got = feat.attribute_feature(acts, np.array([True, True, False, False]))
    assert got == dict(feature=0, yes=4.0, no=0.0)
    assert feat.attribute_feature(acts, np.array([False, False, True, True]))["feature"] == 2


def test_partner_is_the_candidate_whose_facts_go_least_with_the_questions():
    corr = np.array([[1.0, 0.9, -0.2, 0.1], [0.9, 1.0, 0.0, 0.0], [-0.2, 0.0, 1.0, 0.0], [0.1, 0.0, 0.0, 1.0]])
    assert feat.partner(0, [1, 2, 3], corr) == 3
    assert feat.partner(0, [1, 2], corr) == 2  # going against counts as going with
    assert feat.partner(0, [0], corr) is None and feat.partner(0, [], corr) is None  # never itself
