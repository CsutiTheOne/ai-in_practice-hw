import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize, TwoSlopeNorm
import pandas as pd
from shapely.geometry import MultiPolygon
from shapely.geometry.base import BaseGeometry

from src.config import CHARTS_DIR, MAPS_DIR


SEASON_LABELS = {
    "DJF": "Winter (Dec-Feb)",
    "MAM": "Spring (Mar-May)",
    "JJA": "Summer (Jun-Aug)",
    "SON": "Autumn (Sep-Nov)",
}

HEATWAVE_SPECS = (
    (
        "heatwave_event_count",
        "Heatwave events",
        "Events per year",
        "Number of qualifying heatwave events beginning each year.",
    ),
    (
        "heatwave_total_days",
        "Heatwave days",
        "Days per year",
        "Qualifying heatwave days in each calendar year.",
    ),
    (
        "heatwave_average_duration",
        "Average heatwave duration",
        "Days",
        "Average duration of qualifying events beginning each year.",
    ),
    (
        "heatwave_longest_duration",
        "Longest heatwave duration",
        "Days",
        "Longest qualifying event duration among events beginning each year.",
    ),
    (
        "heatwave_intensity",
        "Heatwave intensity",
        "Mean temperature (°C)",
        "Mean daily temperature on qualifying heatwave days.",
    ),
)


plt.rcParams.update({
    "figure.facecolor": "#111827",
    "axes.facecolor": "#111827",
    "axes.edgecolor": "#94a3b8",
    "axes.labelcolor": "#e2e8f0",
    "text.color": "#e2e8f0",
    "xtick.color": "#cbd5e1",
    "ytick.color": "#cbd5e1",
    "grid.color": "#334155",
    "grid.alpha": 0.45,
    "font.size": 10,
})


def save_svg(fig: plt.Figure, path: Path) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, format="svg", bbox_inches="tight")
    plt.close(fig)
    return path.as_posix()


def line_chart(
    frame: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    ylabel: str,
    filename: str,
    moving: str | None = None,
    color: str = "#fb923c",
    series_label: str = "Local series",
) -> str:
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(frame[x], frame[y], color=color, linewidth=1.5, label=series_label)
    if moving:
        ax.plot(frame[x], frame[moving], color="#fef3c7", linewidth=2.2, label="5-year mean")
    ax.set_title(title)
    ax.set_xlabel("Year")
    ax.set_ylabel(ylabel)
    ax.grid(axis="both")
    ax.legend(frameon=False)
    return save_svg(fig, CHARTS_DIR / filename)


