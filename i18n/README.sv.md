# whisper-cz-en

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · [🇪🇸 Español](README.es.md) · [🇧🇷 Português](README.pt-BR.md) · [🇩🇪 Deutsch](README.de.md) · [🇫🇷 Français](README.fr.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇯🇵 日本語](README.ja.md) · **🇸🇪 Svenska** · [🇳🇴 Norsk](README.nb.md) · [🇩🇰 Dansk](README.da.md)

Lokal transkribering av ljud och video på **tjeckiska** och **engelska** med [whisper.cpp](https://github.com/ggml-org/whisper.cpp) på macOS. För dig som behöver skriva ut en podd, en intervju, en föreläsning eller en video utan att ladda upp inspelningarna i molnet eller betala per minut.

Fungerar offline och använder GPU:n i Mac-datorer med Apple Silicon. Whisper upprepar gärna samma text om och om igen vid tystnad; skripten förhindrar det genom att dela upp ljudet i femminutersbitar och köra röstdetektering först.

Författare: [Jindřich Fáborský](https://www.faborsky.com)

## Vad det gör

- Tjeckiska och engelska: `prepsat.sh` transkriberar tjeckiska, `transcribe.sh` engelska.
- Tar emot alla format som ffmpeg kan läsa (MP4, MOV, MP3, M4A, WAV…) och konverterar själv.
- Två utdata på en gång: text (`.md`/`.txt`) och undertexter (`.srt`) med korrekta tidskoder.
- Skydd mot hallucinationer: femminutersbitar, Silero VAD och justerade avkodarparametrar.
- Allt lokalt: inspelningarna lämnar aldrig din dator. Byggt för Claude Code, men fungerar också direkt i terminalen.

## Snabbstart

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

Den fullständiga dokumentationen (krav, installation steg för steg, felsökning) finns på engelska: **[README.md](../README.md)**.

## Licens

MIT · [LICENSE](../LICENSE)

## Författare

[Jindřich Fáborský](https://www.faborsky.com), marknadsförare och utbildare från Brno i Tjeckien. Jag lär marknadsförare att bygga egna verktyg med AI.
