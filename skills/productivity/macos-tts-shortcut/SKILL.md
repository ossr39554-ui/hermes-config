---
name: macos-tts-shortcut
description: macOS 上用 Edge-TTS 实现选中文字后键盘/右键朗读
triggers:
  - macOS TTS 快捷键
  - Edge-TTS 朗读
  - 选中文字右键朗读
---

# macOS TTS 快捷指令

## 触发条件
用户想给 macOS 配一个 TTS 朗读功能，通过右键菜单或键盘快捷键触发，选中文字后自动朗读。

## 核心技能：Edge-TTS

### 为什么用 Edge-TTS
- 免费，音质比 macOS 内置语音好一个档次
- 微软云端 API，不需要本地显卡
- 中文支持好（zh-CN-XiaoxiaoNeural 等多个音色）

### 安装
```bash
pip3 install edge-tts
```

### 正确 API（踩坑记录）
`edge_tts` 模块**没有** `tts()` 函数，正确用法：
```python
from edge_tts import Communicate

communicate = Communicate(text=text, voice=VOICE)
await communicate.save(output_file)
```

### 音色选择
| 音色 | 描述 |
|------|------|
| zh-CN-XiaoxiaoNeural | 女声，柔和（默认）|
| zh-CN-YunxiNeural | 男声，有点磁性 |
| zh-CN-XiaoyiNeural | 女声，偏年轻 |
| zh-CN-XiaobaiNeural | 男声，偏正式 |

### 播放
```bash
afplay output.mp3
```

---

## 方案选择

### 推荐：macOS Shortcuts（最简单可靠）

1. 打开 `快捷指令` App
2. `+` 新建快捷指令
3. 搜索「运行 Shell 脚本」拖进来
4. 命令填：`python3 /Users/rosess/tts_speak.py`
5. 右键「运行 Shell 脚本」→ 提供输入 → 作为 stdin
6. 点右上角 `···` → 添加快捷键（如 `⌃⌥⌘ S`）
7. 系统设置 → 隐私与安全性 → 辅助功能 → 确保快捷指令可运行

### 不推荐：Automator Service/Workflow
Automator workflow 的 plist 格式复杂，手动创建容易损坏。Quick Action 方式比 Service 更难搞。放弃这条路。

---

## 脚本位置
```
/Users/rosess/tts_speak.py
```

## 注意
- Edge-TTS 需要网络连接
- `rmdir()` 在某些 Python 版本不接受 `ignore_errors` 参数，用 `try/except OSError` 兼容
