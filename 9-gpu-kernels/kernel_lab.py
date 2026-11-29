#!/usr/bin/env python3
"""Measure synchronized PyTorch operator time on CPU, Metal or CUDA."""

import argparse
import math
import platform
import statistics
import time
from pathlib import Path

import torch
from torch.nn import functional as F


def choose_device(name):
    if name == "auto":
        if torch.cuda.is_available():
            name = "cuda"
        elif torch.backends.mps.is_available():
            name = "mps"
        else:
            name = "cpu"
    if name == "cuda" and not torch.cuda.is_available():
        raise ValueError("CUDA is unavailable in this PyTorch environment.")
    if name == "mps" and not torch.backends.mps.is_available():
        raise ValueError("MPS is unavailable in this PyTorch environment.")
    return torch.device(name)


def wait_for_device(device):
    if device.type == "cuda":
        torch.cuda.synchronize(device)
    elif device.type == "mps":
        torch.mps.synchronize()


def gemm_cases(random_tensor):
    weight = random_tensor(2048, 2048)
    cases = {}
    for rows in (1, 64, 256):
        inputs = random_tensor(rows, 2048)
        cases[f"matmul M={rows} K=N=2048"] = (
            lambda inputs=inputs: torch.matmul(inputs, weight)
        )
    return cases


def attention_cases(random_tensor, prefill, device, dtype):
    query_length = 1024 if prefill else 1
    cache_length = 1024 if prefill else 4096
    heads, head_dim = 4, 64
    q = random_tensor(1, heads, query_length, head_dim)
    k = random_tensor(1, heads, cache_length, head_dim)
    v = random_tensor(1, heads, cache_length, head_dim)
    if prefill:
        blocked = torch.ones(query_length, cache_length, device=device, dtype=torch.bool).triu(1)
    else:
        blocked = None
    scale = 1 / math.sqrt(head_dim)

    def attention(query, keys, values):
        scores = (query @ keys.transpose(-2, -1)) * scale
        if blocked is not None:
            scores.masked_fill_(blocked, -torch.inf)
        return scores.softmax(dim=-1) @ values

    def explicit():
        return attention(q, k, v)

    def sdpa():
        return F.scaled_dot_product_attention(q, k, v, dropout_p=0.0, is_causal=prefill)

    reference = attention(q.float(), k.float(), v.float()).cpu()
    actual = sdpa().float().cpu()
    rtol, atol = {
        torch.float32: (2e-4, 3e-4),
        torch.float16: (2e-3, 1e-3),
        torch.bfloat16: (2e-2, 6e-3),
    }[dtype]
    torch.testing.assert_close(explicit().float().cpu(), reference, rtol=rtol, atol=atol)
    torch.testing.assert_close(actual, reference, rtol=rtol, atol=atol)
    deviation = (actual - reference).abs().max().item()
    kind = "prefill" if prefill else "decode"
    print(f"{kind} correctness max_abs={deviation:.8g}")
    return {f"{kind} explicit": explicit, f"{kind} sdpa": sdpa}


def benchmark(cases, device, warmup, repeats, calls):
    items = list(cases.items())
    samples = {name: [] for name in cases}
    for _, operation in items:
        for _ in range(warmup):
            operation()
    wait_for_device(device)
    for index in range(repeats):
        order = items if index % 2 == 0 else reversed(items)
        for name, operation in order:
            wait_for_device(device)
            begin = time.perf_counter_ns()
            for _ in range(calls):
                operation()
            wait_for_device(device)
            elapsed_us = (time.perf_counter_ns() - begin) / 1000 / calls
            samples[name].append(elapsed_us)
    return samples


def export_trace(path, cases, device):
    from torch.profiler import ProfilerActivity, profile, record_function

    activities = [ProfilerActivity.CPU]
    if device.type == "cuda":
        activities.append(ProfilerActivity.CUDA)
    with profile(activities=activities, record_shapes=True) as profiler:
        for name, operation in cases.items():
            with record_function(name):
                operation()
                wait_for_device(device)
    profiler.export_chrome_trace(str(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", choices=("auto", "cpu", "mps", "cuda"), default="auto")
    parser.add_argument("--case", choices=("all", "matmul", "prefill", "decode"), default="all")
    parser.add_argument("--dtype", choices=("float32", "float16", "bfloat16"), default="float32")
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--warmup", type=int, default=8)
    parser.add_argument("--repeats", type=int, default=9)
    parser.add_argument("--calls", type=int, default=12, help="operator calls per timed window")
    parser.add_argument("--trace", type=Path, help="export a separate PyTorch Chrome trace")
    args = parser.parse_args()
    if min(args.threads, args.warmup, args.repeats, args.calls) < 1:
        parser.error("threads, warmup, repeats and calls must be positive.")
    try:
        device = choose_device(args.device)
    except ValueError as error:
        parser.error(str(error))
    torch.set_num_threads(args.threads)
    torch.set_float32_matmul_precision("highest")
    generator = torch.Generator(device="cpu").manual_seed(41)
    dtype = getattr(torch, args.dtype)

    def random_tensor(*shape):
        return torch.randn(*shape, generator=generator, dtype=torch.float32).to(device, dtype=dtype)

    print(f"torch={torch.__version__} os={platform.system()} arch={platform.machine()} "
          f"device={device} dtype={args.dtype}")
    print(f"warmup={args.warmup} repeats={args.repeats} calls={args.calls} threads={args.threads}")
    with torch.inference_mode():
        cases = {}
        if args.case in ("all", "matmul"):
            cases.update(gemm_cases(random_tensor))
        if args.case in ("all", "prefill"):
            cases.update(attention_cases(random_tensor, prefill=True, device=device, dtype=dtype))
        if args.case in ("all", "decode"):
            cases.update(attention_cases(random_tensor, prefill=False, device=device, dtype=dtype))
        results = benchmark(cases, device, args.warmup, args.repeats, args.calls)
        print("operator\tmedian_us\tmin_us\tmax_us")
        for name, samples in results.items():
            print(f"{name}\t{statistics.median(samples):.2f}\t{min(samples):.2f}\t{max(samples):.2f}")
        if args.trace is not None:
            export_trace(args.trace, cases, device)
            trace_scope = "CPU+CUDA" if device.type == "cuda" else "CPU-side events"
            print(f"trace={args.trace} ({trace_scope}; collected after timing)")


if __name__ == "__main__":
    main()
