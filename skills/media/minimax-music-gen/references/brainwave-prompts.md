# Brainwave Music Prompts — MiniMax Music 2.6

Verified working prompts for alpha/theta/delta brainwave generation.

## Alpha Waves (8–14 Hz) — 放松、入睡、专注

**用途：** 睡前助眠、冥想、深度放松、提升创意专注

**推荐 Prompt（英文）：**
```
Ambient sleep music, 60 BPM steady rhythm, binaural alpha wave tones at 10Hz
embedded in warm synth pads, gentle pink noise texture, soft nature sounds of
rainfall, slow evolving harmonic overtones, no drums, no sudden changes,
deeply calming, meditative, activating alpha brain waves, dreamlike
atmosphere, perfect for deep relaxation and sleep
```

**实测输出：** ~42 秒纯音乐（API 限制），可 FFmpeg 循环拼接至任意时长

## 脑波音乐 Prompt 核心要素

| 要素 | 作用 | 示例词汇 |
|------|------|---------|
| 目标频率 | 明确 Hz 数 | `10Hz alpha`, `4Hz theta`, `1Hz delta` |
| 节拍速度 | 配合脑波 | `60 BPM` (深睡) / `40 BPM` (θ波) |
| 音色调性 | 温暖/冷调 | `warm synth pads`, `crystalline tones` |
| 噪音纹理 | 诱导放松 | `pink noise`, `white noise`, `brown noise` |
| 自然声响 | 增加沉浸 | `rainfall`, `ocean waves`, `forest ambiance` |
| 变化率 | 禁止突变 | `no sudden changes`, `slow evolving`, `gradual` |
| 禁止元素 | 排除干扰 | `no drums`, `no percussion`, `no bass drops` |

## 其他脑波频段 Prompt 参考

### Theta 波 (4–8 Hz) — 深度冥想、梦境、创意
```
Deep theta wave meditation music, 40 BPM, binaural beats at 6Hz,
ancient singing bowl overtones, soft forest rain, absolutely no sudden
changes, profoundly hypnotic, for deep trance and lucid dreaming
```

### Delta 波 (0.5–4 Hz) — 深度睡眠、疗愈
```
Delta wave sleep music, 20 BPM, binaural beats at 2Hz embedded in deep
warm bass drones, soft pink noise, no melody, no drums, purely
therapeutic, for deep restorative sleep and cellular healing
```

### Beta 波 (14–30 Hz) — 专注、警觉、能量
```
Focus enhancement music, 85 BPM, binaural beta waves at 18Hz,
clean modern ambient synth, minimal structure, no vocals,
sharp cognitive enhancement, perfect for studying and concentration
```

## 关键发现（2026-05-03 实测）

1. **MiniMax 对脑波音乐的生成能力有限**：模型擅长旋律/人声类音乐，纯粉红噪音+binaural tone 的"功能性"音乐生成质量不稳定
2. **推荐方案**：MiniMax 生成氛围铺底（约42秒），再用 FFmpeg 循环拼接 + 混音加入真实的粉红噪音和白噪音
3. **YouTube 替代**：如需真正有效的脑波音乐（时长自由），优先从 YouTube 寻找专门脑波频道（如 "The Power Of You" 的 Alpha Trance 系列），Safari 打开自行判断
4. **Safari 打开命令**：`open -a Safari "https://www.youtube.com/watch?v=VIDEO_ID"`
