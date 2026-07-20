import os
import sys
import math

# Ensure project root is on sys.path so test runner can import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from models.problem import Problem


def test_seed_count():
    with app.app_context():
        cnt = Problem.query.count()
        assert cnt >= 100, f"Expected at least 100 problems seeded, got {cnt}"


def test_sample_expected_outputs():
    with app.app_context():
        p2 = Problem.query.get(2)
        assert p2 is not None
        # id=2 uses template Sum 1..n (n=2)
        assert p2.title.lower().startswith("sum 1..n")
        assert p2.expected_output == str(2 * (2 + 1) // 2)

        p3 = Problem.query.get(3)
        assert p3 is not None
        # id=3 uses factorial template (min(3,8))
        assert p3.title.lower().startswith("factorial")
        assert p3.expected_output == str(math.factorial(3))


def test_some_tags_present():
    with app.app_context():
        some = Problem.query.filter(Problem.tags != None).limit(5).all()
        assert len(some) > 0, "Expected some problems to have tags"