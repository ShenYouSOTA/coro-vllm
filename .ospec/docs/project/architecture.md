---
name: architecture
title: "coro-vllm Architecture"
tags: ["project", "architecture", "coro-vllm", "vllm"]
---

# coro-vllm 架构说明

## 系统架构

coro-vllm 将 vLLM 的 HTTP + 请求管理层从 Python 迁移到 C++23，同时保留 vLLM 的 Python 推理引擎作为 backend。整体进程划分如下：

```
┌─────────────────────────────────────────────────────────────┐
│  Client                                                     │
│  (OpenAI API client / vllm-bench / genai-bench)             │
└─────────────────────┬───────────────────────────────────────┘
                      │ HTTP/1.1 or HTTP/2 (OpenAI API)
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  C++ Frontend (coro-vllm)                                   │
│  - HTTP server (asio + coroutines)                          │
│  - OpenAI protocol handler                                  │
│  - Request scheduler / queue                                │
│  - ZMQ DEALER client                                        │
│  - Metrics exporter                                         │
└─────────────────────┬───────────────────────────────────────┘
                      │ ZMQ + msgpack
                      │ EngineCoreRequest / EngineCoreOutput
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  Python Wrapper (python/wrapper.py)                         │
│  - ZMQ ROUTER socket                                        │
│  - AsyncLLM.from_vllm_config(...)                           │
│  - InputProcessor / OutputProcessor                         │
└─────────────────────┬───────────────────────────────────────┘
                      │ in-process / multiprocess
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  vLLM Engine Core                                           │
│  - AsyncLLM.generate() / LLMEngine.step()                   │
│  - Scheduler + Executor + GPU workers                       │
└─────────────────────────────────────────────────────────────┘
```

## 设计原则

1. **非侵入式**：不修改 vLLM 源码，通过 Python wrapper 调用官方 `AsyncLLM` API。
2. **高性能前端**：C++ 层负责 HTTP 解析、OpenAI 协议转换、请求排队与流式输出，减少 Python GIL 与 asyncio 开销。
3. **清晰协议**：C++ 与 Python wrapper 之间使用明确定义的 `EngineCoreRequest` / `EngineCoreOutput` msgpack 消息。
4. **可评测**：与原生 `vllm serve` 在相同模型、相同 GPU、相同 benchmark 下对比 TTFT/TPOT/throughput。

## 与 vLLM V1 架构的关系

vLLM V1 本身已采用多进程架构：

- **API Server Process**：Python FastAPI，处理 HTTP/OpenAI 请求。
- **Engine Core Process**：`EngineCoreProc`，运行 scheduler + executor。
- **GPU Worker Processes**：执行实际模型 forward。
- **通信**：API Server 与 Engine Core 之间通过 ZMQ（ROUTER/DEALER）+ msgpack 通信。

coro-vllm 的改进点：

- 用 C++ HTTP server 替换 Python FastAPI frontend；
- 用 Python wrapper 替换/复用 vLLM 的 `AsyncLLM` + `EngineCoreClient`；
- 保持与 vLLM V1 相同的 ZMQ+msgpack 协议语义，未来可考虑直接对接 `EngineCoreProc`。

## 数据流

1. 客户端发送 OpenAI `/v1/chat/completions` 请求。
2. C++ HTTP server 解析请求，生成 `request_id`，构造 `EngineCoreRequest`。
3. ZMQ DEALER 将 msgpack 编码后的请求发送给 Python wrapper（ROUTER）。
4. Python wrapper 调用 `AsyncLLM.add_request()` / `generate()` 将请求喂给 vLLM。
5. vLLM 的 `output_handler` 持续拉取 `EngineCoreOutputs`，wrapper 将其转发回 C++ frontend。
6. C++ frontend 将 `EngineCoreOutput` 转换为 OpenAI streaming chunk，通过 HTTP chunked encoding 返回给客户端。
7. 请求完成或客户端断开时，C++ frontend 发送 ABORT 消息给 wrapper。

## 层次

- **Project Knowledge**：OSpec 管理 docs、skills、changes。
- **HTTP + OpenAI Protocol**：C++ HTTP server、路由、协议转换。
- **ZMQ Transport**：C++ DEALER client、msgpack 编解码。
- **Python Wrapper**：ZMQ ROUTER、AsyncLLM 封装、生命周期管理。
- **vLLM Engine**：推理引擎、调度器、GPU worker。
- **Metrics**：Prometheus/OpenMetrics 指标导出。
