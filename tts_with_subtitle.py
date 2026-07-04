"""
交互式 edge-tts 脚本：
1. 选择语言和发音人
2. 选择输入方式：手动粘贴文字（Fin. 结束）或读取 .txt 文件
3. 生成音频和字幕，输出到 output/ 文件夹

安装依赖：
    pip install edge-tts

用法：
    python tts_with_subtitle.py
"""

import asyncio
import os
import sys
from datetime import datetime
import edge_tts

OUTPUT_DIR = "output"
TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
OUTPUT_AUDIO = os.path.join(OUTPUT_DIR, f"{TIMESTAMP}.mp3")
OUTPUT_SRT = os.path.join(OUTPUT_DIR, f"{TIMESTAMP}.srt")

END_MARKER = "Fin."


PRESET_LOCALES = [
    ("zh-CN",  "中文（中国）"),
    ("zh-TW",  "中文（台湾）"),
    ("zh-HK",  "中文（香港）"),
    ("en-US",  "英语（美国）"),
    ("en-GB",  "英语（英国）"),
    ("ja-JP",  "日语"),
    ("ko-KR",  "韩语"),
    ("fr-FR",  "法语"),
    ("de-DE",  "德语"),
    ("es-ES",  "西班牙语"),
]


def choose_locale() -> str:
    print("\n请选择语言：\n")
    for i, (code, label) in enumerate(PRESET_LOCALES, 1):
        print(f"  [{i:2}] {code:<8} {label}")
    print(f"  [ 0] 手动输入地区码（如 pt-BR、ru-RU）")

    while True:
        choice = input(f"\n请输入编号（回车默认 1）: ").strip()
        if choice == "":
            return PRESET_LOCALES[0][0]
        if choice == "0":
            while True:
                code = input("请输入地区码：").strip()
                if code:
                    return code
                print("地区码不能为空，请重新输入。")
        if choice.isdigit() and 1 <= int(choice) <= len(PRESET_LOCALES):
            return PRESET_LOCALES[int(choice) - 1][0]
        print("输入无效，请重新输入。")


async def choose_voice() -> str:
    locale = choose_locale()

    print(f"\n正在拉取发音人列表（{locale}）...")
    all_voices = await edge_tts.list_voices()
    voices = [v for v in all_voices if v["Locale"].startswith(locale)]
    voices.sort(key=lambda v: v["Locale"])

    if not voices:
        print(f"未找到地区码 {locale!r} 对应的发音人，退出。")
        sys.exit(1)

    print(f"\n共找到 {len(voices)} 个发音人：\n")
    for i, v in enumerate(voices, 1):
        gender = v["Gender"]
        loc = v["Locale"]
        name = v["ShortName"]
        friendly = v.get("FriendlyName", "")
        print(f"  [{i:2}] {name:<28} {loc:<8} {gender:<8} {friendly}")

    while True:
        choice = input(f"\n请输入编号选择发音人 (1-{len(voices)}，回车默认用 1): ").strip()
        if choice == "":
            return voices[0]["ShortName"]
        if choice.isdigit() and 1 <= int(choice) <= len(voices):
            return voices[int(choice) - 1]["ShortName"]
        print("输入无效，请重新输入。")


def choose_input_mode() -> str:
    print("\n请选择输入方式：\n")
    print("  [1] 手动输入 / 粘贴文字")
    print("  [2] 从 .txt 文件读取")

    while True:
        choice = input("\n请输入编号（回车默认 1）: ").strip()
        if choice in ("", "1"):
            return "manual"
        if choice == "2":
            return "file"
        print("输入无效，请重新输入。")


def read_text_from_file() -> str:
    path = input("\n请输入或拖入 .txt 文件路径：").strip().strip("'\"")
    if not os.path.isfile(path):
        print(f"错误：找不到文件 {path}")
        sys.exit(1)
    ext = os.path.splitext(path)[1].lower()
    if ext != ".txt":
        print(f"错误：仅支持 .txt 文件（收到 {ext}）。\nMarkdown 的标记符号可能干扰 TTS，暂不支持 .md 文件。")
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()


def read_multiline_text() -> str:
    """从终端读取多行文字，单独一行输入 Fin. 表示结束"""
    print(f"\n请粘贴或输入要合成的文字（支持多行，包括文字中间的空行）：")
    print(f"粘贴/输入完成后，另起一行输入 {END_MARKER} 并回车即可结束：\n")
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == END_MARKER:
            break
        lines.append(line)
    return "\n".join(lines).strip()


async def synthesize(text: str, voice: str):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    communicate = edge_tts.Communicate(text, voice)
    submaker = edge_tts.SubMaker()

    with open(OUTPUT_AUDIO, "wb") as audio_file:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_file.write(chunk["data"])
            elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                submaker.feed(chunk)

    with open(OUTPUT_SRT, "w", encoding="utf-8") as srt_file:
        srt_file.write(submaker.get_srt())

    print(f"\n✅ 音频已保存到 {OUTPUT_AUDIO}")
    print(f"✅ 字幕已保存到 {OUTPUT_SRT}")


async def main():
    voice = await choose_voice()

    mode = choose_input_mode()
    if mode == "file":
        text = read_text_from_file()
    else:
        text = read_multiline_text()

    if not text:
        print("没有输入任何文字，退出。")
        sys.exit(1)

    print(f"\n使用发音人：{voice}，正在合成...")
    await synthesize(text, voice)


if __name__ == "__main__":
    asyncio.run(main())