# whisper-cz-en

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · [🇪🇸 Español](README.es.md) · [🇧🇷 Português](README.pt-BR.md) · [🇩🇪 Deutsch](README.de.md) · [🇫🇷 Français](README.fr.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇯🇵 日本語](README.ja.md) · [🇸🇪 Svenska](README.sv.md) · **🇳🇴 Norsk** · [🇩🇰 Dansk](README.da.md)

Lokal transkribering av lyd og video på **tsjekkisk** og **engelsk** med [whisper.cpp](https://github.com/ggml-org/whisper.cpp) på macOS. For deg som trenger å transkribere en podkast, et intervju, en forelesning eller en video uten å laste opp opptakene til skyen eller betale per minutt.

Kjører offline og bruker GPU-en i Mac-er med Apple Silicon. Whisper gjentar gjerne den samme teksten om og om igjen når det er stille; skriptene hindrer det ved å dele lyden i femminuttersbiter og kjøre stemmedeteksjon først.

Forfatter: [Jindřich Fáborský](https://www.faborsky.com)

## Hva det gjør

- Tsjekkisk og engelsk: `prepsat.sh` transkriberer tsjekkisk, `transcribe.sh` engelsk.
- Tar imot alle formater ffmpeg kan lese (MP4, MOV, MP3, M4A, WAV…) og konverterer selv.
- To utdata samtidig: tekst (`.md`/`.txt`) og undertekster (`.srt`) med riktige tidskoder.
- Beskyttelse mot hallusinasjoner: femminuttersbiter, Silero VAD og justerte dekoderparametere.
- Alt lokalt: opptakene forlater aldri datamaskinen din. Laget for Claude Code, men fungerer også rett i terminalen.

## Hurtigstart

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

Den fullstendige dokumentasjonen (krav, installasjon steg for steg, feilsøking) er på engelsk: **[README.md](../README.md)**.

## Lisens

MIT · [LICENSE](../LICENSE)

## Forfatter

[Jindřich Fáborský](https://www.faborsky.com), markedsfører og underviser fra Brno i Tsjekkia. Jeg lærer markedsførere å bygge egne verktøy med AI.
