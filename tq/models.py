"""Which answering model a run uses, and everything that follows from its size.

Chosen once for the whole run by the setting TQ_MODEL (27b if unset), so no script can mix two sizes. The 27B is the
model every result up to 2026-12-19 was made with: its layer numbers, folders and files are exactly as they were. A
second size gets the same fractions of its own depth (doc/brief-experiment.md, "A second size") and its own folders.
"""
import os
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
ASKER = ("mlx-community/Qwen3-32B-4bit", "bcaaf7f538adf166c1080a2befdb4f6019f66639")
J_REPO = ("neuronpedia/jacobian-lens", "d2527c3cdbaa60dd4b65cbca1604921f044e989a")
# The J++ lens (Ayonrinde and Lindsey 2026), a later file in the same repository, for the 27B only: revision, checksum.
JPP = ("4f6b84bb9b89a0568261b47f9c244dd2681a8184", "511f3e87f0bdf1097e6c9e5183290974715648263bc4652280cf7e172dceadd6")
PINNED = {  # the answering model and its revision, how many layers it has, and the checksum of its published J-lens file
    "27b": (("mlx-community/gemma-3-27b-it-4bit", "83acee3d10064661a7a39ead3732dddb16fe15bb"), 62,
            "53f528a96a763c9146d441baa3059b4556b02af1b94b1a870200447b4ae809d9"),
    "12b": (("mlx-community/gemma-3-12b-it-4bit", "86cc6a8dedbc456dd0e4af01a9d09f396f77e558"), 48,
            "5356d210bf8f9495fc83d4a8b65056b6631664a9a258bd332316ea2fd0e5d91a"),
}


def pick(name):
    name = name or "27b"
    if name not in PINNED:
        raise SystemExit(f"TQ_MODEL must be one of {sorted(PINNED)}, not {name!r}")
    answerer, n, sha = PINNED[name]

    def scaled(layer):
        """A layer of the 27B's 62, at the same fraction of this model's depth."""
        return round(layer * n / 62)

    start, last = round(.38 * n), n - 1  # `last` is one past the last layer but one, the deepest layer with a map
    check = round(.60 * n)
    stem, cache = f"gemma-3-{name}-it", ROOT / "hf_cache"
    return SimpleNamespace(
        name=name, layers=n, answerer=answerer, j_sha256=sha,
        label=f"Gemma 3 {name.upper()}",  # the name on its charts
        j_lens=(*J_REPO, f"{stem}/jlens/Salesforce-wikitext/{stem}_jacobian_lens.pt"),
        jpp_lens=(J_REPO[0], JPP[0], f"{stem}/jpp/Salesforce-wikitext/{stem}_jpp_lens.pt"), jpp_sha256=JPP[1],
        jpp_file=cache / f"jpp_{name}.safetensors",
        band=range(start, round(.92 * n)),  # the J-lens authors' workspace band, 38% to 92% of depth
        saved=range(start, last),
        shown=tuple(scaled(x) for x in (32, 40, 48, 56)),  # where the top words are kept
        check=dict(main=range(check, last), middle=range(check, scaled(54)), later=range(scaled(54), last),
                   old=range(check, scaled(47))),  # the tool check's score, and three bands shown beside it
        results=ROOT / "results" if name == "27b" else ROOT / "results" / name,
        beside=None if name == "27b" else ROOT / "results",  # the 27B's results, drawn dotted on a second size's charts
        map_files=((cache / "jlens_20_46.safetensors", cache / "jlens_rest.safetensors") if name == "27b"
                   else (cache / f"jlens_{name}.safetensors",)))


CHOSEN = pick(os.environ.get("TQ_MODEL"))


def only_27b(model=None):
    """For scripts whose layer numbers were chosen on the 27B and that the second-size plan doesn't repeat."""
    if (model or CHOSEN).name != "27b":
        raise SystemExit("this script was only ever run on the 27B, and isn't part of the plan for another size")
