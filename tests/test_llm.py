"""Copies must behave exactly like the full conversation. Uses a small real model."""
import numpy as np
import pytest
from tq.llm import LLM

pytestmark = pytest.mark.model
MSGS = [dict(role="user", content="Let's play 20 Questions. Answer only Yes or No. Say Ready."),
        dict(role="assistant", content="Ready"),
        dict(role="user", content="Is it a mammal?"), dict(role="assistant", content="Yes")]
ASKS = ["Is it a lion?", "Is it an owl?", "Is it a trout?", "Does it live in the water near Africa?"]


@pytest.fixture(scope="module")
def llm():
    return LLM("mlx-community/gemma-3-4b-it-4bit", None)


def test_copy_matches_full_conversation(llm):
    fast = llm.branch(MSGS, ASKS)
    for ask, got in zip(ASKS, fast):
        llm.reset()
        slow = llm.branch(MSGS, [ask])[0]
        assert got["first"] == slow["first"]
        assert got["p_yes"] == pytest.approx(slow["p_yes"], abs=0.03)


def test_copy_matches_a_greedy_reply(llm):
    for ask, got in zip(ASKS, llm.branch(MSGS, ASKS)):
        full = llm.reply(MSGS + [dict(role="user", content=ask)], max_tokens=5)
        assert full.startswith(got["first"].strip())


def test_copies_do_not_disturb_the_game(llm):
    q = MSGS + [dict(role="user", content="Does it have a mane?")]
    llm.reset()
    before = llm.reply(q, max_tokens=5)
    llm.reset()
    llm.reply(MSGS[:3], max_tokens=5)
    llm.branch(MSGS, ASKS)
    assert llm.reply(q, max_tokens=5) == before


def test_greedy_is_repeatable_and_sampling_follows_the_seed(llm):
    m = [dict(role="user", content="Name a random animal and a random city.")]
    assert llm.reply(m, max_tokens=20) == llm.reply(m, max_tokens=20)
    a = [llm.reply(m, max_tokens=20, temp=1.5, seed=s) for s in (1, 1, 2, 3)]
    assert a[0] == a[1] and len(set(a)) > 1
