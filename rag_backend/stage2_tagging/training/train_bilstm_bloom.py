"""Cloud-runnable training script for the PyTorch BiLSTM Bloom's classifier."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch
import torch.nn as nn

from rag_backend.stage2_tagging.bloom_classifier import BLOOM_LEVELS, BiLSTMBloomClassifier


def _encode(text: str, max_len: int = 32) -> list[int]:
    tokens = [abs(hash(w)) % 1999 + 1 for w in text.lower().split()[:max_len]]
    return tokens + [0] * (max_len - len(tokens))


def train_bilstm(data_path: Path, output_path: Path, epochs: int = 5, lr: float = 1e-3) -> Path:
    rows = [json.loads(line) for line in data_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    label2id = {lvl: idx for idx, lvl in enumerate(BLOOM_LEVELS)}
    x = torch.tensor([_encode(r["text"]) for r in rows], dtype=torch.long)
    y = torch.tensor([label2id[r["bloom_level"]] for r in rows], dtype=torch.long)
    model = BiLSTMBloomClassifier()
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    loss_fn = nn.CrossEntropyLoss()
    model.train()
    for _ in range(epochs):
        opt.zero_grad()
        loss = loss_fn(model(x), y)
        loss.backward()
        opt.step()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), str(output_path))
    return output_path


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--epochs", type=int, default=5)
    args = p.parse_args()
    train_bilstm(args.data, args.output, epochs=args.epochs)


if __name__ == "__main__":
    main()
