# whisper-cz-en

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · [🇪🇸 Español](README.es.md) · [🇧🇷 Português](README.pt-BR.md) · [🇩🇪 Deutsch](README.de.md) · **🇫🇷 Français** · [🇨🇳 简体中文](README.zh-CN.md) · [🇯🇵 日本語](README.ja.md) · [🇸🇪 Svenska](README.sv.md) · [🇳🇴 Norsk](README.nb.md) · [🇩🇰 Dansk](README.da.md)

Transcription locale d'audio et de vidéo en **tchèque** et en **anglais** avec [whisper.cpp](https://github.com/ggml-org/whisper.cpp) sur macOS. Pour tous ceux qui doivent transcrire un podcast, une interview, une conférence ou une vidéo sans envoyer leurs enregistrements dans le cloud ni payer à la minute.

Fonctionne hors ligne et utilise le GPU des Mac Apple Silicon. Whisper a tendance à répéter le même texte en boucle pendant les silences ; ces scripts l'évitent en découpant l'audio en tranches de cinq minutes et en détectant la parole.

Auteur: [Jindřich Fáborský](https://www.faborsky.com)

## Ce qu'il fait

- Tchèque et anglais : `prepsat.sh` transcrit le tchèque, `transcribe.sh` l'anglais.
- Accepte tout format lisible par ffmpeg (MP4, MOV, MP3, M4A, WAV…) et le convertit tout seul.
- Deux sorties d'un coup : texte (`.md`/`.txt`) et sous-titres (`.srt`) avec des horodatages corrects.
- Protection contre les hallucinations : tranches de cinq minutes, Silero VAD et paramètres du décodeur ajustés.
- Tout en local : les enregistrements ne quittent pas ton ordinateur. Conçu pour Claude Code, fonctionne aussi dans le terminal.

## Démarrage rapide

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

La documentation complète (prérequis, installation pas à pas, dépannage) est en anglais : **[README.md](../README.md)**.

## Licence

MIT · [LICENSE](../LICENSE)

## Auteur

[Jindřich Fáborský](https://www.faborsky.com), marketeur et formateur à Brno, en République tchèque. J'apprends aux marketeurs à créer leurs propres outils avec l'IA.
