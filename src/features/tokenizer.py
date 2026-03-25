def kmer_tokenizer(sequence: str, k: int = 3) -> list[str]:
    sequence = sequence.strip().upper()
    if len(sequence) < k:
        return [sequence]
    return [sequence[i:i + k] for i in range(len(sequence) - k + 1)]