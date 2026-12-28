"""Take the J-lens maps (every layer but the last) out of the published file for the chosen model (TQ_MODEL).

27B: writes hf_cache/jlens_20_46.safetensors (layers 20-46, and 60) for the first tool check (s80, since removed), and hf_cache/jlens_rest.safetensors (the
other layers of 0-60). Another size: one file, hf_cache/jlens_<size>.safetensors. None is tracked: this script
remakes them.

`--lens jpp` (27B only): the J++ lens instead (Ayonrinde and Lindsey 2026; the file published for Gemma 3 27B in the
same repository, fitted by a third party with the paper's code: see its CREDIT.md), every layer into
hf_cache/jpp_27b.safetensors. Downloaded on 2026-12-24 with the user's leave. Read, like the J-lens file, by a reader
that refuses anything but plain arrays.
"""
import argparse
import hashlib

import mlx.core as mx
from huggingface_hub import hf_hub_download

from tq import lens, models

p = argparse.ArgumentParser()
p.add_argument("--lens", choices=["jlens", "jpp"], default="jlens")
args = p.parse_args()
m = models.CHOSEN
if args.lens == "jpp":
    models.only_27b()
(repo, revision, name), sha = (m.jpp_lens, m.jpp_sha256) if args.lens == "jpp" else (lens.J_LENS, lens.J_SHA256)
path = hf_hub_download(repo, name, revision=revision)
with open(path, "rb") as f:
    assert hashlib.file_digest(f, "sha256").hexdigest() == sha
every, middle = range(m.layers - 1), [*lens.LAYERS, 60]
parts = [middle, [n for n in every if n not in middle]] if m.name == "27b" else [every]
files = m.map_files
if args.lens == "jpp":
    files, parts = (m.jpp_file,), [every]
for file, layers in zip(files, parts, strict=True):
    file.parent.mkdir(exist_ok=True)
    maps = lens.read_pt(path, layers)
    mx.save_safetensors(str(file), {str(n): mx.array(J) for n, J in maps.items()})
    print(file.stem, len(maps), "maps")
