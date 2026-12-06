from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW_DIR = REPOSITORY_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = REPOSITORY_ROOT / "data" / "processed"
DAILY_OUTPUT = DATA_PROCESSED_DIR / "daily.csv"
LOCATION_INVENTORY_OUTPUT = DATA_PROCESSED_DIR / "location_inventory.json"
WEIGHTS_OUTPUT = DATA_PROCESSED_DIR / "sample_weights.csv"
READINESS_OUTPUT = DATA_PROCESSED_DIR / "readiness.json"
NATIONAL_INDICATORS_OUTPUT = DATA_PROCESSED_DIR / "national.csv"
GRID_INDICATORS_OUTPUT = DATA_PROCESSED_DIR / "grid_indicators.csv"
INDICATOR_COVERAGE_OUTPUT = DATA_PROCESSED_DIR / "indicator_coverage.json"
TRENDS_OUTPUT = DATA_PROCESSED_DIR / "trends.json"
GRID_TRENDS_OUTPUT = DATA_PROCESSED_DIR / "grid_trends.csv"
MOVING_AVERAGES_OUTPUT = DATA_PROCESSED_DIR / "moving_averages.csv"
MODEL_OUTPUT = DATA_PROCESSED_DIR / "model.json"
CHARTS_DIR = REPOSITORY_ROOT / "docs" / "assets" / "charts"
MAPS_DIR = REPOSITORY_ROOT / "docs" / "assets" / "maps"
PUBLIC_DATA_OUTPUT = REPOSITORY_ROOT / "docs" / "assets" / "data" / "results.json"

STUDY_START = "1956-01-01"
STUDY_END = "2025-12-31"
STUDY_START_YEAR = 1956
STUDY_END_YEAR = 2025
MODEL_HORIZON_YEAR = 2050
EXPECTED_DAYS = 25568

SOURCE_URL = "https://open-meteo.com/en/docs/historical-weather-api"
MODEL = "era5"
TIMEZONE = "GMT"
CELL_SELECTION = "nearest"
ELEVATION = "nan"
FORMAT = "csv"
PROVISIONAL_TARGET_ANCHOR = (47.5, 19.0)
SAMPLE_GRID_SPACING_DEGREES = 1.0
MIN_TARGET_LOCATIONS = 11
MAX_TARGET_LOCATIONS = 15
VARIABLE_MAP = {
    "temperature_2m_mean": "tmean_c",
    "temperature_2m_max": "tmax_c",
    "precipitation_sum": "precip_mm",
}

