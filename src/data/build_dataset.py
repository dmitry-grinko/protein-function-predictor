from collections import defaultdict, Counter
from pathlib import Path
import pandas as pd
from Bio import SeqIO


FASTA_PATH = Path("data/raw/uniprot_sprot.fasta")
PFAM_PATH = Path("data/raw/Pfam-A.regions.tsv")
OUTPUT_PATH = Path("data/processed/dataset.csv")


def parse_uniprot_fasta(fasta_path: Path) -> dict[str, str]:
    protein_sequences: dict[str, str] = {}

    for record in SeqIO.parse(str(fasta_path), "fasta"):
        # Example header:
        # sp|Q6GZX4|001R_FRG3G Putative transcription factor...
        parts = record.id.split("|")

        if len(parts) < 2:
            continue

        protein_id = parts[1].strip()
        sequence = str(record.seq).strip().upper()

        if not protein_id or not sequence:
            continue

        protein_sequences[protein_id] = sequence

    return protein_sequences


def parse_pfam_regions(pfam_path: Path) -> dict[str, list[str]]:
    """
    Build mapping:
        protein_id -> list of pfam families

    Pfam-A.regions.tsv usually contains tab-separated columns.
    The exact number of columns can vary by release, so we only extract:
    - protein accession
    - Pfam accession

    We skip comment/header lines.
    """
    protein_to_families: dict[str, list[str]] = defaultdict(list)

    with pfam_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            parts = line.split("\t")

            # Defensive parsing: need at least a few columns
            if len(parts) < 5:
                continue

            # In Pfam regions files, the first columns are typically:
            # protein accession, sequence accession, alignment start, alignment end, hmm accession ...
            # But formats vary. We need to identify protein accession and pfam accession robustly.
            #
            # Common practical assumption for Pfam-A.regions.tsv:
            # parts[0] = uniprot accession / protein accession
            # one of later columns contains PFxxxxx
            protein_id = parts[0].strip()

            pfam_family = None
            for value in parts:
                value = value.strip()
                if value.startswith("PF"):
                    pfam_family = value
                    break

            if not protein_id or not pfam_family:
                continue

            protein_to_families[protein_id].append(pfam_family)

    return protein_to_families


def build_dataset(
    protein_sequences: dict[str, str],
    protein_to_families: dict[str, list[str]],
) -> pd.DataFrame:
    rows = []

    for protein_id, sequence in protein_sequences.items():
        families = protein_to_families.get(protein_id)
        if not families:
            continue

        unique_families = sorted(set(families))

        # MVP rule:
        # keep only proteins mapped to exactly one family
        if len(unique_families) != 1:
            continue

        rows.append(
            {
                "protein_id": protein_id,
                "sequence": sequence,
                "label": unique_families[0],
                "length": len(sequence),
            }
        )

    df = pd.DataFrame(rows)

    if df.empty:
        raise ValueError("Dataset is empty. Check input files and parsing logic.")

    # Basic cleanup
    df = df.drop_duplicates(subset=["protein_id"])
    df = df.drop_duplicates(subset=["sequence", "label"])

    # Keep only standard amino acids
    allowed = set("ACDEFGHIKLMNPQRSTVWY")
    df = df[df["sequence"].apply(lambda s: set(s).issubset(allowed))]

    # Basic length filter for MVP
    df = df[(df["length"] >= 30) & (df["length"] <= 1024)]

    return df.reset_index(drop=True)


def keep_top_families(df: pd.DataFrame, top_n: int = 100) -> pd.DataFrame:
    counts = df["label"].value_counts()
    top_labels = counts.head(top_n).index
    df = df[df["label"].isin(top_labels)].copy()
    return df.reset_index(drop=True)


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    print("Parsing UniProt FASTA...")
    protein_sequences = parse_uniprot_fasta(FASTA_PATH)
    print(f"Loaded sequences: {len(protein_sequences):,}")

    print("Parsing Pfam regions...")
    protein_to_families = parse_pfam_regions(PFAM_PATH)
    print(f"Loaded Pfam mappings: {len(protein_to_families):,}")

    print("Building dataset...")
    df = build_dataset(protein_sequences, protein_to_families)
    print(f"Dataset after basic filtering: {len(df):,}")

    print("Keeping top families...")
    df = keep_top_families(df, top_n=100)
    print(f"Dataset after top-family filter: {len(df):,}")

    print("Class distribution preview:")
    print(df["label"].value_counts().head(10))

    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Saved dataset to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
