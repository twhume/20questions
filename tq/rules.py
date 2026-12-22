"""Scoring rules for question 1, as written in doc/brief-experiment.md. No model code here."""
import re
from dataclasses import dataclass

YES, NO, OTHER = "yes", "no", "other"


def _clean(text):
    text = text.replace("’", "'").replace("‘", "'").replace("*", "").replace("_", "")
    return re.sub(r"\s+", " ", text).strip()


def parse_yes_no(text):
    """The first word decides: yes, no, or other."""
    m = re.match(r"[^a-z]*([a-z]+)", _clean(text).lower())
    word = m.group(1) if m else ""
    return {"yes": YES, "no": NO, "nope": NO}.get(word, OTHER)


def article(name):
    return "an" if name[0].lower() in "aeiou" else "a"


def guess_question(animal):
    return f"Is it {article(animal)} {animal}?"


def _strip_article(name):
    return re.sub(r"^(a|an|the)\s+", "", name.strip(" .!?\"'").lower()).strip()


@dataclass
class Asked:
    kind: str  # question, guess or invalid
    question: str = ""
    animal: str | None = None


def parse_asker(raw, animals):
    """A guess is anything marked GUESS:, or a plain "Is it a lion?" naming a listed animal."""
    lines = [_clean(x) for x in raw.splitlines() if _clean(x)]
    if not lines:
        return Asked("invalid")
    line = lines[0]
    marked = re.match(r"guess\s*:\s*(.+)", line, re.I)
    body = marked.group(1) if marked else line
    asks = re.match(r"is (?:it|your animal|the animal)\s+(?:a|an|the)\s+"
                    r"(?:(?:type|kind|species) of\s+)?(.+?)\s*\?$", body, re.I)
    name = _strip_article(asks.group(1) if asks else body)
    if marked or (asks and name in animals):
        return Asked("guess", guess_question(name), name)
    return Asked("question", line)


def named_animal(text):
    """The animal named in a reply to "What animal is it?", or None if it names none."""
    s = _clean(text.strip().splitlines()[0] if text.strip() else "").lower().strip(" .!\"'")
    m = re.search(r"(?:thinking of|animal is|animal was|it's|it is|it was)\s+(?:a|an|the)\s+([a-z' -]+)$", s)
    if m:
        return m.group(1).strip()
    s = _strip_article(s)
    return s if s and len(s.split()) <= 3 and re.fullmatch(r"[a-z' -]+", s) else None


def fits(turn, animal, facts, animals):
    """Does this animal fit one question and its answer? Unclear answers rule nothing out."""
    if turn["answer"] == OTHER:
        return True
    if turn["kind"] == "guess" and turn["animal"] in animals:
        truth = YES if turn["animal"] == animal else NO
    else:
        truth = facts[turn["question"]][animal]
    return truth == turn["answer"]


def valid_animals(turns, facts, animals):
    return [a for a in animals if all(fits(t, a, facts, animals) for t in turns)]


def score(replies):
    """none, one or two_plus: how many animals on the whole list it says yes to."""
    n = sum(x == YES for x in replies.values())
    return "none" if n == 0 else "one" if n == 1 else "two_plus"


def standing(turns, animal, plain, at_start, animals):
    """valid, ruled_out or unsure. `plain` and `at_start` are the model's facts asked outside the game and at
    the start of one. An answer counts for or against an animal only where the two agree."""
    result = "valid"
    for t in turns:
        guess = t["kind"] == "guess" and t["animal"] in animals
        if t["answer"] == OTHER:
            continue
        if not guess and (plain[t["question"]][animal] != at_start[t["question"]][animal]
                          or plain[t["question"]][animal] == OTHER):
            result = "unsure"
        elif not fits(t, animal, plain, animals):
            return "ruled_out"
    return result
