# whisper-cz-en

[🇬🇧 English](../README.md) · [🇨🇿 Čeština](../README.cs.md) · [🇪🇸 Español](README.es.md) · **🇧🇷 Português** · [🇩🇪 Deutsch](README.de.md) · [🇫🇷 Français](README.fr.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇯🇵 日本語](README.ja.md) · [🇸🇪 Svenska](README.sv.md) · [🇳🇴 Norsk](README.nb.md) · [🇩🇰 Dansk](README.da.md)

Transcrição local de áudio e vídeo em **tcheco** e **inglês** com [whisper.cpp](https://github.com/ggml-org/whisper.cpp) no macOS. Para quem precisa transcrever um podcast, uma entrevista, uma aula ou um vídeo sem mandar as gravações para a nuvem nem pagar por minuto.

Roda offline e usa a GPU dos Macs com Apple Silicon. O Whisper costuma repetir o mesmo texto em loop quando há silêncio; estes scripts evitam isso cortando o áudio em trechos de cinco minutos e usando detecção de voz.

Autor: [Jindřich Fáborský](https://www.faborsky.com)

## O que ele faz

- Tcheco e inglês: `prepsat.sh` transcreve tcheco, `transcribe.sh` inglês.
- Aceita qualquer formato que o ffmpeg leia (MP4, MOV, MP3, M4A, WAV…) e converte sozinho.
- Duas saídas de uma vez: texto (`.md`/`.txt`) e legendas (`.srt`) com tempos corretos.
- Proteção contra alucinações: trechos de cinco minutos, Silero VAD e parâmetros do decodificador ajustados.
- Tudo local: as gravações não saem do seu computador. Feito para o Claude Code, mas funciona também no terminal.

## Início rápido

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

A documentação completa (requisitos, instalação passo a passo, solução de problemas) está em inglês: **[README.md](../README.md)**.

## Licença

MIT · [LICENSE](../LICENSE)

## Autor

[Jindřich Fáborský](https://www.faborsky.com), profissional de marketing e educador de Brno, República Tcheca. Ensino profissionais de marketing a criar suas próprias ferramentas com IA.
