"""Hybrid search over the passages: exact words (BM25) and meaning (MiniLM vectors), joined by rank."""
from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Callable, NamedTuple

import numpy as np

HERE = Path(__file__).parent
MODEL = "sentence-transformers/all-MiniLM-L6-v2"
K1, B, RRF, POOL, OWN_WORDS = 1.4, .7, 60, 20, 1.8
STOP = set("a about an and any are as at be been by can could did do does for from had has have he her him his how i in is it its know "
           "me my of on or pawan she show tell that the their them there they this to use used was were what when where which who why with "
           "work worked would you your ever experience give good got use using project projects ship shipped".split())


class Hit(NamedTuple):
    passage: dict
    index: int
    cosine: float
    words: float


def tokens(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9][a-z0-9+#]*", text.lower())
    return [re.sub(r"(?<=[a-z]{3})s$", "", w) for w in words if w not in STOP]


def local_model() -> Callable[[str], np.ndarray] | None:
    """The embedding model, or None if it can't be downloaded; the search then uses words alone."""
    from fastembed import TextEmbedding
    try:
        model = TextEmbedding(MODEL)
    except Exception as error:  # fastembed raises many kinds; a visitor should still get a reply
        print(f"model unavailable, searching by words only: {error}", file=sys.stderr)
        return None
    return lambda text: next(iter(model.embed([text])))


class Searcher:
    def __init__(self, passages: list[dict], vectors: np.ndarray, embed: Callable[[str], np.ndarray] | None):
        self.passages, self.vectors, self.embed = passages, vectors, embed
        self.counts = [Counter(tokens(f'{p["repo"]} {p["heading"]} {p["text"]}')) for p in passages]
        self.lengths = np.array([sum(c.values()) for c in self.counts], dtype=float)
        seen = Counter(word for c in self.counts for word in c)
        self.idf = {w: math.log(1 + (len(passages) - n + .5) / (n + .5)) for w, n in seen.items()}

    @classmethod
    def load(cls) -> "Searcher":
        passages = json.loads((HERE / "passages.json").read_text())
        return cls(passages, np.load(HERE / "vectors.npy").astype(np.float32), local_model())

    def bm25(self, question: str) -> np.ndarray:
        scores = np.zeros(len(self.passages))
        norm = K1 * (1 - B + B * self.lengths / self.lengths.mean())
        for word in set(tokens(question)) & self.idf.keys():
            count = np.array([c[word] for c in self.counts], dtype=float)
            scores += self.idf[word] * count * (K1 + 1) / (count + norm)
        return scores

    def closeness(self, question: str) -> np.ndarray:
        if self.embed is None:
            return np.zeros(len(self.passages), dtype=np.float32)
        vector = np.asarray(self.embed(" ".join(tokens(question)) or question), dtype=np.float32)
        return self.vectors @ (vector / np.linalg.norm(vector))

    def search(self, question: str) -> list[Hit]:
        words = self.bm25(question)
        cosine = self.closeness(question)
        points: dict[int, float] = {}
        for scores in (words, cosine):
            for rank, i in enumerate(np.argsort(-scores)[:POOL]):
                if scores[i] > 0:
                    points[int(i)] = points.get(int(i), 0) + 1 / (RRF + rank)
        points = {i: p * (OWN_WORDS if self.passages[i]["repo"] == "Profile" else 1) for i, p in points.items()}  # written as answers
        order = sorted(points, key=lambda i: -points[i])
        return [Hit(self.passages[i], i, float(cosine[i]), float(words[i])) for i in order]


if __name__ == "__main__":
    for hit in Searcher.load().search(" ".join(sys.argv[1:]))[:5]:
        print(f'{hit.cosine:.2f} {hit.words:5.1f}  {hit.passage["repo"][:24]:24} {hit.passage["text"][:140]}')
