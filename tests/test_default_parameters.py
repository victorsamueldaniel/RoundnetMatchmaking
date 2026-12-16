from core.default_parameters import PARAMETER_DEFAULTS, resolve_session_params


def test_session_params_no_longer_duplicate_extra_optimization_keys():
    session_params = PARAMETER_DEFAULTS["session_params"]
    assert "num_iter" not in session_params
    assert "weight_same_teammate" not in session_params
    assert "never_met_bonus_per_player" not in session_params
    assert "never_met_bonus_cap" not in session_params
    assert "lambda_weight" not in session_params
    assert "percentile" not in session_params


def test_resolve_session_params_mirrors_top_level_overrides_into_extra_parameters():
    params, _unknown = resolve_session_params(
        {
            "num_iter": 777,
            "weight_same_teammate": 11,
            "lambda_weight": 3.1,
            "percentile": 25,
        }
    )
    assert params["num_iter"] == 777
    assert params["weight_same_teammate"] == 11
    assert params["lambda_weight"] == 3.1
    assert params["percentile"] == 25
    assert params["extra_parameters"]["num_iter"] == 777
    assert params["extra_parameters"]["weight_same_teammate"] == 11
    assert params["extra_parameters"]["happiness"]["lambda_weight"] == 3.1
    assert params["extra_parameters"]["happiness"]["percentile"] == 25


def test_happiness_is_the_canonical_ui_and_objective_source():
    assert "runtime_defaults" not in PARAMETER_DEFAULTS
    happiness = PARAMETER_DEFAULTS["extra_parameters"]["happiness"]
    assert happiness["level_round_play_priority"] == 1.0
    assert happiness["lambda_weight"] == 2.0
    assert happiness["percentile"] == 33

