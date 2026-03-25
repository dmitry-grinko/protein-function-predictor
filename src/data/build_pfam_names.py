from pathlib import Path
import csv


INPUT_PATH = Path("data/raw/pfamA.txt")
OUTPUT_PATH = Path("data/processed/pfam_names.csv")


def main():
    rows = []

    with INPUT_PATH.open() as f:
        for line in f:
            parts = line.strip().split("\t")

            if len(parts) < 3:
                continue

            pfam_id = parts[0]
            family_name = parts[2]

            rows.append({
                "pfam_id": pfam_id,
                "family_name": family_name
            })

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_PATH.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["pfam_id", "family_name"])
        writer.writeheader()
        writer.writerows(rows)

    print("Saved", OUTPUT_PATH)


if __name__ == "__main__":
    main()
