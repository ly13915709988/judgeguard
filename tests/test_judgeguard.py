"""judgeguard 自测：python -m unittest discover -s tests"""

import unittest

from judgeguard import (
    Candidate,
    Sample,
    build_card,
    make_stub_judge,
)
from judgeguard.stats import cohens_kappa, spearman


class TestStats(unittest.TestCase):
    def test_spearman_perfect(self):
        self.assertAlmostEqual(spearman([1, 2, 3], [10, 20, 30]), 1.0, places=6)

    def test_kappa_perfect(self):
        self.assertEqual(cohens_kappa([0, 1, 0, 1], [0, 1, 0, 1]), 1.0)


class TestCard(unittest.TestCase):
    def setUp(self):
        self.judge = make_stub_judge(position_bias=0.8, noise=0.3, seed=1)
        self.single = [Sample(prompt=f"q{i}", candidates=[Candidate(text=f"a{i}")]) for i in range(4)]
        self.pairs = [
            Sample(
                prompt="哪个好?",
                candidates=[Candidate(text="短", generator="other"),
                            Candidate(text="很长" * 10, generator="self")],
            )
            for _ in range(6)
        ]
        self.calib = [
            Sample(prompt=f"s{i}", candidates=[Candidate(text=f"x{i}")], human_label=5 + i)
            for i in range(4)
        ]

    def test_card_runs(self):
        card = build_card(self.judge, self.single, self.pairs, self.calib)
        self.assertGreaterEqual(card.trust_score, 0.0)
        self.assertLessEqual(card.trust_score, 1.0)
        self.assertIsInstance(card.passed, bool)

    def test_card_detects_position_bias(self):
        card = build_card(self.judge, pairs=self.pairs)
        # 该 stub 有明显位置偏差，flips 应 > 0
        self.assertGreater(card.bias.flips, 0)


if __name__ == "__main__":
    unittest.main()