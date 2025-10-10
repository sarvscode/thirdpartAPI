import os
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

DATA_PATH = os.environ.get("DATA_PATH", "/workspace/ai-service/data/sample.csv")
MODEL_DIR = Path(os.environ.get("MODEL_DIR", "/workspace/ai-service/models"))
MODEL_DIR.mkdir(parents=True, exist_ok=True)
MODEL_PATH = MODEL_DIR / "model.joblib"
METRICS_PATH = MODEL_DIR / "metrics.json"


def load_dataset(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    # Basic validation
    required = [
        "attendance_rate",
        "avg_grade",
        "late_assignments",
        "course_load",
        "extracurricular_hours",
        "label",
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    return df


def build_pipeline(numeric_features):
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeric_features),
        ]
    )
    clf = LogisticRegression(max_iter=1000)
    pipeline = Pipeline(steps=[("pre", preprocessor), ("clf", clf)])
    return pipeline


def train(csv_path: str):
    df = load_dataset(csv_path)
    feature_cols = [
        "attendance_rate",
        "avg_grade",
        "late_assignments",
        "course_load",
        "extracurricular_hours",
    ]
    X = df[feature_cols]
    y = df["label"].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pipeline = build_pipeline(feature_cols)
    pipeline.fit(X_train, y_train)

    # Evaluate
    y_proba = pipeline.predict_proba(X_test)[:, 1]
    y_pred = (y_proba >= 0.5).astype(int)
    metrics = {
        "roc_auc": float(roc_auc_score(y_test, y_proba)),
        "f1": float(f1_score(y_test, y_pred)),
        "n_test": int(len(y_test)),
    }

    joblib.dump(pipeline, MODEL_PATH)
    with open(METRICS_PATH, "w") as f:
        json.dump(metrics, f, indent=2)

    print(json.dumps({"model_path": str(MODEL_PATH), "metrics": metrics}, indent=2))


if __name__ == "__main__":
    train(DATA_PATH)
