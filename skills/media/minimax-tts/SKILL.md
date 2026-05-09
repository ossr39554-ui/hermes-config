---
name: minimax-tts
description: MiniMax 文字转语音（TTS）—— 将文本合成语音。支持 WebSocket 流式（实时播放）和异步模式（长文本）。触发条件：用户提到语音合成、文字转语音、TTS、文本转语音、把文字变成语音、语音播报、数字人配音等。
---

# MiniMax 文字转语音（TTS）

## 核心信息

- **每日额度**：9,000 字符（北京时间 24:00 重置）
- **支持语言**：40 种语言（中文、粤语、英语、日语、韩语等）
- **WebSocket 流式**：单次最多 10,000 字符，适合实时播放
- **异步模式**：单次最多 100,000 字符，适合长文本

## 支持模型

| 模型 | 特点 | 适用场景 |
|------|------|---------|
| speech-2.8-hd | 情绪渲染最自然 | 高质量配音、数字人 |
| speech-2.8-turbo | 极速 + 音质好 | 语音聊天、实时对话 |
| speech-2.6-hd | 超低延时 | 低延迟需求 |
| speech-2.6-turbo | 便宜快 | 数字人、批量配音 |
| speech-02-hd | 复刻相似度高 | 克隆音色 |
| speech-02-turbo | 小语种能力强 | 多语言场景 |

## 工具选择

| 场景 | 推荐方式 |
|------|---------|
| 短文本实时播报（≤10,000字） | WebSocket 流式 |
| 长文本（≤100,000字） | 异步模式 |
| 需要字幕时间戳 | 异步模式 |
| 实时语音对话 | WebSocket |

## WebSocket 流式（推荐用于实时播报）

### 环境要求

需要安装 mpv 播放器（macOS: `brew install mpv`，Linux: `apt install mpv`）

### 请求示例

```python
import asyncio
import websockets
import json
import ssl
import subprocess
import os

MINIMAX_API_KEY = os.environ.get("MINIMAX_API_KEY")
MODEL = "speech-2.8-hd"
VOICE_ID = "male-qn-qingse"  # 可替换为其他音色 ID
FILE_FORMAT = "mp3"

class StreamAudioPlayer:
    def __init__(self):
        self.mpv_process = None

    def start_mpv(self):
        try:
            self.mpv_process = subprocess.Popen(
                ["mpv", "--no-cache", "--no-terminal", "--", "fd://0"],
                stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
            return True
        except FileNotFoundError:
            print("Error: mpv not found")
            return False

    def play_audio_chunk(self, hex_audio):
        if self.mpv_process and self.mpv_process.stdin:
            self.mpv_process.stdin.write(bytes.fromhex(hex_audio))
            self.mpv_process.stdin.flush()
            return True
        return False

    def stop(self):
        if self.mpv_process:
            self.mpv_process.stdin.close()
            self.mpv_process.wait(timeout=20)

async def tts_stream(text, output_path="output.mp3"):
    url = "wss://api.minimaxi.com/ws/v1/t2a_v2"
    headers = {"Authorization": f"Bearer {MINIMAX_API_KEY}"}
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE

    async with websockets.connect(url, additional_headers=headers, ssl=ssl_context) as ws:
        # 等待连接成功
        connected = json.loads(await ws.recv())
        if connected.get("event") != "connected_success":
            raise Exception("Connection failed")

        # 发送开始任务
        await ws.send(json.dumps({
            "event": "task_start",
            "model": MODEL,
            "voice_setting": {
                "voice_id": VOICE_ID,
                "speed": 1,
                "vol": 1,
                "pitch": 0,
                "english_normalization": False
            },
            "audio_setting": {
                "sample_rate": 32000,
                "bitrate": 128000,
                "format": FILE_FORMAT,
                "channel": 1
            }
        }))
        resp = json.loads(await ws.recv())
        if resp.get("event") != "task_started":
            raise Exception(f"Task start failed: {resp}")

        # 发送文本
        await ws.send(json.dumps({"event": "task_continue", "text": text}))

        # 接收音频流
        audio_data = b""
        while True:
            resp = json.loads(await ws.recv())
            if "data" in resp and resp["data"].get("audio"):
                audio_data += bytes.fromhex(resp["data"]["audio"])
            if resp.get("is_final"):
                break

    # 保存音频
    with open(output_path, "wb") as f:
        f.write(audio_data)
    return output_path

# 使用
asyncio.run(tts_stream("你好，这是一段测试语音。"))
```

