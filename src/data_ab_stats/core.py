"""A/B test statistics: frequentist, Bayesian, power, and SRM checks."""

from __future__ import annotations

import math
import random


def norm_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def two_proportion_ztest(a_conv, a_n, b_conv, b_n):
    if a_n <= 0 or b_n <= 0:
        raise ValueError("sample sizes must be positive")
    pa, pb = a_conv / a_n, b_conv / b_n
    pooled = (a_conv + b_conv) / (a_n + b_n)
    se = math.sqrt(pooled * (1 - pooled) * (1 / a_n + 1 / b_n))
    if se == 0:
        return {
            "z": 0.0,
            "p_value": 1.0,
            "diff": round(pb - pa, 6),
            "ci95": [round(pb - pa, 6), round(pb - pa, 6)],
        }
    z = (pb - pa) / se
    p_value = 2 * (1 - norm_cdf(abs(z)))
    diff_se = math.sqrt(pa * (1 - pa) / a_n + pb * (1 - pb) / b_n)
    diff = pb - pa
    return {
        "z": round(z, 6),
        "p_value": round(p_value, 6),
        "diff": round(diff, 6),
        "relative_lift": round(diff / pa, 6) if pa else 0.0,
        "ci95": [round(diff - 1.96 * diff_se, 6), round(diff + 1.96 * diff_se, 6)],
    }


def bayesian_probability_b_wins(a_conv, a_n, b_conv, b_n, samples=20000, seed=42):
    rng = random.Random(seed)
    wins = 0
    for _ in range(samples):
        a = rng.betavariate(a_conv + 1, a_n - a_conv + 1)
        b = rng.betavariate(b_conv + 1, b_n - b_conv + 1)
        if b > a:
            wins += 1
    return {"prob_b_wins": round(wins / samples, 6), "samples": samples, "seed": seed}


def required_sample_size(baseline, mde, alpha=0.05, power=0.8):
    if not (0 < baseline < 1) or mde <= 0:
        raise ValueError("baseline must be in (0,1) and mde positive")
    z_alpha = 1.96
    z_power = {0.8: 0.84, 0.9: 1.28, 0.95: 1.64}.get(round(power, 2), 0.84)
    p1, p2 = baseline, baseline + mde
    if p2 >= 1:
        raise ValueError("baseline + mde must be < 1")
    pooled = (p1 + p2) / 2
    n = ((z_alpha + z_power) ** 2 * 2 * pooled * (1 - pooled)) / (mde**2)
    return {
        "per_group": int(math.ceil(n)),
        "baseline": baseline,
        "mde": mde,
        "alpha": alpha,
        "power": power,
    }


def srm_check(a_n, b_n, alpha=0.01):
    total = a_n + b_n
    expected = total / 2
    chi2 = ((a_n - expected) ** 2 + (b_n - expected) ** 2) / expected
    p_value = math.erfc(math.sqrt(chi2 / 2))
    return {
        "chi2": round(chi2, 6),
        "p_value": round(p_value, 6),
        "srm": p_value < alpha,
        "alpha": alpha,
    }


def analyse_ab(a_conv, a_n, b_conv, b_n):
    return {
        "frequentist": two_proportion_ztest(a_conv, a_n, b_conv, b_n),
        "bayesian": bayesian_probability_b_wins(a_conv, a_n, b_conv, b_n),
        "srm": srm_check(a_n, b_n),
        "rates": {"a": round(a_conv / a_n, 6), "b": round(b_conv / b_n, 6)},
    }
