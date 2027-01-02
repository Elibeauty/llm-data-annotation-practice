#!/bin/bash
# 音频体检脚本：对指定的 wav 文件批量测量客观指标
# 用法：./checkup.sh a01.wav b01.wav   或   ./checkup.sh *.wav
# 依赖：ffmpeg / ffprobe（macOS 可用 brew install ffmpeg）

if [ $# -eq 0 ]; then
  echo "用法：./checkup.sh <文件1.wav> [文件2.wav ...]"
  exit 1
fi

for f in "$@"; do
  echo "########## $f"

  # 1) 基本属性：采样率 / 声道 / 位深 / 时长
  ffprobe -v error -show_entries stream=sample_rate,channels,bits_per_sample:format=duration \
    -of default=noprint_wrappers=1 "$f" | tr '\n' ' '; echo

  # 2) 峰值 / RMS / Flat factor（Flat factor > 0 即削波）
  ffmpeg -hide_banner -i "$f" -af "astats=metadata=0:measure_perchannel=none" -f null - 2>&1 \
    | grep -E "Peak level|RMS level|Flat factor" | tr '\n' ' '; echo

  # 3) 综合响度 I / 响度范围 LRA / 真峰值 True Peak
  ffmpeg -hide_banner -i "$f" -af ebur128=peak=true -f null - 2>&1 \
    | grep -E "^ +(I|LRA|Peak):" | tr '\n' ' '; echo

  # 4) 高频带（>3400 Hz）RMS
  ffmpeg -hide_banner -i "$f" -af "highpass=f=3400,astats=metadata=0:measure_perchannel=none" -f null - 2>&1 \
    | grep "RMS level"

  # 5) 低频带（<300 Hz）RMS
  ffmpeg -hide_banner -i "$f" -af "lowpass=f=300,astats=metadata=0:measure_perchannel=none" -f null - 2>&1 \
    | grep "RMS level"
done