def generate_regional_maps(
    boundary: BaseGeometry,
    regional_trends: pd.DataFrame,
    output_dir: Path = MAPS_DIR,
) -> list[dict[str, str]]:
    """Render regional Sen slopes at actual sample points, without interpolation."""
    map_specs = [
        ("annual_mean_temperature", "Annual mean temperature trend", "°C per decade", "RdBu"),
        ("annual_precipitation", "Annual precipitation trend", "mm per decade", "RdBu_r"),
        ("heatwave_total_days", "Annual heatwave days trend", "days per decade", "RdBu"),
        ("consecutive_dry_days", "Annual consecutive dry days trend", "days per decade", "YlOrBr"),
    ]
    polygons = list(boundary.geoms) if isinstance(boundary, MultiPolygon) else [boundary]
    sample_count = regional_trends["location_id"].nunique()
    manifest: list[dict[str, str]] = []

    for indicator, title, unit, color_map in map_specs:
        subset = regional_trends[regional_trends["indicator"] == indicator].copy()
        if subset.empty or subset["slope_per_decade"].isna().any():
            raise ValueError(f"Cannot render {title}: sampled slopes are missing")
        if subset["location_id"].nunique() != sample_count:
            raise ValueError(f"Cannot render {title}: sample locations are inconsistent")

        slopes = subset["slope_per_decade"].astype(float)
        minimum, maximum = float(slopes.min()), float(slopes.max())
        if minimum == maximum:
            padding = max(abs(minimum) * 0.05, 0.01)
            norm = Normalize(minimum - padding, maximum + padding)
        elif minimum < 0 < maximum:
            norm = TwoSlopeNorm(vmin=minimum, vcenter=0, vmax=maximum)
        else:
            norm = Normalize(minimum, maximum)

        fig, ax = plt.subplots(figsize=(8, 7))
        for polygon in polygons:
            exterior = list(polygon.exterior.coords)
            ax.fill(
                [point[0] for point in exterior],
                [point[1] for point in exterior],
                facecolor="#1f2937",
                edgecolor="#cbd5e1",
                linewidth=1.2,
                zorder=1,
            )
            for interior in polygon.interiors:
                coordinates = list(interior.coords)
                ax.fill(
                    [point[0] for point in coordinates],
                    [point[1] for point in coordinates],
                    facecolor="#111827",
                    edgecolor="#cbd5e1",
                    linewidth=0.7,
                    zorder=2,
                )

        points = ax.scatter(
            subset["longitude"],
            subset["latitude"],
            c=slopes,
            cmap=color_map,
            norm=norm,
            s=88,
            edgecolors="#f8fafc",
            linewidths=0.9,
            zorder=3,
        )
        colorbar = fig.colorbar(points, ax=ax, shrink=0.78, pad=0.03)
        colorbar.set_label(f"Sen slope ({unit})")
        ax.scatter(
            [],
            [],
            color="#f8fafc",
            edgecolors="#111827",
            s=54,
            label=f"{sample_count} actual ERA5 sample locations",
        )
        ax.legend(loc="lower left", frameon=False, fontsize=8)
        ax.set_title(f"{title}\nSampled locations only; no interpolation")
        ax.set_xlabel("Longitude (°E)")
        ax.set_ylabel("Latitude (°N)")
        ax.grid(color="#475569", linewidth=0.5, alpha=0.45)
        latitude_midpoint = sum(boundary.bounds[1::2]) / 2
        ax.set_aspect(
            1 / max(0.1, math.cos(math.radians(latitude_midpoint)))
        )
        min_x, min_y, max_x, max_y = boundary.bounds
        ax.set_xlim(min_x - 0.25, max_x + 0.25)
        ax.set_ylim(min_y - 0.2, max_y + 0.2)
        fig.tight_layout()

        filename = f"{indicator}_trend.png"
        output_dir.mkdir(parents=True, exist_ok=True)
        fig.savefig(
            output_dir / filename,
            dpi=180,
            bbox_inches="tight",
            facecolor=fig.get_facecolor(),
        )
        plt.close(fig)
        median_slope = float(slopes.median())
        increasing_count = int((slopes > 0).sum())
        manifest.append({
            "key": f"map_{indicator}",
            "path": f"assets/maps/{filename}",
            "title": title,
            "description": (
                f"Colors show Sen slope ({unit}) at {sample_count} ERA5 sample "
                f"locations. Median: {median_slope:+.2f}; positive at "
                f"{increasing_count}/{sample_count} points. No interpolation."
            ),
        })

    return manifest


def seasonal_indicator_data(
    national: pd.DataFrame, season: str, indicator_suffix: str
) -> pd.DataFrame:
    indicator = f"{season}_{indicator_suffix}"
    return national.loc[
        (national["season"] == season) & (national["indicator"] == indicator)
    ]


