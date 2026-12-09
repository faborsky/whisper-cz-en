# whisper-cz-en

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · [🇪🇸 Español](README.es.md) · [🇧🇷 Português](README.pt-BR.md) · [🇩🇪 Deutsch](README.de.md) · [🇫🇷 Français](README.fr.md) · [🇨🇳 简体中文](README.zh-CN.md) · **🇯🇵 日本語** · [🇸🇪 Svenska](README.sv.md) · [🇳🇴 Norsk](README.nb.md) · [🇩🇰 Dansk](README.da.md)

macOS 上で [whisper.cpp](https://github.com/ggml-org/whisper.cpp) を使い、**チェコ語**と**英語**の音声・動画をローカルで文字起こしするツールです。ポッドキャスト、インタビュー、講義、動画を文字にしたいけれど、録音をクラウドに上げたくない、分単位で課金されたくない人向け。

オフラインで動作し、Apple Silicon の Mac では GPU を使います。Whisper は無音部分で同じ文を繰り返しがちですが、このスクリプトは音声を 5 分ごとに区切り、音声区間検出をかけることでそれを防ぎます。

作者：[Jindřich Fáborský](https://www.faborsky.com)

## できること

- チェコ語と英語：`prepsat.sh` がチェコ語、`transcribe.sh` が英語を文字起こしします。
- ffmpeg が読める形式なら何でも可（MP4、MOV、MP3、M4A、WAV…）。変換は自動です。
- テキスト（`.md`/`.txt`）と正しいタイムコード付き字幕（`.srt`）を同時に出力。
- ハルシネーション対策：5 分ごとの分割、Silero VAD、調整済みのデコーダー設定。
- すべてローカル処理で、録音がパソコンの外に出ることはありません。Claude Code 向けに作っていますが、ターミナルから直接も使えます。

## クイックスタート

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

完全なドキュメント（動作環境、インストール手順、トラブルシューティング）は英語です：**[README.md](../README.md)**

## ライセンス

MIT · [LICENSE](../LICENSE)

## 作者

[Jindřich Fáborský](https://www.faborsky.com)、チェコ・ブルノ在住のマーケター・講師。マーケターが AI で自分のツールを作れるよう教えています。
