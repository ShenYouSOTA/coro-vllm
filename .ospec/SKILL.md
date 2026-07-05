---
name: coro-vllm
title: "coro-vllm Project"
tags: ["ospec", "project", "full", "coro-vllm", "vllm", "cpp23"]
---

# coro-vllm

> Layer: project root

## Project Overview

- **Project**: coro-vllm
- **Mode**: full
- **Status**: research phase completed, ready for first implementation change
- **Summary**: A C++23 OpenAI-compatible serving frontend for vLLM. The Python wrapper owns the vLLM engine; the C++ binary owns the HTTP frontend and talks to the wrapper over ZMQ+msgpack.

## Tech Stack

- C++23 (GCC >= 13 / Clang >= 16)
- xmake (build system)
- asio, cppzmq, msgpack-cxx, nlohmann_json
- vLLM (Python backend)
- pyzmq / msgspec (Python wrapper)

## Architecture

- **C++ Frontend**: HTTP server, OpenAI protocol handler, request scheduler, ZMQ DEALER client, metrics exporter.
- **Python Wrapper**: ZMQ ROUTER socket, `AsyncLLM` / `vllm.v1.engine` wrapper.
- **vLLM Engine Core**: Scheduler + Executor + GPU workers.

## Navigation

- Project overview: [docs/project/overview.md](docs/project/overview.md)
- Tech stack: [docs/project/tech-stack.md](docs/project/tech-stack.md)
- Architecture: [docs/project/architecture.md](docs/project/architecture.md)
- Module map: [docs/project/module-map.md](docs/project/module-map.md)
- API overview: [docs/project/api-overview.md](docs/project/api-overview.md)
- Docs hub: [docs/SKILL.md](docs/SKILL.md)
- AI guide: [for-ai/ai-guide.md](for-ai/ai-guide.md)

## Plugin Gates

- Read `.skillrc` before advancing an active change.
- If Stitch is enabled and the current change activates `stitch_design_review`, inspect `changes/active/<change>/artifacts/stitch/approval.json`.
- When Stitch approval is missing or its status is not `approved`, treat the change as blocked until design review is complete.

## Active Changes

- `research-vllm-engine-api-and-architecture` — completed research and planning docs.
- Next: `implement-minimal-cpp-frontend-and-wrapper` — bootstrap C++ HTTP server + Python wrapper ZMQ link.
