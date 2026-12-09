"""
PyTorch text classifier pipeline & 100-message sanity check (NM Owner).
Classic step-by-step script style without lambda functions.
"""
import argparse
import json
import random
import re
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset

ROOT = Path(__file__).resolve().parent.parent
QUEUES = ["FRAUD", "CARDS", "CHARGES", "TRANSFERS", "TOPUPS", "ACCOUNT", "CASH"]

QUEUE_TO_IDX = {}
for idx, q in enumerate(QUEUES):
    QUEUE_TO_IDX[q] = idx

SEED = 42
MAX_VOCAB = 8000
MAX_LEN = 48
EMBED_DIM = 64
SANITY_EPOCHS = 30


def set_seed(seed=SEED):
    """Fix Python, NumPy, and PyTorch random seeds."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def tokenize(text):
    """Split text into lowercase alphanumeric tokens."""
    return re.findall(r"[a-z0-9]+", str(text).lower())


def build_vocab(texts, max_vocab, min_freq):
    """Build word -> index dictionary with <PAD>=0 and <UNK>=1."""
    counts = Counter()
    for text in texts:
        tokens = tokenize(text)
        counts.update(tokens)

    vocab = {"<PAD>": 0, "<UNK>": 1}
    for tok, freq in counts.most_common(max_vocab - 2):
        if freq < min_freq:
            break
        vocab[tok] = len(vocab)
    return vocab


def encode_text(text, vocab, max_len):
    """Convert text string into a fixed-length list of integer IDs."""
    tokens = tokenize(text)[:max_len]
    ids = []
    for tok in tokens:
        if tok in vocab:
            ids.append(vocab[tok])
        else:
            ids.append(1)  # <UNK>
    while len(ids) < max_len:
        ids.append(0)  # <PAD>
    return ids


class TriageDataset(Dataset):
    """Simple PyTorch Dataset holding encoded texts and integer labels."""

    def __init__(self, texts, labels, vocab, max_len):
        encoded_rows = []
        for t in texts:
            encoded_rows.append(encode_text(t, vocab, max_len))
        self.x = torch.tensor(encoded_rows, dtype=torch.long)
        self.y = torch.tensor(labels, dtype=torch.long)

    def __len__(self):
        return len(self.y)

    def __getitem__(self, idx):
        return self.x[idx], self.y[idx]


class MeanPoolClassifier(nn.Module):
    """Embedding layer + masked average pooling + linear layer."""

    def __init__(self, vocab_size, embed_dim, num_classes):
        super(MeanPoolClassifier, self).__init__()
        self.emb = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        self.head = nn.Linear(embed_dim, num_classes)

    def forward(self, x):
        mask = (x != 0).unsqueeze(-1).float()
        emb = self.emb(x) * mask
        summed = emb.sum(dim=1)
        counts = mask.sum(dim=1).clamp(min=1.0)
        pooled = summed / counts
        return self.head(pooled)


def run_sanity_check(train_csv):
    """Overfit 100 in-scope messages to verify the PyTorch loop works."""
    set_seed(SEED)
    df = pd.read_csv(train_csv)
    in_scope = df[df["queue"].isin(QUEUE_TO_IDX)].sample(n=100, random_state=SEED)

    texts = in_scope["text"].tolist()
    labels = []
    for q in in_scope["queue"]:
        labels.append(QUEUE_TO_IDX[q])

    vocab = build_vocab(texts, max_vocab=MAX_VOCAB, min_freq=1)
    dataset = TriageDataset(texts, labels, vocab, MAX_LEN)
    loader = DataLoader(dataset, batch_size=16, shuffle=True)

    model = MeanPoolClassifier(len(vocab), EMBED_DIM, len(QUEUES))
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    loss_fn = nn.CrossEntropyLoss()

    for epoch in range(1, SANITY_EPOCHS + 1):
        model.train()
        total_loss = 0.0
        correct = 0
        for batch_x, batch_y in loader:
            optimizer.zero_grad()
            logits = model(batch_x)
            loss = loss_fn(logits, batch_y)
            loss.backward()
            optimizer.step()

            total_loss += loss.item() * len(batch_y)
            preds = logits.argmax(dim=1)
            correct += int((preds == batch_y).sum())

        if epoch in (1, 10, 20, SANITY_EPOCHS):
            avg_loss = total_loss / float(len(dataset))
            acc = correct / float(len(dataset))
            print("Epoch %02d | loss=%.4f | acc=%.3f" % (epoch, avg_loss, acc))

    vocab_out = ROOT / "models" / "vocab_sanity.json"
    vocab_out.parent.mkdir(parents=True, exist_ok=True)
    with open(vocab_out, "w", encoding="utf-8") as f:
        json.dump(vocab, f, indent=2)
    print("Sanity check complete (vocab size=%d)." % len(vocab))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", type=Path, default=ROOT / "data" / "splits" / "train.csv")
    parser.add_argument("--sanity-check", action="store_true", help="Overfit 100 messages")
    args = parser.parse_args()
    run_sanity_check(args.train)
