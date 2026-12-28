# 20 Questions: when a model says it has thought of an animal, has it?

Two language models play 20 Questions about animals. One asks; the other, Gemma 3 (27B, then 12B), says it has thought of an animal and answers yes or no. We look at whether the answerer behaves as if it holds one animal, and at what a published tool for reading its internal state (the Jacobian lens, or J-lens) shows as the game goes on.

- **The paper:** *Gemma 3 models say they've picked an animal in 20 Questions, but don't commit to one*: [doc/paper.pdf](doc/paper.pdf), built from [doc/paper.md](doc/paper.md) by `python3 doc/latex/build.py`
- **The conclusions, in the author's words, as they were reached:** [FINDINGS.md](FINDINGS.md)

## What we found

From the paper's abstract:

> Consistent with Shanahan et al., we find strong behavioral evidence that the models do not commit to an initial choice (after 15 turns, 62% of ongoing 27B games and 69% of 12B games accepted guesses of two or more animals). Internal-state readouts via the Jacobian lens are consistent with a narrowing set of candidate answers - though less distinctly on the 12B model, which showed the pattern at least as strongly when merely reading the game as a transcript. The readouts were observational only: attempts to intervene on the 27B model's internal state found no compact representation that both read and steered an answer in the same layers - the best vectors steered answers when added in early layers, but read the animal only in later ones (see [Appendix D](doc/paper.md#appendix-d)).

The limits are in section 4.7 of the paper. The main ones: two models from one family; the internal readings are observations, and our attempts to show them causal on the 27B did not succeed (the paper's Appendix D); the check of the J-lens itself failed on the 12B, and the simpler measure the results use did not pass that check on either model; and several analyses were chosen after seeing earlier results.

## What is in here

| Path | What it is |
|---|---|
| `tq/` | The library: playing games, the rules for reading answers, the J-lens readout, the measures, the statistics. Tested. |
| `scripts/` | One thin runner per stage (`s10_play.py` … `s111_rise_show.py`). Each header states its rules. `s120_swap.py`, `s121_swap_show.py` and `s130_feat.py` are the attempts to intervene (the paper's Appendix D). `s140_sceptic.py` holds the follow-up checks against other explanations (the paper's section 4.5). |
| [PIPELINE.md](PIPELINE.md) | One line per live script: what it does, what it writes, what it needs. |
| `results/` | The 27B's saved games, readings, tables and charts. Each file is named after the script that wrote it. |
| `results/12b/` | The same for the 12B, under the same names. |
| `results/swap/`, `results/feat/` | The saved replies and tables behind Appendix D (27B only). |
| `results/sceptic/`, `results/12b/sceptic/` | The saved games, readings and tables behind the follow-up checks (section 4.5). |
| `doc/` | The paper, the experiment's plan ([brief-experiment.md](doc/brief-experiment.md)), the plan and record of the J-lens check, and the claims ledger. |
| `data/` | The J-lens authors' own test prompts (see [data/README.md](data/README.md)). |
| `tests/` | Unit tests for the library. |
| [Log.md](Log.md) | The working log, including mistakes and corrections. |

To find the code and data behind a number in the paper, start from [doc/claims-ledger.md](doc/claims-ledger.md) or [PIPELINE.md](PIPELINE.md).

## Running it

Made on Apple silicon with [MLX](https://github.com/ml-explore/mlx). Python 3.12.

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install mlx==0.32.5 mlx-lm==0.32.2 numpy==2.5.5 matplotlib==3.11.2 safetensors==0.8.0 transformers==5.27.1 huggingface-hub==2.7.0 pytest==9.2.0
PYTHONPATH=. python -m pytest
```

Those are the versions the results were made with; there is no lock file.

**Rebuilding the tables and charts needs no model.** They are made from the saved games and readings:

```bash
export PYTHONPATH=.
python scripts/s50_summary.py --tag full                              # behaviour (paper 4.1)
python scripts/s111_rise_show.py --games full --real --more full2     # J-lens readings in the 200 games (4.2, 4.3)
python scripts/s98_final_check.py --half test_long                    # the check of the J-lens, to turn 20
```

Put `TQ_MODEL=12b` in front for the 12B (and add `--moved` to the last one). Run the 27B first: the 12B's charts draw the 27B's lines dotted, from files the 27B's run saves.

**Playing the games again needs the models.** They are fetched from Hugging Face at the revisions pinned in `tq/models.py` (also listed in the paper's Appendix C): the two Gemma 3 answerers and the Qwen3 questioner, all 4-bit MLX builds, and the published J-lens maps. `run_full.sh` holds the full run of the behaviour question and the rules fixed before it; [PIPELINE.md](PIPELINE.md) gives the order of the rest. The answerer runs at temperature 0, so games replay; a few near-tied answers can differ between a game and a copy of it.

## What is tracked and what is not

- **Tracked:** code, every game played (`.jsonl`), the answers to every guess, the J-lens readings the tables are made from (`.npz`, added by hand), tables, charts and documents.
- **Not tracked:** model weights and the J-lens map files (`hf_cache/`). Both come back from Hugging Face at the pinned revisions; `scripts/s70_lens_maps.py` checks the J-lens file's checksum. The same goes for the two extra files Appendix D uses, the J++ lens maps and the Gemma Scope 2 feature dictionaries: their sources and checksums are in `tq/models.py` and `tq/feat.py` and in the paper's Appendix C.

## What is not in this copy

This is a cleaned copy of the working repository. Pilot runs, exploratory looks that fed no result, and working notes are left out, and the history starts afresh here. `Log.md`, `PIPELINE.md`, `FINDINGS.md` and `doc/claims-ledger.md` are kept as written, as are the scripts' headers, so they mention some files, plans, pilot folders and commit ids that are not in this copy.

## Credits and terms

- The Jacobian lens is from Gurnee, Sofroniew et al. (2026), [Verbalizable Representations Form a Global Workspace in Language Models](https://transformer-circuits.pub/2026/workspace/index.html). The maps used here are the published ones from `neuronpedia/jacobian-lens` on Hugging Face.
- The prompts in `data/` are from [anthropics/jacobian-lens](https://github.com/anthropics/jacobian-lens), Apache License 2.0, unchanged.
- The Gemma 3 models are used under Google's Gemma terms.
- The code is under the [MIT License](LICENSE). The paper, the other documents and the saved games, readings, tables and charts are under [Creative Commons Attribution 4.0](LICENSE-CC-BY-4.0.md).
