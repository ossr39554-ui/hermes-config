#!/usr/bin/env python3
"""TTS script using Edge-TTS. Reads clipboard text and speaks it aloud."""

import sys
import os
import tempfile
import asyncio
import subprocess
from edge_tts import Communicate

TMP_DIR = tempfile.mkdtemp()
OUTPUT_FILE = os.path.join(TMP_DIR, "tts_output.mp3")

# 声音列表（中文），可以切换
# zh-CN-XiaoxiaoNeural   - 女声，柔和（默认）
# zh-CN-YunxiNeural      - 男声，有点磁性
# zh-CN-XiaoyiNeural     - 女声，偏年轻
# zh-CN-XiaobaiNeural    - 男声，偏正式
VOICE = "zh-CN-XiaoxiaoNeural"


async def tts_speak(text: str):
    text = text.strip()
    if not text:
        print("No text to speak.")
        return

    print(f"Speaking: {text[:50]}{'...' if len(text) > 50 else ''}")

    try:
        communicate = Communicate(text=text, voice=VOICE)
        await communicate.save(OUTPUT_FILE)
        subprocess.run(["afplay", OUTPUT_FILE], check=True)
    except subprocess.CalledProcessError:
        # afplay failed, try with say as fallback
        subprocess.run(["say", text])
    finally:
        # cleanup
        try:
            if os.path.exists(OUTPUT_FILE):
                os.remove(OUTPUT_FILE)
            os.rmdir(TMP_DIR)
        except OSError:
            pass


def main():
    if len(sys.argv) > 1:
        # 从 stdin 或参数读取
        text = " ".join(sys.argv[1:])
    else:
        # 从剪贴板读取
        try:
            import subprocess
            text = subprocess.check_output(
                ["pbpaste"], text=True, stderr=subprocess.DEVNULL
            )
        except Exception:
            print("No text provided and clipboard empty.")
            sys.exit(1)

    asyncio.run(tts_speak(text))


if __name__ == "__main__":
    main()
