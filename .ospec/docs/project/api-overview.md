---
name: api-overview
title: "coro-vllm API Overview"
tags: ["project", "api", "overview", "coro-vllm", "openai"]
---

# coro-vllm API 总览

## OpenAI 兼容 HTTP API

coro-vllm 对外提供与 OpenAI 兼容的 REST API，计划优先实现以下端点：

| 端点 | 方法 | 说明 |
|---|---|---|
| `/v1/chat/completions` | POST | Chat completions，支持 streaming |
| `/v1/completions` | POST | Text completions，支持 streaming |
| `/v1/models` | GET | 列出可用模型 |
| `/health` | GET | 健康检查 |
| `/metrics` | GET | Prometheus 指标 |

## 第一阶段 API 范围

第一阶段以 `/v1/chat/completions` 的 streaming 模式为主，支持常见参数：

- `model`
- `messages`
- `max_tokens`
- `temperature` / `top_p` / `top_k`
- `stream`
- `stop`
- `frequency_penalty` / `presence_penalty`
- `seed`

不支持的参数将在 HTTP 层返回 `400 Bad Request` 或忽略并记录警告。

## 内部 ZMQ API

C++ frontend 与 Python wrapper 之间的消息基于 vLLM V1 的 `EngineCoreRequest` / `EngineCoreOutput` 语义。

### EngineCoreRequest（C++ → wrapper）

| 字段 | 类型 | 说明 |
|---|---|---|
| `request_id` | string | 唯一请求 ID |
| `prompt_token_ids` | list[int] \| null | 已分词的 prompt |
| `mm_features` | list \| null | 多模态特征（第一阶段可 null） |
| `sampling_params` | object \| null | temperature、max_tokens 等 |
| `pooling_params` | object \| null | 仅用于 embedding（第一阶段可 null） |
| `arrival_time` | float | 到达时间戳 |
| `lora_request` | object \| null | LoRA 请求（第一阶段可 null） |
| `cache_salt` | string \| null | prefix cache salt |
| `data_parallel_rank` | int \| null | DP rank |
| `priority` | int | 请求优先级 |
| `trace_headers` | dict \| null | trace headers |

### EngineCoreOutput（wrapper → C++）

| 字段 | 类型 | 说明 |
|---|---|---|
| `request_id` | string | 对应请求 ID |
| `new_token_ids` | list[int] | 本 step 新增 token ids |
| `new_logprobs` | object \| null | 可选 logprobs |
| `finish_reason` | int \| null | 0=stop, 1=length, 2=abort, 3=error, 4=repetition |
| `stop_reason` | int/string \| null | stop token/string |
| `events` | list \| null | 调度事件 |
| `prefill_stats` | object \| null | prefill 统计 |
| `num_nans_in_logits` | int | logits NaN 计数 |

### 控制消息

除了 ADD/OUTPUT，C++ frontend 还需支持：

- `ABORT`：取消指定 `request_id`。
- `UTILITY`：保留给未来扩展（如健康检查、统计信息）。

## 数据流时序

```
Client          C++ Frontend        Python Wrapper      vLLM Engine
  │                  │                    │                  │
  │ POST /v1/chat/   │                    │                  │
  │ completions      │                    │                  │
  │─────────────────▶│                    │                  │
  │                  │ EngineCoreRequest  │                  │
  │                  │ (ADD)              │                  │
  │                  │───────────────────▶│                  │
  │                  │                    │ AsyncLLM.add()   │
  │                  │                    │─────────────────▶│
  │                  │                    │ EngineCoreOutputs│
  │                  │ EngineCoreOutput   │◀─────────────────│
  │                  │◀───────────────────│                  │
  │ SSE chunk        │                    │                  │
  │◀─────────────────│                    │                  │
  │                  │        ...         │       ...        │
  │                  │                    │                  │
  │                  │ EngineCoreOutput   │                  │
  │                  │ (finish_reason)    │                  │
  │                  │◀───────────────────│                  │
  │ [DONE]           │                    │                  │
  │◀─────────────────│                    │                  │
```

## 下一阶段扩展

- 非 streaming completions
- `/v1/embeddings`
- tool calling / function calling
- LoRA 动态加载
- 多模态输入
