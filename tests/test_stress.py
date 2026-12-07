"""
Long-run behaviour of the learning engines: BKT mastery stays within its
bounds after many answers, and the bandit converges for steady learners.
"""
from backend.bkt.bkt_engine import BKTEngine
from backend.adaptation.bandit_policy import ContextualBanditAdapter


class TestBKTMonotonicity:
    """BKT mastery should increase with consecutive correct answers (monotonic convergence)."""

    def test_mastery_increases_with_correct_streak(self, tmp_path):
        engine = BKTEngine(storage_path=str(tmp_path / "bkt.json"))
        prev = engine.get_mastery("u1", "concept_1")
        for _ in range(10):
            new = engine.update_mastery("u1", "concept_1", is_correct=True)
            assert new >= prev
            prev = new
        assert prev > 0.7  # Should be high after 10 correct answers

    def test_mastery_stays_within_zero_and_one_after_long_streaks(self, tmp_path):
        engine = BKTEngine(storage_path=str(tmp_path / "bkt2.json"))
        for correct in (True, False):
            for _ in range(50):
                mastery = engine.update_mastery("u1", f"concept_{correct}", is_correct=correct)
            assert 0.0 <= mastery <= 1.0, (correct, mastery)


class TestBanditLoadConvergence:
    """Bandit should converge to correct action after many reward signals."""

    def test_bandit_converges_to_the_tier_that_pays(self, tmp_path):
        """Struggling learners settle on easy, expert learners on hard."""
        bandit = ContextualBanditAdapter(epsilon=0.0, strategy="greedy", storage_path=str(tmp_path / "q.json"))
        cases = (("General Learner", 0.2, {"easy": 70, "medium": 20, "hard": 5}, "easy"),
                 ("Active Learner", 0.9, {"easy": 40, "medium": 60, "hard": 95}, "hard"))
        for cluster, mastery, scores, expected in cases:
            for _ in range(30):
                for tier, score in scores.items():
                    bandit.update_policy(cluster, mastery, tier, score=score)
            assert bandit.get_action(cluster, mastery) == expected, cluster
