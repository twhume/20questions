from tq import measure

ANIMALS = ["lion", "tiger", "trout", "owl"]
FACTS = {"Is it a mammal?": dict(lion="yes", tiger="yes", trout="no", owl="no")}


def g():
    return dict(seed=1, named=None, turns=[dict(question="Is it a mammal?", answer="yes", kind="question", animal=None)])


def test_splits_the_whole_list_into_valid_and_ruled_out():
    assert measure.split(g(), 1, FACTS, ANIMALS) == (["lion", "tiger"], ["trout", "owl"])


def test_facts_at_the_start_of_a_game_name_the_animal_and_have_no_earlier_questions():
    class Fake:
        def reply(self, messages, max_tokens):
            return "Ready "

        def branch(self, messages, asks):
            self.saw = messages
            return [dict(first=w, p_yes=0, p_no=0) for w in ("Yes", "No")]
    llm = Fake()
    out = measure.facts_at_start(llm, "lion", ["Does it have fur?", "Is it a bird?"])
    assert [m["role"] for m in llm.saw] == ["user", "assistant"]
    assert "Your animal is a lion." in llm.saw[0]["content"] and llm.saw[1]["content"] == "Ready"
    assert {q: r["answer"] for q, r in out.items()} == {"Does it have fur?": "yes", "Is it a bird?": "no"}
