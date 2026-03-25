# build_dataset.py

This document explains what `src/data/build_dataset.py` does and why we need it.

## Purpose

The goal of the script is to build a clean training dataset for machine learning.

We start with two raw data sources:

1. `data/raw/uniprot_sprot.fasta`
2. `data/raw/Pfam-A.regions.tsv`

The script combines them into one processed dataset:

`data/processed/dataset.csv`

The final dataset has this structure:

```csv
protein_id,sequence,label,length
Q6GZX4,MAFSAEDVLKEYDRRRRMEALLLSLYYPNDRK...,PF14111,256
```

Where:

- `protein_id` is the UniProt accession
- `sequence` is the amino acid sequence
- `label` is the Pfam family
- `length` is the sequence length

---

## Why this script exists

Raw biological data is not immediately ready for ML training.

We have:

- protein sequences in UniProt
- protein family annotations in Pfam

But the model needs:

```text
sequence -> label
```

So the script builds that mapping.

---

## Input files

### 1. UniProt FASTA

File:

`data/raw/uniprot_sprot.fasta`

This file contains protein records in FASTA format.

Example:

```text
>sp|Q6GZX4|001R_FRG3G Putative transcription factor 001R ...
MAFSAEDVLKEYDRRRRMEALLLSLYYPNDRKLLDYKEWSPPRVQVECPK...
```

What we extract from it:

- `protein_id = Q6GZX4`
- `sequence = MAFSAEDVLKEYDRRRRMEALLLSLYYPNDRKLLDYK...`

This gives us:

```text
protein_id -> sequence
```

---

### 2. Pfam regions TSV

File:

`data/raw/Pfam-A.regions.tsv`

This file contains Pfam annotations for proteins.

Important columns:

- `pfamseq_acc` = protein accession
- `pfamA_acc` = Pfam family accession

Example:

```text
A0A9Q0FGN1 ... PF14111 ...
```

What we extract from it:

- `protein_id = A0A9Q0FGN1`
- `label = PF14111`

This gives us:

```text
protein_id -> Pfam family
```

---

## What the script does step by step

## Step 1: Parse UniProt FASTA

Function:

`parse_uniprot_fasta()`

What it does:

- reads the FASTA file
- extracts UniProt protein IDs
- extracts amino acid sequences
- stores them in a dictionary

Output:

```python
{
    "Q6GZX4": "MAFSAEDVLKEYDRRRRMEALLLSLYYPNDRK...",
    "Q6GZX3": "MSIIGATRLQNDKSDTYSAGPCYAGGCSAFTPR...",
}
```

This gives us fast lookup by protein ID.

---

## Step 2: Parse Pfam regions

Function:

`parse_pfam_regions()`

What it does:

- reads the TSV file line by line
- skips header and comment lines
- extracts the protein accession
- finds the Pfam family accession (`PFxxxxx`)
- stores the mapping in a dictionary

Output:

```python
{
    "A0A9Q0FGN1": ["PF14111"],
    "A0A9J5ZBM4": ["PF14111"],
}
```

A protein can appear more than once, because:

- one protein can match multiple Pfam domains
- one family can cover different regions of the same sequence

So the result is:

```text
protein_id -> list of families
```

---

## Step 3: Join UniProt and Pfam

Function:

`build_dataset()`

What it does:

- iterates over UniProt sequences
- checks whether the protein also exists in the Pfam mapping
- keeps only proteins that have Pfam labels
- keeps only proteins mapped to exactly one unique family

Why keep only one family for MVP:

- it makes the first ML version simpler
- it avoids multi-label or multi-domain ambiguity
- it gives us cleaner classification targets

At this stage each row becomes:

```text
protein_id, sequence, label, length
```

---

## Step 4: Clean the dataset

Still inside `build_dataset()` the script applies basic filters.

### Remove duplicate proteins

It drops duplicates by:

- `protein_id`
- `sequence + label`

This avoids repeated entries.

### Keep only standard amino acids

Allowed characters:

```text
ACDEFGHIKLMNPQRSTVWY
```

Rows containing other symbols are removed.

### Filter by length

Current limits:

- minimum length = 30
- maximum length = 1024

Why:

- very short sequences are often not useful for the task
- very long sequences make training harder
- this keeps the MVP manageable

---

## Step 5: Keep only the most common families

Function:

`keep_top_families()`

What it does:

- counts how many samples each Pfam family has
- keeps only the top `N` families
- current default is `top_n=100`

Why:

- Pfam contains many rare families
- class imbalance becomes severe if we keep everything
- training is easier and more stable on the most common families

This reduces the task to a practical first version:

```text
protein sequence -> one of top 100 Pfam families
```

---

## Step 6: Save the processed dataset

The script writes the final output to:

`data/processed/dataset.csv`

This file is the main training dataset for the next project stage.

---

## Expected output

The script prints progress messages like:

```text
Parsing UniProt FASTA...
Loaded sequences: 600,000

Parsing Pfam regions...
Loaded Pfam mappings: 8,000,000

Building dataset...
Dataset after basic filtering: 150,000

Keeping top families...
Dataset after top-family filter: 95,000

Saved dataset to: data/processed/dataset.csv
```

The exact numbers depend on the current data release.

---

## Why the script may take time

The slowest part is parsing:

`Pfam-A.regions.tsv`

Because it is very large and contains many rows.

Typical runtime:

- UniProt FASTA parsing: tens of seconds
- Pfam TSV parsing: a few minutes
- final dataset creation: tens of seconds

Total runtime is often:

```text
~3 to 10 minutes
```

depending on the machine.

---

## Limitations of the current MVP

This script is intentionally simplified.

### 1. Single-family only
Proteins with multiple Pfam families are skipped.

### 2. No biological similarity-aware split
The script builds the dataset, but does not yet create train/validation/test splits.

### 3. Top families only
Rare families are ignored in the first version.

### 4. No advanced validation
This is a practical MVP, not a final production pipeline.

---

## Why this is still useful

Even with these simplifications, the script gives us a strong starting point:

- real biological sequences
- real family labels
- a supervised learning dataset
- a clean pipeline from raw data to processed data

That is enough to build the first baseline model.

---

## Next step after this script

After `dataset.csv` is created, the next stage is:

```text
dataset.csv
-> train/validation/test split
-> baseline model training
-> evaluation
-> inference API
```

---

## Summary

`build_dataset.py` converts raw biological files into a machine learning dataset.

It does this by:

1. reading protein sequences from UniProt
2. reading family labels from Pfam
3. joining them by protein ID
4. filtering and cleaning the results
5. keeping the top families
6. saving a final CSV file for ML training

In short:

```text
raw biological data -> clean supervised dataset
```
