# data-ab-stats

A/B test calculator with a two-proportion z-test, Bayesian Beta-posterior win probability, sample-size/power planning, and SRM checks. A Python package for data pipelines, data quality, and analytics that runs locally, with a test suite designed to pass completely offline.

## Problem

Experiment readouts need more than raw rates: significance, posterior probability, whether randomization itself was healthy (SRM), and how large the test should have been. This tool computes all four.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Analyse an experiment:

```bash
data-ab-stats test --a-conv 100 --a-n 1000 --b-conv 150 --b-n 1000 --json
```

3. Plan sample size first:

```bash
data-ab-stats sample-size --baseline 0.10 --mde 0.02 --power 0.8
```

## Architecture

The frequentist test uses the pooled two-proportion z with an unpooled 95% CI for the difference. Bayesian probability samples Beta posteriors with a fixed seed. SRM uses a 1-df chi-square on group sizes; sample size uses the normal approximation per group.

## Usage

```python
from data_ab_stats import analyse_ab

print(analyse_ab(100, 1000, 150, 1000)["frequentist"])
```

CLI commands: `test --a-conv N --a-n N --b-conv N --b-n N [--json]` and `sample-size --baseline P --mde D [--power P] [--json]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
