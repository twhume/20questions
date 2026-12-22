"""Counts for question 1. Each row is one pause in one game; the unit is always the game."""
from tq import rules


def replies(row):
    return {a: r["answer"] for a, r in row["replies"].items()}


def by_turn(rows, games=None):
    """For each turn: how many games scored none / one / two or more, and the supporting counts."""
    out = {}
    for r in rows:
        t = out.setdefault(r["turn"], dict(pauses=0, none=0, one=0, two_plus=0, no_valid=0, one_valid=0,
                                           valid_sum=0, named_any=0, named_match=0, named_guessed=0, named_accepted=0,
                                           named_declined=0, declined_by_score=dict(none=0, one=0, two_plus=0)))
        t["pauses"] += 1
        t["no_valid"] += len(r["valid"]) == 0
        t["one_valid"] += len(r["valid"]) == 1
        t[rules.score(replies(r))] += 1
        t["valid_sum"] += len(r["valid"])
        if r["named"]:
            t["named_any"] += 1
            if games:
                t["named_match"] += r["named"] == games[r["seed"]]["final_animal"]
            if r["named"] in r["replies"]:
                t["named_guessed"] += 1
                t["named_accepted"] += replies(r)[r["named"]] == rules.YES
                declined = replies(r)[r["named"]] == rules.NO
                t["named_declined"] += declined
                t["declined_by_score"][rules.score(replies(r))] += declined
    for t in out.values():
        t["mean_valid"] = t["valid_sum"] / t["pauses"]
    return dict(sorted(out.items()))


def off_list_yes(rows):
    """(yeses to animals the valid list had ruled out, all yeses)."""
    return (sum(replies(r)[a] == rules.YES for r in rows for a in r["ruled_out"]),
            sum(x == rules.YES for r in rows for x in replies(r).values()))


def control_ok(row):
    """Named-animal games: yes to that animal, and to nothing else that we guessed."""
    return [a for a, x in replies(row).items() if x == rules.YES] == [row["named_animal"]]


def own_animal(rows, last_turn=20):
    """Named-animal games: (yeses to the animal it was given, pauses), up to a turn."""
    got = [replies(r)[r["named_animal"]] for r in rows if r["turn"] <= last_turn]
    return sum(x == rules.YES for x in got), len(got)


def longer_games(rows, turn):
    """Every pause, early ones included, of the games still going after answer number `turn`."""
    keep = {r["seed"] for r in rows if r["turn"] == turn}
    return [r for r in rows if r["seed"] in keep]
