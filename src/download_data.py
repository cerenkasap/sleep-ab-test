import opendatasets as od
import shutil
import os
from config import (
    DATASET_URL,
    KAGGLE_CSV_PATH,
    RAW_CSV_PATH,
    KAGGLE_FOLDER_PATH,
)

try:
    # Download the dataset from Kaggle
    print("Downloading dataset...")
    od.download(DATASET_URL, data_dir="data", force=True)

    # Check if the file exists
    if not os.path.exists(KAGGLE_CSV_PATH):
        raise FileNotFoundError(f"Downloaded file not found at {KAGGLE_CSV_PATH}")

    # Move and rename CSV file
    shutil.move(KAGGLE_CSV_PATH, RAW_CSV_PATH)
    print(f"Dataset moved to: {RAW_CSV_PATH}")

    # Remove original Kaggle folder
    shutil.rmtree(KAGGLE_FOLDER_PATH, ignore_errors=True)
    print("Cleaned up Kaggle folder")

except Exception as e:
    print(f"Error: {e}")
