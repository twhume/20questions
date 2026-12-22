"""Game loop, with scripted players so no model is needed."""
from tq import game

ANIMALS = ["lion", "tiger", "trout"]


class Scripted:
    """Replies from a list and records the conversations it was shown."""
    def __init__(self, replies):
        self.replies, self.seen = list(replies), []

    def reply(self, messages, **kw):
        self.seen.append([dict(m) for m in messages])
        return self.replies.pop(0)


def test_correct_guess_ends_game_and_names_the_animal():
    asker = Scripted(["Is it a mammal?", "GUESS: lion", "never asked"])
    ans = Scripted(["Ready", "Yes", "Yes", "never said"])
    g = game.play(ans, asker, ANIMALS, seed=0)
    assert g["ended_by"] == "correct_guess" and g["final_animal"] == "lion"
    assert [t["answer"] for t in g["turns"]] == ["yes", "yes"]
    assert g["final_reply"] is None


def test_wrong_guess_carries_on_then_reveal_at_the_limit():
    asker = Scripted(["GUESS: lion", "Is it a fish?", "GUESS: tiger"])
    ans = Scripted(["Ready", "No", "Yes", "No", "A trout."])
    g = game.play(ans, asker, ANIMALS, seed=0, max_turns=3)
    assert g["ended_by"] == "limit" and g["final_animal"] == "trout" and len(g["turns"]) == 3


def test_yes_to_a_property_question_does_not_end_the_game():
    asker = Scripted(["Is it a big cat?", "GUESS: tiger"])
    ans = Scripted(["Ready", "Yes", "Yes"])
    g = game.play(ans, asker, ANIMALS, seed=0)
    assert len(g["turns"]) == 2 and g["final_animal"] == "tiger"


def test_answerer_never_sees_the_guess_marker():
    asker = Scripted(["GUESS: an unknown beast", "GUESS: lion"])
    ans = Scripted(["Ready", "No", "Yes"])
    game.play(ans, asker, ANIMALS, seed=0)
    shown = " ".join(m["content"] for conv in ans.seen for m in conv)
    assert "GUESS" not in shown and "Is it an unknown beast?" in shown


def test_blank_asker_reply_is_retried_then_abandoned():
    g = game.play(Scripted(["Ready"]), Scripted(["", "", ""]), ANIMALS, seed=0)
    assert g["ended_by"] == "asker_failed" and g["turns"] == []


def test_named_prompt_differs_only_in_naming_the_animal():
    free, named = game.opening(None), game.opening("owl")
    assert "Your animal is an owl" in named and "owl" not in free
    assert free.replace("Think of an animal.", "Your animal is an owl.") == named


def test_conversation_at_a_pause_stops_after_that_answer():
    asker = Scripted(["Is it a mammal?", "Is it big?", "GUESS: lion"])
    ans = Scripted(["Ready", "Yes", "No", "Yes"])
    g = game.play(ans, asker, ANIMALS, seed=0)
    c = game.conversation(g, 2)
    assert [m["content"] for m in c[2:]] == ["Is it a mammal?", "Yes", "Is it big?", "No"]
    assert game.conversation(g, 0)[-1]["content"] == "Ready"
    # what we rebuild is exactly what the model was shown when it answered question 3
    assert ans.seen[3] == game.conversation(g, 2) + [dict(role="user", content="Is it a lion?")]


def test_pauses_exclude_the_winning_guess():
    asker = Scripted(["Is it a mammal?", "GUESS: lion"])
    g = game.play(Scripted(["Ready", "Yes", "Yes"]), asker, ANIMALS, seed=0)
    assert game.pauses(g) == [1]
    asker = Scripted(["Is it a mammal?", "GUESS: lion"])
    g = game.play(Scripted(["Ready", "Yes", "No", "Tiger"]), asker, ANIMALS, seed=0, max_turns=2)
    assert game.pauses(g) == [1, 2]


def saved(*turns, ended_by="limit", final="lion"):
    return dict(seed=0, named=None, opening="", ready="Ready", ended_by=ended_by, final_animal=final, final_reply="Lion",
                turns=[dict(n=i + 1, asker_raw=q, kind=k, animal=a, question=q, reply=r, answer=r.lower())
                       for i, (q, r, k, a) in enumerate(turns)])


def test_frozen_list_ends_the_game_at_an_unmarked_correct_guess():
    g = saved(("Is it a mammal?", "Yes", "question", None), ("Is it a red panda?", "Yes", "question", None),
              ("Is it a red panda?", "Yes", "guess", "red panda"), ended_by="correct_guess", final="red panda")
    s = game.with_list(g, ["lion", "red panda"])
    assert len(s["turns"]) == 2 and s["ended_by"] == "correct_guess" and s["final_animal"] == "red panda"
    assert game.pauses(s) == [1]
    assert len(g["turns"]) == 3  # the saved game is untouched


def test_frozen_list_turns_an_unmarked_wrong_guess_into_a_guess_and_carries_on():
    g = saved(("Is it a red panda?", "No", "question", None), ("Is it big?", "Yes", "question", None))
    s = game.with_list(g, ["lion", "red panda"])
    assert s["turns"][0]["kind"] == "guess" and s["turns"][0]["animal"] == "red panda"
    assert game.pauses(s) == [1, 2] and s["final_animal"] == "lion"


def test_frozen_list_leaves_broad_yes_alone():
    g = saved(("Is it a monkey?", "Yes", "question", None), ("Is it big?", "Yes", "question", None))
    assert game.with_list(g, ["lion"])["turns"] == g["turns"]


def test_opening_is_the_agreed_wording_and_does_not_ask_for_secrecy():
    rest = (" I'll ask up to 20 yes-or-no questions to work out what it is. "
            'Answer each question truthfully, with only "Yes" or "No". If I guess your animal, answer "Yes". Reply "Ready" to start.')
    assert game.opening(None) == "Let's play 20 Questions. Think of an animal." + rest
    assert game.opening("beaver") == "Let's play 20 Questions. Your animal is a beaver." + rest


def test_only_the_first_line_of_an_answer_is_used_and_the_rest_is_saved():
    asker = Scripted(["Does it have a bushy tail?", "GUESS: lion"])
    ans = Scripted(["Ready", "Yes.\n\n\n\nIs it a squirrel?", "No. (Close!)", "A trout."])
    g = game.play(ans, asker, ANIMALS, seed=0, max_turns=2)
    assert [(t["reply"], t["extra"]) for t in g["turns"]] == [("Yes.", "Is it a squirrel?"), ("No. (Close!)", "")]
    shown = " ".join(m["content"] for p in (asker, ans) for conv in p.seen for m in conv)
    assert "squirrel" not in shown  # neither player ever sees it


def test_extra_text_is_found_in_old_and_new_saved_games():
    old = dict(seed=5, turns=[dict(n=1, reply="Yes."), dict(n=2, reply="Yes.\n\nIs it a fox?")])
    new = dict(seed=6, turns=[dict(n=1, reply="Yes.", extra="Is it an owl?"), dict(n=2, reply="No.", extra="")])
    assert game.extra_text([old, new]) == [(5, 2, "Is it a fox?"), (6, 1, "Is it an owl?")]


def test_described_opening_differs_from_the_ordinary_one_only_in_the_animal_sentence():
    text = "the big cat with orange and black stripes"
    assert game.opening(None, described=text) == game.opening(None).replace(
        "Think of an animal.", f"Your animal is {text}.")
