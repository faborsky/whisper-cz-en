# whisper-cz-en

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · [🇪🇸 Español](README.es.md) · [🇧🇷 Português](README.pt-BR.md) · **🇩🇪 Deutsch** · [🇫🇷 Français](README.fr.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇯🇵 日本語](README.ja.md) · [🇸🇪 Svenska](README.sv.md) · [🇳🇴 Norsk](README.nb.md) · [🇩🇰 Dansk](README.da.md)

Lokale Transkription von Audio und Video auf **Tschechisch** und **Englisch** mit [whisper.cpp](https://github.com/ggml-org/whisper.cpp) unter macOS. Für alle, die einen Podcast, ein Interview, einen Vortrag oder ein Video transkribieren wollen, ohne die Aufnahmen in die Cloud zu laden oder pro Minute zu zahlen.

Läuft offline und nutzt die GPU von Macs mit Apple Silicon. Whisper wiederholt bei Stille gern denselben Text in Schleife; die Skripte verhindern das, indem sie das Audio in Fünf-Minuten-Stücke schneiden und eine Spracherkennung vorschalten.

Autor: [Jindřich Fáborský](https://www.faborsky.com)

## Was es kann

- Tschechisch und Englisch: `prepsat.sh` transkribiert Tschechisch, `transcribe.sh` Englisch.
- Nimmt jedes Format, das ffmpeg lesen kann (MP4, MOV, MP3, M4A, WAV…), und konvertiert es selbst.
- Zwei Ausgaben auf einmal: Text (`.md`/`.txt`) und Untertitel (`.srt`) mit korrekten Zeitstempeln.
- Schutz vor Halluzinationen: Fünf-Minuten-Stücke, Silero VAD und angepasste Decoder-Parameter.
- Alles lokal: Die Aufnahmen verlassen deinen Rechner nicht. Gebaut für Claude Code, funktioniert aber auch im Terminal.

## Schnellstart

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

Die vollständige Dokumentation (Voraussetzungen, Installation Schritt für Schritt, Fehlerbehebung) gibt es auf Englisch: **[README.md](../README.md)**.

## Lizenz

MIT · [LICENSE](../LICENSE)

## Autor

[Jindřich Fáborský](https://www.faborsky.com), Marketer und Dozent aus Brno, Tschechien. Ich bringe Marketern bei, mit KI eigene Tools zu bauen.
