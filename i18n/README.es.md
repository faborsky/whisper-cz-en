# whisper-cz-en

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · **🇪🇸 Español** · [🇧🇷 Português](README.pt-BR.md) · [🇩🇪 Deutsch](README.de.md) · [🇫🇷 Français](README.fr.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇯🇵 日本語](README.ja.md) · [🇸🇪 Svenska](README.sv.md) · [🇳🇴 Norsk](README.nb.md) · [🇩🇰 Dansk](README.da.md)

Transcripción local de audio y vídeo en **checo** e **inglés** con [whisper.cpp](https://github.com/ggml-org/whisper.cpp) en macOS. Para quien necesita transcribir un podcast, una entrevista, una clase o un vídeo sin subir las grabaciones a la nube ni pagar por minuto.

Funciona sin conexión y usa la GPU de los Mac con Apple Silicon. Whisper tiende a repetir el mismo texto en bucle cuando hay silencio; estos scripts lo evitan cortando el audio en tramos de cinco minutos y usando detección de voz.

Autor: [Jindřich Fáborský](https://www.faborsky.com)

## Qué hace

- Checo e inglés: `prepsat.sh` transcribe checo, `transcribe.sh` inglés.
- Acepta cualquier formato que lea ffmpeg (MP4, MOV, MP3, M4A, WAV…) y lo convierte solo.
- Dos salidas a la vez: texto (`.md`/`.txt`) y subtítulos (`.srt`) con tiempos correctos.
- Protección contra alucinaciones: tramos de cinco minutos, Silero VAD y parámetros del decodificador ajustados.
- Todo en local: las grabaciones no salen de tu ordenador. Pensado para Claude Code, funciona también desde la terminal.

## Inicio rápido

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

La documentación completa (requisitos, instalación paso a paso, solución de problemas) está en inglés: **[README.md](../README.md)**.

## Licencia

MIT · [LICENSE](../LICENSE)

## Autor

[Jindřich Fáborský](https://www.faborsky.com), marketer y formador de Brno, República Checa. Enseño a los marketers a crear sus propias herramientas con IA.
