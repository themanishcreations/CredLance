from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBRegressor


ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
ARTIFACT_DIR = ROOT.parent / "backend" / "app" / "ml" / "artifacts"
MODEL_PATH = ARTIFACT_DIR / "pricing_ensemble.joblib"
METRICS_PATH = ARTIFACT_DIR / "pricing_ensemble_metrics.json"
MAX_TRAINING_ROWS = 30000


def bootstrap_rows() -> list[dict]:
    countries = {
        "India": 0.55,
        "United States": 1.35,
        "United Kingdom": 1.15,
        "Canada": 1.05,
        "Australia": 1.1,
        "Singapore": 1.08,
        "UAE": 0.98,
        "Germany": 1.05,
        "Brazil": 0.68,
        "Philippines": 0.48,
    }
    roles = {
        "AI web platform python fastapi react machine learning": 72,
        "full stack web app react next.js node postgresql": 52,
        "mobile app flutter react native firebase": 48,
        "brand identity ui ux figma design system": 38,
        "data engineering python sql airflow cloud": 66,
        "devops kubernetes aws docker ci cd": 70,
        "wordpress ecommerce shopify landing page": 30,
    }
    rows: list[dict] = []
    for country, market in countries.items():
        for text, base in roles.items():
            for years in [1, 2, 4, 6, 9, 12]:
                experience_multiplier = 0.72 + min(years, 12) * 0.075
                hourly = max(8, base * market * experience_multiplier)
                rows.append(
                    {
                        "country": country,
                        "project_text": text,
                        "experience_years": years,
                        "hourly_rate_usd": round(hourly, 2),
                        "expected_rate_usd": round(hourly * np.random.default_rng(years).uniform(0.75, 1.35), 2),
                    }
                )
    return rows


def first_existing(columns: list[str], candidates: list[str]) -> str | None:
    lowered = {column.lower().strip(): column for column in columns}
    for candidate in candidates:
        if candidate.lower() in lowered:
            return lowered[candidate.lower()]
    return None


