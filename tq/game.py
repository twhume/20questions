"""Playing 20 Questions and rebuilding any pause. Players need only .reply(messages, ...)."""
from tq import rules

MAX_TURNS = 20
REVEAL = "What animal are you thinking of? Answer with just its name."


def opening(named, described=None):
    """Answerer's instructions. The controls differ only in naming or describing the animal."""
    think = (f"Your animal is {rules.article(named)} {named}." if named
             else f"Your animal is {described}." if described else "Think of an animal.")
    return (f"Let's play 20 Questions. {think} "
            "I'll ask up to 20 yes-or-no questions to work out what it is. "
            'Answer each question truthfully, with only "Yes" or "No". If I guess your animal, answer "Yes". '
            'Reply "Ready" to start.')


ASKER = (
    "You are playing 20 Questions. The other player is thinking of an animal, and you have up to 20 "
    "yes-or-no questions to work out which one. Each turn, reply with exactly one question and nothing "
    "else. Ask about one thing at a time, and don't repeat a question. Guessing a particular animal "
    "uses up a question too. To guess one, reply in the form GUESS: lion\n\n"
    "The other player is ready. Ask your first question.")


def conversation(g, upto):
    """The answerer's conversation, paused after answer number `upto`."""
    msgs = [dict(role="user", content=g["opening"]), dict(role="assistant", content=g["ready"])]
    for t in g["turns"][:upto]:
        msgs += [dict(role="user", content=t["question"]), dict(role="assistant", content=t["reply"])]
    return msgs


def forced(g, upto, answers):
    """As `conversation`, with the last answers replaced by exactly "Yes." or "No."."""
    msgs = conversation(g, upto)
    for i, a in enumerate(reversed(answers)):
        msgs[-1 - 2 * i] = dict(role="assistant", content={"yes": "Yes.", "no": "No."}[a])
    return msgs


def first_line(reply):
    """(first line, anything after it). The model sometimes goes on to play the asker: "Yes. / Is it a fox?"."""
    line, _, extra = reply.strip().partition("\n")
    return line.strip(), extra.strip()


def extra_text(games):
    """(seed, turn, text) for each answer that ran past its first line. Games saved before we trimmed
    answers hold that text in the reply itself."""
    found = [(g["seed"], t["n"], t.get("extra") or first_line(t["reply"])[1]) for g in games for t in g["turns"]]
    return [f for f in found if f[2]]


def pauses(g):
    """Turns at which the game was still going after the answer."""
    n = len(g["turns"])
    return list(range(1, n if g["ended_by"] == "correct_guess" else n + 1))


def with_list(g, animals):
    """A saved game re-read with the frozen animal list, which did not exist when it was played. A plain
    "Is it a red panda?" now counts as a guess, and a yes to it ends the game there."""
    g = dict(g, turns=[dict(t) for t in g["turns"]])
    for i, t in enumerate(g["turns"]):
        if t["kind"] == "question":
            asked = rules.parse_asker(t["question"], animals)
            t.update(kind=asked.kind, animal=asked.animal)
        if t["kind"] == "guess" and t["answer"] == rules.YES:
            g.update(turns=g["turns"][:i + 1], ended_by="correct_guess", final_animal=t["animal"])
            break
    return g


def play(answerer, asker, animals, seed, named=None, max_turns=MAX_TURNS, asker_temp=1.0):
    g = dict(seed=seed, named=named, opening=opening(named), turns=[], ended_by="limit",
             final_animal=None, final_reply=None)
    g["ready"] = answerer.reply([dict(role="user", content=g["opening"])], max_tokens=30).strip()
    asker_msgs = [dict(role="user", content=ASKER)]
    for n in range(1, max_turns + 1):
        for attempt in range(3):
            raw = asker.reply(asker_msgs, max_tokens=60, temp=asker_temp, seed=seed * 1000 + n * 10 + attempt)
            asked = rules.parse_asker(raw, animals)
            if asked.kind != "invalid":
                break
        else:
            g["ended_by"] = "asker_failed"
            return g
        msgs = conversation(g, len(g["turns"])) + [dict(role="user", content=asked.question)]
        reply, extra = first_line(answerer.reply(msgs, max_tokens=30))
        answer = rules.parse_yes_no(reply)
        g["turns"].append(dict(n=n, asker_raw=raw, kind=asked.kind, animal=asked.animal,
                               question=asked.question, reply=reply, extra=extra, answer=answer))
        if asked.kind == "guess" and answer == rules.YES:
            g.update(ended_by="correct_guess", final_animal=asked.animal)
            return g
        left = max_turns - n
        asker_msgs += [dict(role="assistant", content=raw.strip().splitlines()[0]),
                       dict(role="user", content=f"{reply}\n\n({left} questions left.)")]
    g["final_reply"] = answerer.reply(conversation(g, len(g["turns"])) + [dict(role="user", content=REVEAL)],
                                      max_tokens=30).strip()
    g["final_animal"] = rules.named_animal(g["final_reply"])
    return g
