#!/usr/bin/env python3
"""
Baseline benchmark for stock vLLM.

Usage:
    python benchmarks/run_baseline.py \
        --model hugging-quants/Meta-Llama-3.1-8B-Instruct-AWQ-INT4 \
        --port 8000 \
        --concurrency 1 4 8 \
        --num-requests 32 \
        --input-len 256 \
        --output-len 128 \
        --output benchmarks/results/baseline.csv

The script:
1. Starts `vllm serve` as a subprocess.
2. Waits for the server to be healthy.
3. Runs an async OpenAI client with the requested concurrency levels.
4. Records TTFT, TPOT, total latency, throughput, and GPU memory.
5. Writes a CSV and prints a summary.
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import json
import os
import signal
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import pynvml
import openai
import psutil


@dataclass
class BenchmarkConfig:
    model: str
    port: int
    concurrency_levels: list[int]
    num_requests: int
    input_len: int
    output_len: int
    output_csv: Path
    vllm_extra_args: list[str]


@dataclass
class RequestResult:
    concurrency: int
    request_id: int
    input_tokens: int
    output_tokens: int
    ttft_ms: float
    tpot_ms: float
    total_ms: float
    chunks: int


@dataclass
class Snapshot:
    timestamp: float
    gpu_mem_used_mb: float
    gpu_mem_total_mb: float
    gpu_util_pct: float
    cpu_percent: float
    rss_mb: float


def make_prompt(token_len: int) -> str:
    # Use a fixed token-like pattern so tokenizer output length is stable.
    # "hello world " is roughly 2 tokens for Llama-3 tokenizer.
    words = ["hello", "world", "benchmark", "token", "inference"]
    tokens = 0
    parts: list[str] = []
    idx = 0
    while tokens < token_len:
        word = words[idx % len(words)]
        # rough estimate: each word ~1 token on average for BPE
        parts.append(word)
        tokens += 1
        idx += 1
    return " ".join(parts)


async def wait_for_server(base_url: str, timeout: float = 300.0) -> None:
    client = openai.AsyncOpenAI(base_url=base_url, api_key="dummy")
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            await client.models.list()
            return
        except Exception:
            await asyncio.sleep(1.0)
    raise TimeoutError(f"Server did not become ready within {timeout}s")


async def run_one_request(
    client: openai.AsyncOpenAI,
    concurrency: int,
    request_id: int,
    config: BenchmarkConfig,
) -> RequestResult:
    prompt = make_prompt(config.input_len)
    start = time.perf_counter()
    first_token_time: float | None = None
    output_tokens = 0
    chunks = 0
    try:
        response = await client.chat.completions.create(
            model=config.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=config.output_len,
            stream=True,
            stream_options={"include_usage": True},
        )
        async for chunk in response:
            chunks += 1
            now = time.perf_counter()
            if first_token_time is None:
                first_token_time = now
            if chunk.choices and chunk.choices[0].delta.content:
                output_tokens += 1
    except Exception as e:
        print(f"Request {request_id} failed: {e}", file=sys.stderr)
        raise

    total = time.perf_counter() - start
    ttft = (first_token_time - start) if first_token_time else total
    tpot = (total - ttft) / output_tokens if output_tokens > 0 else total
    return RequestResult(
        concurrency=concurrency,
        request_id=request_id,
        input_tokens=config.input_len,
        output_tokens=output_tokens,
        ttft_ms=ttft * 1000.0,
        tpot_ms=tpot * 1000.0,
        total_ms=total * 1000.0,
        chunks=chunks,
    )


async def run_concurrency_level(
    concurrency: int,
    config: BenchmarkConfig,
    base_url: str,
) -> list[RequestResult]:
    client = openai.AsyncOpenAI(base_url=base_url, api_key="dummy")
    semaphore = asyncio.Semaphore(concurrency)

    async def bounded(request_id: int) -> RequestResult:
        async with semaphore:
            return await run_one_request(client, concurrency, request_id, config)

    tasks = [asyncio.create_task(bounded(i)) for i in range(config.num_requests)]
    return await asyncio.gather(*tasks)


def start_monitoring(process: psutil.Process | None) -> list[Snapshot]:
    snapshots: list[Snapshot] = []

    def sample() -> None:
        try:
            pynvml.nvmlInit()
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            gpu_mem_used_mb = mem.used / 1024 / 1024
            gpu_mem_total_mb = mem.total / 1024 / 1024
            gpu_util_pct = util.gpu
        except Exception:
            gpu_mem_used_mb = gpu_mem_total_mb = gpu_util_pct = 0.0

        try:
            cpu_percent = process.cpu_percent(interval=None) if process else 0.0
            rss_mb = process.memory_info().rss / 1024 / 1024 if process else 0.0
        except Exception:
            cpu_percent = 0.0
            rss_mb = 0.0

        snapshots.append(
            Snapshot(
                timestamp=time.time(),
                gpu_mem_used_mb=gpu_mem_used_mb,
                gpu_mem_total_mb=gpu_mem_total_mb,
                gpu_util_pct=gpu_util_pct,
                cpu_percent=cpu_percent,
                rss_mb=rss_mb,
            )
        )

    return snapshots, sample


async def main() -> int:
    parser = argparse.ArgumentParser(description="Run vLLM baseline benchmark")
    parser.add_argument("--model", required=True, help="HuggingFace model id")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument(
        "--concurrency",
        type=int,
        nargs="+",
        default=[1, 4, 8],
        help="Concurrency levels to test",
    )
    parser.add_argument("--num-requests", type=int, default=32)
    parser.add_argument("--input-len", type=int, default=256)
    parser.add_argument("--output-len", type=int, default=128)
    parser.add_argument("--output", type=Path, default=Path("benchmarks/results/baseline.csv"))
    parser.add_argument("--vllm-arg", action="append", default=[], dest="vllm_extra_args")
    args = parser.parse_args()

    config = BenchmarkConfig(
        model=args.model,
        port=args.port,
        concurrency_levels=args.concurrency,
        num_requests=args.num_requests,
        input_len=args.input_len,
        output_len=args.output_len,
        output_csv=args.output,
        vllm_extra_args=args.vllm_extra_args,
    )

    base_url = f"http://127.0.0.1:{config.port}/v1"
    output_dir = config.output_csv.parent
    output_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        "vllm", "serve", config.model,
        "--port", str(config.port),
        "--max-model-len", "4096",
        *config.vllm_extra_args,
    ]
    print("Starting server:", " ".join(cmd))
    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)

    # Find the actual vLLM server process for monitoring.
    vllm_process: psutil.Process | None = None
    try:
        vllm_process = psutil.Process(proc.pid)
    except Exception:
        pass

    snapshots: list[Snapshot] = []
    monitor_task: asyncio.Task | None = None

    async def monitor() -> None:
        nonlocal snapshots
        while True:
            try:
                pynvml.nvmlInit()
                handle = pynvml.nvmlDeviceGetHandleByIndex(0)
                mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
                util = pynvml.nvmlDeviceGetUtilizationRates(handle)
                gpu_mem_used_mb = mem.used / 1024 / 1024
                gpu_mem_total_mb = mem.total / 1024 / 1024
                gpu_util_pct = float(util.gpu)
            except Exception:
                gpu_mem_used_mb = gpu_mem_total_mb = gpu_util_pct = 0.0

            try:
                cpu_percent = vllm_process.cpu_percent(interval=None) if vllm_process else 0.0
                rss_mb = vllm_process.memory_info().rss / 1024 / 1024 if vllm_process else 0.0
            except Exception:
                cpu_percent = 0.0
                rss_mb = 0.0

            snapshots.append(
                Snapshot(
                    timestamp=time.time(),
                    gpu_mem_used_mb=gpu_mem_used_mb,
                    gpu_mem_total_mb=gpu_mem_total_mb,
                    gpu_util_pct=gpu_util_pct,
                    cpu_percent=cpu_percent,
                    rss_mb=rss_mb,
                )
            )
            await asyncio.sleep(1.0)

    all_results: list[RequestResult] = []
    try:
        print("Waiting for server to be ready...")
        await wait_for_server(base_url)
        print("Server ready.")

        monitor_task = asyncio.create_task(monitor())

        for concurrency in config.concurrency_levels:
            print(f"Running concurrency={concurrency}...")
            results = await run_concurrency_level(concurrency, config, base_url)
            all_results.extend(results)
            # Small cooldown between levels.
            await asyncio.sleep(2.0)
    finally:
        if monitor_task:
            monitor_task.cancel()
            try:
                await monitor_task
            except asyncio.CancelledError:
                pass
        proc.send_signal(signal.SIGINT)
        try:
            proc.wait(timeout=60.0)
        except subprocess.TimeoutExpired:
            proc.kill()

    # Write CSV.
    fieldnames = [
        "concurrency", "request_id", "input_tokens", "output_tokens",
        "ttft_ms", "tpot_ms", "total_ms", "chunks",
    ]
    with config.output_csv.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in all_results:
            writer.writerow(asdict(r))

    # Compute summary.
    summary_rows: list[dict[str, Any]] = []
    for concurrency in config.concurrency_levels:
        subset = [r for r in all_results if r.concurrency == concurrency]
        if not subset:
            continue
        total_time_s = (max(r.total_ms for r in subset) - min(r.total_ms for r in subset)) / 1000.0
        total_time_s = max(total_time_s, sum(r.total_ms for r in subset) / 1000.0 / concurrency)
        throughput = sum(r.output_tokens for r in subset) / total_time_s if total_time_s > 0 else 0.0
        summary_rows.append(
            {
                "concurrency": concurrency,
                "avg_ttft_ms": sum(r.ttft_ms for r in subset) / len(subset),
                "p99_ttft_ms": sorted(r.ttft_ms for r in subset)[int(len(subset) * 0.99)],
                "avg_tpot_ms": sum(r.tpot_ms for r in subset) / len(subset),
                "p99_tpot_ms": sorted(r.tpot_ms for r in subset)[int(len(subset) * 0.99)],
                "avg_total_ms": sum(r.total_ms for r in subset) / len(subset),
                "throughput_tokens_per_s": throughput,
            }
        )

    print("\nSummary:")
    print(json.dumps(summary_rows, indent=2))

    if snapshots:
        avg_gpu_mem = sum(s.gpu_mem_used_mb for s in snapshots) / len(snapshots)
        peak_gpu_mem = max(s.gpu_mem_used_mb for s in snapshots)
        avg_gpu_util = sum(s.gpu_util_pct for s in snapshots) / len(snapshots)
        print(f"\nGPU memory avg: {avg_gpu_mem:.1f} MB, peak: {peak_gpu_mem:.1f} MB")
        print(f"GPU utilization avg: {avg_gpu_util:.1f}%")

    print(f"\nResults written to {config.output_csv}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(asyncio.run(main()))
    except KeyboardInterrupt:
        sys.exit(1)
