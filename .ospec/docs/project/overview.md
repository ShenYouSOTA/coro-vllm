---
name: project-overview
title: "coro-vllm Project Overview"
tags: ["project", "overview", "coro-vllm", "vllm"]
---

# coro-vllm 项目概览

## 背景

coro-vllm 是一个用 C++23 编写的高性能 OpenAI 兼容 serving frontend，用于替换 vLLM 原生的 Python HTTP + 请求管理层。核心思路是：

- Python wrapper（`python/wrapper.py`）持有 vLLM 推理引擎；
- C++ 二进制负责 HTTP frontend，并通过 ZMQ + msgpack 与 wrapper 通信；
- 目标是在 TTFT（Time-To-First-Token）、TPOT（Time-Per-Output-Token）、吞吐量和前端 CPU/内存占用上优于原生 vLLM。

## 当前目标

1. 建立清晰的项目知识文档（overview / tech-stack / architecture / module-map / api-overview）。
2. 完成 vLLM 引擎 API 与架构的研究，确定 Python wrapper 的最小 API 表面。
3. 设计 C++ 模块边界与目录结构。
4. 制定与原生 vLLM 的基准评测方案。
5. 进入第一个实现 change：搭建最小可运行的 C++ HTTP frontend + Python wrapper 链路。

## 关键决策

- **目标 vLLM 版本**：v0.9.x / latest stable V1（以 `AsyncLLM` / `vllm.v1.engine` 为主研究对象）。
- **Python wrapper API**：使用 `AsyncLLM.from_vllm_config()` + `AsyncLLM.generate()`，通过 `EngineCoreRequest` / `EngineCoreOutput` 与引擎核心交互。
- **通信协议**：ZMQ DEALER（frontend）↔ ROUTER（wrapper），payload 使用 msgpack 编码。
- **构建系统**：xmake，C++23，不引入 CMake/Make。

## 参考文档

- [`/AGENTS.md`](/AGENTS.md) — 构建系统、入口点、评测协议
- 技术栈：[`tech-stack.md`](./tech-stack.md)
- 架构说明：[`architecture.md`](./architecture.md)
- 模块地图：[`module-map.md`](./module-map.md)
- API 总览：[`api-overview.md`](./api-overview.md)
