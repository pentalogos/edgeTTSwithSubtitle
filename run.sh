#!/bin/bash

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$SCRIPT_DIR/venv"

if [ ! -d "$VENV_DIR" ]; then
    echo "首次运行，正在创建虚拟环境..."
    python3 -m venv "$VENV_DIR"
fi

source "$VENV_DIR/bin/activate"

pip3 install edge-tts

echo "环境准备完毕，启动 tts_with_subtitle.py"
echo "----------------------------------------"
python "$SCRIPT_DIR/tts_with_subtitle.py" "$@"

deactivate
