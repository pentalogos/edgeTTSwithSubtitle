# edgeTTSwithSubtitle

用免费的 [edge-tts](https://github.com/rany2/edge-tts)（调用微软 Edge 内置在线语音合成服务）把文字转成语音，并自动生成带时间戳的 SRT 字幕，方便直接导入剪辑软件。

## 特性

- 完全免费
- 交互式选择语言（内置常用语言预设，支持手动输入任意地区码）和发音人
- 支持多行文字粘贴输入，或直接拖入 `.txt` 文件
- 基于 `WordBoundary` / `SentenceBoundary` 生成精确到毫秒的 SRT 字幕
- 输出文件统一保存到 `output/` 文件夹，带时间戳命名，多次运行不覆盖
- 一键脚本自动创建虚拟环境、安装依赖，无需手动管理 Python 环境

## 环境要求

- Python 3
- macOS / Linux（Windows 用户可参考下方手动运行方式）

## 快速开始

```bash
git clone https://github.com/pentalogos/edgeTTSwithSubtitle.git
cd edgeTTSwithSubtitle
chmod +x run.sh
./run.sh
```

首次运行会自动创建虚拟环境并安装依赖，之后再运行会直接复用已有环境。

## 使用流程

1. **选择语言**：从预设列表选择（默认普通话），或输入 `0` 手动填写地区码（如 `pt-BR`）
2. **选择发音人**：显示该语言下所有可用发音人，输入编号选择（直接回车默认第一个）
3. **选择输入方式**：
   - **[1] 手动输入 / 粘贴**：粘贴文字后，另起一行输入 `Fin.` 并回车结束
   - **[2] 从 .txt 文件读取**：在提示出现后，直接将文件拖入终端（或粘贴路径）并回车
4. 等待合成完成，输出文件保存到 `output/` 文件夹：
   - `output/YYYYMMDD_HHMMSS.mp3` —— 合成的语音
   - `output/YYYYMMDD_HHMMSS.srt` —— 对应的时间戳字幕

文件名带时间戳，多次运行不会互相覆盖。

## 手动运行（不使用 run.sh）

```bash
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install edge-tts
python tts_with_subtitle.py
```

## License

MIT
