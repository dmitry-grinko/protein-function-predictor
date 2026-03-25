# train_model.py

## Purpose
Train a machine learning model that predicts a protein family from an amino acid sequence.

## Input
data/processed/train.csv
data/processed/val.csv

Fields:
protein_id
sequence
label
length

Model uses:
sequence → input
label → target

## Process
1. Load train.csv
2. Load val.csv
3. Convert sequences into k-mers
4. Convert k-mers to numeric features using TF-IDF
5. Train Logistic Regression classifier
6. Evaluate on validation set
7. Save trained model

## Feature extraction
Sequence is split into k-mers (k=3).

Example:
MAFSAED → MAF, AFS, FSA, SAE, AED

These tokens are vectorized using TF-IDF.

## Model

sequence
→ k-mer tokenizer
→ TF-IDF vectorizer
→ Logistic Regression

## Output
models/model.joblib
models/metrics.json

model.joblib contains the trained model.

metrics.json contains:
validation_accuracy
train_size
val_size
num_classes

## Result
sequence → predicted Pfam family