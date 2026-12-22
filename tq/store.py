"""Append-only result files that can be resumed."""
import json
from pathlib import Path

from tq import models

RESULTS = models.CHOSEN.results  # results/ for the 27B; a second size has its own folder inside it


def read(path):
    path = Path(path)
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def append(path, row):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
