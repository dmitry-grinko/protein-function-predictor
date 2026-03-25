from pathlib import Path
import json
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report
from src.features.tokenizer import kmer_tokenizer


TEST_PATH = Path("data/processed/test.csv")
MODEL_PATH = Path("models/model.joblib")
OUTPUT_PATH = Path("models/test_metrics.json")


def main() -> None:
    test_df = pd.read_csv(TEST_PATH)

    model = joblib.load(MODEL_PATH)

    X_test = test_df["sequence"]
    y_test = test_df["label"]

    y_pred = model.predict(X_test)

    test_accuracy = accuracy_score(y_test, y_pred)

    print(f"Test accuracy: {test_accuracy:.4f}")
    print()
    print(classification_report(y_test, y_pred, zero_division=0))

    metrics = {
        "test_accuracy": test_accuracy,
        "test_size": len(test_df),
        "num_classes": int(test_df["label"].nunique()),
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_PATH.open("w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print(f"Saved test metrics to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
