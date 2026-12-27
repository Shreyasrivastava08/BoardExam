"""Cloud-runnable fine-tuning script for BERT syllabus unit tagger."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List


def load_jsonl(path: Path) -> List[Dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def train_bert_tagger(
    data_path: Path,
    output_dir: Path,
    base_model: str = "bert-base-multilingual-cased",
    epochs: int = 3,
) -> Path:
    """Fine-tune a sequence classifier on JSONL rows with {'text', 'label'}."""
    from transformers import AutoModelForSequenceClassification, AutoTokenizer, Trainer, TrainingArguments

    rows = load_jsonl(data_path)
    labels = sorted({r["label"] for r in rows})
    label2id = {lbl: idx for idx, lbl in enumerate(labels)}
    tokenizer = AutoTokenizer.from_pretrained(base_model)
    encodings = tokenizer([r["text"] for r in rows], truncation=True, padding=True, max_length=256)
    dataset = [
        {**{k: v[i] for k, v in encodings.items()}, "labels": label2id[rows[i]["label"]]}
        for i in range(len(rows))
    ]
    model = AutoModelForSequenceClassification.from_pretrained(
        base_model, num_labels=len(labels), id2label={v: k for k, v in label2id.items()}, label2id=label2id
    )
    args = TrainingArguments(output_dir=str(output_dir), num_train_epochs=epochs, per_device_train_batch_size=8)
    Trainer(model=model, args=args, train_dataset=dataset).train()
    model.save_pretrained(str(output_dir))
    tokenizer.save_pretrained(str(output_dir))
    return output_dir


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--model", default="bert-base-multilingual-cased")
    p.add_argument("--epochs", type=int, default=3)
    args = p.parse_args()
    train_bert_tagger(args.data, args.output, base_model=args.model, epochs=args.epochs)


if __name__ == "__main__":
    main()