## 异步模式（适合长文本）

### 流程

1. 调用创建任务 API → 获取 task_id
2. 轮询查询任务状态
3. 任务完成后用 file_id 下载音频

### 创建任务

```python
import requests
import json
import os

API_KEY = os.environ.get("MINIMAX_API_KEY")
URL = "https://api.minimaxi.com/v1/t2a_async_v2"

payload = json.dumps({
    "model": "speech-2.8-hd",
    "text": "要转换的文本内容...",
    "language_boost": "auto",  # 可选：强化某种语言
    "voice_setting": {
        "voice_id": "male-qn-qingse",
        "speed": 1,
        "vol": 10,
        "pitch": 1
    },
    "pronunciation_dict": {
        "tone": ["草地/(cao3)(di1)"]  # 可选：自定义读音
    },
    "audio_setting": {
        "audio_sample_rate": 32000,
        "bitrate": 128000,
        "format": "mp3",
        "channel": 2
    },
    "voice_modify": {
        "pitch": 0,
        "intensity": 0,
        "timbre": 0,
        "sound_effects": "spacious_echo"  # 可选：spacious_echo 等
    }
})

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

resp = requests.post(URL, headers=headers, data=payload)
task_id = resp.json()["data"]["task_id"]
```

### 查询任务状态

```python
resp = requests.get(
    f"https://api.minimaxi.com/v1/query/t2a_async_query_v2?task_id={task_id}",
    headers={"Authorization": f"Bearer {API_KEY}"}
)
# 返回: {"status": "pending|running|success|failed", "file_id": "..."}
# 成功时 file_id 用于下载音频
```

### 下载音频

```python
file_id = "从查询结果获取的file_id"
resp = requests.get(
    f"https://api.minimaxi.com/v1/files/retrieve_content?file_id={file_id}",
    headers={"Authorization": f"Bearer {API_KEY}"}
)
with open("output.mp3", "wb") as f:
    f.write(resp.content)
# 下载链接 9 小时内有效
```

### 文件输入方式（长文本）

如果文本超过限制，可先上传 zip 文件：

```python
# 1. 上传文件获取 file_id
resp = requests.post(
    "https://api.minimaxi.com/v1/files/upload",
    headers={"Authorization": f"Bearer {API_KEY}"},
    data={"purpose": "t2a_async_input"},
    files=[("file", ("text.zip", open("text.zip", "rb"), "application/zip"))]
)
text_file_id = resp.json()["data"]["file_id"]

# 2. 创建任务时用 text_file_id 替代 text
payload["text_file_id"] = text_file_id
del payload["text"]
```

## 高级参数

| 参数 | 说明 |
|------|------|
| `language_boost` | 强制某种语言，可选 `auto` |
| `pronunciation_dict` | 自定义多音字读音，格式 `["词/(读音)"]` |
| `voice_modify.pitch` | 音调偏移（-10~10） |
| `voice_modify.intensity` | 强度（-10~10） |
| `voice_modify.timbre` | 音色（-10~10） |
| `voice_modify.sound_effects` | 音效，如 `spacious_echo` |

## 字幕时间戳

异步任务成功返回后，可通过 `file_id` 下载音频，同时支持字幕精确到句的时间戳返回（请求时设置相关参数）。

## 常用音色 ID 参考

**详细音色列表（含所有语言）** → `references/voice-list.md`

| 场景 | 推荐音色 |
|------|---------|
| 中文男声-青年-清晰 | `male-qn-qingse` |
| 中文女声-甜美 | `female-tianmei` |
| 中文女声-御姐 | `female-yujie` |
| 中文男声-霸道 | `male-qn-badao` |
| 中文播报/解说 | `Chinese (Mandarin)_Male_Announcer` |
| 英文男声-可靠 | `English_Trustworthy_Man` |
| 英文女声-优雅 | `English_Graceful_Lady` |
| 日文女声-温柔 | `Japanese_KindLady` |
| 韩文女声-甜美 | `Korean_SweetGirl` |

## 注意事项

1. **额度重置**：每日 9,000 字符，北京时间 24:00 重置
2. **超时处理**：WebSocket 流式需保持网络稳定
3. **字符计算**：中英文均按字符计费
4. **mpv 安装**：WebSocket 实时播放需提前安装 mpv
5. **下载链接有效期**：异步模式 9 小时，及时下载

## 适用场景

- 文章/资讯音频化（文字转语音播报）
- 数字人配音
- 语音播报机器人
- 有声书制作
- 多语言配音
