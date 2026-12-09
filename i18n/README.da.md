# whisper-cz-en

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · [🇪🇸 Español](README.es.md) · [🇧🇷 Português](README.pt-BR.md) · [🇩🇪 Deutsch](README.de.md) · [🇫🇷 Français](README.fr.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇯🇵 日本語](README.ja.md) · [🇸🇪 Svenska](README.sv.md) · [🇳🇴 Norsk](README.nb.md) · **🇩🇰 Dansk**

Lokal transskribering af lyd og video på **tjekkisk** og **engelsk** med [whisper.cpp](https://github.com/ggml-org/whisper.cpp) på macOS. Til dig, der skal transskribere en podcast, et interview, en forelæsning eller en video uden at uploade optagelserne til skyen eller betale per minut.

Kører offline og bruger GPU'en i Mac'er med Apple Silicon. Whisper gentager gerne den samme tekst igen og igen, når der er stille; scriptene forhindrer det ved at dele lyden op i femminutters stykker og køre stemmegenkendelse først.

Forfatter: [Jindřich Fáborský](https://www.faborsky.com)

## Hvad det gør

- Tjekkisk og engelsk: `prepsat.sh` transskriberer tjekkisk, `transcribe.sh` engelsk.
- Tager alle formater, ffmpeg kan læse (MP4, MOV, MP3, M4A, WAV…), og konverterer selv.
- To output på én gang: tekst (`.md`/`.txt`) og undertekster (`.srt`) med korrekte tidskoder.
- Beskyttelse mod hallucinationer: femminutters stykker, Silero VAD og justerede dekoderparametre.
- Alt lokalt: optagelserne forlader aldrig din computer. Bygget til Claude Code, men virker også direkte i terminalen.

## Hurtig start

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

Den fulde dokumentation (krav, installation trin for trin, fejlfinding) er på engelsk: **[README.md](../README.md)**.

## Licens

MIT · [LICENSE](../LICENSE)

## Forfatter

[Jindřich Fáborský](https://www.faborsky.com), marketingmand og underviser fra Brno i Tjekkiet. Jeg lærer marketingfolk at bygge deres egne værktøjer med AI.
