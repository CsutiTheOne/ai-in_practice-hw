import logging
import pandas as pd
import json

from src.config import DATA_PROCESSED_DIR, GRID_TRENDS_OUTPUT
from src.load_data import (
    discover_csv_files,
    discover_hungary_boundary,
    load_local_files,
)
from src.preprocess import preprocess
from src.indicators import compute_and_persist_indicators
from src.config import WEIGHTS_OUTPUT
from src.config import TRENDS_OUTPUT
from src.statistics import compute_statistics
from src.extrapolation import extrapolate_temperature
from src.visualization import generate_charts
from src.geography import load_hungary_boundary
from src.export import export_results


logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")


def main() -> int:
    csv_paths = discover_csv_files()
    boundary_paths = discover_hungary_boundary()
    if not csv_paths:
        logging.error("No local climate CSV found under data/raw/")
        return 1

    logging.info("Loading %d local climate CSV file(s)", len(csv_paths))
    try:
        frame, inventory = load_local_files(csv_paths)
    except ValueError as exc:
        logging.error("Data loading failed: %s", exc)
        return 1

    readiness = preprocess(frame, inventory, boundary_paths)
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    weights = pd.read_csv(WEIGHTS_OUTPUT)
    national, grid, _ = compute_and_persist_indicators(frame, weights, readiness)
    compute_statistics(national, grid, readiness["national_stage_ready"])
    model = extrapolate_temperature(national, readiness["national_stage_ready"])
    trends = json.loads(TRENDS_OUTPUT.read_text(encoding="utf-8"))
    boundary = (
        load_hungary_boundary(boundary_paths[0])
        if readiness["national_stage_ready"]
        else None
    )
    regional_trends = (
        pd.read_csv(GRID_TRENDS_OUTPUT)
        if readiness["national_stage_ready"]
        else None
    )
    manifest = generate_charts(
        national,
        grid,
        model,
        trends,
        boundary=boundary,
        regional_trends=regional_trends,
    )
    export_results(national, grid, manifest)
    logging.info(
        "Processed %d distinct location(s); national readiness=%s",
        readiness["available_distinct_locations"],
        readiness["national_stage_ready"],
    )
    if readiness["national_stage_ready"]:
        logging.info(
            "National sampled analysis ready: %d in-country lattice locations",
            readiness["available_distinct_locations"],
        )
    else:
        logging.warning(
            "National analysis remains blocked: %s",
            readiness["missing_inputs"],
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
