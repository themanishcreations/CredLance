from __future__ import annotations

import os
from pathlib import Path

from kaggle.api.kaggle_api_extended import KaggleApi


ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
DATASETS = [
    "shaistashahid/freelancer-income-vs-skills",
    "mohankrishnathalla/global-ai-and-data-jobs-salary-dataset",
    "msjahid/global-ai-ml-and-data-science-salaries",
]


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if not os.getenv("KAGGLE_USERNAME") or not os.getenv("KAGGLE_KEY"):
        print("Kaggle credentials missing. Set KAGGLE_USERNAME and KAGGLE_KEY to download datasets.")
        print(f"Training can still run with bootstrap seed data. Raw directory: {RAW_DIR}")
        return
    api = KaggleApi()
    api.authenticate()
    for dataset in DATASETS:
        target = RAW_DIR / dataset.split("/")[-1]
        target.mkdir(parents=True, exist_ok=True)
        print(f"Downloading {dataset} -> {target}")
        api.dataset_download_files(dataset, path=str(target), unzip=True)


if __name__ == "__main__":
    main()