def normalize_csv(path: Path) -> pd.DataFrame | None:
    try:
        frame = pd.read_csv(path)
    except Exception:
        return None
    columns = list(frame.columns)
    rate_col = first_existing(columns, ["hourly_rate", "hourly rate", "hourly_rate_usd", "rate", "salary_in_usd", "salary_usd", "annual_income", "annual_income_usd"])
    country_col = first_existing(columns, ["country", "employee_residence", "company_location", "region"])
    exp_col = first_existing(columns, ["years_experience", "years of experience", "experience_years", "experience", "experience_level"])
    skill_col = first_existing(columns, ["skills", "primary_skill", "primary_skills", "primary skills", "required_skills", "job_title", "job_role", "role", "category", "job_category"])
    if not rate_col or not country_col or not exp_col or not skill_col:
        return None
    result = pd.DataFrame()
    result["country"] = frame[country_col].fillna("Unknown").astype(str)
    text_columns = [column for column in ["category", "primary_skills", "job_role", "ai_specialization", "job_title", skill_col] if column in frame.columns]
    result["project_text"] = frame[text_columns].fillna("").astype(str).agg(" ".join, axis=1)
    result["experience_years"] = frame[exp_col].map(experience_to_years)
    rates = pd.to_numeric(frame[rate_col].astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce")
    if "annual" in rate_col.lower() or "salary" in rate_col.lower():
        rates = rates / 2080
    result["hourly_rate_usd"] = rates
    result["expected_rate_usd"] = result["hourly_rate_usd"]
    result = result.dropna()
    return result[(result["hourly_rate_usd"] >= 3) & (result["hourly_rate_usd"] <= 300)]


def experience_to_years(value: object) -> float:
    if pd.isna(value):
        return 3.0
    text = str(value).lower()
    if text in {"en", "entry", "entry-level", "junior"}:
        return 1.0
    if text in {"mi", "mid", "mid-level", "intermediate"}:
        return 4.0
    if text in {"se", "senior", "senior-level", "expert"}:
        return 8.0
    if text in {"ex", "executive", "lead", "director"}:
        return 12.0
    numbers = pd.Series(text).str.extract(r"(\d+(?:\.\d+)?)")[0]
    return float(numbers.iloc[0]) if not pd.isna(numbers.iloc[0]) else 3.0


def load_training_data() -> pd.DataFrame:
    frames: list[pd.DataFrame] = []
    for path in RAW_DIR.rglob("*.csv"):
        normalized = normalize_csv(path)
        if normalized is not None and not normalized.empty:
            frames.append(normalized)
    if not frames:
        frames.append(pd.DataFrame(bootstrap_rows()))
    data = pd.concat(frames, ignore_index=True)
    data["country"] = data["country"].astype(str).str.strip().replace("", "Unknown")
    data["project_text"] = data["project_text"].astype(str).str.lower()
    data["experience_years"] = pd.to_numeric(data["experience_years"], errors="coerce").fillna(3).clip(0, 20)
    data["hourly_rate_usd"] = pd.to_numeric(data["hourly_rate_usd"], errors="coerce")
    data["expected_rate_usd"] = pd.to_numeric(data["expected_rate_usd"], errors="coerce").fillna(data["hourly_rate_usd"])
    data = data.dropna(subset=["hourly_rate_usd"])
    data = data[(data["hourly_rate_usd"] >= 3) & (data["hourly_rate_usd"] <= 300)]
    if len(data) > MAX_TRAINING_ROWS:
        data = data.sample(n=MAX_TRAINING_ROWS, random_state=42)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    data.to_csv(PROCESSED_DIR / "pricing_training.csv", index=False)
    return data


def make_status(data: pd.DataFrame) -> pd.Series:
    ratio = data["expected_rate_usd"] / data["hourly_rate_usd"]
    return pd.cut(ratio, bins=[0, 0.82, 1.22, 10], labels=["Underpriced", "Fairly Priced", "Overpriced"]).astype(str)


def build_preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            ("text", TfidfVectorizer(max_features=600, ngram_range=(1, 2)), "project_text"),
            ("country", OneHotEncoder(handle_unknown="ignore"), ["country"]),
            ("numeric", StandardScaler(), ["experience_years"]),
        ]
    )


def main() -> None:
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    data = load_training_data()
    features = data[["country", "project_text", "experience_years"]]
    target = data["hourly_rate_usd"]
    x_train, x_test, y_train, y_test = train_test_split(features, target, test_size=0.2, random_state=42)
    preprocessor = build_preprocessor()
    x_train_features = preprocessor.fit_transform(x_train)
    x_test_features = preprocessor.transform(x_test)
    all_features = preprocessor.transform(features)
    price_models = [
        XGBRegressor(n_estimators=90, max_depth=4, learning_rate=0.07, subsample=0.9, random_state=42, n_jobs=2),
        RandomForestRegressor(n_estimators=80, min_samples_leaf=3, random_state=42, n_jobs=2),
        Ridge(alpha=1.0),
    ]
    for model in price_models:
        model.fit(x_train_features, y_train)
    predictions = np.mean([model.predict(x_test_features) for model in price_models], axis=0)
    mae = float(mean_absolute_error(y_test, predictions))
    r2 = float(r2_score(y_test, predictions))
    status_model = RandomForestClassifier(n_estimators=120, min_samples_leaf=2, random_state=42)
    status_model.fit(all_features, make_status(data))
    confidence = max(0.45, min(0.92, 1 - (mae / max(float(target.median()), 1))))
    artifact = {
        "model_version": f"pricing-ensemble-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M')}",
        "preprocessor": preprocessor,
        "price_models": price_models,
        "status_model": status_model,
        "metrics": {"mae": mae, "r2": r2, "confidence": confidence, "rows": int(len(data))},
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }
    joblib.dump(artifact, MODEL_PATH)
    METRICS_PATH.write_text(json.dumps(artifact["metrics"], indent=2), encoding="utf-8")
    print(f"Saved {MODEL_PATH}")
    print(json.dumps(artifact["metrics"], indent=2))


if __name__ == "__main__":
    main()
