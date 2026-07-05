---
feature: implement-minimal-cpp-frontend-and-wrapper
created: 2026-07-05
optional_steps: []
---

## Context References

**Project docs:**
- 项目概览: [.ospec/docs/project/overview.md](../../../docs/project/overview.md)
- 技术栈: [.ospec/docs/project/tech-stack.md](../../../docs/project/tech-stack.md)
- 架构说明: [.ospec/docs/project/architecture.md](../../../docs/project/architecture.md)
- 模块地图: [.ospec/docs/project/module-map.md](../../../docs/project/module-map.md)
- API 总览: [.ospec/docs/project/api-overview.md](../../../docs/project/api-overview.md)

**Related docs:**
- 已归档研究 change：`changes/archived/2026-07/2026-07-05/research-vllm-engine-api-and-architecture`
- [`/AGENTS.md`](/AGENTS.md)

## Task Checklist

### Phase 1: Evaluation Baseline
- [x] 创建 `benchmarks/` 目录。
- [x] 确定 benchmark 工具：`vllm-bench` 或自研 `bench_client.py`。
- [x] 编写 `benchmarks/run_baseline.py`：解析参数、启动 `vllm serve`、运行 benchmark、收集指标、输出 CSV。
- [x] 选择模型：`hugging-quants/Meta-Llama-3.1-8B-Instruct-AWQ-INT4`。
- [x] 确定负载参数：并发数、请求总数、输入/输出 token 长度。
- [ ] 在 RTX 4050 上实际运行基线并记录结果（blocked：CUDA 驱动/PyTorch 运行时版本不匹配，需升级 Windows NVIDIA 驱动）。
- [x] 创建 `benchmarks/README.md`：环境、命令、结果表格、已知限制。
- [ ] 更新 `.ospec/SKILL.md` 与 `SKILL.index.json`。

### Phase 2: Minimal C++ Frontend + Python Wrapper
- [ ] 创建 `xmake.lua`：C++23、添加 `asio`、`cppzmq`、`msgpack-cxx`、`nlohmann_json`。
- [ ] 创建 `python/wrapper.py`：ZMQ ROUTER、AsyncLLM、ADD/ABORT/OUTPUT 转发。
- [ ] 创建 `src/main.cpp` 与最小模块：HTTP server、ZMQ client、OpenAI handler。
- [ ] 端到端冒烟测试：C++ frontend → wrapper → vLLM → SSE stream。
- [ ] 同一 benchmark 在 coro-vllm 上跑通。
- [ ] 更新项目文档与 SKILL.md。
- [ ] 运行 `ospec index build` 与 `ospec verify`。
