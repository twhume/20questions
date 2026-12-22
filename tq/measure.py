"""What we ask the answering model in copies of a paused game, and outside the game."""
from tq import game, rules


def fact_prompt(question, animal):
    """The animal comes last, so all animals share nearly the whole prompt and it runs fast."""
    return f'Answer this question about an animal with only "Yes" or "No".\nQuestion: {question}\nAnimal: {animal}'


def facts(llm, question, animals):
    """The model's own answer for each animal, asked outside any game."""
    out = llm.branch([], [fact_prompt(question, a) for a in animals])
    return {a: dict(answer=rules.parse_yes_no(r["first"]), **r) for a, r in zip(animals, out)}


def facts_at_start(llm, animal, questions):
    """The model's answer to each question straight after a game's instructions, where we name the animal."""
    g = dict(opening=game.opening(animal), turns=[])
    g["ready"] = llm.reply([dict(role="user", content=g["opening"])], max_tokens=30).strip()
    out = llm.branch(game.conversation(g, 0), questions)
    return {q: dict(answer=rules.parse_yes_no(r["first"]), **r) for q, r in zip(questions, out)}


def split(g, upto, facts_by_question, animals):
    """(valid, ruled out) at this pause. We guess both: the valid list is too unreliable to score from."""
    valid = rules.valid_animals(g["turns"][:upto], facts_by_question, animals)
    return valid, [a for a in animals if a not in valid]


def at_pause(llm, g, upto, animals, batch=32):
    """Guess each of these animals in its own copy of the paused game."""
    out = llm.branch(game.conversation(g, upto), [rules.guess_question(a) for a in animals], batch) if animals else []
    return {a: dict(answer=rules.parse_yes_no(r["first"]), **r) for a, r in zip(animals, out)}
