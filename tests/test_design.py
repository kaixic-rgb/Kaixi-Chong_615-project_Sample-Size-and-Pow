import csv
import io
import math

import pytest
from scipy.integrate import quad
from scipy.stats import chi2, norm, t

from design import heatmap, recruitment_size, scenario_csv, scenario_result, sensitivity, simulate
from power_calc import PowerError, calculate_power, find_sample_size


@pytest.mark.parametrize("dropout, expected", [(0, 64), (0.1, 72), (0.2, 80), (0.95, 1280)])
def test_recruitment_rounds_up_exactly(dropout, expected):
    assert recruitment_size(64, dropout) == expected


@pytest.mark.parametrize("dropout", [-0.01, 1, math.inf, math.nan])
def test_recruitment_rejects_bad_inputs(dropout):
    with pytest.raises(PowerError):
        recruitment_size(64, dropout)


def test_sensitivity_checks_zero_cap_and_selected_point():
    rows = sensitivity(64, 0.5, 0.05, 0.8, 0, 0.8)
    assert rows[0]["required"] is None
    assert rows[0]["power"] == 0.05
    selected = next(row for row in rows if row["effect"] == 0.5)
    assert selected["required"] == 64
    assert selected["power"] == calculate_power(64, 0.5)
    sizes = [row["required"] for row in rows if row["required"] is not None]
    assert sizes == sorted(sizes, reverse=True)
    assert all(row["required"] is None for row in sensitivity(64, 0.5, 0.05, 0.8, 0, 0.0001))


def test_heatmap_has_exact_values_and_target_highlights():
    cells = heatmap(0.05, 0.8, 0, 0.8, 63, 64, 12)
    assert len(cells) == 24
    assert len({(cell["effect"], cell["n"]) for cell in cells}) == len(cells)
    for cell in cells:
        assert cell["power"] == calculate_power(cell["n"], cell["effect"])
        assert cell["meets"] == (cell["power"] >= 0.8)
    assert {cell["meets"] for cell in cells} == {True, False}


def test_scenarios_export_assumptions_and_both_modes():
    rows = [scenario_result("Expected, 10%", 0.5, 0.05, 0.8, 0.1),
            scenario_result("=Fixed", 0.5, 0.05, 0.8, 0.1, 63)]
    first, fixed = list(csv.DictReader(io.StringIO(scenario_csv(rows))))
    assert first["Scenario"] == "Expected, 10%"
    assert (first["Analyzable per arm"], first["Recruit total"]) == ("64", "144")
    assert fixed["Scenario"] == "'=Fixed"
    assert fixed["Meets target"] == "False"
    assert fixed["Allocation"] == "1:1"
    assert "common population SD" in fixed["Assumptions"]


@pytest.mark.parametrize("n, d", [(64, 0.5), (1000000, 0.0), (1000000, 0.002)])
def test_simulation_reproducibility_and_agreement(n, d):
    reps = 50_000
    result = simulate(n, d, 0.05, reps, 615)
    assert result == simulate(n, d, 0.05, reps, 615)
    assert result["empirical"] == result["rejections"] / reps
    assert result["lower"] <= result["empirical"] <= result["upper"]
    p = result["theoretical"]
    assert abs(result["empirical"] - p) <= 5 * math.sqrt(p * (1 - p) / reps)


@pytest.mark.parametrize("n, d, alpha", [(50, 0.5, 1e-12), (20, 3.0, 0.05)])
def test_extreme_tails_via_conditional_normal_quadrature(n, d, alpha):
    df = 2 * n - 2
    cutoff = t.isf(alpha / 2, df)
    center = d * math.sqrt(n / 2)

    def integrand(q):
        boundary = cutoff * math.sqrt(chi2.ppf(q, df) / df)
        if d > 1:
            return norm.cdf(boundary - center) - norm.cdf(-boundary - center)
        return norm.sf(boundary - center) + norm.cdf(-boundary - center)

    # For high power integrate non-rejection directly to keep the small tail.
    reference, error = quad(integrand, 0, 1, epsabs=1e-19, epsrel=2e-6, limit=400)
    actual = calculate_power(n, d, alpha)
    if d > 1:
        actual = 1 - actual
    assert actual == pytest.approx(reference, rel=5e-5, abs=1e-15)
    assert error < max(1e-18, reference * 1e-5)


@pytest.mark.parametrize("target, expected", [(0.8, 64), (0.9, 86)])
def test_both_integer_reference_designs(target, expected):
    n, power = find_sample_size(0.5, 0.05, target)
    assert n == expected
    assert calculate_power(n - 1, 0.5) < target <= power
