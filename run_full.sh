#!/bin/zsh
# The full run of question 1, in two parts: ./run_full.sh play, then ./run_full.sh guess.
# Safe to stop and restart.
#
# Fixed on 2026-12-16, before any of these games were played:
# - 100 new ordinary games (seeds 100-199; the pilot's 20 aren't reused, because turn 15 was chosen after
#   seeing them) and 20 new named-animal games (seeds 10-29; the pilot used 0-9).
# - Main number: share of ordinary games still going after 15 answers that say yes to two or more animals,
#   with a 95% Wilson interval, quoted beside the "one" and "none" shares.
# - The run counts only if the named-animal games say yes to their own animal and to nothing else in at
#   least 90% of games still going at turn 15. Otherwise it is void, and we fix the test.
# - Longer-games check: the same chart using only games still going after 18 answers.
# - Between the parts, animals that were named or ended on are added to tq/animals.py by hand, overlaps are
#   removed, and the list is frozen and committed. No guesses are made until then.
set -e
cd "$(dirname "$0")"; source .venv/bin/activate
export PYTHONPATH=. HF_HUB_OFFLINE=1
case $1 in
  play)
    python scripts/s10_play.py --tag full --condition free --games 100 --first-seed 100
    python scripts/s10_play.py --tag full --condition named --games 20 --first-seed 10
    for c in named free; do python scripts/s20_name.py --tag full --condition $c; done ;;
  guess)
    python scripts/s30_facts.py --tag full
    for c in named free; do python scripts/s40_guess.py --tag full --condition $c; done
    python scripts/s50_summary.py --tag full ;;
  *) echo "usage: ./run_full.sh play|guess"; exit 1 ;;
esac
