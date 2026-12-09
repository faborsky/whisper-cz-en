# whisper-cz-en

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · [🇪🇸 Español](README.es.md) · [🇧🇷 Português](README.pt-BR.md) · [🇩🇪 Deutsch](README.de.md) · [🇫🇷 Français](README.fr.md) · **🇨🇳 简体中文** · [🇯🇵 日本語](README.ja.md) · [🇸🇪 Svenska](README.sv.md) · [🇳🇴 Norsk](README.nb.md) · [🇩🇰 Dansk](README.da.md)

在 macOS 上用 [whisper.cpp](https://github.com/ggml-org/whisper.cpp) 本地转录**捷克语**和**英语**的音频与视频。适合需要转录播客、访谈、讲座或视频，又不想把录音传到云端、也不想按分钟付费的人。

完全离线运行，在 Apple Silicon Mac 上使用 GPU 加速。Whisper 遇到静音时容易反复输出同一段文字；这些脚本把音频切成五分钟一段，并先做语音检测，从而避免这个问题。

作者：[Jindřich Fáborský](https://www.faborsky.com)

## 功能

- 捷克语和英语：`prepsat.sh` 转录捷克语，`transcribe.sh` 转录英语。
- 支持 ffmpeg 能读取的任何格式（MP4、MOV、MP3、M4A、WAV…），自动转换。
- 一次输出两种结果：纯文本（`.md`/`.txt`）和时间轴正确的字幕（`.srt`）。
- 防幻觉：五分钟分段、Silero VAD 和调整过的解码参数。
- 全部在本地完成，录音不会离开你的电脑。为 Claude Code 设计，也可以直接在终端使用。

## 快速开始

```bash
brew install cmake ffmpeg
git clone --recursive https://github.com/faborsky/whisper-cz-en.git
cd whisper-cz-en

cd whisper.cpp
cmake -B build -DGGML_METAL=ON
cmake --build build -j --config Release
cd models
bash download-ggml-model.sh large-v3
bash download-vad-model.sh silero-v6.2.0
cd ../..

./prepsat.sh recording.m4a               # → recording.md + recording.srt
./transcribe.sh lesson.mov               # → lesson.txt + lesson.srt
```

完整文档（系统要求、分步安装、故障排除）为英文：**[README.md](../README.md)**。

## 许可证

MIT · [LICENSE](../LICENSE)

## 作者

[Jindřich Fáborský](https://www.faborsky.com)，来自捷克布尔诺的营销人和讲师，教营销人员用 AI 自己做工具。
