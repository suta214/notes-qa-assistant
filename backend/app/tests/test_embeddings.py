from __future__ import annotations

import numpy as np
import pytest

from app.embeddings import normalize_vector, similarity


def test_normalize_vector_zero():
    result = normalize_vector([0.0, 0.0, 0.0])
    assert np.allclose(result, np.array([0.0, 0.0, 0.0], dtype=np.float32))


def test_similarity_identical_vectors():
    vector = [1.0, 2.0, 3.0]
    assert similarity(vector, vector) == pytest.approx(1.0, abs=1e-6)


def test_similarity_orthogonal_vectors():
    assert similarity([1.0, 0.0], [0.0, 1.0]) == 0.0
