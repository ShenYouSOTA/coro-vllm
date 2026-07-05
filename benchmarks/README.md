# coro-vllm Benchmarks

This directory contains benchmark scripts and results for comparing stock vLLM against the coro-vllm C++ frontend.

## Environment

Recorded during baseline run:

- **GPU**: NVIDIA GeForce RTX 4050 Laptop GPU, 6 GB VRAM
- **CUDA**: 12.8 (driver 572.83, WSL2)
- **CPU**: 16 cores
- **RAM**: 19 GB
- **vLLM**: 0.24.0
- **PyTorch**: 2.11.0

## Model

Baseline uses a quantized Llama-3.1-8B-Instruct to fit into 6 GB VRAM:

```text
hugging-quants/Meta-Llama-3.1-8B-Instruct-AWQ-INT4
```

## Running the baseline

Activate the project virtual environment:

```bash
source .venv/bin/activate
```

Run the baseline benchmark:

```bash
python benchmarks/run_baseline.py \
  --model hugging-quants/Meta-Llama-3.1-8B-Instruct-AWQ-INT4 \
  --port 8000 \
  --concurrency 1 4 8 \
  --num-requests 32 \
  --input-len 256 \
  --output-len 128 \
  --output benchmarks/results/baseline.csv
```

Results are written to `benchmarks/results/baseline.csv`.

## Results

### Stock vLLM baseline

| concurrency | avg TTFT (ms) | p99 TTFT (ms) | avg TPOT (ms) | p99 TPOT (ms) | throughput (tok/s) | peak GPU mem (MB) |
|------------:|--------------:|--------------:|--------------:|--------------:|-------------------:|------------------:|
| ...         | ...           | ...           | ...           | ...           | ...                | ...               |

*To be filled after running the baseline.*

### coro-vllm

*To be filled after the C++ frontend is implemented and benchmarked.*

## Notes

- The RTX 4050 has only 6 GB VRAM, so FP16 8B models do not fit. AWQ/GPTQ quantization is required.
- `--max-model-len 4096` is set to reduce KV-cache memory pressure.
- The benchmark client uses the OpenAI-compatible `/v1/chat/completions` endpoint with streaming enabled.

## Known Issues

### CUDA driver / PyTorch runtime mismatch

On WSL2 with an NVIDIA driver reporting CUDA 12.8, the latest vLLM (0.24.0) pulled in PyTorch 2.11.0 which requires CUDA 12.9+ runtime. `vllm serve` fails with:

```text
RuntimeError: The NVIDIA driver on your system is too old (found version 12080).
```

**Resolution options:**

1. Upgrade the host Windows NVIDIA driver to the latest Game Ready / Studio driver (576.x+), then restart WSL2 (`wsl --shutdown`).
2. Or pin PyTorch to a CUDA 12.6 build that matches the current driver:
   ```bash
   uv pip install torch==2.6.1+cu126 --find-links https://download.pytorch.org/whl/torch_stable.html
   ```
   Note: this is not guaranteed to be compatible with vLLM 0.24.0; prefer option 1.

## TODO

- [ ] Resolve driver mismatch and run baseline.
- [ ] Fill baseline results table.
- [ ] Implement coro-vllm C++ frontend.
- [ ] Run the same benchmark against coro-vllm.
- [ ] Add comparison chart or CSV merge script.
