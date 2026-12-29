"""
evaluation.py
=============
Settings of the tests, used by trends.py (question 1) and personalization.py (question 2).
"""

from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar

from spotify_drift.config import CONFIG_DIR, YamlConfig


@dataclass(frozen=True)
class EvaluationConfig(YamlConfig):
    """configs/evaluation.yaml"""

    default_path: ClassVar[Path] = CONFIG_DIR / "evaluation.yaml"

    alpha: float            # for all tests of a question together
    interval_level: float
    permutations: int
    seed: int

    def limit(self, n_tests):
        """Largest p-value that counts as significant (Bonferroni correction)."""
        return self.alpha / n_tests
