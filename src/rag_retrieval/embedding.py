"""A small, fully local text embedder.

Each text becomes a fixed-size vector of hashed character trigram counts.
Similar wording shares trigrams, so similar texts point in similar
directions. No model, download or network call is involved.
"""
import re
import zlib

import numpy as np

DIM = 256


def _trigrams(text: str):
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        padded = f" {word} "
        for i in range(len(padded) - 2):
            yield padded[i:i + 3]


def embed(text: str) -> np.ndarray:
    vector = np.zeros(DIM, dtype=np.float32)
    for gram in _trigrams(text or ""):
        vector[zlib.crc32(gram.encode("utf-8")) % DIM] += 1.0
    return vector
