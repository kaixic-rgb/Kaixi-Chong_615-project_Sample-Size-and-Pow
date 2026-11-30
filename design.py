"""Planning and verification calculations for the equal-allocation design."""

import csv
import io
import math
from decimal import Decimal
from fractions import Fraction

import numpy as np
from scipy.stats import binomtest, t

from power_calc import (
    PowerError, UnattainablePower, calculate_power, check_alpha, check_effect,
    check_n, find_sample_size, finite_number,
)


def recruitment_size(n, dropout):
    n = check_n(n)
    dropout = finite_number(dropout, "Dropout fraction")
    if not 0 <= dropout < 1:
        raise PowerError("Dropout must be between 0% and 100%, excluding 100%.")
    retention = 1 - Fraction(str(dropout))
    return math.ceil(n / retention)


def effect_grid(low, high, count):
    low = finite_number(low, "Minimum effect")
    high = finite_number(high, "Maximum effect")
    if not 0 <= low < high <= 10:
        raise PowerError("Use 0 ≤ minimum d < maximum d ≤ 10 for exploration.")
    return np.linspace(low, high, count).tolist()


def sensitivity(n, d, alpha, target, low, high):
    effects = effect_grid(low, high, 25)
    effects = sorted(set(effects + ([d] if low <= d <= high else [])))
    rows = []
    for effect in effects:
        try:
            required, _ = find_sample_size(effect, alpha, target)
            status = "Reached"
        except UnattainablePower as exc:
            required, status = None, str(exc)
        rows.append({
            "effect": effect, "power": calculate_power(n, effect, alpha),
            "required": required, "status": status,
        })
    return rows


def heatmap(alpha, target, low_d, high_d, low_n, high_n, count):
    low_n, high_n = check_n(low_n), check_n(high_n)
    if low_n >= high_n or count not in (12, 20, 30):
        raise PowerError("Choose increasing sample sizes and a supported grid resolution.")
    effects = effect_grid(low_d, high_d, count)
    sizes = np.unique(np.rint(np.linspace(low_n, high_n, count)).astype(int))
    rows = []
    for n in sizes:
        for d in effects:
            power = calculate_power(n, d, alpha)
            rows.append({"n": int(n), "effect": d, "power": power, "meets": power >= target})
    return rows


def scenario_result(name, d, alpha, target, dropout, fixed_n=None):
    name = name.strip()
    if not name:
        raise PowerError("Enter a scenario name.")
    d, alpha = check_effect(d), check_alpha(alpha)
    target = finite_number(target, "Target power")
    if not alpha < target < 1:
        raise PowerError("Target power must be greater than alpha and less than 1.")
    if fixed_n is None:
        n, power = find_sample_size(d, alpha, target)
    else:
        n, power = check_n(fixed_n), calculate_power(fixed_n, d, alpha)
    recruits = recruitment_size(n, dropout)
    return {
        "Scenario": name, "Mode": "Minimum n" if fixed_n is None else "Fixed n",
        "Cohen d": d, "Alpha": alpha, "Target power": target, "Achieved power": power,
        "Meets target": power >= target, "Dropout fraction": dropout,
        "Analyzable per arm": n, "Analyzable total": 2 * n,
        "Recruit per arm": recruits, "Recruit total": 2 * recruits,
        "Allocation": "1:1", "Test": "Two-sided pooled independent t",
        "Assumptions": "Independent normal observations; common population SD",
    }


def scenario_csv(rows):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=list(rows[0]))
    writer.writeheader()
    for row in rows:
        name = row["Scenario"]
        # Neutralize formula-like names when opened in a spreadsheet.
        if name.startswith(("=", "+", "-", "@")):
            name = "'" + name
        writer.writerow({**row, "Scenario": name})
    return output.getvalue()


def dropout_fraction(percent):
    return float(Decimal(str(percent)) / 100)


def simulate(n, d, alpha, replications, seed):
    theoretical = calculate_power(n, d, alpha)
    d = check_effect(d)
    if type(replications) is not int or not 1_000 <= replications <= 100_000:
        raise PowerError("Use 1,000 to 100,000 replications.")
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise PowerError("Use an integer seed from 0 to 2^32-1.")
    rng = np.random.default_rng(seed)
    df = 2 * n - 2
    critical = t.isf(alpha / 2, df)
    rejections = 0
    for start in range(0, replications, 4096):
        chunk = min(4096, replications - start)
        numerator = rng.normal(d * math.sqrt(n / 2), 1, chunk)
        denominator = np.sqrt(rng.chisquare(df, chunk) / df)
        rejections += int(np.count_nonzero(np.abs(numerator) > critical * denominator))
    estimate = rejections / replications
    interval = binomtest(rejections, replications).proportion_ci(method="wilson")
    return {
        "rejections": rejections, "empirical": estimate, "theoretical": theoretical,
        "mcse": math.sqrt(estimate * (1 - estimate) / replications),
        "lower": interval.low, "upper": interval.high,
    }
