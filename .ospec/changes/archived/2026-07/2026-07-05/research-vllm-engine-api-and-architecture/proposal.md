---
name: research-vllm-engine-api-and-architecture
status: archived
created: 2026-07-04T00:00:00.000Z
affects:
  - docs/project/architecture.md
  - docs/project/module-map.md
  - docs/project/tech-stack.md
flags: []
---

## Background

coro-vllm replaces vLLM's Python OpenAI frontend with a C++23 high-performance frontend. Before writing the first line of code, we need to understand:

1. Which vLLM repository/branch/version to study and possibly clone.
2. The exact Python API we can use from a non-intrusive wrapper (`LLMEngine`, `AsyncLLMEngine`, or `AsyncLLM`).
3. The internal ZMQ+msgpack protocol between vLLM's API server and engine core, in case we later bypass the Python wrapper.
4. How vLLM's HTTP layer, request routing, streaming, and metrics are organized.

The output of this change is a concrete development plan and module layout for the implementation change that follows.

## Project Context

**Project docs:**
- 项目概览: [.ospec/docs/project/overview.md](../../../../../docs/project/overview.md)
- 技术栈: [.ospec/docs/project/tech-stack.md](../../../../../docs/project/tech-stack.md)
- 架构说明: [.ospec/docs/project/architecture.md](../../../../../docs/project/architecture.md)
- 模块地图: [.ospec/docs/project/module-map.md](../../../../../docs/project/module-map.md)
- API 总览: [.ospec/docs/project/api-overview.md](../../../../../docs/project/api-overview.md)

**Related design / planning docs:**
- [`/AGENTS.md`](../../../../../../../../../../AGENTS.md) — build system, entrypoints, evaluation protocol

## Goals

- Decide the vLLM version/branch to target and the clone/read strategy.
- Identify the minimal Python engine API surface for the wrapper (`python/wrapper.py`).
- Map the message types and lifecycle between frontend and engine.
- Produce a module-level C++ directory layout and a phased implementation plan.
- Document the evaluation baseline commands and expected metrics.

## Scope

**In scope:**
- Clone or read vLLM source (target v0.9.x or latest stable V1).
- Inspect `vllm/v1/engine`, `vllm/entrypoints/openai`, `vllm/engine`.
- Document `EngineCoreRequest`, `EngineCoreOutput`, and `AsyncLLMEngine.generate()` semantics.
- Decide C++ module boundaries (HTTP, OpenAI protocol, ZMQ client, scheduler, metrics).
- Update project docs (`architecture.md`, `module-map.md`, `tech-stack.md`).

**Out of scope:**
- Implementing the C++ frontend.
- Modifying vLLM source code.
- Running GPU benchmarks.

## Acceptance Criteria

- [ ] vLLM target version and clone/read path documented.
- [ ] Python wrapper API choice documented with rationale (e.g., `AsyncLLMEngine` vs `LLMEngine`).
- [ ] ZMQ/message protocol summary written, or explicit note if wrapper hides it.
- [ ] C++ module layout proposed and accepted.
- [ ] `docs/project/architecture.md`, `module-map.md`, and `tech-stack.md` updated.
- [ ] Next implementation change named and its rough scope written.
