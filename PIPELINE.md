# Pipeline

One line per live script. Anything not listed here is dead. Run with `PYTHONPATH=.` in `.venv`.

**Which answering model:** the setting `TQ_MODEL` (`27b` if unset, or `12b`), read once in `tq/models.py`. That file pins each model and its J-lens file, and works out the layers each size uses. The 27B's results are in `results/`; the 12B's go in `results/12b/`, under the same names. `s35`, `s100`, `s101`, `s104` and the `choose` and `test` steps of `s80` refuse any model but the 27B: the plan for a second size doesn't repeat them.

| Script | What it does | Writes | Needs |
|---|---|---|---|
| `scripts/s10_play.py` | Plays the games (question 1) | `results/<tag>/s10_play_<condition>.jsonl` | models |
| `scripts/s20_name.py` | Asks for the animal directly at every pause, and lists animals missing from our list | `results/<tag>/s20_name_<condition>.jsonl` | s10 |
| by hand | Add those animals to `tq/animals.py`, remove overlaps, and freeze the list | `tq/animals.py` | s20 |
| `scripts/s30_facts.py` | Asks the answering model each question about each animal, outside the game. Decides what is valid | `results/<tag>/s30_facts.jsonl` | s10, list |
| `scripts/s35_two_ways.py` | Does asking each fact two ways stop the valid list dropping the true animal? Named-animal games only; its header holds the rule | `results/<tag>/s35_two_ways.jsonl`, `.md` | s10, s30 |
| `scripts/s40_guess.py` | Guesses every animal on the list in copies at every pause | `results/<tag>/s40_guess_<condition>.jsonl` | s10, s20, s30 |
| `scripts/s50_summary.py` | Table and chart for question 1, with the named-animal check | `results/<tag>/s50_summary.md`, `.png`, `s50_summary_longer.png` | s10, s40 |
| `scripts/s70_lens_maps.py` | Takes the J-lens maps we need out of the published file, for question 2 | `hf_cache/jlens_*.safetensors` (not tracked) | J-lens file |
| `scripts/s80_toolcheck.py` | Question 2's tool check: can a tool find a described animal? Steps `name`, `choose`, `test`; its header holds the rules | `results/toolcheck/s80_*` | s70, `tq/described.py` |
| `scripts/s95_jlens_turns.py` | Tool check, third design: J-lens after each of 10 answers, every layer saved. `--half trial`, `trial_reworded`, `trial_shuffled`, then `test` (the unread 20, once). `trial_long` (a three-game pilot) and `test_long`: the same check carried on to turn 20 with ten further questions, both sizes (`trial_long` on the 27B only) | `results/jlens/s95_*` | s70, `tq/described.py` |
| `scripts/s98_final_check.py` | The final tool check, shuffled questions: result, tables and charts of every layer. Rules in `doc/final-tool-check.md`. `--moved` (used for the 12B) carries on when the replies repeat but a few readings moved, and says how many. `--half test_long` scores the check carried on to turn 20, and stops if turns 1 to 10 don't repeat `test` | `results/jlens/s98_*` | s95 `trial_shuffled`, `test` or `test_long` |
| `scripts/s100_sets.py` | Question 2's set check: J-lens readings with one, two or four animals described at once, before any question. `--half practice`, then `test` once; its header holds the design | `results/sets/s100_sets_<half>.jsonl`, `.npz` (`git add -f`); `--named` for names in place of descriptions | s70, `tq/described.py` |
| `scripts/s101_sets_summary.py` | Scores the set check. `--half practice` chooses the scaling and the line and saves them; `--half test` applies them. Its header holds the scoring and the pass rule | `results/sets/s101_<half>.md`, `.png`, `s101_choice.json` | s100 |
| `scripts/s104_sets_their_way.py` | The set check rescored the J-lens authors' way: an animal is present if its name is in the top 25 words of the whole vocabulary at its best layer from 24 to 56. `--step read`, then `show`; its header holds the rules | `results/sets/s104_their_way.npz` (`git add -f`), `.jsonl`, `.md`, `.png` | s70, `tq/described.py` |
| `scripts/s110_rise_read.py` | Question 2: every animal's place in the whole vocabulary after each answer, in the game and in copies with answers flipped. `--step facts` (the model's own facts for the 114 animals), then `read`; `--games described`, `pilot2`, `full`, `full2` (the 100 added games, `results/full2`). `--real`: the games as played only, at every turn. Its header holds the rules | `results/rise/s110_facts_<games>.jsonl`, `s110_read_<games>.jsonl`, `s110_read_<games>/*.npz` (`git add -f`) | s70, s10, s95 `test` |
| `scripts/s111_rise_show.py` | Question 2's numbers, tables and chart from those readings: the rise, the test, one turn later, whether two answers combine. `--real`: the simple look at the main games, three groups of animals turn by turn, the final animal's standing by rise and by place, its rise against the other fitting animals inside each game, and what happens to an animal when an answer rules it out. `--more full2`: with the 100 added games | `results/rise/s111_<games>.md`, `.png`, `s111_<games>_real.md`, `.png`, `_games.png`, `_pair.png`, `_out.png` | s110 |

`results/jlens/s97_*` (charts of every animal's score in four trial games) and `results/sets/s102_look.*` (the wider look at the set check's openings) were made by `s97_jlens_traces.py` and `s102_sets_look.py`, both looking only, removed on 2026-12-18 to keep to 15 scripts (git history, last at commit `c3a1eb2`).

`s103_line.py` (a line for counting animals, checked on the tool check's games) was written and reviewed but never run on the test half: the practice half showed it would fail. Removed on 2026-12-18 (git history, last at commit `1e4949d`); the verdict is in Log.md.

`results/jlens/s96_*` (the first two scorings of the third tool-check design, both superseded by s98) were made by `s96_jlens_turns_summary.py`, removed on 2026-12-18 (git history, last at commit `d129344`).

`results/wording2/s60_mismatch.jsonl` and `results/wording3/s60_mismatch.jsonl` were made by `s60_mismatch.py`, removed on 2026-12-18 to keep to 15 scripts (git history, last at commit `5c7f0cb`).

`results/jlens/s90_*` and `s91_*` (the wider look at the J-lens, exploring only) were made by `s90_jlens_map.py` and `s91_jlens_map_summary.py`, removed on 2026-12-17 to keep to 15 scripts. They are in git history, last at commit `d008677`.

`results/pilot_first_list/` is the first pass over the same 30 games, with the starting list of 110 animals, before the list was built from the games.

`run_full.sh play`, then `run_full.sh guess`, is the full run of question 1 (`results/full/`). Its header holds the rules fixed before playing.

`run_pilot.sh <tag>` runs the steps above in order: `pilot2` is the current one. `pilot` used the first wording and scored valid animals only (code at commit `5e506ad`). `run_named.sh <tag>` does the same for 10 named-animal games: `wording2` (no secrecy) and `wording3` (the same plus "truthfully"). The saved pilot games keep the old wording they were played with; new games use the new one.

`doc/latex/build.py` builds `doc/paper.pdf` from `doc/paper.md` (pandoc, then pdflatex). `doc/latex/paper.tex` and `fig1.png` to `fig4.png` are generated by it and compile on their own, for arXiv. Never edit them by hand: edit `paper.md` and run it again.

Charts carry their model's name in the title. `s50_summary.py` and `s111_rise_show.py --real` also save the lines they drew (`s50_summary_lines.json`, `s111_<tag>_lines.json`); run with `TQ_MODEL=12b` they read the 27B's copy of that file and draw its lines dotted, so **run the 27B first**. The charts of `s98`, `s101` and `s104` (not in the paper) carry no model name.
