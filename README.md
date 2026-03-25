# Protein Function Predictor

## Short description

Machine learning service that predicts a Pfam protein family from an
amino acid sequence.

------------------------------------------------------------------------

## Detailed description

This project is an end‑to‑end machine learning pipeline for biological
sequence classification.

It downloads biological data, builds a dataset, trains a model,
evaluates it, and exposes the model through a REST API.

Goal:

sequence → Pfam protein family

Pipeline:

raw data → dataset → split → train → evaluate → API

------------------------------------------------------------------------

# Project workflow

## Short

raw data → dataset → split → train → evaluate → API

## Detailed

1.  Raw data from UniProt and Pfam
2.  Dataset generation
3.  Train / validation / test split
4.  Model training
5.  Evaluation
6.  REST API inference

------------------------------------------------------------------------

# Directory structure

## Short

data/ -- datasets\
models/ -- trained model artifacts\
src/ -- project source code

## Detailed

data/raw -- downloaded biological datasets\
data/processed -- cleaned ML datasets

models -- trained models and metrics

src/data -- dataset building scripts\
src/features -- feature extraction logic\
src/models -- training and evaluation code\
src/api -- prediction API

------------------------------------------------------------------------

# Files

## Short

build_dataset.py -- build dataset\
split_dataset.py -- split dataset\
train_model.py -- train model\
evaluate_model.py -- evaluate model\
predict.py -- inference logic\
server.py -- API server

------------------------------------------------------------------------

## Detailed

### build_dataset.py

Parses UniProt sequences and Pfam annotations and builds the ML dataset.

Output: data/processed/dataset.csv

Fields: protein_id sequence label length

------------------------------------------------------------------------

### split_dataset.py

Splits dataset into:

train.csv val.csv test.csv

Split ratio: 80 / 10 / 10

------------------------------------------------------------------------

### train_model.py

Trains the classifier.

Pipeline:

sequence → k‑mer tokenizer → TF‑IDF vectorizer → Logistic Regression

Outputs:

models/model.joblib models/metrics.json

------------------------------------------------------------------------

### evaluate_model.py

Loads the trained model and evaluates it on test.csv.

Output: models/test_metrics.json

------------------------------------------------------------------------

### tokenizer.py

Contains the k‑mer tokenizer used by the model.

Example:

MAFSAED → MAF, AFS, FSA, SAE, AED

------------------------------------------------------------------------

### predict.py

Loads the trained model and generates predictions for a sequence.

Returns:

predicted_label\
top_k predictions

------------------------------------------------------------------------

### server.py

FastAPI server exposing:

GET /health\
POST /predict

------------------------------------------------------------------------

# Running the project

## Short

./build_dataset.sh\
./split_dataset.sh\
./train_model.sh\
./evaluate_model.sh\
./run_api.sh

------------------------------------------------------------------------

## Detailed

Build dataset: ./build_dataset.sh

Split dataset: ./split_dataset.sh

Train model: ./train_model.sh

Evaluate model: ./evaluate_model.sh

Start API: ./run_api.sh

------------------------------------------------------------------------

# API example

Request:

{ "sequence":
"MAAVCDICGKGPGFGKSVSHSHRRTSRRWDPNVQTVHMVTRPGGNKQQLKVCTSCIKAGKVTRG" }

Response:

{ "sequence_length": 64, "predicted_label": "PF00830", "top_k": \[ {
"label": "PF00830", "score": 0.66 } \] }

------------------------------------------------------------------------

# Summary

Short: Predict Pfam protein families from amino acid sequences.

Detailed: This repository implements a complete ML pipeline and API for
protein family prediction.
