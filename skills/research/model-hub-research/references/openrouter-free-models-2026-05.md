# OpenRouter 免费模型参考数据

> 数据截至：2026-05-07
> 来源：https://openrouter.ai/api/v1/models?free=true

## 筛选条件
- `pricing.prompt === "0" && pricing.completion === "0"`（完全免费）
- 排除音乐生成模型（Lyria）、OCR专用模型
- 关注 Chat、代码、数学推理三类场景

---

## 代码模型

| 模型 | ID | 上下文 | 说明 |
|------|----|--------|------|
| Qwen3 Coder 480B A35B | `qwen/qwen3-coder:free` | 262K | MoE代码专用，Agent工作流优化，支持Tool Use |
| Poolside Laguna M.1 | `poolside/laguna-m.1:free` | 131K | 旗舰编程Agent，支持工具调用和推理 |
| MiniMax M2.5 | `minimax/minimax-m2.5:free` | 196K | 编程+Agent能力，实战环境训练 |
| CoBuddy | `baidu/cobuddy:free` | 131K | 百度代码生成，低延迟，原生工具调用 |
| Poolside Laguna XS.2 | `poolside/laguna-xs.2:free` | 131K | 轻量编程Agent，工具调用+推理 |
| GPT-OSS 120B | `openai/gpt-oss-120b:free` | 131K | OpenAI开源MoE，Apache 2.0，通用强 |
| GPT-OSS 20B | `openai/gpt-oss-20b:free` | 131K | OpenAI开源轻量MoE，Apache 2.0 |
| Qwen3 Next 80B A3B | `qwen/qwen3-next-80b-a3b-instruct:free` | 262K | Qwen3快速响应版，代码+推理 |

---

## 通用 Chat 模型

| 模型 | ID | 上下文 | 说明 |
|------|----|--------|------|
| Hermes 3 405B | `nousresearch/hermes-3-llama-3.1-405b:free` | 131K | 通用大模型，Agent能力强，多轮对话优秀 |
| Llama 3.3 70B | `meta-llama/llama-3.3-70b-instruct:free` | 65K | Meta旗舰开源，多语言，生态成熟 |
| GLM-4.5 Air | `z-ai/glm-4.5-air:free` | 131K | 智谱轻量MoE，Agent专用优化 |
| Gemma 4 31B | `google/gemma-4-31b-it:free` | 262K | Google旗舰多模态Dense，可配推理模式 |
| Gemma 4 26B A4B | `google/gemma-4-26b-a4b-it:free` | 262K | Google MoE，3.8B激活达近31B质量 |
| Qwen3 Next 80B A3B | `qwen/qwen3-next-80b-a3b-instruct:free` | 262K | 无推理痕迹，快速响应，复杂任务 |
| Llama 3.2 3B | `meta-llama/llama-3.2-3b-instruct:free` | 131K | 轻量多语言，适合资源受限环境 |
| Owl Alpha | `openrouter/owl-alpha` | 1M+ | OpenRouter自研Foundation，Agent专用 |
| Ling-2.6-1T | `inclusionai/ling-2.6-1t:free` | 262K | 万亿参数旗舰Agent模型，高效执行 |
| Venice Uncensored | `cognitivecomputations/dolphin-mistral-24b-venice-edition:free` | 32K | Mistral 24B微调，无审查，自由输出 |
| GPT-OSS 120B | `openai/gpt-oss-120b:free` | 131K | OpenAI开源120B MoE，Apache 2.0 |
| GPT-OSS 20B | `openai/gpt-oss-20b:free` | 131K | OpenAI开源21B MoE，Apache 2.0 |

---

## 数学/推理模型

| 模型 | ID | 上下文 | 说明 |
|------|----|--------|------|
| Nemotron 3 Super 120B | `nvidia/nemotron-3-super-120b-a12b:free` | 262K | NVIDIA 120B混合MoE，激活12B，复杂推理强 |
| Magistral Medium | `mistralai/magistral-medium-2509` | 131K | Mistral首款推理模型，长思维链 |
| Gemma 4 31B | `google/gemma-4-31b-it:free` | 262K | 可配Thinking模式，256K上下文 |
| Nemotron 3 Nano 30B | `nvidia/nemotron-3-nano-30b-a3b:free` | 256K | 推理专用MoE小模型，Agent优化 |
| Nemotron 3 Nano Omni | `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` | 256K | 多模态推理，图文视频输入 |
| LFM2.5-1.2B Thinking | `liquid/lfm-2.5-1.2b-thinking:free` | 32K | 轻量推理，Agent任务/数据提取，边缘可跑 |
| Tencent Hy3 Preview | `tencent/hy3-preview:free` | 262K | 腾讯MoE，可配推理级别（关/低/高） |
| Nemotron Nano 9B V2 | `nvidia/nemotron-nano-9b-v2:free` | 128K | NVIDIA统一推理+非推理，-thinking开关 |

---

## 多模态模型

| 模型 | ID | 上下文 | 说明 |
|------|----|--------|------|
| Nemotron Nano 12B VL | `nvidia/nemotron-nano-12b-v2-vl:free` | 128K | 视频理解+文档智能，Transformer-Mamba混合 |
| Gemma 4 31B | `google/gemma-4-31b-it:free` | 262K | 图文输入，Google旗舰Dense多模态 |
| Nemotron 3 Nano Omni | `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` | 256K | 企业级多模态Agent |

---

## 已排除的非文本模型

| 模型 | ID | 说明 |
|------|----|------|
| Lyria 3 Pro Preview | `google/lyria-3-pro-preview` | 音乐生成，$0.08/首 |
| Lyria 3 Clip Preview | `google/lyria-3-clip-preview` | 音乐片段，$0.04/片段 |
| Qianfan-OCR-Fast | `baidu/qianfan-ocr-fast:free` | OCR专用模型 |

---

## 调用示例

```bash
curl https://openrouter.ai/api/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  -d '{
    "model": "qwen/qwen3-coder:free",
    "messages": [{"role": "user", "content": "用Python写一个快速排序"}]
  }'
```
