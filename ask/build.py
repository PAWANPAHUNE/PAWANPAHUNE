"""Rebuilds passages.json and vectors.npy from the READMEs:  python -m ask.build <folder of repo.md files>
Needs umap-learn as well as requirements.txt. Every passage also gets the place on the map where it is drawn."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from ask.passages import passages_from_readme
from ask.search import HERE, MODEL

EVEN = .6
GITHUB = "https://github.com/PAWANPAHUNE/"
REPOS = {  # repo: short name on the map
    "ControlPlane_AI": "ControlPlane.ai", "FINBUZZ.AI---Final-Project": "FinBuzz.AI", "QML_For_Supply_Chain_Management": "Quantum supply chain",
    "ArXiv-Paper-Curator-Production-Grade-Agentic-RAG-Research-Assistant": "arXiv curator", "Azure-Compliance-Ingestion-Engine": "Azure compliance",
    "weather-aware-truck-routing": "Truck routing", "Speech-to-Text-Transformers-From-Scratch": "Speech to text",
    "Text-to-Speech-Model-From-Scratch": "Text to speech", "Malaria_Parasite_Detection_end_to_end_Deep_Learning_Project": "Malaria detection",
    "-Computer-Vision-Based-Laser-Line-Triangulation-Sensor-for-Weld-Bead-Geometry-Measurement": "Laser weld sensor",
    "AIFA-Course-Project-AlphaHVAC-": "AlphaHVAC", "freight-rate-prediction": "Freight rates"}


def collect(folder: Path) -> list[dict]:
    facts = json.loads((HERE / "facts.json").read_text())
    found = [{"repo": "Profile", "heading": " ".join(f["key"]), "text": f["text"],
              "url": f["source"] if f["source"].startswith("https://") else GITHUB.rstrip("/")} for f in facts]
    for repo, name in REPOS.items():
        found += [{**p, "url": GITHUB + repo} for p in passages_from_readme((folder / f"{repo}.md").read_text(), name)]
    return list({p["text"]: p for p in found}.values())


def positions(vectors: np.ndarray) -> np.ndarray:
    import umap
    flat = umap.UMAP(n_neighbors=12, min_dist=.45, spread=1.2, metric="cosine", random_state=11).fit_transform(vectors)
    low, high = np.percentile(flat, 1, axis=0), np.percentile(flat, 99, axis=0)
    place = np.clip((flat - low) / (high - low), 0, 1)
    rank = flat.argsort(axis=0).argsort(axis=0) / (len(flat) - 1)
    return EVEN * rank + (1 - EVEN) * place  # partly by rank, so that groups fill the picture without losing their neighbours


def main() -> None:
    from fastembed import TextEmbedding
    passages = collect(Path(sys.argv[1]))
    vectors = np.array(list(TextEmbedding(MODEL).embed([f'{p["repo"]}. {p["heading"]}. {p["text"]}' for p in passages])))
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    placed = [{**p, "x": round(float(x), 4), "y": round(float(y), 4)} for p, (x, y) in zip(passages, positions(vectors))]
    (HERE / "passages.json").write_text(json.dumps(placed, ensure_ascii=False, indent=0) + "\n")
    np.save(HERE / "vectors.npy", vectors.astype(np.float16))
    print(len(placed), "passages")


if __name__ == "__main__":
    main()
