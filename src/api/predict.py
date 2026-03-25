from pathlib import Path
import joblib
import pandas as pd

from src.features.tokenizer import kmer_tokenizer


MODEL_PATH = Path("models/model.joblib")
PFAM_NAMES_PATH = Path("data/processed/pfam_names.csv")
ALLOWED_AMINO_ACIDS = set("ACDEFGHIKLMNPQRSTVWY")

_model = None
_pfam_names = None


def get_model():
    global _model
    if _model is None:
        _model = joblib.load(MODEL_PATH)
    return _model


def get_pfam_names():
    global _pfam_names
    if _pfam_names is None:
        df = pd.read_csv(PFAM_NAMES_PATH)
        _pfam_names = dict(zip(df["pfam_id"], df["family_name"]))
    return _pfam_names


def validate_sequence(sequence: str) -> str:
    sequence = sequence.strip().upper()

    if not sequence:
        raise ValueError("Sequence is empty")

    if len(sequence) < 30:
        raise ValueError("Sequence is too short")

    if len(sequence) > 1024:
        raise ValueError("Sequence is too long")

    invalid_chars = set(sequence) - ALLOWED_AMINO_ACIDS
    if invalid_chars:
        raise ValueError(f"Invalid amino acids: {''.join(sorted(invalid_chars))}")

    return sequence


def predict_sequence(sequence: str) -> dict:
    model = get_model()
    pfam_names = get_pfam_names()

    sequence = validate_sequence(sequence)

    predicted_label = model.predict([sequence])[0]

    probabilities = model.predict_proba([sequence])[0]
    classes = model.classes_

    top_indices = probabilities.argsort()[::-1][:3]
    top_k = [
        {
            "label": classes[i],
            "family_name": pfam_names.get(classes[i], "unknown"),
            "score": float(probabilities[i]),
        }
        for i in top_indices
    ]

    return {
        "sequence_length": len(sequence),
        "predicted_label": predicted_label,
        "predicted_family_name": pfam_names.get(predicted_label, "unknown"),
        "top_k": top_k,
    }
