from pathlib import Path

import pytest

from tq import models

ROOT = Path(models.__file__).resolve().parent.parent


def test_the_27b_is_the_model_unless_another_is_asked_for():
    m = models.pick(None)
    assert m.name == "27b" and m.layers == 62
    assert m.answerer == ("mlx-community/gemma-3-27b-it-4bit", "83acee3d10064661a7a39ead3732dddb16fe15bb")
    assert m.j_lens == ("neuronpedia/jacobian-lens", "d2527c3cdbaa60dd4b65cbca1604921f044e989a",
                        "gemma-3-27b-it/jlens/Salesforce-wikitext/gemma-3-27b-it_jacobian_lens.pt")
    assert m.j_sha256 == "53f528a96a763c9146d441baa3059b4556b02af1b94b1a870200447b4ae809d9"


def test_the_27b_keeps_every_layer_number_it_was_run_with():
    m = models.pick("27b")
    assert m.band == range(24, 57) and m.saved == range(24, 61) and m.shown == (32, 40, 48, 56)
    assert m.check == {"main": range(37, 61), "middle": range(37, 54), "later": range(54, 61), "old": range(37, 47)}


def test_the_27b_keeps_its_folders_and_map_files():
    m = models.pick("27b")
    assert m.results == ROOT / "results"
    assert m.map_files == (ROOT / "hf_cache" / "jlens_20_46.safetensors", ROOT / "hf_cache" / "jlens_rest.safetensors")


def test_the_12b_gets_the_same_fractions_of_its_48_layers():
    m = models.pick("12b")
    assert m.layers == 48
    assert m.band == range(18, 44) and m.saved == range(18, 47) and m.shown == (25, 31, 37, 43)
    assert m.check == {"main": range(29, 47), "middle": range(29, 42), "later": range(42, 47), "old": range(29, 36)}


def test_the_12b_is_pinned_and_kept_apart():
    m = models.pick("12b")
    assert m.answerer == ("mlx-community/gemma-3-12b-it-4bit", "86cc6a8dedbc456dd0e4af01a9d09f396f77e558")
    assert m.j_lens == ("neuronpedia/jacobian-lens", "d2527c3cdbaa60dd4b65cbca1604921f044e989a",
                        "gemma-3-12b-it/jlens/Salesforce-wikitext/gemma-3-12b-it_jacobian_lens.pt")
    assert m.j_sha256 == "5356d210bf8f9495fc83d4a8b65056b6631664a9a258bd332316ea2fd0e5d91a"
    assert m.results == ROOT / "results" / "12b"
    assert m.map_files == (ROOT / "hf_cache" / "jlens_12b.safetensors",)


def test_an_unknown_model_is_refused():
    with pytest.raises(SystemExit):
        models.pick("9b")


def test_a_script_written_for_the_27b_refuses_another_model():
    models.only_27b(models.pick("27b"))
    with pytest.raises(SystemExit):
        models.only_27b(models.pick("12b"))


def test_the_rest_of_the_library_follows_the_chosen_model():
    from tq import rise, store
    assert rise.BAND == models.CHOSEN.band and rise.SAVED == models.CHOSEN.saved
    assert store.RESULTS == models.CHOSEN.results


def test_each_size_has_a_name_to_put_on_its_charts():
    assert models.pick("27b").label == "Gemma 3 27B" and models.pick("12b").label == "Gemma 3 12B"


def test_a_second_size_knows_where_the_27bs_results_are_to_draw_beside_its_own():
    assert models.pick("12b").beside == models.pick("27b").results and models.pick("27b").beside is None
