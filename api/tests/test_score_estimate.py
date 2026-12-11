"""Tahmini puan ve TDN bantları (P06-T04)."""

import pytest

from app.exams.score_estimate import (
    estimate,
    linear_v1,
    papier_linear_v1,
    speaking_scaled,
    tdn_for_scaled,
    writing_scaled,
)


@pytest.mark.parametrize(
    ("scaled", "band"),
    [(0, "unter3"), (4, "unter3"), (5, "3"), (9, "3"), (10, "4"), (15, "4"), (16, "5"), (20, "5")],
)
def test_band_boundaries(scaled, band):
    assert tdn_for_scaled(scaled) == band


def test_linear_v1_rounds_half_up_and_clamps():
    assert linear_v1(17, 34).scaled == 10  # 10,0
    assert linear_v1(8, 34).scaled == 5  # 4,7 → 5 (TDN 3 sınırı)
    assert linear_v1(7, 34).scaled == 4  # 4,1 → 4
    assert linear_v1(1, 8).scaled == 3  # 2,5 → 3 (banker yuvarlaması değil)
    assert linear_v1(34, 34) == linear_v1(40, 34)
    assert linear_v1(0, 0).scaled == 0
    e = linear_v1(27, 34)  # 15,88 → 16
    assert (e.scaled, e.tdn, e.method) == (16, "5", "linear_v1")


def test_paper_bands():
    assert papier_linear_v1(39, 100).tdn == "unter3"
    assert papier_linear_v1(40, 100).tdn == "3"
    assert papier_linear_v1(60, 100).tdn == "4"
    assert papier_linear_v1(80, 100).tdn == "5"
    assert papier_linear_v1(80, 100).scaled is None
    assert estimate("papier_linear_v1", 1, 2).method == "papier_linear_v1"
    assert estimate("linear_v1", 1, 2).scaled == 10


def test_writing_and_speaking():
    assert writing_scaled([4, 3]).scaled == 14
    assert writing_scaled([5]).scaled == 10  # eksik görev 0
    assert writing_scaled([2.5, 2]).tdn == "3"  # 9
    assert speaking_scaled([3, 4]).scaled == 14
    assert speaking_scaled([]).tdn == "unter3"
    assert speaking_scaled([5, 5, 5]).scaled == 20
