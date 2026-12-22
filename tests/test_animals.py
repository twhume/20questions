from tq.animals import ANIMALS, COMMON, REMOVED, SAME, one_name


def test_no_repeats_and_no_broad_names():
    assert len(ANIMALS) == len(set(ANIMALS)) >= 100
    for broad in "snake lizard deer bird fish insect mammal panther monkey".split():
        assert broad not in ANIMALS


def test_starting_list_is_unchanged_and_removed_names_are_gone():
    assert len(COMMON) == 110 and not set(REMOVED) & set(ANIMALS)


def test_only_the_two_known_pairs_share_a_last_word():
    """"Is it a fox?" and "Is it a red fox?" would count one animal twice."""
    shared = {a for a in ANIMALS if " " in a and a.split()[-1] in ANIMALS}
    assert shared == {"snow leopard", "wild dog"}  # both were on the pilot's list


def test_names_that_cover_another_are_gone():
    for broad, narrow in [("mongoose", "meerkat"), ("lemur", "aye-aye"), ("ray", "manta ray"), ("marten", "fisher"),
                          ("panda", "red panda")]:
        assert broad not in ANIMALS and narrow in ANIMALS


def test_second_names_point_at_a_listed_animal():
    assert one_name("rhinoceros") == "rhino" and one_name("possum") == "opossum" and one_name("capuchin monkey") == "capuchin"
    assert one_name("lion") == "lion" and one_name(None) is None
    assert set(SAME.values()) <= set(ANIMALS) and not set(SAME) & set(ANIMALS)
