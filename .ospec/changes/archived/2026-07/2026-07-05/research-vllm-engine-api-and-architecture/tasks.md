---
feature: research-vllm-engine-api-and-architecture
created: 2026-07-04
optional_steps: []
---

## Context References

**Project docs:**
- 项目概览: [.ospec/docs/project/overview.md](../../../../../docs/project/overview.md)
- 技术栈: [.ospec/docs/project/tech-stack.md](../../../../../docs/project/tech-stack.md)
- 架构说明: [.ospec/docs/project/architecture.md](../../../../../docs/project/architecture.md)
- 模块地图: [.ospec/docs/project/module-map.md](../../../../../docs/project/module-map.md)
- API 总览: [.ospec/docs/project/api-overview.md](../../../../../docs/project/api-overview.md)

**Related docs:**
- [`/AGENTS.md`](../../../../../../../../../../AGENTS.md)

## Task Checklist

- [x] Decide vLLM target version and clone/read strategy.
- [x] Inspect vLLM engine entrypoints (`vllm/v1/engine/__init__.py`, `vllm/v1/engine/core.py`, `vllm/v1/engine/async_llm.py`).
- [x] Inspect vLLM OpenAI frontend (`vllm/entrypoints/openai/api_server.py`, `vllm/entrypoints/openai/generate/`).
- [x] Inspect engine Python API (`vllm/engine/async_llm_engine.py`, `vllm/llm.py`, `vllm/engine/llm_engine.py`).
- [x] Document the Python wrapper API choice and streaming lifecycle.
- [x] Document `EngineCoreRequest`/`EngineCoreOutput` fields and serialization.
- [x] Propose C++ module layout under `src/`.
- [x] Propose dependency list for `xmake.lua`.
- [x] Write evaluation baseline commands (vllm serve + vllm-bench / genai-bench).
- [x] Update `docs/project/architecture.md`.
- [x] Update `docs/project/module-map.md`.
- [x] Update `docs/project/tech-stack.md`.
- [x] Update `docs/project/api-overview.md` if needed.
- [x] Draft the next implementation change name and scope.
- [x] Run `ospec progress` and `ospec verify`.
