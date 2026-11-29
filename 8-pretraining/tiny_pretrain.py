#!/usr/bin/env python3
"""Train a small causal decoder on a synthetic corpus. Run with PyTorch on CPU."""

import argparse
import math
import random
import re
from collections import Counter
from pathlib import Path
from tempfile import NamedTemporaryFile

import torch
from torch import nn
from torch.nn import functional as F

PAD, BOS, EOS = 256, 257, 258
FIRST_MERGE = 259
IGNORE = -100
BLOCK = 64
WIDTH = 64
HEADS = 4
LAYERS = 2
BATCH = 16


def make_corpus():
    names = ("Nora", "Mina", "Ivo", "Hana", "Lea", "Arun", "Emil", "Sora")
    places = ("harbor", "garden", "studio", "market", "library", "station")
    items = ("lantern", "map", "book", "basket", "notebook", "parcel", "letter", "bottle")
    groups = [
        (
            f"At dawn, {name} went to the {place}. {name} carried a {item}.",
            f"At dusk, {name} left the {place}. {name} packed a {item}.",
        )
        for name in names
        for place in places
        for item in items
    ]
    random.Random(17).shuffle(groups)
    cut = 4 * len(groups) // 5
    train = [doc for group in groups[:cut] for doc in group]
    validation = [doc for group in groups[cut:] for doc in group]
    return train, validation


def merge_pair(ids, pair, replacement):
    merged = []
    index = 0
    while index < len(ids):
        if index + 1 < len(ids) and (ids[index], ids[index + 1]) == pair:
            merged.append(replacement)
            index += 2
        else:
            merged.append(ids[index])
            index += 1
    return tuple(merged)


class ByteBPE:
    def __init__(self, rules=()):
        self.rules = list(rules)
        self.vocab = [bytes([index]) for index in range(256)] + [b"", b"", b""]
        for left, right in self.rules:
            self.vocab.append(self.vocab[left] + self.vocab[right])

    @staticmethod
    def pieces(text):
        return [tuple(piece.encode("utf-8")) for piece in re.findall(r"\s+|\S+", text)]

    @classmethod
    def fit(cls, documents, max_merges=96):
        pieces = Counter(piece for doc in documents for piece in cls.pieces(doc))
        rules = []
        for _ in range(max_merges):
            pairs = Counter()
            for piece, count in pieces.items():
                for pair in zip(piece, piece[1:]):
                    pairs[pair] += count
            if not pairs:
                break
            pair = min(pairs, key=lambda item: (-pairs[item], item))
            if pairs[pair] < 2:
                break
            updated = Counter()
            for piece, count in pieces.items():
                updated[merge_pair(piece, pair, FIRST_MERGE + len(rules))] += count
            pieces = updated
            rules.append(pair)
        return cls(rules)

    def encode(self, text):
        ids = []
        for piece in self.pieces(text):
            for index, pair in enumerate(self.rules, FIRST_MERGE):
                piece = merge_pair(piece, pair, index)
            ids.extend(piece)
        return ids

    def decode(self, ids):
        return b"".join(self.vocab[index] for index in ids).decode("utf-8", errors="replace")


def encode_documents(tokenizer, documents):
    encoded = []
    for doc in documents:
        ids = [BOS] + tokenizer.encode(doc) + [EOS]
        if len(ids) - 1 > BLOCK:
            raise ValueError("A document exceeds the lab's context limit.")
        encoded.append(ids)
    return encoded


def batch_from(documents):
    width = max(len(document) - 1 for document in documents)
    inputs = torch.full((len(documents), width), PAD, dtype=torch.long)
    targets = torch.full_like(inputs, IGNORE)
    for row, document in enumerate(documents):
        length = len(document) - 1
        inputs[row, :length] = torch.tensor(document[:-1])
        targets[row, :length] = torch.tensor(document[1:])
    return inputs, targets


