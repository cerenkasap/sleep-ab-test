from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RAW_CSV_PATH = (
    ROOT / "sleep-health-and-lifestyle-dataset" / "Sleep_health_and_lifestyle_dataset.csv"
)
RESULTS_DIR = ROOT / "results"
IMAGES_DIR = ROOT / "images"
