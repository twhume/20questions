"""Take the J-lens maps (every layer but the last) out of the published file for the chosen model (TQ_MODEL).

27B: writes hf_cache/jlens_20_46.safetensors (layers 20-46, and 60) for s80, and hf_cache/jlens_rest.safetensors (the
other layers of 0-60). Another size: one file, hf_cache/jlens_<size>.safetensors. None is tracked: this script
remakes them.
"""
import hashlib

import mlx.core as mx
from huggingface_hub import hf_hub_download

from tq import lens, models

path = hf_hub_download(lens.J_LENS[0], lens.J_LENS[2], revision=lens.J_LENS[1])
with open(path, "rb") as f:
    assert hashlib.file_digest(f, "sha256").hexdigest() == lens.J_SHA256
m = models.CHOSEN
every, middle = range(m.layers - 1), [*lens.LAYERS, 60]
parts = [middle, [n for n in every if n not in middle]] if m.name == "27b" else [every]
for file, layers in zip(m.map_files, parts, strict=True):
    file.parent.mkdir(exist_ok=True)
    maps = lens.read_pt(path, layers)
    mx.save_safetensors(str(file), {str(n): mx.array(J) for n, J in maps.items()})
    print(file.stem, len(maps), "maps")