class CausalBlock(nn.Module):
    def __init__(self):
        super().__init__()
        self.attn_norm = nn.LayerNorm(WIDTH)
        self.qkv = nn.Linear(WIDTH, 3 * WIDTH, bias=False)
        self.out = nn.Linear(WIDTH, WIDTH, bias=False)
        self.ffn_norm = nn.LayerNorm(WIDTH)
        self.ffn = nn.Sequential(nn.Linear(WIDTH, 4 * WIDTH), nn.GELU(),
                                 nn.Linear(4 * WIDTH, WIDTH))

    def forward(self, x):
        batch, time, _ = x.shape
        q, k, v = (t.reshape(batch, time, HEADS, WIDTH // HEADS).transpose(1, 2)
                   for t in self.qkv(self.attn_norm(x)).chunk(3, dim=-1))
        attended = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + self.out(attended.transpose(1, 2).reshape(batch, time, WIDTH))
        return x + self.ffn(self.ffn_norm(x))


class Decoder(nn.Module):
    def __init__(self, vocab_size):
        super().__init__()
        self.tokens = nn.Embedding(vocab_size, WIDTH)
        self.positions = nn.Embedding(BLOCK, WIDTH)
        self.blocks = nn.Sequential(*(CausalBlock() for _ in range(LAYERS)))
        self.norm = nn.LayerNorm(WIDTH)
        self.apply(self.initialize)

    @staticmethod
    def initialize(module):
        if isinstance(module, (nn.Linear, nn.Embedding)):
            nn.init.normal_(module.weight, std=0.02)
        if isinstance(module, nn.Linear) and module.bias is not None:
            nn.init.zeros_(module.bias)

    def forward(self, inputs):
        positions = torch.arange(inputs.shape[1], device=inputs.device)
        state = self.tokens(inputs) + self.positions(positions)
        return F.linear(self.norm(self.blocks(state)), self.tokens.weight)


def nll_sum(logits, targets):
    return F.cross_entropy(logits.flatten(0, 1), targets.flatten(),
                           ignore_index=IGNORE, reduction="sum")


@torch.no_grad()
def evaluate(model, documents, byte_count):
    model.eval()
    loss_sum = 0.0
    text_loss_sum = 0.0
    count = 0
    for index in range(0, len(documents), BATCH):
        x, y = batch_from(documents[index:index + BATCH])
        losses = F.cross_entropy(model(x).flatten(0, 1), y.flatten(),
                                 ignore_index=IGNORE, reduction="none").view_as(y)
        loss_sum += losses.sum().item()
        text_loss_sum += losses[(y != IGNORE) & (y != EOS)].sum().item()
        count += int((y != IGNORE).sum())
    model.train()
    return loss_sum / count, text_loss_sum / (byte_count * math.log(2))


def learning_rate(step, total):
    maximum = 0.003
    warmup = min(20, max(1, total // 8))
    if step <= warmup:
        return maximum * step / warmup
    fraction = (step - warmup) / (total - warmup)
    return maximum * (0.1 + 0.9 * (1 + math.cos(math.pi * fraction)) / 2)


@torch.no_grad()
def complete(model, tokenizer, prefix):
    model.eval()
    ids = [BOS] + tokenizer.encode(prefix)
    for _ in range(32):
        logits = model(torch.tensor([ids[-BLOCK:]]))[0, -1]
        logits[[PAD, BOS]] = -torch.inf
        token = int(logits.argmax())
        if token == EOS:
            break
        ids.append(token)
    model.train()
    return tokenizer.decode(ids)


def save_checkpoint(path, state):
    temporary = None
    try:
        with NamedTemporaryFile(dir=path.parent, prefix=path.name + ".", delete=False) as file:
            temporary = Path(file.name)
            torch.save(state, file)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--steps", type=int, default=240, help="planned optimizer steps")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--merges", type=int, default=96, help="maximum byte-BPE merges")
    parser.add_argument("--checkpoint", type=Path, help="save state at the end of this run")
    parser.add_argument("--resume", type=Path, help="resume a checkpoint created by this lab")
    parser.add_argument("--stop-after", type=int, help="stop this run at the specified step")
    args = parser.parse_args()
    stop_after = args.steps if args.stop_after is None else args.stop_after
    if not (args.steps >= stop_after >= 1 and args.threads >= 1):
        parser.error("Require 1 <= stop-after <= steps and threads >= 1.")
    if args.merges < 0:
        parser.error("merges must be nonnegative.")

    torch.set_num_threads(args.threads)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(args.seed)
    sampler = torch.Generator().manual_seed(args.seed + 1)
    train_docs, val_docs = make_corpus()
    tokenizer = ByteBPE.fit(train_docs, max_merges=args.merges)
    train = encode_documents(tokenizer, train_docs)
    val = encode_documents(tokenizer, val_docs)
    val_bytes = sum(len(doc.encode("utf-8")) for doc in val_docs)

    model = Decoder(len(tokenizer.vocab))
    decayed = [parameter for parameter in model.parameters() if parameter.ndim >= 2]
    other = [parameter for parameter in model.parameters() if parameter.ndim < 2]
    optimizer = torch.optim.AdamW([
        {"params": decayed, "weight_decay": 0.1},
        {"params": other, "weight_decay": 0.0},
    ], lr=0.003, betas=(0.9, 0.95))

    step, tokens_seen = 0, 0
    config = {
        "steps": args.steps, "seed": args.seed, "threads": args.threads, "merges": args.merges,
    }
    if args.resume is not None:
        state = torch.load(args.resume, map_location="cpu", weights_only=True)
        if state["config"] != config or state["merges"] != tokenizer.rules:
            parser.error("The plan, seed, threads, and tokenizer must match the checkpoint.")
        step, tokens_seen = state["step"], state["tokens_seen"]
        if step > stop_after:
            parser.error("The checkpoint is already beyond stop-after.")
        model.load_state_dict(state["model"])
        optimizer.load_state_dict(state["optimizer"])
        sampler.set_state(state["sampler"])
        torch.set_rng_state(state["rng"])

    parameters = sum(parameter.numel() for parameter in model.parameters())
    print(f"torch={torch.__version__} device=cpu threads={args.threads} seed={args.seed}")
    print(f"train_docs={len(train)} val_docs={len(val)} vocab={len(tokenizer.vocab)} "
          f"params={parameters} val_tokens={sum(len(doc) - 1 for doc in val)} val_bytes={val_bytes}")
    print("step\ttarget_tokens\ttrain_nll\tval_nll\tval_ppl\tval_bpb")

    def report(current, train_nll):
        val_nll, val_bpb = evaluate(model, val, val_bytes)
        train_text = "-" if train_nll is None else f"{train_nll:.4f}"
        print(f"{current}\t{tokens_seen}\t{train_text}\t{val_nll:.4f}\t{math.exp(val_nll):.4f}\t{val_bpb:.4f}")

    report(step, None)
    while step < stop_after:
        step += 1
        indices = torch.randint(len(train), (BATCH,), generator=sampler).tolist()
        x, y = batch_from([train[index] for index in indices])
        count = int((y != IGNORE).sum())
        tokens_seen += count
        for group in optimizer.param_groups:
            group["lr"] = learning_rate(step, args.steps)
        optimizer.zero_grad(set_to_none=True)
        loss = nll_sum(model(x), y) / count
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        optimizer.step()

        if step % 60 == 0 or step == stop_after:
            report(step, loss.item())

    print("generation:", complete(model, tokenizer, "At dawn, "))
    if args.checkpoint is not None:
        save_checkpoint(args.checkpoint, {
            "config": config, "merges": tokenizer.rules,
            "step": step, "tokens_seen": tokens_seen,
            "model": model.state_dict(), "optimizer": optimizer.state_dict(),
            "sampler": sampler.get_state(), "rng": torch.get_rng_state(),
        })


if __name__ == "__main__":
    main()
