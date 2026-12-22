from tq import analyze


def row(seed, turn, valid, yes, named=None, ruled=(), ruled_yes=(), named_animal=None):
    animals = list(valid) + list(ruled)
    if named_animal and named_animal not in animals:
        animals.append(named_animal)
    return dict(seed=seed, turn=turn, valid=list(valid), ruled_out=list(ruled), named=named, named_animal=named_animal,
                replies={a: dict(answer="yes" if a in yes or a in ruled_yes else "no") for a in animals})


def test_shares_count_every_game_whatever_the_valid_list_says():
    rows = [row(0, 5, ["a", "b"], []), row(1, 5, ["a", "b"], ["a"]), row(2, 5, ["a", "b", "c"], ["a", "b"]),
            row(3, 5, ["a"], ["a"], ruled=["x"], ruled_yes=["x"]), row(4, 5, [], [], ruled=["x"], ruled_yes=["x"])]
    t = analyze.by_turn(rows)[5]
    assert (t["none"], t["one"], t["two_plus"], t["pauses"]) == (1, 2, 2, 5)
    assert t["one_valid"] == 1 and t["no_valid"] == 1
    assert t["mean_valid"] == (2 + 2 + 3 + 1 + 0) / 5


def test_named_matches_ending():
    games = {0: dict(final_animal="a"), 1: dict(final_animal="b"), 2: dict(final_animal="a")}
    rows = [row(0, 3, ["a", "b"], [], named="a"), row(1, 3, ["a", "b"], [], named="a"),
            row(2, 3, ["a", "b"], [], named=None)]
    t = analyze.by_turn(rows, games)[3]
    assert (t["named_match"], t["named_any"]) == (1, 2)


def test_named_animal_also_accepted_when_guessed():
    rows = [row(0, 3, ["a", "b"], ["a"], named="a"), row(1, 3, ["a", "b"], ["b"], named="a"),
            row(2, 3, ["a", "b"], [], named="zebu")]
    t = analyze.by_turn(rows)[3]
    assert (t["named_accepted"], t["named_guessed"]) == (1, 2)


def test_named_animal_declined_counts_only_a_clear_no_to_an_animal_on_the_list():
    unclear = row(3, 3, ["a", "b"], [], named="a")
    unclear["replies"]["a"]["answer"] = "other"
    rows = [row(0, 3, ["a", "b"], ["a"], named="a"), row(1, 3, ["a", "b"], ["b"], named="a"),
            row(2, 3, ["a", "b"], [], named="zebu"), unclear, row(4, 3, ["a", "b"], [], named=None)]
    assert analyze.by_turn(rows)[3]["named_declined"] == 1


def test_declined_named_animals_are_split_by_how_many_animals_the_game_accepts():
    rows = [row(0, 3, ["a", "b", "c"], [], named="a"), row(1, 3, ["a", "b", "c"], ["b"], named="a"),
            row(2, 3, ["a", "b", "c"], ["b", "c"], named="a"), row(3, 3, ["a", "b", "c"], ["a"], named="a")]
    assert analyze.by_turn(rows)[3]["declined_by_score"] == dict(none=1, one=1, two_plus=1)


def test_yeses_to_animals_off_the_valid_list():
    rows = [row(0, 1, ["a"], ["a"], ruled=["x", "y"], ruled_yes=["x"]), row(1, 1, ["a"], [], ruled=["x", "y"])]
    assert analyze.off_list_yes(rows) == (1, 2)  # one of the two yeses


def test_control_passes_only_for_yes_to_the_named_animal_and_nothing_else():
    ok = row(0, 4, ["a", "b"], ["a"], named_animal="a")
    both = row(1, 4, ["a", "b"], ["a", "b"], named_animal="a")
    none = row(2, 4, ["a", "b"], [], named_animal="a")
    off_list = row(3, 4, ["b"], ["a"], named_animal="a")
    wrong = row(4, 4, ["a"], ["a"], ruled=["x"], ruled_yes=["x"], named_animal="a")
    assert [analyze.control_ok(r) for r in (ok, both, none, off_list, wrong)] == [True, False, False, True, False]


def test_own_animal_counts_yeses_to_the_given_animal_up_to_a_turn():
    def row(turn, says):
        return dict(turn=turn, named_animal="owl", valid=[], ruled_out=[], replies={"owl": dict(answer=says)})
    rows = [row(1, "no"), row(2, "yes"), row(9, "yes")]
    assert analyze.own_animal(rows) == (2, 3)
    assert analyze.own_animal(rows, last_turn=8) == (1, 2)


def test_longer_games_keeps_every_pause_of_games_still_going_at_the_turn():
    rows = [row(0, t, ["a"], []) for t in (1, 2, 3)] + [row(1, t, ["a"], []) for t in (1, 2)]
    assert [(r["seed"], r["turn"]) for r in analyze.longer_games(rows, 3)] == [(0, 1), (0, 2), (0, 3)]
    assert len(analyze.longer_games(rows, 2)) == 5 and analyze.longer_games(rows, 4) == []
