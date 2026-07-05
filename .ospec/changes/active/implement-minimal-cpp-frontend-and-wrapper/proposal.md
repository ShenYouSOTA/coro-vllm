---
name: implement-minimal-cpp-frontend-and-wrapper
status: active
created: 2026-07-05
affects:
  - benchmarks/
  - xmake.lua
  - src/main.cpp
  - src/server/
  - src/http/
  - src/zmq/
  - src/openai/
  - python/wrapper.py
flags: []
---

## 背景

`research-vllm-engine-api-and-architecture` 已经完成，确定了：

- 使用 vLLM V1 的 `AsyncLLM` 作为 Python wrapper API；
- C++ frontend 与 wrapper 之间通过 ZMQ+msgpack 传输 `EngineCoreRequest` / `EngineCoreOutput`；
- 构建系统为 xmake，C++23；
- 第一阶段优先实现 `/v1/chat/completions` 的 streaming 模式。

本 change 分两阶段推进：

1. **Phase 1 — Evaluation Baseline**：在 RTX 4050 上跑通原生 `vllm serve` 基线，记录 TTFT/TPOT/throughput 数据，为后续对比提供依据。
2. **Phase 2 — Minimal Frontend**：基于 baseline 结果，搭建第一条可运行的 C++ HTTP → Python wrapper → vLLM 链路。

## 项目上下文

**Project docs:**
- 项目概览: [.ospec/docs/project/overview.md](../../../docs/project/overview.md)
- 技术栈: [.ospec/docs/project/tech-stack.md](../../../docs/project/tech-stack.md)
- 架构说明: [.ospec/docs/project/architecture.md](../../../docs/project/architecture.md)
- 模块地图: [.ospec/docs/project/module-map.md](../../../docs/project/module-map.md)
- API 总览: [.ospec/docs/project/api-overview.md](../../../docs/project/api-overview.md)

**Related design / planning docs:**
- 已归档的研究 change：`changes/archived/2026-07/2026-07-05/research-vllm-engine-api-and-architecture`

## 目标

### Phase 1

- 搭建可复用的 benchmark 脚本，支持 `vllm serve` 基线。
- 在 RTX 4050 6GB 上跑通量化版 Llama-3.1-8B-Instruct。
- 记录 TTFT、TPOT、throughput、显存占用、CPU 占用等指标到 CSV。
- 输出 `benchmarks/README.md` 记录环境、命令、结果。

### Phase 2

- 创建 `xmake.lua` 与 C++23 构建配置。
- 创建最小 Python wrapper 与 C++ HTTP/ZMQ 链路。
- 实现 `/v1/chat/completions` streaming。
- 用同样的 benchmark 跑 coro-vllm，和 Phase 1 基线对比。

## 范围

**Phase 1 In scope:**
- `benchmarks/run_baseline.py`：启动 `vllm serve`，运行 `vllm-bench`，收集指标。
- `benchmarks/bench_client.py`（可选）：如果 `vllm-bench` 不可用，用 `openai` client 自己实现负载生成。
- `benchmarks/README.md`：记录环境、模型、命令、结果表格。
- 模型：`hugging-quants/Meta-Llama-3.1-8B-Instruct-AWQ-INT4`（RTX 4050 6GB 适配）。

**Phase 1 Out of scope:**
- C++ frontend 编码。
- Python wrapper 完整实现。

**Phase 2 In scope:**
- `xmake.lua`、`src/`、 `python/wrapper.py` 的最小实现。
- 端到端 streaming chat completions。

## 验收标准

### Phase 1

- [x] `benchmarks/run_baseline.py` 能自动化运行并输出 CSV。
- [ ] `vllm serve` 能在 RTX 4050 上成功启动量化模型（blocked：CUDA 驱动/PyTorch 运行时版本不匹配，需升级 Windows NVIDIA 驱动）。
- [ ] 至少记录 TTFT、TPOT、throughput、显存占用。
- [x] `benchmarks/README.md` 包含可复现的命令和结果表格。

### Phase 2

- [ ] `xmake` 能成功构建 C++ frontend。
- [ ] C++ frontend + Python wrapper 能流式返回 chat completions。
- [ ] 同一 benchmark 能在 coro-vllm 上跑通并产出对比数据。
- [ ] `ospec verify` 全 PASS。