def generate_charts(
    national: pd.DataFrame,
    grid: pd.DataFrame,
    model: dict,
    trends: dict,
    boundary: BaseGeometry | None = None,
    regional_trends: pd.DataFrame | None = None,
) -> list[dict[str, str]]:
    manifest: list[dict[str, str]] = []
    annual = national[national["season"] == "annual"]
    national_ready = bool(trends.get("national_stage_ready"))
    series_label = "Sampled mean" if national_ready else "Local series"
    scope_description = (
        "sampled-location estimate" if national_ready else "local development series"
    )

    temperature = annual[annual["indicator"] == "annual_mean_temperature"].copy()
    moving = pd.read_csv(
        CHARTS_DIR.parents[2] / "data" / "processed" / "moving_averages.csv"
    )
    temp_moving = moving[moving["indicator"] == "annual_mean_temperature"]
    temperature = temperature.merge(
        temp_moving[["year", "moving_average"]],
        on="year",
        how="left",
    )
    manifest.append({
        "key": "temperature_annual",
        "path": "assets/charts/temperature_annual.svg",
        "title": "Annual mean temperature",
        "description": (
            "Sampled-location estimate with five-year complete-year moving mean."
            if national_ready
            else "Local development series with five-year complete-year moving mean."
        ),
    })
    line_chart(
        temperature, "year", "value", "Annual mean temperature",
        "Temperature (°C)", "temperature_annual.svg", "moving_average",
        series_label=series_label,
    )

    anomaly = annual[annual["indicator"] == "annual_temperature_anomaly"].copy()
    fig, ax = plt.subplots(figsize=(9, 4.5))
    colors = ["#60a5fa" if value < 0 else "#ef4444" for value in anomaly["value"]]
    ax.bar(anomaly["year"], anomaly["value"], color=colors, width=0.8)
    ax.axhline(0, color="#94a3b8", linewidth=1)
    ax.set(title="Annual temperature anomaly", xlabel="Year", ylabel="Anomaly (°C)")
    ax.grid(axis="y")
    save_svg(fig, CHARTS_DIR / "temperature_anomaly.svg")
    manifest.append({
        "key": "temperature_anomaly",
        "path": "assets/charts/temperature_anomaly.svg",
        "title": "Annual temperature anomaly",
        "description": (
            f"Annual {scope_description} minus its 1961-1990 reference mean."
        ),
    })

    fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex=True)
    for ax, season in zip(axes.flat, SEASON_LABELS):
        subset = seasonal_indicator_data(national, season, "mean_temperature")
        ax.plot(subset["year"], subset["value"], color="#fb923c", linewidth=1.4)
        ax.set_title(f"{season} - {SEASON_LABELS[season]}")
        ax.set_ylabel("°C")
        ax.grid()
    fig.suptitle("Seasonal mean temperatures")
    fig.supxlabel("Year")
    save_svg(fig, CHARTS_DIR / "seasonal_temperature.svg")
    manifest.append({
        "key": "seasonal_temperature",
        "path": "assets/charts/seasonal_temperature.svg",
        "title": "Seasonal mean temperatures",
        "description": (
            f"{scope_description.capitalize()} daily mean temperatures: "
            "DJF winter (Dec-Feb), MAM spring "
            "(Mar-May), JJA summer (Jun-Aug), and SON autumn (Sep-Nov)."
        ),
    })

    hot = annual[annual["indicator"] == "hot_days"]
    line_chart(hot, "year", "value", "Annual hot days", "Days at >=30 °C",
               "hot_days.svg", color="#dc2626", series_label=series_label)
    manifest.append({
        "key": "hot_days",
        "path": "assets/charts/hot_days.svg",
        "title": "Annual hot days",
        "description": "Days per year with local daily maximum temperature at least 30 °C.",
    })

    for indicator, title, ylabel, description in HEATWAVE_SPECS:
        subset = annual[annual["indicator"] == indicator]
        filename = f"{indicator}.svg"
        line_chart(
            subset,
            "year",
            "value",
            title,
            ylabel,
            filename,
            color="#9f1239",
            series_label=series_label,
        )
        manifest.append({
            "key": indicator,
            "path": f"assets/charts/{filename}",
            "title": title,
            "description": (
                f"{description} {scope_description.capitalize()} using the "
                "existing qualifying heatwave definition."
            ),
        })

    precip = annual[annual["indicator"] == "annual_precipitation"]
    line_chart(precip, "year", "value", "Annual precipitation", "Precipitation (mm)",
               "precipitation_annual.svg", color="#2563eb", series_label=series_label)
    manifest.append({
        "key": "precipitation_annual",
        "path": "assets/charts/precipitation_annual.svg",
        "title": "Annual precipitation",
        "description": f"Annual {scope_description} precipitation total.",
    })

    precip_anomaly = annual[annual["indicator"] == "annual_precipitation_anomaly"].copy()
    if not precip_anomaly.empty:
        fig, ax = plt.subplots(figsize=(9, 4.5))
        colors = [
            "#60a5fa" if value >= 0 else "#d97706"
            for value in precip_anomaly["value"]
        ]
        ax.bar(precip_anomaly["year"], precip_anomaly["value"], color=colors, width=0.8)
        ax.axhline(0, color="#94a3b8", linewidth=1)
        ax.set(
            title="Annual precipitation anomaly",
            xlabel="Year",
            ylabel="Anomaly (mm)",
        )
        ax.grid(axis="y")
        save_svg(fig, CHARTS_DIR / "precipitation_anomaly.svg")
        manifest.append({
            "key": "precipitation_anomaly",
            "path": "assets/charts/precipitation_anomaly.svg",
            "title": "Annual precipitation anomaly",
            "description": (
                f"Annual {scope_description} precipitation minus its 1961-1990 "
                "reference mean."
            ),
        })

    for season, season_name in SEASON_LABELS.items():
        subset = seasonal_indicator_data(national, season, "precipitation")
        filename = f"seasonal_precipitation_{season}.svg"
        fig, ax = plt.subplots(figsize=(11, 5.5))
        ax.bar(subset["year"], subset["value"], color="#2563eb", width=0.8)
        ax.set(
            title=f"{season_name} precipitation total",
            xlabel="Year",
            ylabel="Precipitation (mm)",
        )
        ax.grid(axis="y")
        save_svg(fig, CHARTS_DIR / filename)
        manifest.append({
            "key": f"seasonal_precipitation_{season}",
            "path": f"assets/charts/{filename}",
            "title": f"{season_name} precipitation",
            "description": (
                f"{season_name} precipitation total in mm; {scope_description}. "
                "DJF is assigned to the year in which January and February occur."
                if season == "DJF"
                else f"{season_name} precipitation total in mm; {scope_description}."
            ),
        })

    rainy = annual[annual["indicator"] == "rainy_days"]
    line_chart(rainy, "year", "value", "Annual rainy days", "Days at >=1 mm",
               "rainy_days.svg", color="#38bdf8", series_label=series_label)
    manifest.append({
        "key": "rainy_days",
        "path": "assets/charts/rainy_days.svg",
        "title": "Annual rainy days",
        "description": (
            f"Days per year with precipitation of at least 1 mm at each location, "
            f"aggregated as a {scope_description}."
        ),
    })

    cdd = annual[annual["indicator"] == "consecutive_dry_days"]
    line_chart(cdd, "year", "value", "Annual consecutive dry days",
               "Longest dry run (days)", "cdd.svg", color="#d97706",
               series_label=series_label)
    manifest.append({
        "key": "cdd",
        "path": "assets/charts/cdd.svg",
        "title": "Annual consecutive dry days",
        "description": (
            f"Annual longest precipitation-below-1-mm run at each location, "
            f"aggregated as a {scope_description}; a CDD dry-spell proxy."
        ),
    })

    observations = pd.DataFrame(model["historical"]).sort_values("year")
    future = pd.DataFrame(model["future"])
    horizon_year = int(future["year"].max())
    last_observed_year = int(observations["year"].max())
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(
        observations["year"],
        observations["value"],
        color="#fb923c",
        label="Sampled estimate" if national_ready else "Local observations",
    )
    ax.plot(
        future["year"], future["value"], color="#a855f7", linestyle="--",
        label=f"{horizon_year} extrapolation",
    )
    ax.set(
        title=f"Temperature outlook through {horizon_year}",
        xlabel="Year",
        ylabel="Temperature (°C)",
    )
    ax.grid()
    ax.legend(frameon=False)
    save_svg(fig, CHARTS_DIR / "extrapolation.svg")
    manifest.append({
        "key": "extrapolation",
        "path": "assets/charts/extrapolation.svg",
        "title": f"Temperature outlook through {horizon_year}",
        "description": (
            f"Sampled-location estimate and dashed linear extrapolation through "
            f"{horizon_year}; not validated beyond the last observation "
            f"({last_observed_year}); no uncertainty band."
            if national_ready
            else (
                f"Local observations and dashed linear extrapolation through "
                f"{horizon_year}; not validated beyond the last observation "
                f"({last_observed_year}); no uncertainty band."
            )
        ),
    })

    if national_ready:
        if boundary is None or regional_trends is None:
            raise ValueError(
                "National maps require the validated boundary and regional slopes"
            )
        manifest.extend(generate_regional_maps(boundary, regional_trends))

    return manifest
