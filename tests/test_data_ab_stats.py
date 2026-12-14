import json

from data_ab_stats import analyse_ab, required_sample_size, srm_check
from data_ab_stats.cli import main


def test_significant_difference():
    result = analyse_ab(100, 1000, 150, 1000)
    assert result["frequentist"]["p_value"] < 0.01
    assert result["bayesian"]["prob_b_wins"] > 0.99
    assert result["srm"]["srm"] is False


def test_srm_detected():
    assert srm_check(100, 900)["srm"] is True
    assert srm_check(5000, 5100)["srm"] is False


def test_sample_size_grows_with_precision():
    coarse = required_sample_size(0.1, 0.05)
    fine = required_sample_size(0.1, 0.01)
    assert fine["per_group"] > coarse["per_group"] * 10


def test_cli(capsys):
    assert (
        main(
            [
                "test",
                "--a-conv",
                "100",
                "--a-n",
                "1000",
                "--b-conv",
                "150",
                "--b-n",
                "1000",
                "--json",
            ]
        )
        == 0
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload["rates"]["b"] == 0.15
