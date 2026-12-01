import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import odyssey_model as om


def test_pareto_drops_dominated():
    pts = [(1, 5), (2, 4), (2, 6), (3, 1), (4, 1)]
    assert sorted(pts[k] for k in om.pareto(pts)) == [(1, 5), (2, 4), (3, 1)]


def test_incremental_matches_plan_cost_on_one_plan():
    cards = om.make_query(7, 2)
    res = om.incremental(cards, coupled=True, key_with_m=True)
    ex = om.exhaustive(cards, coupled=True)
    assert om.frontier_recall(ex["frontier"], res["frontier"]) == 1.0


@pytest.mark.parametrize("coupled", [False, True])
def test_keyed_variant_is_exact_on_three_stages(coupled):
    cards = om.make_query(3, 3)
    ex = om.exhaustive(cards, coupled)
    assert om.frontier_recall(ex["frontier"], om.incremental(cards, coupled, key_with_m=True)["frontier"]) == 1.0


def test_separable_model_as_written_is_exact():
    cards = om.make_query(5, 3)
    ex = om.exhaustive(cards, coupled=False)
    assert om.frontier_recall(ex["frontier"], om.incremental(cards, coupled=False)["frontier"]) == 1.0


def test_recall_counts_missing_points():
    assert om.frontier_recall([(1.0, 2.0), (2.0, 1.0)], [(1.0, 2.0)]) == 0.5
