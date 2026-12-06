import json

import numpy as np
import pandas as pd

from src.config import MODEL_HORIZON_YEAR, MODEL_OUTPUT, STUDY_END_YEAR


def fit_linear_model(years: np.ndarray, values: np.ndarray) -> tuple[np.ndarray, float]:
    design = np.column_stack([np.ones(len(years)), years])
    coefficients, _, _, _ = np.linalg.lstsq(design, values, rcond=None)
    intercept = float(coefficients[0])
    slope = float(coefficients[1])
    return np.asarray([intercept, slope], dtype=float), float(
        np.mean(np.asarray(values))
    )


def evaluate_temperature_model(
    years: np.ndarray, values: np.ndarray
) -> tuple[float, float, float, float]:
    train = (years >= 1956) & (years <= 2005)
    test = (years >= 2006) & (years <= 2025)
    if int(train.sum()) != 50 or int(test.sum()) != 20:
        raise ValueError("The temperature split requires 1956-2005 and 2006-2025")
    coefficients, training_mean = fit_linear_model(years[train], values[train])
    predictions = coefficients[0] + coefficients[1] * years[test]
    baseline = np.full(len(years[test]), training_mean)
    model_errors = predictions - values[test]
    baseline_errors = baseline - values[test]
    model_mae = float(np.mean(np.abs(model_errors)))
    model_rmse = float(np.sqrt(np.mean(model_errors ** 2)))
    baseline_mae = float(np.mean(np.abs(baseline_errors)))
    baseline_rmse = float(np.sqrt(np.mean(baseline_errors ** 2)))
    return model_mae, model_rmse, baseline_mae, baseline_rmse


def extrapolate_temperature(
    national: pd.DataFrame,
    national_ready: bool,
) -> dict[str, object]:
    subset = national[
        (national["indicator"] == "annual_mean_temperature")
        & (national["season"] == "annual")
    ].dropna(subset=["value"])
    years = subset["year"].to_numpy(dtype=float)
    values = subset["value"].to_numpy(dtype=float)
    train = (years >= 1956) & (years <= 2005)
    test = (years >= 2006) & (years <= 2025)
    if len(years[train]) != 50 or len(years[test]) != 20:
        raise ValueError("A complete 1956-2025 annual temperature series is required")

    coefficients, training_mean = fit_linear_model(years[train], values[train])
    model_mae, model_rmse, baseline_mae, baseline_rmse = evaluate_temperature_model(
        years, values
    )
    full_coefficients, _ = fit_linear_model(years, values)

    historical = [
        {"year": int(year), "value": float(value)}
        for year, value in zip(years, values)
    ]
    historical_predictions = [
        {
            "year": int(year),
            "value": float(full_coefficients[0] + full_coefficients[1] * year),
        }
        for year in years
    ]
    future = [
        {
            "year": int(year),
            "value": float(full_coefficients[0] + full_coefficients[1] * year),
        }
        for year in range(STUDY_END_YEAR + 1, MODEL_HORIZON_YEAR + 1)
    ]

    model = {
        "scope": "local_only" if not national_ready else "sample_estimate",
        "national_stage_ready": national_ready,
        "train_period": [1956, 2005],
        "test_period": [2006, 2025],
        "horizon": [STUDY_END_YEAR + 1, MODEL_HORIZON_YEAR],
        "model": "ordinary least squares linear regression",
        "baseline": "constant training-period mean",
        "baseline_training_mean_c": training_mean,
        "training_coefficients": {
            "intercept_c": float(coefficients[0]),
            "slope_c_per_year": float(coefficients[1]),
        },
        "full_coefficients": {
            "intercept_c": float(full_coefficients[0]),
            "slope_c_per_year": float(full_coefficients[1]),
        },
        "evaluation": {
            "model_mae_c": model_mae,
            "model_rmse_c": model_rmse,
            "baseline_mae_c": baseline_mae,
            "baseline_rmse_c": baseline_rmse,
        },
        "historical": historical,
        "historical_predictions": historical_predictions,
        "future": future,
        "extrapolation_warning": "Conditional extrapolation, not a physical climate forecast. Emissions, nonlinear change, and natural variability are not modeled.",
        "limitations": [
            "ERA5 reanalysis series",
            (
                "Sparse sampled-location national estimate, not an official national observation"
                if national_ready
                else "Local-only development series"
            ),
            "No uncertainty bands",
        ],
    }
    MODEL_OUTPUT.write_text(
        json.dumps(model, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return model
