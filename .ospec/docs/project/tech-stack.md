---
name: tech-stack
title: "coro-vllm Tech Stack"
tags: ["project", "tech-stack", "coro-vllm"]
---

# coro-vllm 技术栈

## 项目

- **Project**: coro-vllm
- **目标语言**: C++23
- **构建系统**: xmake
- **推理后端**: vLLM（Python wrapper）
- **通信协议**: ZMQ + msgpack

## C++ 层

| 依赖 | 用途 | 来源 |
|---|---|---|
| asio | 异步 HTTP/TCP 网络与协程 | xmake package |
| cppzmq | ZMQ C++ 封装 | xmake package |
| msgpack-cxx | msgpack 序列化/反序列化 | xmake package |
| nlohmann_json | JSON 处理（OpenAI 协议） | xmake package |
| C++23 标准库 | `std::format`、`std::jthread`、协程等 | 系统编译器 |

## Python 层

| 组件 | 用途 |
|---|---|
| vLLM | 推理引擎（`AsyncLLM` / `vllm.v1.engine`） |
| pyzmq | wrapper 侧 ZMQ socket |
| msgspec | wrapper 侧 msgpack 编解码（与 vLLM 内部保持一致） |

## 工具链要求

- GCC >= 13 或 Clang >= 16（完整 C++23 支持）。
- Python 3.9+，已安装 vLLM 与依赖。
- xmake >= 2.8（支持 `add_requires` 与 C++23）。

## 构建命令

```bash
xmake              # 构建
xmake -r           # 重建
xmake run          # 构建并运行 C++ frontend
xmake test         # 运行测试目标
xmake f -m release # release 配置
xmake f -m debug   # debug 配置
```

## Python wrapper 启动

```bash
python python/wrapper.py --model meta-llama/Llama-3.1-8B-Instruct --zmq-port 5555
```

## 评测基准

- 原生 vLLM：`vllm serve <model> --port 8000`
- 本方案：先启动 wrapper，再启动 C++ frontend 在 8000 端口。
- 使用 `vllm-bench` 或 `genai-bench` 比较 TTFT / TPOT / throughput / CPU / 内存。
