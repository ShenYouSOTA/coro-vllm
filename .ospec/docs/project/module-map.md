---
name: module-map
title: "coro-vllm Module Map"
tags: ["project", "modules", "map", "coro-vllm"]
---

# coro-vllm 模块地图

## 目录结构（规划）

```
coro-vllm/
├── src/
│   ├── main.cpp                 # C++ 可执行入口
│   ├── server/
│   │   └── server.cpp/.hpp      # HTTP server 启动与生命周期
│   ├── http/
│   │   ├── router.cpp/.hpp      # 路由分发
│   │   ├── request.cpp/.hpp     # HTTP 请求解析
│   │   └── response.cpp/.hpp    # HTTP 响应与 chunked encoding
│   ├── openai/
│   │   ├── chat_completions.cpp/.hpp  # /v1/chat/completions 处理
│   │   ├── completions.cpp/.hpp       # /v1/completions 处理
│   │   ├── models.cpp/.hpp            # /v1/models 处理
│   │   └── streaming.cpp/.hpp         # SSE/streaming chunk 生成
│   ├── zmq/
│   │   ├── client.cpp/.hpp      # ZMQ DEALER client
│   │   └── protocol.cpp/.hpp    # EngineCoreRequest/Output 编解码
│   ├── scheduler/
│   │   └── request_queue.cpp/.hpp  # 请求排队与取消
│   ├── metrics/
│   │   └── exporter.cpp/.hpp    # Prometheus/OpenMetrics 指标
│   └── utils/
│       └── config.cpp/.hpp      # 配置解析与日志
├── python/
│   └── wrapper.py               # Python 推理 wrapper
├── xmake.lua                    # 构建配置（唯一构建真相源）
├── benchmarks/
│   └── README.md                # 评测方案与结果
└── AGENTS.md                    # 项目约定
```

## 模块职责

| 模块 | 职责 | 主要对外接口 |
|---|---|---|
| `server` | 启动 asio io_context、监听端口、挂载 handler | `run_server(port)` |
| `http` | HTTP/1.1 解析、路由、请求/响应封装 | `HttpRequest`, `HttpResponse` |
| `openai` | OpenAI 兼容 API 协议实现 | `handle_chat_completions`, `build_sse_chunk` |
| `zmq` | 与 Python wrapper 的 ZMQ+msgpack 通信 | `ZmqClient::send_request`, `ZmqClient::recv_outputs` |
| `scheduler` | 请求排队、超时、取消、流控 | `RequestQueue::add`, `RequestQueue::abort` |
| `metrics` | 指标收集与导出 | `Metrics::record_ttft`, `Metrics::render` |
| `utils` | 配置、日志、错误处理 | `Config`, `Logger` |
| `python/wrapper` | 持有 vLLM AsyncLLM，转发 ZMQ 消息 | `main()`, `serve_zmq()` |

## 关键数据类型

- `EngineCoreRequest`：C++ 与 wrapper 之间的请求消息。
- `EngineCoreOutput`：wrapper 返回的增量输出消息。
- `OpenAIChatCompletionRequest`：HTTP 层接收的 JSON 请求。
- `OpenAIChatCompletionStreamResponse`：HTTP 层返回的 SSE chunk。

## 依赖关系

```
main.cpp
  └─ server
       ├─ http/router
       │    └─ openai/chat_completions
       │         ├─ zmq/client
       │         └─ scheduler/request_queue
       ├─ metrics/exporter
       └─ utils/config

python/wrapper.py
  └─ vllm.v1.engine.AsyncLLM
       └─ EngineCoreProc (ZMQ ROUTER)
```
