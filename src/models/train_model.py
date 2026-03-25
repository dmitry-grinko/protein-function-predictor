from pathlib import Path
import json
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.pipeline import Pipeline
from src.features.tokenizer import kmer_tokenizer

TRAIN_PATH = Path("data/processed/train.csv")
VAL_PATH = Path("data/processed/val.csv")

MODEL_DIR = Path("models")
MODEL_PATH = MODEL_DIR / "model.joblib"
METRICS_PATH = MODEL_DIR / "metrics.json"


def main() -> None:
    train_df = pd.read_csv(TRAIN_PATH)
    val_df = pd.read_csv(VAL_PATH)

    X_train = train_df["sequence"]
    y_train = train_df["label"]

    X_val = val_df["sequence"]
    y_val = val_df["label"]

    model = Pipeline(
        steps=[
            (
                "tfidf",
                TfidfVectorizer(
                    analyzer=kmer_tokenizer,
                    lowercase=False,
                    min_df=2,
                ),
            ),
            (
                "clf",
                LogisticRegression(
                    max_iter=1000,
                    random_state=42,
                ),
            ),
        ]
    )

    model.fit(X_train, y_train)

    val_pred = model.predict(X_val)
    val_accuracy = accuracy_score(y_val, val_pred)

    print(f"Validation accuracy: {val_accuracy:.4f}")
    print()
    print(classification_report(y_val, val_pred, zero_division=0))

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    metrics = {
        "validation_accuracy": val_accuracy,
        "train_size": len(train_df),
        "val_size": len(val_df),
        "num_classes": int(train_df["label"].nunique()),
        "model_path": str(MODEL_PATH),
    }

    with METRICS_PATH.open("w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print(f"Saved model to: {MODEL_PATH}")
    print(f"Saved metrics to: {METRICS_PATH}")


if __name__ == "__main__":
    main()
